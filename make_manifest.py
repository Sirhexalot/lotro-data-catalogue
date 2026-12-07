#!/usr/bin/env python3
"""Write manifest.json for the catalogue files in this directory.

Records the schema versions, the per-language counts and the size and SHA-256 of
every data file, so a consumer can verify what they downloaded and notice a
change between two builds.

    python3 make_manifest.py
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = ["catalogue.json"]
DETAIL = ["catalogue-details-en.json", "catalogue-details-de.json", "catalogue-details-fr.json"]
EDGES = ["edges-en.json", "edges-de.json", "edges-fr.json"]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    catalogue = json.loads((HERE / "catalogue.json").read_text(encoding="utf-8"))
    files = []
    for name in DATA + DETAIL + EDGES:
        path = HERE / name
        if not path.is_file():
            print(f"missing {name}")
            return 1
        files.append({"name": name, "size": path.stat().st_size, "sha256": sha256(path)})

    manifest = {
        "schema": catalogue.get("schema"),
        "builder_schema": catalogue.get("builder_schema"),
        "kind": catalogue.get("kind"),
        "locales": catalogue.get("locales", []),
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "counts": catalogue.get("counts", {}),
        "edges": {},
        "files": files,
    }
    for locale in manifest["locales"]:
        path = HERE / f"edges-{locale}.json"
        payload = json.loads(path.read_text(encoding="utf-8"))
        manifest["edges"][locale] = len(payload.get("edges", []))

    (HERE / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"manifest.json written: {len(files)} files, "
          f"{sum(f['size'] for f in files) // (1 << 20)} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
