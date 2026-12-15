#!/usr/bin/env python3
"""Check one build of this dataset against its manifest and itself.

Checks:
  1. every file in the build manifest exists, with the recorded gzip size and
     SHA-256, and unpacks to the recorded size and SHA-256
  2. all three languages carry the same quest and deed ids
  3. every edge starts at an entity this dataset holds
  4. every edge target of a type this dataset holds resolves; the other target
     types (virtue, emote, level) are counted and reported, not treated as
     errors
  5. every edge kind belongs to the closed vocabulary

Exit code 0 when everything checks out, 1 otherwise.

    python3 validate_catalogue.py
    python3 validate_catalogue.py --build 2026-12-07
    python3 validate_catalogue.py --dataset /path/to/dataset
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOCABULARY = {
    'prerequisite', 'reward', 'grants', 'ingredient', 'result', 'member_of',
    'sold_by', 'bartered_for', 'dropped_in', 'detects', 'located_in', 'part_of',
    'same_as', 'requires_class', 'requires_level', 'requires', 'bestowed_by',
    'follows', 'targets', 'counts',
}
EDGE_FILES = ('edges-de.json', 'edges-en.json', 'edges-fr.json',
              'item-edges.json', 'recipe-edges.json', 'vendor-edges.json',
              'container-edges.json', 'instance-edges.json')


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path):
    with gzip.open(path, 'rb') as handle:
        return json.loads(handle.read().decode('utf-8'))


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--dataset', type=Path, default=HERE)
    parser.add_argument('--build', default=None,
                        help='build directory name; default: the newest')
    args = parser.parse_args()

    root = args.dataset
    index_path = root / 'manifest.json'
    if not index_path.is_file():
        print('missing %s' % index_path)
        return 1
    index = json.loads(index_path.read_text(encoding='utf-8'))
    build_name = args.build or index.get('latest')
    if not build_name:
        print('no build in %s' % index_path)
        return 1
    build = root / build_name
    manifest_path = build / 'manifest.json'
    if not manifest_path.is_file():
        print('missing %s' % manifest_path)
        return 1
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))

    problems: list[str] = []
    notes: list[str] = []
    version = manifest.get('generator_version')
    notes.append('generator_version: %s' % (version if version else 'missing (older build)'))

    # 1. files, sizes, hashes (packed and unpacked)
    for entry in manifest.get('files', []):
        path = build / entry['name']
        if not path.is_file():
            problems.append('%s: missing' % entry['name'])
            continue
        packed = path.read_bytes()
        if len(packed) != entry['size']:
            problems.append('%s: size %d != %d' % (entry['name'], len(packed), entry['size']))
            continue
        if sha256(packed) != entry['sha256']:
            problems.append('%s: sha256 mismatch' % entry['name'])
            continue
        raw = gzip.decompress(packed)
        if len(raw) != entry['uncompressed_size']:
            problems.append('%s: unpacked size differs' % entry['name'])
        elif sha256(raw) != entry['uncompressed_sha256']:
            problems.append('%s: unpacked sha256 mismatch' % entry['name'])
        else:
            notes.append('%s: ok (%.1f MB)' % (entry['name'], len(packed) / 1048576))

    def data(name):
        path = build / (name + '.gz')
        return read_json(path) if path.is_file() else None

    # 2. ids, identical in every language
    catalogue = data('catalogue.json')
    if catalogue is None:
        print('catalogue.json missing')
        return 1
    locales = catalogue.get('locales', [])
    ids: dict[str, dict[str, set[str]]] = {}
    for kind in ('quests', 'deeds'):
        per_locale = {}
        for locale in locales:
            per_locale[locale] = {row['id'] for row in catalogue.get(kind, {}).get(locale, [])}
        base = per_locale.get(locales[0], set())
        for locale in locales[1:]:
            if per_locale[locale] != base:
                problems.append('%s: ids differ between %s and %s'
                                % (kind, locales[0], locale))
        ids[kind] = base
        notes.append('%s: %d ids in %d languages' % (kind, len(base), len(locales)))

    # 3./4. known ids per entity type
    known: dict[str, set[str]] = {
        'quest': ids['quests'],
        'deed': ids['deeds'],
        'area': {entry['key'] for entry in catalogue.get('area_tree', [])},
    }
    for old_key, new_key in (catalogue.get('area_aliases') or {}).items():
        if new_key not in known['area']:
            problems.append('catalogue.json: area alias %s -> unknown %s'
                            % (old_key, new_key))
        if old_key in known['area']:
            problems.append('catalogue.json: aliased area key still in tree: %s'
                            % old_key)
    area_rows = data('areas.json')
    if area_rows is not None:
        rows = area_rows.get('areas') or {}
        if area_rows.get('count') != len(rows):
            problems.append('areas.json: count != rows')
        mapped = 0
        for aid, row in rows.items():
            key = row.get('tree_key')
            if key:
                mapped += 1
                if key not in known['area']:
                    problems.append('areas.json: %s points at unknown area %s'
                                    % (aid, key))
            if row.get('status') not in ('assigned', 'duplicate', 'hidden'):
                problems.append('areas.json: %s bad status %r'
                                % (aid, row.get('status')))
            if row.get('duplicate_of') and row['duplicate_of'] not in rows:
                problems.append('areas.json: %s unknown duplicate_of %s'
                                % (aid, row['duplicate_of']))
            if row.get('status') in ('assigned', 'duplicate') and not key:
                problems.append('areas.json: %s without tree key' % aid)
        notes.append('areas.json: %d client rows, %d mapped to area_tree'
                     % (len(rows), mapped))
    items = data('items.json')
    if items:
        known['item'] = set(items.get('items') or {})
    recipes = data('recipes.json')
    if recipes:
        known['recipe'] = {row['id'] for row in recipes.get('recipes') or []}
    vendors = data('vendors.json')
    if vendors:
        known['vendor'] = set(vendors.get('vendors') or {})
    containers = data('containers.json')
    if containers:
        known['container'] = set(containers.get('containers') or {})
    instances = data('instances.json')
    if instances:
        rows = instances.get('instances') or []
        known['instance'] = {row['id'] for row in rows}
        known['cluster'] = {str(row['cluster_id']) for row in rows
                            if row.get('cluster_id') is not None}
    landmarks = data('landmarks.json')
    if landmarks:
        known['landmark'] = set(landmarks.get('landmarks') or {})
    sets = data('item-sets.json')
    if sets:
        known['set'] = {row['id'] for row in sets.get('sets') or []}
    classes = data('classes.json')
    if classes:
        known['class'] = {row['key'] for row in classes.get('classes') or []}
        # Monster-player classes have no class record; the file lists them so
        # item bindings resolve instead of dangling.
        known['class'] |= {row['key'] for row in classes.get('monster_play') or []}
    virtues = data('virtues.json')
    if virtues:
        known['virtue'] = {row['id'] for row in virtues.get('virtues') or []}
    npcs = data('npcs.json')
    if npcs:
        known['npc'] = set((npcs.get('npcs') or {}).keys())
    races = data('races.json')
    if races:
        known['race'] = set((races.get('races') or {}).keys())
    professions = data('professions.json')
    if professions:
        known['profession'] = set((professions.get('professions') or {}).keys())
    factions = data('factions.json')
    if factions:
        known['faction'] = set((factions.get('factions') or {}).keys())
    mobs = data('mobs.json')
    if mobs:
        known['mob'] = set((mobs.get('mobs') or {}).keys())
    # effects.json only covers the effects of sets and traits; a quest
    # requirement may name another one, so effect targets stay external.
    titles = data('titles.json')
    if titles:
        known['title'] = set(titles.get('titles') or {})
    traits = data('traits.json')
    if traits:
        known['trait'] = {'%08X' % (row['id'] & 0xffffffff)
                          for row in traits.get('traits') or []}

    # 5. edges
    external: dict[str, int] = {}
    kinds: set[str] = set()
    for name in EDGE_FILES:
        payload = data(name)
        if payload is None:
            if name.startswith('edges-'):
                problems.append('%s: missing' % name)
            continue
        edges = payload.get('edges') or []
        unknown = set(payload.get('vocabulary') or []) - VOCABULARY
        if unknown:
            problems.append('%s: unknown vocabulary %s' % (name, sorted(unknown)))
        bad = 0
        for edge in edges:
            src, dst, kind = edge['from'], edge['to'], edge['kind']
            kinds.add(kind)
            if kind not in VOCABULARY:
                problems.append('%s: unknown kind %s' % (name, kind))
                bad += 1
            if not edge.get('source'):
                problems.append('%s: edge without source (%s %s)' % (name, kind, src['id']))
                bad += 1
            if src['type'] in known and src['id'] not in known[src['type']]:
                problems.append('%s: %s: unknown source %s %s'
                                % (name, kind, src['type'], src['id']))
                bad += 1
            if dst['type'] in known:
                if dst['id'] not in known[dst['type']]:
                    problems.append('%s: %s: unknown target %s %s'
                                    % (name, kind, dst['type'], dst['id']))
                    bad += 1
            else:
                external[dst['type']] = external.get(dst['type'], 0) + 1
        notes.append('%s: %d edges, %d problems' % (name, len(edges), bad))

    missing_kinds = VOCABULARY - kinds
    if missing_kinds:
        notes.append('kinds without an edge in this build: %s'
                     % ', '.join(sorted(missing_kinds)))

    for note in notes:
        print(note)
    if external:
        summary = ', '.join('%s %d' % (kind, count)
                            for kind, count in sorted(external.items(), key=lambda kv: -kv[1]))
        notes.append('targets outside this dataset: %s' % summary)
        print(notes[-1])
    if problems:
        print()
        for problem in problems[:50]:
            print('PROBLEM %s' % problem)
        if len(problems) > 50:
            print('... and %d more' % (len(problems) - 50))
        return 1
    print('\nall checks passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
