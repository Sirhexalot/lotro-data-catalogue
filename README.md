# LOTRO catalogue data

A normalised catalogue of quests and deeds from The Lord of the Rings Online:
German, English and French, with stable ids and the **relations between entries
already resolved**.

This is not a raw export. A raw export carries the client's property map
(`Quest_QuestTreasureDID`, `Usage_QuestRequirements`, `Quest_Category` …). Here
those are turned into fields and edges that can be read without knowing the
client's data model.

Built by [lotro-dat-exporter](https://github.com/Sirhexalot/lotro-dat-exporter)
from the client's own files. The website that consumes it is
[LOTRO Log Book](https://llb.sirhexalot.de/).

## Files

| File | Size | Content |
|---|---|---|
| `catalogue.json` | 20 MB | one file for all three languages: quests, deeds, area tree, counts, sources |
| `catalogue-details-en.json` | 34 MB | descriptions, steps and objectives, English |
| `catalogue-details-de.json` | 36 MB | idem, German |
| `catalogue-details-fr.json` | 36 MB | idem, French |
| `edges-en.json` | 10 MB | typed relations, English names |
| `edges-de.json` | 10 MB | idem, German |
| `edges-fr.json` | 10 MB | idem, French |
| `manifest.json` | small | schema versions, counts, sizes, SHA-256 per file |
| `validate_catalogue.py` | small | checks the files against the manifest and each other |

Everything is plain JSON, uncompressed, one record per line where lists appear,
so a file can be opened, searched and diffed without tooling.

## Entities

Counts are identical in all three languages; only display text differs.

| Entity | Records | Visible |
|---|---|---|
| quest | 15,692 | 15,118 |
| deed | 5,534 | 5,528 |

Hidden entries (test and developer content) stay in the data and are **flagged**,
not dropped, so a consumer can decide. See `hidden` / `hidden_reason`.

### Quest fields

| Field | Meaning |
|---|---|
| `id` | stable eight-digit hex id |
| `name` | display name |
| `level` | quest level |
| `min_level` | minimum character level where the source states one |
| `path` | area path as `[{key, label}]`, region → zone → area |
| `step_count` | number of steps |
| `giver`, `giver_position` | quest giver name and map position (map id, coordinates) |
| `reputation` | reputation gain, with faction and tier where stated |
| `requires_quests`, `requires_any`, `requires_other` | prerequisites: all, one of, and non-quest conditions |
| `previous_quests`, `next_quest` | chain context |
| `repeatable`, `daily_reset`, `time_limit` | repetition and time rules |
| `session_play`, `monster_play`, `scaling`, `instance`, `fellowship` | flags |
| `mutually_exclusive` | quest that rules this one out |
| `lotro_points` | where the source states them |
| `hidden`, `hidden_reason` | excluded from display |

### Deed fields

`id`, `name`, `level`, `path`, `lotro_points`, `reputation`, `monster_play`,
`fellowship`, `replaced_by` (older duplicate id), `repeatable`, `hidden`,
`hidden_reason`.

Fields are **sparse by design**: a record carries only what the source evidences.
A missing field means "not stated", never "zero" or "no".

## Relations

This is the part that a raw export does not give you. Relations are one flat
list, one direction stored, the inverse left to the consumer.

```jsonc
{ "from": {"type": "quest", "id": "70000003"},
  "to":   {"type": "item",  "id": "70000D75"},
  "kind": "reward",
  "attributes": {"quantity": 1, "selectable": false},
  "source": "rw" }
```

`source` names the field the edge came from. An edge without a source is not
written.

### Vocabulary

| Kind | From → to | Meaning |
|---|---|---|
| `prerequisite` | quest/deed → quest/deed | needs the target first |
| `reward` | quest/deed → item | the entry gives that item |
| `grants` | quest/deed → title, virtue, trait, emote | grants it without being a reward item |
| `located_in` | quest/deed → area, region | belongs to that area; `attributes.level` says which level of the tree |
| `detects` | quest/deed → landmark | the entry detects that landmark |
| `ingredient` | recipe → item | the target is used up |
| `result` | recipe → item | the target is produced |
| `member_of` | item → set | the target is a set |
| `sold_by` | item → vendor | the target sells it |
| `bartered_for` | item → vendor | the vendor hands it out for barter |
| `dropped_in` | item → instance/chest | loot with tier, class and chance |
| `part_of` | instance → cluster, area | structural grouping |
| `same_as` | any → any | duplicate or variant |
| `requires_class` | any → class | restricted to a class |
| `requires_level` | any → level | restricted to a level |

Used today by this dataset: `located_in` (33,196), `reward` (23,201),
`prerequisite` (7,979), `grants` (3,450), `detects` (2,430) — 70,256 edges per
language. The remaining kinds belong to items, recipes and vendors and arrive
with those tables.

### Stored or derived

| Edge | Comes from |
|---|---|
| `prerequisite` | the requirement blob of the source record, resolved |
| `reward`, `grants` | the reward table the entry points at, resolved to items, titles, virtues, traits |
| `located_in` | the map path assigned during the build |
| `detects` | the landmark reference in the source record |

A `prerequisite` is a source fact. Its target type is not guessed: quests and
deeds share one id space, so the target's record decides whether the edge says
`quest` or `deed`. A requirement that points at an id the catalogue does not
hold (5 quests ask for `70000D8B`) is not written as an edge; the target id is
listed in the file's `unresolved` array instead. `located_in` is computed: the
path assignment is the build's decision and is reproducible, not an independent
record.

### What an edge does not say

- It does not say a character may reach the target.
- It does not say the relation is reciprocal; the inverse is not stored.
- `located_in` is a catalogue classification, not an exact position.
- Multiplicity is observed, not guaranteed.

## Area tree

`catalogue.json` carries `area_tree` (keys, labels, parent) and `area_names`
(display names per area key), so `located_in` targets can be rendered without a
second source.

## Schema and stability

| Value | Meaning |
|---|---|
| `schema: 1` | this data format |
| `builder_schema: 3` | the builder revision that produced it |

- Field and edge names are **stable within schema 1**. A removal or rename gets a
  new schema number and a note here.
- New optional fields can appear without a version bump; consumers must ignore
  unknown fields.
- `manifest.json` records the build, the counts and the file hashes. Compare it
  before and after an update.

## Limits

- **Quests and deeds only.** Items, recipes and vendors are built by the same
  exporter but are not part of this repository yet.
- **No character state.** Nothing here knows what a player has completed.
- **No completeness claim.** A missing relation means the source had none, the
  target is outside this dataset, or the builder does not emit that kind.
- **Game text.** Names and descriptions are the game's, not ours.

## Provenance

Built from an export of the client's own data files, with the reference tables
(maps, land blocks, labels) read from the client as well. The build is
reproducible with
[lotro-dat-exporter](https://github.com/Sirhexalot/lotro-dat-exporter); the
fields each value comes from are named in that repository's `docs/sources.md`.

## Rights

The code and the structure of this repository are Apache 2.0. The quest and deed
texts are game content and belong to their rights holders (Standing Stone Games
and the Tolkien rights holders); no licence here covers them. The data is
provided as a fan project, generated from one's own game installation, in the
same spirit as other community catalogues.

## Checking the files

```sh
python3 validate_catalogue.py
```

Verifies the manifest against the files (sizes, hashes), that the three
languages carry the same ids, and that every edge points at an id that exists in
the catalogue.
