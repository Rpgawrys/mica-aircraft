# Corpus v2: numeric evidence, built beside v1

The v1 corpus was written to test entity resolution. Its documents rarely state a number ("the RCS band may run slightly wider than the figure typically quoted"), so nothing could be checked against a model limit. v2 keeps every v1 document's topic, source, date and hedge, and gives each one the values it implies, written twice: once in a "Reported values" table and once in a sentence that names the platform, system and source. Seventeen behaviour documents are added: loadouts, integration status, operators, sources that disagree, and variant ambiguity. Everything is fictional.

## Files

| File | What it is |
|---|---|
| `model_v2.py` | The v2 baseline layer: bands on every estimated figure, extra measures (EW frequency coverage, detection range, production rate, radar modes, seeker variants, dispenser capacity), 9 non-radar sensors and 57 components. Some sensors and parts are held back on purpose so documents can introduce them. |
| `claims_v2.py` | What each of the 197 documents reports, as structured claims naming the model element and the values. |
| `build_corpus_v2.py` | Renders `docs/<platform>/<file>.md`, `manifest.json` and `ground_truth.json`. The expected finding for each claim is worked out from the v2 model with the same `kinds/measures.py` the app uses. |
| `autograph_v2.py` | Builds the corpus as its own AutoGraph project over the platform API (create, upload, corpus build, strategize, patch entity types, orchestrate, retriever, delete the build service). Uses the platform's secret profile, never a key. |
| `docs/` | 197 Markdown documents, one AutoGraph category per platform. |
| `manifest.json` | Title, platforms, system, part, type, source, date and reliability per document. |
| `ground_truth.json` | What a correct analysis proposes for each document, plus the conflicts between documents. |

Expected findings across the corpus:

| Kind | Count |
|---|---|
| update | 94 |
| validate | 60 |
| new | 16 |
| attention | 15 |
| outside the model | 22 |

## Rebuilding

```bash
python3 build_model_v2.py                      # data/graph_model_v2.json, data/schema_v2.json
python3 corpus/v2/build_corpus_v2.py           # docs, manifest, ground truth
STRUCTURED_DB_NAME=aircraft_model_v2 python3 build_model_v2.py --load   # with ARANGO_CLOUD_* set
python3 corpus/v2/autograph_v2.py all          # with ARANGO_SUCCESS_* set
```

`build_model_v2.py --load` refuses to write over the v1 database `aircraft_model`. The AutoGraph build creates the database `Aircraft_KG_v2`, the project of the same name and a retriever, and deletes the build service afterwards; the retriever keeps answering.

## Scoring

`build/check_truth.py` asks the badge questions (`build/demo_questions.py`) through a running MICA and scores every card against `ground_truth.json`: found with the right kind, found with the wrong kind, missed, or extra. Answers go through demo mode, so a scored run also fills the demo cache.

Measured on 2026-12-08, all nine platforms, the five badge questions each (45 answers, model `gpt-5.4` for agent 3, retriever `gpt-5.4-mini`):

| Result | Count |
|---|---|
| Expected findings in the questions' scope | 215 |
| Found with the right kind | 203 (94%) |
| Found with another kind | 4 |
| Missed | 8 |
| Cards served that match a ground-truth finding | 277 of 287 (96.5%) |

The remaining misses are mostly omissions on the platforms with the most documents. The remaining extra cards are attention questions the agent raised about documents that only call for a decision in the analyst's judgement.

