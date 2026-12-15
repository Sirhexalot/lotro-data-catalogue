# LOTRO catalogue data

A normalised catalogue of The Lord of the Rings Online: quests, deeds, items,
recipes, vendors, containers, instances, missions, encounter templates, birds,
landmarks, classes and the world tables — German, English and French, with
stable ids and the **relations between the entries already resolved**.

This is not a raw export. A raw export carries the client's property map
(`Quest_QuestTreasureDID`, `Usage_QuestRequirements`, `Quest_Category` …). Here
those are turned into fields and edges that can be read without knowing the
client's data model.

Built by [lotro-dat-exporter](https://github.com/Sirhexalot/lotro-dat-exporter)
from the client's own files. The website that consumes it is
[LOTRO Log Book](https://llb.sirhexalot.de/).

## Layout

One directory per day, named after the date; a later run of the same day
replaces its content. Every file is gzipped and pinned by size and SHA-256:

```
manifest.json              builds and the newest one
2026-12-07/
  manifest.json            files, groups, sizes, hashes
  catalogue.json.gz
  catalogue-details-de.json.gz
  ...
```

```sh
gunzip -c 2026-12-07/catalogue.json.gz | head -c 200
```

`manifest.json` in a build names the group of every file, so a consumer can
fetch only what it needs:

Sizes below are for the 2026-12-15 build.

| Group | Files | Packed |
|---|---|---|
| `quests` | `catalogue.json`, `catalogue-details-<lang>.json`, `edges-<lang>.json`, `npcs.json` | 27.5 MB |
| `items` | `items.json`, `item-edges.json`, `item-sets.json`, `item-stats.json`, `item-variants-<lang>.json` | 11.8 MB |
| `recipes` | `recipes.json`, `recipe-edges.json` | 0.7 MB |
| `vendors` | `vendors.json`, `vendor-edges.json` | 1.3 MB |
| `containers` | `containers.json`, `container-edges.json` | 10.6 MB |
| `instances` | `instances.json`, `instance-edges.json` | 0.1 MB |
| `landmarks` | `landmarks.json` | 0.3 MB |
| `classes` | `classes.json`, `class-enums.json`, `skills.json`, `effects.json`, `traits.json`, `trait-trees.json`, `races.json`, `professions.json` | 1.5 MB |
| `world` | `factions.json`, `travel.json`, `stats.json`, `mobs.json`, `disenchantments.json`, `titles.json`, `virtues.json`, `milestones.json`, `areas.json` | 4.6 MB |
| `mounts` | `mounts.json` | 0.04 MB |
| `tasks` | `tasks.json` | 0.2 MB |
| `baubles` | `baubles.json` | 0.01 MB |
| `collections` | `collections.json` | 0.002 MB |
| `relics` | `relics.json` | 0.06 MB |
| `birds` | `birds.json` | 0.09 MB |
| `encounters` | `encounters.json` | 0.43 MB |
| `other` | `allegiances.json`, `cosmetic-pets.json`, `dungeons.json`, `emotes.json`, `hobbies.json`, `housing.json`, `missions.json`, `reputation-modifiers.json`, `warbands.json` | 0.4 MB |

Everything is plain JSON inside the gzip; nothing is invented to fill a gap.

### Build 2026-12-15

The 2026-12-15 build packs the client patch of 09.12.2026 (`data_date:
2026-12-09`): 57 files, 62,515,825 bytes (59.6 MiB) packed, 924,622,460 bytes
unpacked. Record and edge counts stay at 15,702 quests, 5,536 deeds and
2,393,140 edges; the existing entities gain fields that were already in the
client export, and two optional entity files are added. The 2026-12-15 build
was refreshed after the area migration (catalogue schema 2) and now carries
the epic story model (catalogue schema 3):

- **Epic story model:** 1,554 epic quests (1,551 visible, 3 hidden developer
  placeholders) form 10 chains with 61 book sections and 908 chapter stations
  (Vol. I 159, Vol. II 87, Vol. III 169, Vol. IV 80, Vol. V 8, Before the
  Shadow 37, Black Book of Mordor 91, Legacy of Durin 75, Song of Waves and
  Wind 167, Verses of Victory 35). Every epic quest carries an `epic` object:
  `chain`, `chain_order`, optional `start`, `book`, `book_order`, `book_kind`,
  `role` (`chapter`, `instance`, `side`), optional `side_kind`, optional
  `station`, `chapter`, `order`, `counts_progress`, optional `variants` (other
  quest ids of the same chapter station) and optional `implies` (transitively
  earlier station ids of the same linear chain). `catalogue.json` gains
  top-level `epic_chains` (chains, books, station ids) and `epic_stations`
  (908 stations with sorted `members`, `implies`, `kind`, `order` and
  `counts_progress`). Before the Shadow is a starting epic (`start: true`).
  Implication is derived from the client graph, not chapter numbers alone, so
  parallel branches (Vol. I Book 3 Chapters 4-6), off-spine chapters (Black
  Book 3.2/3.3) and the unnumbered Halros choice (Vol. III Book 1 between
  Chapters 4 and 5) do not create false mandatory edges. Raw quest fields and
  `pq` are unchanged; `Quests_<lang>.lua` gains a nested `ep` table with short
  keys. Details and edges files also carry schema 3; their records are
  otherwise unchanged (the catalogue hash is pinned in files that reference
  it). Field contract and consumer recipe:
  [docs/catalogue-epic.md](https://github.com/Sirhexalot/lotro-dat-exporter/blob/main/docs/catalogue-epic.md).

- **Areas (`areas.json`) and area tree:** all 679 client class-690 area rows
  stay explicit (606 names, 52 duplicate names over 73 extra rows; 611
  assigned, 53 duplicate, 15 hidden test/placeholder rows). `area_tree` keeps
  8 regions and 78 zones and gains complete client geography: 638 area nodes
  (602 visible client areas under the client territory's zone, 8 hidden client
  nodes, 28 existing special names), with `client_ids` and `icon` on
  client-derived nodes and 9 self-named client areas merged into their zone
  node. 21 removed legacy keys are mapped in `area_aliases`. 527 quests and 12
  deeds moved to the client territory's zone / `(King's Gondor)` area;
  `located_in` edges and the structured fields follow. Thematic branches are
  unchanged. The area migration was published as schema 2 (`areas.json` is
  schema 1); schema 3 supersedes it with the epic story model above. Downstream
  `warbands.json` (21 area links) and source hashes in `birds.json`,
  `missions.json` and `encounters.json` changed accordingly.
- **Birds (`birds.json`):** 470 class-796 bird items with DE/EN/FR names,
  Elvish name and gloss, the class/subclass/type/found-in/habitats parsed from
  each localized Description block, `ItemQuality` quality with label, numeric
  `bird_type` with its exact client enum identifier `bird_type_label`
  (`HobbyBirdType`, 587203737; literal, not localized), numeric `bird_call` (a
  sound Data File ID without a name table), icons and background, and evidenced
  relations to `birding` and to 576 matched hobby area links (all 470 birds
  resolve in `items.json`).

- **Birds (`birds.json`):** 470 class-796 bird items with DE/EN/FR names,
  Elvish name and gloss, the class/subclass/type/found-in/habitats parsed from
  each localized Description block, `ItemQuality` quality with label, numeric
  `bird_type` with its exact client enum identifier `bird_type_label`
  (`HobbyBirdType`, 587203737; literal, not localized), numeric `bird_call` (a
  sound Data File ID without a name table), icons and background, and evidenced
  relations to `birding` and to 576 matched hobby area links (all 470 birds
  resolve in `items.json`).
- **Encounter templates (`encounters.json`):** all 1,579 client records of
  classes 2651 and 1368 (586 + 993): 415 missions, 173 finder templates, 1
  prototype and 990 private instance templates; 11 hidden (3 filtered, 1
  placeholder, 1 prototype, 6 test). Localized names/descriptions, WorldJoin
  type/cluster labels, group sizes, player limits, level bands, difficulty
  tiers, linked quest references, positive duration, delving flag, content
  layer, milestone and public-instance flag are read from the templates. The
  167 finder instances in `instances.json` and 415 missions in `missions.json`
  stay unchanged.

- **Items:** `value`, `icon_background`, `icon_shadow`, `icon_underlay`,
  `item_class` and localized `item_class_label` (152,232 items carry a class;
  the other 27 have no `Item_Class` property in the client).
- **Recipes:** `xp`, `guild`, `one_time`, localized `facility` (7,573 recipes;
  357 state no facility property) and `cooldown` in seconds resolved through
  the client's `CooldownControl` duration map (2,262 recipes: 64,800 s,
  237,600 s or 583,200 s).
- **Mobs:** localized classification labels (`genus_labels`, `species_label`,
  `sub_species_label`, `alignment_label`, `class_label`,
  `class_filter_label`), `gender`, `trophies`, `faction` and `areas` (the
  distinct placement areas with localized names from `geo-areas.json`; 17,800
  mobs). The comfort lists `quests` and `deeds` (sorted ids) are added by the
  post-catalogue `mob-targets` stage from the `targets` edges only: 3,091 mobs
  (2,894 with quests, 341 with deeds; 3,130 quest links and 350 deed links).
  The edge files stay the source for objective index and unresolved creatures;
  the mob and catalogue stages remain acyclic.
- **Emotes:** the four chat messages `first_person`, `third_person`,
  `first_person_target` and `third_person_target`; `hidden`
  (`Emote_HideInEmotesPage`, 25), `store` (`Emote_WebStoreItem`, 67) and
  `store_exclusive` (`Emote_MTXExclusive`, 43).
- **Virtues:** `trait_id`, `description`, `max_rank`, `min_level` and `icon`
  for all 20 records.
- **Titles:** `placement` (`before`/`after`) and the localized `template`.
- **Dungeons:** `requires` (trait needed to enter; 117 records).
- **Housing:** `characteristic_traits` with localized names (225 houses), and
  per homestead the template's `house_plots`, `initial_instances`,
  `rollout_step` and `occupancy_threshold` (no static total of neighbourhoods).
- **Hobbies:** all 10 title names resolved.
- **Travel:** `swift` and `paper_items` on every route, plus `sold_by` node ids
  on every route and `masters` travel-NPC ids where the selling nodes have one
  (5,301 routes).
- **Landmarks:** all 6,000 `placements` over 2,761 landmarks; the 2,473
  landmarks with a nonzero `MapNote_Discoverable` carry the raw enum code
  `map_note_discoverable` and its client key `map_note_discoverable_key`
  (enum 587202671, `Discoverable_lm_*`). It is an identity, not a boolean; 334
  zero values and 2 absent properties stay out and no `discoverable` flag is
  published.
- **Quests:** `contains_instance_quest`, `can_bestow_inside_instance`,
  `show_raid_in_journal`, `auto_share` and `pay_to_repeat_cost` (positive
  numeric client value only: 1,014 quests; 19 -1 and 19 0 values are omitted;
  no currency unit is proven, so none is attached); detail `targets` carry the
  client location fields `objective_index`, `condition_index`, `target_id`,
  `cell`, `block_x`, `block_y`, `local_x`, `local_y` and `local_z`.
- **Deeds:** `min_level`.

### Build 2026-12-14

The 2026-12-14 build packs the client patch of 09.12.2026 (`data_date:
2026-12-09`): 54 files, 51,230,492 bytes packed, 787,121,087 bytes unpacked.
Record and edge counts match 2026-12-13 (15,702 quests, 5,536 deeds and
2,393,140 edges in eight edge files). What is new is the explicit structure on
deeds and quests and the grown `area_tree`:

- Deeds and quests carry language-neutral `regions`, `zones`, `areas` and
  `place_sources` keys from `area_tree`; the existing localized `path` stays
  unchanged. The fields are identical in the DE, EN and FR lists.
- Deeds add `type`, `class`, `deed_filter`, `deed_tab` and `deed_group`.
  Among the 5,530 visible deeds: slayer 2,273, reputation 1,203, class 674,
  explorer 503, lore 501, event 375, race 1.
- Quests add `category_id`, `topic`, `class`, `origin`, `event` and
  `world_event_ids`. Among the 15,128 visible quests: regional 10,171, epic
  1,551, mission 699, event 652, instance 628, task 540, class 181, craft 154,
  allegiance 148, neighbour 111, special 99, origin 93, reputation 46, delving
  42, housing 13.
- `area_tree` grows from 218 to 655 keys: 8 regions, 78 zones and 569 areas
  (+435 area keys and +2 zone keys over 2026-12-13). `area_names` stays at
  1,610 entries.

The field rules and sources are documented in
`docs/catalogue-structure.md` of
[lotro-dat-exporter](https://github.com/Sirhexalot/lotro-dat-exporter).

### Build 2026-12-13

The 2026-12-13 build packs the client patch of 09.12.2026 (`data_date:
2026-12-09`): 54 files, 776,227,764 bytes unpacked. It adds four families the
2026-12-09 build did not carry:

| Family | File | Records |
|---|---|---|
| warband | `warbands.json` | 84 leaders, 97 warband quests |
| mission | `missions.json` | 415 (3 hidden) |
| relic | `relics.json` | 706 |
| barter requirement | `vendors.json` → `barter.profiles.*.requires` | 1,564 of 3,468 profiles, 1,654 requirement rows |

The build carries 2,393,140 edges in eight edge files.

## Entities

| Entity | Records |
|---|---|
| quest | 15,702 (15,128 visible) |
| deed | 5,536 |
| item | 152,259 |
| recipe | 7,930 |
| vendor / barterer | 2,293 |
| container (chest) | 5,736 |
| instance | 167 |
| landmark | 2,809 |
| item set | 2,223 |
| class | 12 playable + 7 monster-player |
| trait | 3,955 |
| skill | 13,685 |
| title | 3,153 |
| virtue | 20 |
| mount | 335 (293 in the collection) |
| task | 551 |
| bauble | 98 |
| collection | 29 (22 mount sets, 7 pet sets) |
| warband | 84 |
| mission | 415 (3 hidden) |
| encounter template | 1,579 (415 missions, 173 finder, 1 prototype, 990 private; 11 hidden) |
| bird | 470 |
| relic | 706 |
| area | 679 client rows; `area_tree`: 8 regions, 78 zones, 638 area nodes |

Hidden quests and deeds (test and developer content) stay in the data and are
**flagged**, not dropped, so a consumer can decide. See `hidden` /
`hidden_reason`.

### Area tree and area fields

`catalogue.json` is **schema 3** since the 2026-12-15 epic story model;
schema 2 in the same build introduced the complete area tree. `area_tree`
nodes have `key`, `labels` (DE/EN/FR) and `parent`. Client-derived
area nodes add `client_ids` (sorted 8-digit uppercase hex client area ids; one
node per zone and English name with all merged duplicates) and `icon` (nonzero
client `Area_Icon`). Hidden client nodes carry `hidden: true` and
`hidden_reason` (`test` or `placeholder`). The 9 zone nodes whose client area
has the same name as the zone carry `client_ids` and `icon` instead of a
duplicate area key. `area_aliases` maps the 21 removed legacy area keys
(13 old multiple assignments plus 8 spelling variants) to their canonical key;
consumers must resolve persisted old keys through it. The visible order stays
8 regions and 78 zones; `area_tree` has 724 keys (8 regions, 78 zones, 638
area nodes). `area_names` maps English area names to DE/EN/FR.

`areas.json` (schema 1, `kind: "areas"`) carries every client row keyed by
8-digit uppercase id: localized `name` (DE/EN/FR), `territory` id, `region` id,
`icon`, resolved `zone` (`zone:...` or null), `tree_key` (area node, or zone
node for self-merged rows, or null), `status` (`assigned`, `duplicate`,
`hidden`), `hidden`/`hidden_reason` (`test`/`placeholder`), `duplicate_of`
(canonical client id on duplicate rows) and `merged_into` (zone key on
self-merged rows). Top-level `regions`, `territories` and `areas` maps carry
the localized names and parents; `counts` records 5 regions, 86 territories
(82 names), 679 areas (606 names, 52 duplicate names / 73 extra rows), 611
assigned (602 to area nodes, 9 to zone nodes), 53 duplicate (49 / 4), 15
hidden (6 test, 9 placeholder; 8 in the tree, 7 unmapped in Hithaeglir and
Seamia), 9 merged zones (13 rows). The canonical client id is the lowest
8-digit hex id of a duplicate group; its icon is the node icon. Full field
rules are in `docs/sources.md` of
[lotro-dat-exporter](https://github.com/Sirhexalot/lotro-dat-exporter).

### Quest fields

| Field | Meaning |
|---|---|
| `id` | stable eight-digit hex id |
| `name` | display name |
| `level` | quest level |
| `epic` | epic story fields for epic-category quests: `chain`, `book`, `station`, `order`, `role`, `side_kind`, `counts_progress`, `variants`, `implies`, `start` (see `catalogue-epic.md`) |
| `min_level` | minimum character level where the source states one |
| `path` | area path as `[{key, label}]`, region → zone → area |
| `regions`, `zones`, `areas` | language-neutral keys from `area_tree` (`region:…`, `zone:…`, `area:Zone:Area`), sorted and unique; empty when no source evidences one |
| `place_sources` | provenance of the place fields (e.g. `quest_category:<code>`, `quest_category_alias:<label>`, `instance_cluster:<id>`, `did_position:<npc id>`, `locations:<area id>`, `path:<key>`) |
| `category_id` | raw client `Quest_Category` value |
| `topic` | journal topic: `regional`, `epic`, `mission`, `instance`, `event`, `class`, `origin`, `craft`, `task`, `delving`, `allegiance`, `neighbour`, `housing`, `special` or `reputation` |
| `class` | class keys from a class category and/or the required-class list, sorted; optional |
| `origin` | origin category (`Hobbit`, `Human`, `Elf`, `Dwarf`, `High Elf`, `Beorning`, `Stout-axe`, `River Hobbit`); optional |
| `event` | festival or event key (`yule`, `spring`, `summer`, `harvest_fall`, `farmers_faire`, `midsummer`, `anniversary`, `baggins_birthday`, `generic_festival`, `flower_event`, `durins_day`, `thorins_hall_craft`, `hobnanigans`); optional |
| `world_event_ids` | sorted unique raw world-event ids from the quest's requirement and objective fields; optional |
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

| Field | Meaning |
|---|---|
| `id`, `name`, `level`, `path` | stable id, localized name, level and the existing localized path |
| `regions`, `zones`, `areas` | language-neutral keys from `area_tree`, sorted and unique; `areas` is empty where no source names a sub-area |
| `place_sources` | provenance of the place fields; `path:<key>` marks the path fallback, other codes name client evidence (`monster_division`, `geo_area`, `quest_category`, `quest_ref`, `deed_ref`, `locations`, `did_position`) |
| `type` | one of `slayer`, `reputation`, `class`, `explorer`, `lore`, `event`, `race` from the client's `Accomplishment_Category` |
| `class` | class key for specific class deeds; absent for generic class deeds and non-class deeds |
| `deed_filter` | `explorer`, `reputation`, `lore` or `slayer` where the deed has a UI filter; optional |
| `deed_tab` | client UI tab number (`Accomplishment_UITab`) |
| `deed_group` | group of the tab from the client's deed UI groups; optional |
| `lotro_points`, `reputation` | where the source states them |
| `monster_play`, `fellowship`, `repeatable` | flags |
| `replaced_by` | older duplicate id |
| `hidden`, `hidden_reason` | excluded from display |

### Mount fields

`id`, `name`, `description`, `source` (the collection's own sentence on where
the mount comes from), `hidden` (not listed in the Mounts collection), `store`
(sold in the LOTRO Store), `icon`, `variants`.

A mount is one collectible, not one record: a mount for both rider sizes has two
client skills, listed under `variants` with their own `id`, `size` (`horse`,
`pony` or absent when the name states none), `name`, `description`, `model` and
`icon`. The entry's `name` is the tall-rider variant's. War-steed skills are not
collectible mounts and are not in this file.

### Task fields

`id`, `name`, `description`, `level`, `hand_in` (item id, name, number),
`faction` (id, name, reputation tier), `max_times` (`-1` = no limit) and
`objectives` (the board's texts: progress, billboard, role success and failure).

A task is a quest record with the client's task category; its quest is in
`catalogue.json` as well. The German game word is "Auftrag", an ordinary quest
is an "Aufgabe".

### Bauble fields

`id`, `name`, `description`, `source` (left out where it only repeats the
description), `hidden`, `store`, `icon`.

A bauble is one record, without the mount's size pair. The panel membership
comes from the client's bauble directory; two category-166 placeholder skills
are not listed and are not part of this file.

### Collection fields

`id`, `name`, `tab` (`mounts` or `pets`), `pieces` (mount or pet skill ids,
joining the mount catalogue's variant ids), `titles` (the rendered reward
title, absent when the set grants none) and `races` (the race keys the set is
restricted to, absent when it is not).

The client files the two rider sizes as two sets with the same name, once for
hobbit/dwarf and once for man/elf/beorning/high-elf.

Fields are **sparse by design**: a record carries only what the source evidences.
A missing field means "not stated", never "zero" or "no".

### Warband, mission, encounter, bird and relic fields

A warband is one landscape leader, keyed by its creature id: localized name,
title and description, level, area path and area, the places it patrols, its
warband quests and deeds, whether it repeats, its group size, reputation, loot
and `min_level` where stated. The client has no warband object; the row is built
from the warband quest's kill objective and its title prefix.

A mission is keyed by its client id: localized name and description, level band,
player and group sizes, difficulty tiers, `delving_eligible`, linked quest, area
path and area, repeatability, loot, `requires` and `hidden` (with
`hidden_reason`) for the three test entries. A field appears only where the
source states it.

An encounter template is keyed by its client id: `class_index`, structural
`kind` (`mission`, `finder_instance`, `prototype` or `private_instance`),
localized name and description, optional `encounter_type`, WorldJoin `type`/
`type_label` and `cluster_id`/`cluster`, `group_sizes`, `max_players`, `levels`,
`difficulty_tiers`, linked quest ids (`quest`, `quests`, `featured_instance`,
`associated_quests`, `random_bestowal_quests`, `epic_quest`), positive
`duration_minutes`, `delving_eligible`, `content_layer`, `milestone`,
`public_instance` and `hidden`/`hidden_reason` for test, prototype and
hidden-quest templates. All 1,579 templates of classes 2651 and 1368 are in
this file; `instances.json` remains the 167-entry finder selection and
`missions.json` the 415 mission subset.

A bird is keyed by its class-796 client id (the same key as `items.json`):
localized cleaned `name`, the raw `description` block with real line breaks,
parsed localized `class`, `subclass`, `type`, `found_in` and `habitats`,
`elvish_name` and `elvish_gloss`, `quality` (`code`, item key and localized
enum `label`), numeric `bird_type` and `bird_call`, `icon`, `icon_large`,
`icon_background`, `hobby`/`hobby_id` (`birding`) and `areas` with the area
record id and names, `min_proficiency`/`max_proficiency`, `weight`,
`catalogue_area` and the matched `area_key`. Parsing rules and label sources
are documented in `docs/sources.md` of the exporter repository.

A relic is keyed by its client id: localized name, `type` and `types`
(`SETTING`, `GEM`, `RUNE`, `CRAFTED_RELIC`), tier, item level, the slots it fits
(`container_slots`, `slots`), deconstruction value, stats, refund, and where
present `required_item_level`, `min_level`, sealed items, relic lists, treasure
groups, class restrictions, extra stats and effects. A relic's stats resolve
through `stats.json`; none are unresolved in this build.

### Barter requirements

`vendors.json` carries the barter profiles under `barter.profiles`. A profile
that the vendor gates carries `requires`, one entry per requirement: faction
(with tier), quest, world event (with the client's text), class list,
`min_level` or `monster_player`. In this build 1,564 of 3,468 profiles state
requirements, 1,654 rows in all. The values are the client's, kept as stated;
they are not turned into edges.

## Relations

This is what the raw DAT export does not give you — it carries the client's
property map instead. LOTRO Companion's XML *does* carry the same references, but
embeds them per object: a quest holds its bestower, its maps and its rewards as
child elements. Here they are one flat list, one direction stored, the inverse
left to the consumer — about 70,000 rows per language, spanning quests and deeds
in one shape.

```jsonc
{ "from": {"type": "quest", "id": "70000003"},
  "to":   {"type": "item",  "id": "70000D75"},
  "kind": "reward",
  "attributes": {"quantity": 1, "selectable": false},
  "source": "rw" }
```

`source` names the field the edge came from. An edge without a source is not
written. 2,393,140 edges in this build, in eight files.

### Vocabulary

| Kind | From → to | Meaning | Edges |
|---|---|---|---|
| `prerequisite` | quest/deed → quest/deed | needs the target first | 23,961 |
| `reward` | quest/deed → item | the entry gives that item | 69,642 |
| `grants` | quest/deed → title, virtue, trait, emote | grants it without being a reward item | 10,377 |
| `bestowed_by` | quest/deed → npc | the quest's bestowal role names that NPC | 34,590 |
| `follows` | quest → quest | the quest's next-quest link | 10,272 |
| `located_in` | quest/deed → area | belongs to that area; `attributes.level` says which level of the tree | 100,737 |
| `detects` | quest/deed → landmark | the entry detects that landmark | 7,290 |
| `targets` | quest/deed → mob | an objective names that creature | 10,440 |
| `counts` | deed → quest/deed | an objective wants that entry completed | 18,375 |
| `requires` | quest/deed → race, faction, profession, trait, effect, rank, level, world event | the permission blob requires it | 13,830 |
| `ingredient` | recipe → item | the target is used up | 29,038 |
| `result` | recipe → item | the target is produced | 12,491 |
| `member_of` | item → set | the target is a set | 11,159 |
| `same_as` | item → item | the member points at its variant group's representative | 62,451 |
| `requires_class` | item → class | restricted to that class; a multi-class item yields one edge per class | 32,522 |
| `requires_level` | item → level | restricted to that character level | 149,765 |
| `sold_by` | item → vendor | the vendor sells it | 91,820 |
| `bartered_for` | item → vendor | the vendor hands it out for barter | 103,113 |
| `dropped_in` | item → container | it can drop there; the per-class chance is in `containers.json` | 1,601,101 |
| `part_of` | instance → cluster | the finder category it belongs to | 166 |

### Stored or derived

| Edge | Comes from |
|---|---|
| `prerequisite` | the requirement blob of the source record, resolved |
| `reward`, `grants` | the reward table the entry points at, resolved to items, titles, virtues, traits |
| `bestowed_by`, `follows` | the quest's bestowal roles and next-quest link |
| `targets`, `counts` | the objective events, resolved to creatures and quest/deed entries |
| `requires` | the permission blob of the source record, resolved per requirement kind |
| `located_in` | the map path assigned during the build |
| `detects` | the landmark reference in the source record |
| `same_as` | identical name in DE/EN/FR plus category and slot; the lowest id represents the group |
| `member_of`, `requires_*` | the item record's own fields |
| `sold_by`, `bartered_for` | the vendor stock and the barter profiles |
| `dropped_in` | the container's loot tables, resolved with the client's rules |
| `part_of` | the finder's encounter category |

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
- `dropped_in` carries no chance; the per-class chance is in `containers.json`.
- `requires_class` names every class the item binds; the class table holds the
  playable classes only, so monster-player classes stay references without a
  record.
- Multiplicity is observed, not guaranteed.

## Area tree

`catalogue.json` carries `area_tree` (keys, labels, parent) and `area_names`
(display names per area key), so `located_in` targets can be rendered without a
second source. In the 2026-12-14 build the tree holds 655 keys (8 regions, 78
zones, 569 areas); the explicit deed and quest structure fields added 435 area
keys and 2 zone keys over 2026-12-13.

## Schema and stability

| Value | Meaning |
|---|---|
| `schema: 3` | the format of these data files (catalogue schema 3 since 2026-12-15; schema 2 added the area tree, schema 3 the epic story model) |
| `generator_version` | the release of the tool that wrote them (`llb.__version__`) |
| `builder_schema: 4` | the revision of the builder logic that produced them |
| `data_date` | the client patch date the build comes from (present in newer builds) |

The format, the generator and the builder revision are deliberately separate:
the format can stay at `schema: 1` while the tool moves on, and a builder
revision says nothing about the format. `data_date` is provenance, not a
version. The
generator version is a statement, not a check — the validator only reports it.

- Field and edge names are **stable within a schema**. A removal or rename gets
  a new schema number and a note here; schema 3 only adds fields.
- New optional fields can appear without a version bump; consumers must ignore
  unknown fields.
- A build's `manifest.json` records the files, groups, sizes and hashes.
  Compare it before and after an update.

## Limits

- **No character state.** Nothing here knows what a player has completed.
- **No completeness claim.** A missing relation means the source had none, the
  target is outside this dataset, or the builder does not emit that kind.
- **Game text.** Names and descriptions are the game's, not ours.
- The non-quest requirement kinds of the game (race, faction, profession,
  trait, effect, glory rank, difficulty, level cap, world event) are fields on
  the record and, where the build resolves them, `requires` edges carrying the
  kind; a requirement the build cannot resolve stays a field.

## Provenance

Built from an export of the client's own data files, with the reference tables
(maps, land blocks, labels) read from the client as well. The build is
reproducible with
[lotro-dat-exporter](https://github.com/Sirhexalot/lotro-dat-exporter)
(`python3 -m llb.catalogue.all`); the fields each value comes from are named in
that repository's `docs/sources.md`.

## Rights

The code and the structure of this repository are Apache 2.0. The texts are game
content and belong to their rights holders (Standing Stone Games and the Tolkien
rights holders); no licence here covers them. The data is provided as a fan
project, generated from one's own game installation, in the same spirit as other
community catalogues.

## Checking the files

```sh
python3 validate_catalogue.py
python3 validate_catalogue.py --build 2026-12-07
```

Verifies the manifest against the files (packed and unpacked sizes and hashes),
that the three languages carry the same ids, that the epic chains, stations and
per-quest `epic` fields agree across languages and are internally consistent,
that every edge starts at an entity this dataset holds, that every target type
this dataset holds resolves, and that every edge kind belongs to the closed
vocabulary.
