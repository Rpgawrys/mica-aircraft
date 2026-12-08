#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AGENT 1 - the structured-model agent.

Translates the analyst's natural-language question into AQL, runs it against the
STRUCTURED graph only (aircraft_model), and returns both the generated query and
its results. It never sees the unstructured corpus - that separation is the whole
point of the comparison the analyst is shown.

Text-to-AQL is done with Claude grounded in data/schema.md (derived from the live
graph, so it cannot drift). This sits behind `generate_aql()` so an ArangoDB
AQLizer service can be dropped in later without touching anything else.

Safety: generated AQL is hard-blocked from mutating. The model is told to produce
read-only queries, and independently the query is regex-screened for write
operations and then validated with /_api/explain before it is allowed to run.
"""

import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import arango_client as arango  # noqa: E402

import aql_backends  # noqa: E402
import llm  # noqa: E402

MODEL = os.environ.get("AQL_AGENT_MODEL", "claude-sonnet-5")

# Row cap for a question with no platform selected. The model holds nine
# platforms, so a per-platform comparison still fits under it; anything broader
# gets trimmed, and the agent has to say so in `note` rather than let a partial
# result read as the whole answer.
FLEET_ROW_LIMIT = 10
MODEL_ONLY = os.environ.get("AQL_MODEL_ONLY", "1").strip().lower() not in ("0", "false", "no", "off")
ROWS_CHECK = os.environ.get("AQL_ROWS_CHECK", "1").strip().lower() not in ("0", "false", "no", "off")
SCHEMA = (Path(__file__).parent.parent / "data" / "schema.md").read_text(encoding="utf-8")

# An exact match on a name that returns nothing is the one empty result worth
# doubting: entity names are full designators, so `w.name == "AIM-120"` finds
# nothing while the model does hold "AIM-120C-7 AMRAAM". Everything else that
# comes back empty is left alone; empty is usually the honest answer.
NAME_EQUALITY = re.compile(r"\bname\s*==", re.I)

# A valid AQL query ends with RETURN, never with LIMIT. Told to "use LIMIT 10",
# a model sometimes appends it after the RETURN, where it parses as a second
# statement and the whole query is rejected. Feeding the parser error back does
# not reliably fix it, and the mistake is unambiguous, so repair it in place
# rather than spending another model call on it.
TRAILING_LIMIT = re.compile(r"\s*\bLIMIT\s+\d+\s*(?:,\s*\d+\s*)?;?\s*$", re.I)


def strip_trailing_limit(aql):
    """Returns (cleaned_aql, was_repaired)."""
    if not aql:
        return aql, False
    body = aql.rstrip()
    cleaned = TRAILING_LIMIT.sub("", body)
    return (cleaned, True) if cleaned != body else (aql, False)

# any of these appearing as a bare keyword means the query is not read-only
WRITE_OPS = re.compile(
    r"\b(INSERT|UPDATE|REPLACE|REMOVE|UPSERT|TRUNCATE|CREATE|DROP)\b", re.I)

SYSTEM = """You translate an intelligence analyst's question into a single ArangoDB AQL query.

You are querying the OFFICIAL STRUCTURED DATA MODEL only. This graph contains solely
what is formally recorded about each platform. It contains nothing derived from
unstructured reporting.

Rules:
- Return ONE read-only AQL query. Never INSERT, UPDATE, REPLACE, REMOVE, UPSERT or TRUNCATE.
- Use bind parameters (@name) for literal values, especially the platform name.
- Prefer returning whole documents or named projections over scalars, so the analyst
  can see what the model actually holds.
- If the question asks about something the schema has no field for, still return a
  valid query retrieving the closest relevant nodes, and say so in `note`. Do not
  invent collections or attributes that are not in the schema.
- Keep results small (LIMIT where sensible); this is for on-screen review.
- Names in this model are full designators ("AIM-120C-7 AMRAAM", "R-73 (AA-11
  Archer)"). When the analyst names a weapon, radar, engine or system, assume they
  gave a partial designator and match with LIKE(x.name, CONCAT("%", @v, "%"), true),
  never with ==. An equality filter on a partial name returns zero rows, which
  reads to the analyst as "the model does not hold this".
- Edge collections (has_*, equipped_*, carries_weapon, operated_by) contain ONLY
  edges. Reach a connected document by traversing:
      FOR v IN 1..1 OUTBOUND doc <edge_collection> RETURN v
  Never write `FOR e IN <edge_collection> FILTER e._from == ...` and then read
  attributes off e. That returns the edge, every attribute reads as null, and the
  query still succeeds, so the mistake is invisible until the answer is wrong.

