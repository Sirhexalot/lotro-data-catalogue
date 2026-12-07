#!/usr/bin/env python3
"""Check the catalogue files against the manifest and against each other.

Checks:
  1. every file listed in manifest.json exists, with the recorded size and SHA-256
  2. all three languages carry the same quest and deed ids
  3. every edge starts at a quest or deed that exists in the catalogue
  4. edges that point into this dataset (quest, deed, area) resolve;
     targets outside it (items, titles, virtues, traits, landmarks) are counted
     and reported, not treated as errors

Exit code 0 when everything checks out, 1 otherwise.

    python3 validate_catalogue.py
    python3 validate_catalogue.py --data /path/to/dataset
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
INTERNAL = {"quest", "deed", "area"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data", type=Path, default=HERE)
    args = parser.parse_args()
    root = args.data

    problems: list[str] = []
    notes: list[str] = []

    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        print(f"missing {manifest_path}")
        return 1
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    # 1. files, sizes, hashes
    for entry in manifest.get("files", []):
        path = root / entry["name"]
        if not path.is_file():
            problems.append(f"{entry['name']}: missing")
            continue
        size = path.stat().st_size
        if size != entry["size"]:
            problems.append(f"{entry['name']}: size {size} != {entry['size']}")
            continue
        digest = sha256(path)
        if digest != entry["sha256"]:
            problems.append(f"{entry['name']}: sha256 mismatch")
        else:
            notes.append(f"{entry['name']}: ok ({size // 1024} KiB)")

    catalogue = json.loads((root / "catalogue.json").read_text(encoding="utf-8"))
    locales = catalogue.get("locales", [])
    if sorted(locales) != sorted(manifest.get("locales", [])):
        problems.append("locales in catalogue.json and manifest.json differ")

    # 2. same ids in every language
    ids: dict[str, dict[str, set[str]]] = {}
    for kind in ("quests", "deeds"):
        per_locale = {}
        for locale in locales:
            per_locale[locale] = {row["id"] for row in catalogue.get(kind, {}).get(locale, [])}
        base_locale = locales[0]
        base = per_locale[base_locale]
        for locale in locales[1:]:
            if per_locale[locale] != base:
                problems.append(f"{kind}: ids differ between {base_locale} and {locale}")
        ids[kind] = per_locale[base_locale]
        notes.append(f"{kind}: {len(base)} ids in {len(locales)} languages")

    areas = {entry["key"] for entry in catalogue.get("area_tree", [])}
    known = {"quest": ids["quests"], "deed": ids["deeds"], "area": areas}

    # 3./4. edges
    external: dict[str, int] = {}
    for locale in locales:
        edges_path = root / f"edges-{locale}.json"
        if not edges_path.is_file():
            problems.append(f"edges-{locale}.json: missing")
            continue
        payload = json.loads(edges_path.read_text(encoding="utf-8"))
        edges = payload.get("edges", [])
        bad = 0
        for edge in edges:
            src, dst, kind = edge["from"], edge["to"], edge["kind"]
            if not edge.get("source"):
                problems.append(f"{locale}: edge without source ({kind} {src['id']})")
                bad += 1
            if src["type"] in known and src["id"] not in known[src["type"]]:
                problems.append(f"{locale}: {kind}: unknown source {src['type']} {src['id']}")
                bad += 1
            if dst["type"] in INTERNAL:
                if dst["id"] not in known[dst["type"]]:
                    other = "deed" if dst["type"] == "quest" else "quest"
                    if dst["id"] in known[other]:
                        problems.append(
                            f"{locale}: {kind}: {src['id']} points at {other} {dst['id']} "
                            f"but the edge says {dst['type']}")
                    else:
                        problems.append(
                            f"{locale}: {kind}: unknown target {dst['type']} {dst['id']}")
                    bad += 1
            else:
                external[dst["type"]] = external.get(dst["type"], 0) + 1
        notes.append(f"edges-{locale}.json: {len(edges)} edges, {bad} problems")

    if external:
        summary = ", ".join(f"{t} {n}" for t, n in sorted(external.items(), key=lambda kv: -kv[1]))
        notes.append(f"edge targets outside this dataset: {summary}")

    for note in notes:
        print(note)
    if problems:
        print()
        for problem in problems[:50]:
            print(f"PROBLEM {problem}")
        if len(problems) > 50:
            print(f"… and {len(problems) - 50} more")
        return 1
    print("\nall checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
