# Corpus and seed data

Everything MICA's two graphs are built from. All 180 evidence documents are fictional, written for this demo. The aircraft, weapon and country names are real; the events, organisations and reports are not.

## What is here

| Path | What it is |
|---|---|
| `fighter_aircraft_dataset_v10.csv` | Kaggle [Military Aircraft Dataset](https://www.kaggle.com/datasets/oxcartcorporation/military-aircraft-dataset) by OXCART, CC0. 48 aircraft; nine are used. |
| `load_csv.py` | Parses the CSV and synthesises tolerance bands (RCS ±15%, combat radius ±10%, max speed ±5%). |
| `synthetic_data.json` | Hand-authored layer the dataset lacks: weapons, defensive systems, operator countries, and the edges between them and the aircraft. |
| `autograph_package/evidence/` | The 180 evidence documents (108 PDF, 72 txt), 20 per aircraft. This is what was uploaded to ArangoDB's AutoGraph importer. |
| `autograph_package/aircraft_kg_base_data.md` | The baseline workbook as seven Markdown tables, uploaded alongside the evidence. The importer no longer accepts `.xlsx`. |
| `evidence_content.py` | Source of all 180 documents as structured data. Generated; do not hand-edit. |
| `linkage_map.py` | Filename → aircraft, parent system and part for every document. |
| `su35s_expanded.py` | Full-length versions of the 20 Su-35S documents. |
| `build_augmented_evidence.py`, `render_evidence.py`, `render_su35s.py`, `build_xlsx.py` | Generators and renderers. |
| `su35s_weak_variant.py`, `propagate_su35s.py` | Build and distribute a "weak" variant that never names the aircraft, for entity-resolution experiments. Not used by the app. |

## Which graph uses what

- **Structured graph `aircraft_model`**: `../build_graph_model.py` reads the CSV through `load_csv.py`, adds `synthetic_data.json`, writes `../data/graph_model.json`, and loads it into ArangoDB with `--load`.
- **GraphRAG knowledge graph**: the contents of `autograph_package/` uploaded to an AutoGraph project. The importer builds the entity, relation, chunk and community collections; the app's retriever queries them.

## How the evidence was generated

1. An original set of 180 documents was written with the aircraft **hidden** in the two lower tiers (documents about a weapon, or about a part of a weapon), so a knowledge-graph builder had to infer the link by matching the system name against the workbook. `linkage_map.py` records the intended answer for every file.
2. `build_augmented_evidence.py` rewrote that set so every document **states** its aircraft and system chain, and translated nine of eleven Russian documents to English. The two that remain gloss the aircraft in English and keep designators in Latin script.
3. The 20 Su-35S documents were expanded to full length (`su35s_expanded.py`). Every load-bearing claim and its exact hedge ("alleged", "single source", stated plainly) stays the same; everything added is supporting detail.
4. `render_evidence.py` renders the set to PDF and text, using a Unicode font for the Cyrillic.

| Tier | Documents | Names |
|---|---|---|
| aircraft | 55 | the aircraft |
| subcomponent | 64 | a weapon, defensive system, radar or engine it carries |
| subsubcomponent | 61 | a part of one of those |

## Regenerating

```bash
python3 render_evidence.py     # autograph_package/evidence/*.pdf|txt from evidence_content.py
python3 build_xlsx.py          # autograph_package/aircraft_kg_base_data.xlsx (not committed)
```

`render_evidence.py` needs `reportlab` and a Unicode TrueType font (it looks for Arial Unicode on macOS). `build_augmented_evidence.py` rewrites `evidence_content.py` from the original hidden-aircraft set, which is not in this repository; set `ORIGINAL_EVIDENCE_DIR` to a folder holding that set's `evidence_content.py` to rerun it. `render_su35s.py` and `propagate_su35s.py` write to sibling folders outside this directory. Rendering also writes a zip of the package, which is ignored by git.