- Figures can carry a band: the nominal sits in <attr> or <attr>_nominal and the limits in
  <attr>_min and <attr>_max. Return all three, so the analyst sees the limits.
- Links carry their own facts: carries_weapon has integration_status and qty_typical,
  operated_by has quantity_est, since_year and variant, equipped_sensor has integration_status.
  Read them with FOR v, e IN 1..1 OUTBOUND ... and return e's fields beside v's.
- When the schema has Component and Sensor collections: a system's parts are reached with
  FOR c IN 1..1 OUTBOUND <weapon|defensive system|radar|engine|sensor> has_component, and
  non-radar sensors with FOR s IN 1..1 OUTBOUND <Sensors node> equipped_sensor.
- Return one row per element (one row per weapon, per part, per country), never one row
  holding lists of everything; a list of rows is easier to compare than a row of lists.
- When the request names a KIND of element (a jamming pod, a chaff dispenser, an IRST, an AESA
  radar, a thermal battery, an actuator), filter on the categorical field (system_type,
  sensor_type, radar_type, part_type, weapon_type) with the stored value listed in the schema
  notes, such as ds.system_type == "EW_JAMMING_POD". Never filter a name with a paraphrase of
  its kind: no jamming pod is named "jamming pod".

Respond with ONLY a JSON object, no prose and no code fences:
{"aql": "...", "bind_vars": {...}, "note": "one sentence on what the query retrieves and any limitation"}"""


# The analyst's question mixes the model and the evidence ("is there a replacement program
# for any component inside its jamming pod?"). Sent as is, agent 1 queries for evidence the
# graph cannot hold and returns empty rows (LESSONS_FOR_AIRCRAFT.md 2.1). So it is first
# rewritten into a request for the model's own data about the subject.
MODEL_REQUEST_SYSTEM = """You prepare a request for a database that holds an aircraft capability model of record:
platforms with their performance, signature, airframe, program and propulsion figures (many as
bands with lower and upper limits), their radars, sensors, defensive systems and weapons, the
parts (components) of those systems with reliability and service figures, the weapons each
platform carries with integration status and typical load, and the countries that operate each
platform. It holds no documents, reports, claims or evidence.

Rewrite the analyst's question as a request for what this model holds about the question's
subject, and nothing else: drop every part about documents, reporting, evidence, changes,
replacements, disputes or anything new, and ask instead for the recorded figures and elements
that the analyst would compare such evidence against. Keep the platform and the subject.
Keep it narrow: ask only for the elements the question is about (for a jamming pod, the
platform's defensive systems and their components; for combat radius, the performance node),
never for the platform's other categories, its program or "any associated data".

Example: "Is there a scheduled replacement program for any component inside its jamming pod?"
-> "List the platform's defensive systems of type jamming pod, and every component of each,
with the component's status and service-life figures."

Respond with ONLY JSON: {"request": "one or two sentences", "subject": "a few words"}"""

ROWS_CHECK_SYSTEM = """You check whether a database result answers a request.
The request asks a model of record for its own data. "The model does not hold this" is a
complete answer: zero rows answer a request about something the model has no place for, and
rows that show the model's figures answer it even when they are few.
A result fails only when it is about the wrong thing (another platform, another system, edge
documents with empty fields), when every value in it is null, or when it returns one row
holding lists that should be one row per element.
Respond with ONLY JSON: {"answers": true|false, "problem": "one sentence when false"}"""


def model_request(question, platform=None):
    """The model-only request agent 1 generates AQL for. Falls back to the question."""
    try:
        ctx = ("Platform in focus: %s\n" % platform) if platform else "No single platform is in focus.\n"
        data = llm.complete_json(MODEL_REQUEST_SYSTEM, ctx + "Analyst question: " + question,
                                 model=MODEL, max_tokens=1500)
        req = str(data.get("request") or "").strip()
        return req or question
    except Exception:                                  # noqa: BLE001
        return question


def _nested(rows):
    """One row whose values are mostly lists of objects: the shape LLM queries like to return."""
    if len(rows) != 1 or not isinstance(rows[0], dict):
        return False
    lists = [v for v in rows[0].values() if isinstance(v, list) and len(v) >= 2
             and all(isinstance(x, dict) for x in v)]
    return bool(lists)


def rows_answer(request, aql, rows):
    """(answers, problem). A failed check never blocks an answer; it buys one retry."""
    if _nested(rows):
        return False, ("The query returned one row holding lists of objects. Return one row per element "
                       "instead, with the parent's name on every row.")
    if not rows and re.search(r"LIKE\(|==\s*@", aql or ""):
        return False, ("The query returned no rows. A filter probably matched nothing: a kind of element "
                       "must be filtered on its categorical field with a stored value from the schema notes "
                       "(system_type, sensor_type, radar_type, part_type, weapon_type), never on its name. If "
                       "unsure, drop that filter and return all of the platform's elements of that sort.")
    if rows and all(isinstance(r, dict) and all(v in (None, [], {}) for k, v in r.items()
                                                 if k not in ("platform", "name")) for r in rows):
        return False, ("Every field came back empty, which usually means an edge collection was iterated "
                       "instead of traversed.")
    try:
        sample = json.dumps(rows[:6], default=str)[:3000]
        data = llm.complete_json(ROWS_CHECK_SYSTEM, "Request: %s\n\nAQL:\n%s\n\nRows (%d, first shown):\n%s"
                                 % (request, aql, len(rows), sample), model=MODEL, max_tokens=1200)
        ok = data.get("answers")
        return (ok is not False), str(data.get("problem") or "")
    except Exception:                                  # noqa: BLE001
        return True, ""


def _extract_json(text):
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-z]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start >= 0 and end > start:
        text = text[start:end + 1]
    return json.loads(text)


def generate_aql(question, platform=None, client=None, prior=None):
    """NL -> {aql, bind_vars, note}. Swap this body for an AQLizer call if desired.

    `prior` is (rejected_aql, error) from a failed validation. ArangoDB's parser
    message names the offending token and position, which is better feedback than
    anything this prompt could anticipate, so it goes straight back.
    """
    ctx = "Schema:\n\n%s\n\n" % SCHEMA
    if platform:
        ctx += ("The analyst is currently looking at the platform named exactly "
                "'%s'. Scope the query to it unless the question is explicitly "
                "cross-platform.\n\n" % platform)
    else:
        ctx += ("The analyst is asking across EVERY platform in the model. Do not "
                "scope the query to one platform and do not pick one yourself. "
                "Name the platform in every row you return, so a row can be read "
                "without a second lookup. Where the question compares something, "
                "return one row per platform and sort so the comparison is "
                "obvious.\n"
                "Cap the result at %d rows. Put the LIMIT inside the FOR body, "
                "immediately before the RETURN. A LIMIT written after the RETURN "
                "is a syntax error. The model holds nine platforms, so one row "
                "each still fits. If the question asks for something broader, sort "
                "so the %d most relevant rows come first, and state in `note` that "
                "the result is capped at %d and is not the full set.\n\n"
                % (FLEET_ROW_LIMIT, FLEET_ROW_LIMIT, FLEET_ROW_LIMIT))
    if prior:
        ctx += ("Your previous query was rejected by ArangoDB and never ran.\n"
                "Rejected query:\n%s\n\nArangoDB said: %s\n\n"
                "Fix that specific problem and return the corrected query.\n\n"
                % (prior[0], prior[1]))
    return llm.complete_json(SYSTEM, ctx + "Question: " + question,
                             model=MODEL, max_tokens=6000)


def is_read_only(aql_text):
    # strip string literals so a write keyword inside a value can't trip the check
    stripped = re.sub(r'"[^"]*"|\'[^\']*\'', '""', aql_text)
    hit = WRITE_OPS.search(stripped)
    return (hit is None), (hit.group(0) if hit else None)


def _generate(question, platform, client, prior, backend):
    """Route to whichever engine is selected. Both return the same shape, so the
    read-only screen, the explain validation and the retries below apply equally."""
    if backend == "aqlizer":
        return aql_backends.generate(question, platform, prior=prior)
    return generate_aql(question, platform, client, prior=prior)


def run(question, platform=None, client=None, backend=None):
    backend = (backend or aql_backends.DEFAULT).strip().lower()
    if backend not in aql_backends.BACKENDS:
        backend = "builtin"
    out = {"agent": "structured", "question": question, "platform": platform,
           "backend": backend,
           "aql": None, "bind_vars": None, "note": None,
           "rows": [], "row_count": 0, "error": None}
    request = model_request(question, platform) if MODEL_ONLY else question
    if request != question:
        out["model_request"] = request
    question = request
    try:
        try:
            gen = _generate(question, platform, client, None, backend)
        except aql_backends.BackendRefused as refused:
            # Answer the question rather than hand the analyst a service error.
            # The swap is recorded so the UI can say which engine actually ran.
            out["fell_back"] = str(refused)
            backend = out["backend"] = "builtin"
            gen = _generate(question, platform, client, None, backend)
        out["aql"], repaired = strip_trailing_limit(gen.get("aql"))
        if repaired:
            out["repaired"] = "removed a LIMIT written after the RETURN"
        out["bind_vars"] = gen.get("bind_vars") or {}
        out["note"] = gen.get("note")

        ok, offending = is_read_only(out["aql"] or "")
        if not ok:
            out["error"] = ("Generated query was rejected as non-read-only "
                            "(contains %s). Nothing was executed." % offending)
            return out

        # A generated query can look fine and still not parse. Hand the parser's
        # complaint back once rather than reporting zero rows to an analyst who
        # cannot tell a real empty result from a broken query.
        try:
            arango.explain(out["aql"], out["bind_vars"])       # validate, don't run
        except Exception as first:
            out["retried"] = "%s" % first
            gen = _generate(question, platform, client,
                            (out["aql"], str(first)), backend)
            out["aql"], repaired = strip_trailing_limit(gen.get("aql"))
            if repaired:
                out["repaired"] = "removed a LIMIT written after the RETURN"
            out["bind_vars"] = gen.get("bind_vars") or {}
            out["note"] = gen.get("note")
            ok, offending = is_read_only(out["aql"] or "")
            if not ok:
                out["error"] = ("Corrected query was rejected as non-read-only "
                                "(contains %s). Nothing was executed." % offending)
                return out
            arango.explain(out["aql"], out["bind_vars"])
        rows, _stats = arango.aql(out["aql"], out["bind_vars"])

        if not rows and NAME_EQUALITY.search(out["aql"] or ""):
            hint = ("That query ran and returned zero rows. It filters a name with "
                    "==, and names in this model are full designators, so an exact "
                    "match on a partial name finds nothing. Rewrite it using "
                    "LIKE(x.name, CONCAT(\"%\", @value, \"%\"), true) and keep "
                    "everything else the same.")
            try:
                gen = _generate(question, platform, client,
                                (out["aql"], hint), backend)
                cand, _ = strip_trailing_limit(gen.get("aql"))
                binds = gen.get("bind_vars") or {}
                ok, _off = is_read_only(cand or "")
                if ok and cand:
                    arango.explain(cand, binds)
                    retry_rows, _ = arango.aql(cand, binds)
                    # only keep the rewrite if it actually found something
                    if retry_rows:
                        out["aql"], out["bind_vars"] = cand, binds
                        out["note"] = gen.get("note")
                        out["widened"] = "exact name match found nothing; retried with partial matching"
                        rows = retry_rows
            except Exception:                          # noqa: BLE001
                pass                                   # keep the honest empty result

        if ROWS_CHECK and out.get("aql"):
            ok, problem = rows_answer(question, out["aql"], rows)
            if not ok:
                out["rows_check"] = problem
                try:
                    gen = _generate(question, platform, client, (out["aql"], problem), "builtin")
                    cand, _ = strip_trailing_limit(gen.get("aql"))
                    binds = gen.get("bind_vars") or {}
                    good, _off = is_read_only(cand or "")
                    if good and cand:
                        arango.explain(cand, binds)
                        retry_rows, _ = arango.aql(cand, binds)
                        if retry_rows or not rows:
                            out["aql"], out["bind_vars"], out["note"] = cand, binds, gen.get("note")
                            out["rows_retried"] = True
                            rows = retry_rows
                except Exception:                      # noqa: BLE001
                    pass                               # keep the first answer

        if not platform and len(rows) > FLEET_ROW_LIMIT:
            out["capped"] = ("showing %d of %d rows; the question was asked across "
                             "every platform" % (FLEET_ROW_LIMIT, len(rows)))
            rows = rows[:FLEET_ROW_LIMIT]
        out["rows"] = rows
        out["row_count"] = len(rows)
    except Exception as e:
        out["error"] = "%s: %s" % (type(e).__name__, e)
    return out


if __name__ == "__main__":
    q = sys.argv[1] if len(sys.argv) > 1 else \
        "What electronic warfare systems does this platform carry?"
    p = sys.argv[2] if len(sys.argv) > 2 else "Su-35S Flanker-E"
    r = run(q, p)
    print(json.dumps(r, indent=2)[:2500])
