#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The aircraft model of record, as agent 3 and agent 4 see it, and what their
proposals do to it.

Lessons ported from MICA Radar (LESSONS_FOR_AIRCRAFT.md, sections 4 and 7):

  * The agent never names a key or a model value. It reads a numbered catalog of
    every element (platforms' category nodes, weapons, sensors, components, and
    the carries / equipped / operated-by links) and answers with catalog numbers
    and the numbers the documents state. Keys and model values come from here.
  * The verdict on every comparison row is computed from the numbers
    (kinds.measures.judge), never taken from the LLM, and the kind of change
    follows from the verdicts: an "update" whose value sits inside the band is a
    validation; a "validate" whose value reaches past it is an update; a value
    far outside the band is a question for the analyst.
  * Code rules after the LLM fix the classic mistakes: a "new" weapon, sensor or
    part the model already holds; a value cited to a document that does not
    hold it; the same finding proposed once per document; one figure on an
    Update card and a Validate card at once; two documents that cannot both be
    right.

Four kinds of change, and what accepting one writes:

    validate   records the corroboration on the element (its `validations`
               list); no value changes
    update     widens a band to the union, replaces a point, appends to a set or
               moves a status forward; the old value stays in `updates`
    new        adds a weapon, sensor, radar, defensive system, component or
               operator under a named parent (or links an existing one); flagged
               structural
    attention  flags the elements for the analyst (`attention` list); nothing in
               the model changes
"""

import copy
import datetime
import re
import threading
import uuid

import arango_client as arango
import corpus_store
from kinds import measures as M

KIND = "aircraft"
OPS = ("validate", "update", "new", "attention")
_lock = threading.Lock()
_cache = {"sig": None, "rows": None}

CATEGORY = ["Performance", "Signature", "Airframe", "Program", "Propulsion", "Sensors",
            "ElectronicWarfare", "Armament", "Operators"]
ENTITY = ["Engine", "RadarSystem", "Sensor", "DefensiveSystem", "Weapon", "Component", "Country"]
EDGES = ["has_performance", "has_signature", "has_airframe", "has_program", "has_propulsion",
         "has_sensors", "has_electronic_warfare", "has_armament", "has_operators", "equipped_engine",
         "equipped_radar", "equipped_sensor", "equipped_defensive_system", "carries_weapon",
         "operated_by", "has_component"]
LINK_ROWS = {"carries_weapon", "operated_by", "equipped_sensor"}      # edges with their own catalog line
# fields written as <attr>_nominal/_min/_max (the others keep <attr> as the nominal)
NOMINAL_STYLE = {"max_speed_kmh", "combat_radius_km", "rcs_m2", "seeker_range_km", "detection_range_km",
                 "mtbf_hours", "shelf_life_years", "inspection_interval_hours", "service_interval_months",
                 "service_life_hours", "acceptance_tolerance_pct", "thermal_margin_c"}
# what a new element of each type hangs from, and by which edge
NEW_PARENT = {"Weapon": ("Armament", "carries_weapon"), "Sensor": ("Sensors", "equipped_sensor"),
              "RadarSystem": ("Sensors", "equipped_radar"),
              "DefensiveSystem": ("ElectronicWarfare", "equipped_defensive_system"),
              "Country": ("Operators", "operated_by"), "Component": (None, "has_component")}
TYPE_ALIASES = {"weapon": "Weapon", "missile": "Weapon", "bomb": "Weapon", "carries": "Weapon",
                "loadout": "Weapon", "sensor": "Sensor", "irst": "Sensor", "targeting pod": "Sensor",
                "radar": "RadarSystem", "radarsystem": "RadarSystem", "defensivesystem": "DefensiveSystem",
                "ew": "DefensiveSystem", "jammer": "DefensiveSystem", "component": "Component", "part": "Component",
                "country": "Country", "operator": "Country", "operated_by": "Country"}

IDENTITY = re.compile(r"variant|another (aircraft|system|radar|version|emitter|type)|different (aircraft|system|"
                      r"radar|version|configuration)|export|ordered|delivered|prospective|contract|misidentif|"
                      r"successor|supersed|which is right|disagree|conflict|belong|designation", re.I)

SECTIONS = [("official", "In the model", "#2E4451"),
            ("attention", "Needs analyst attention", "#2C6E8F"),
            ("update", "Update: evidence reaches past the model", "#C97C1C"),
            ("new", "New: what the model does not hold", "#6A3D8F"),
            ("validate", "Validate: evidence that matches the model", "#2F7D5F")]


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def invalidate():
    with _lock:
        _cache["rows"] = None


# ===================================================================== catalog
def _existing():
    rows, _ = arango.aql("FOR c IN COLLECTIONS() FILTER !STARTS_WITH(c.name, '_') RETURN c.name")
    return set(rows)


def _fetch():
    have = _existing()
    colls = [c for c in ["Platform"] + CATEGORY + ENTITY if c in have]
    edges = [e for e in EDGES if e in have]
    lets, binds = [], {}
    for i, c in enumerate(colls + edges):
        binds["@c%d" % i] = c
        lets.append("LET c%d = (FOR d IN @@c%d RETURN d)" % (i, i))
    ret = ", ".join('"%s": c%d' % (c, i) for i, c in enumerate(colls + edges))
    rows, _ = arango.aql("\n".join(lets) + "\nRETURN {%s}" % ret, binds)
    data = rows[0] if rows else {}
    return {c: data.get(c) or [] for c in colls}, {e: data.get(e) or [] for e in edges}


def catalog(refresh=False):
    """Every element of the model, numbered. Stable order: platforms by name, and under
    each its category nodes, systems, links and parts; a shared element is numbered where it
    first appears and listed under every platform that reaches it."""
    sig = (arango.URL, arango.STRUCTURED_DB)
    with _lock:
        if _cache["rows"] is not None and _cache["sig"] == sig and not refresh:
            return _cache["rows"]
    V, E = _fetch()
    by_id = {"%s/%s" % (c, d["_key"]): (c, d) for c, docs in V.items() for d in docs}
    out_e = {}
    for ec, docs in E.items():
        for e in docs:
            out_e.setdefault(e["_from"], []).append((ec, e))
    rows, index = [], {}

    def add(coll, doc, platform, parent=None, edge=None, label=None):
        rid = "%s/%s" % (coll, doc["_key"])
        if rid in index:
            r = rows[index[rid]]
            if platform and platform not in r["platforms"]:
                r["platforms"].append(platform)
            return r
        meas = {}
        for a in M.MEASURES.get(coll, []):
            m = M.read(doc, a)
            if m is not None:
                meas[a] = m
        r = {"n": len(rows) + 1, "id": rid, "coll": coll, "key": doc["_key"], "edge": bool(edge),
             "name": doc.get("name") or label or doc.get("platform") or doc["_key"],
             "label": label or doc.get("name") or coll, "platforms": [platform] if platform else [],
             "parent": parent, "measures": meas, "provenance": doc.get("provenance"),
             "validations": len(doc.get("validations") or []), "updates": len(doc.get("updates") or []),
             "attention": len(doc.get("attention") or [])}
        if coll == "Component":
            r["of"] = doc.get("parent")
            r["part_type"] = doc.get("part_type")
            r["label"] = "%s %s" % (doc.get("parent"), doc.get("name"))
        if coll in ("Sensor", "RadarSystem", "DefensiveSystem", "Weapon"):
            r["type"] = doc.get("sensor_type") or doc.get("radar_type") or doc.get("system_type") or doc.get("weapon_type")
        if edge:
            r.update({"from": edge["_from"], "to": edge["_to"]})
        index[rid] = len(rows)
        rows.append(r)
        return r

    def components(owner_id, platform):
        for ec, e in out_e.get(owner_id, []):
            if ec == "has_component" and e["_to"] in by_id and owner_id in index:
                c, d = by_id[e["_to"]]
                add(c, d, platform, parent=rows[index[owner_id]]["n"])     # a catalog number, not a list position

    for p in sorted(V.get("Platform", []), key=lambda d: d.get("name", "")):
        pid = "Platform/%s" % p["_key"]
        pname = p["name"]
        add("Platform", p, pname, label=pname)
        for ec, e in sorted(out_e.get(pid, []), key=lambda x: EDGES.index(x[0]) if x[0] in EDGES else 99):
            if e["_to"] not in by_id:
                continue
            cc, cd = by_id[e["_to"]]
            cat = add(cc, cd, pname, parent=rows[index[pid]]["n"], label="%s %s" % (pname, cc))
            for ec2, e2 in out_e.get(e["_to"], []):
                if e2["_to"] not in by_id:
                    continue
                tc, td = by_id[e2["_to"]]
                if ec2 in LINK_ROWS:
                    tname = td.get("name", td["_key"])
                    verb = {"carries_weapon": "carries", "operated_by": "operated by",
                            "equipped_sensor": "equipped with"}[ec2]
                    add(ec2, e2, pname, parent=cat["n"], edge=e2, label="%s %s %s" % (pname, verb, tname))
                if tc != "Country":
                    ent = add(tc, td, pname, parent=cat["n"])
                    components(e2["_to"], pname)
                    ent.setdefault("via", ec2)
    with _lock:
        _cache.update({"sig": sig, "rows": rows})
    return rows


def _platform_of(rows, platform):
    if not platform:
        return None
    p = str(platform).strip().lower()
    for r in rows:
        if r["coll"] == "Platform" and (r["name"].lower() == p or r["key"].lower() == p):
            return r["name"]
    return None


def _mtext(a, m):
    if m.get("shape") == "set":
        return "%s: %s" % (a, ", ".join(m["items"]) or "none")
    if m.get("shape") in ("status", "text"):
        return "%s: %s" % (a, m["text"])
    return "%s %s" % (a, M.text(m, signed=a in M.SPEC))


def catalog_text(platform=None, rows=None):
    """The catalog as the agents read it. With a platform, only the elements that platform
    reaches (numbers stay global, so a proposal resolves against the full catalog)."""
    rows = rows if rows is not None else catalog()
    pname = _platform_of(rows, platform)
    keep = [r for r in rows if not pname or pname in r["platforms"]]
    out, cur = [], None
    for r in keep:
        if r["coll"] == "Platform":
            cur = r["name"]
            out.append("\n%s" % r["name"])
            out.append("  [%d] Platform %s" % (r["n"], r["name"]))
            continue
        ind = "    " if r["coll"] == "Component" else "  "
        if r["coll"] in CATEGORY:
            head = "[%d] %s" % (r["n"], r["coll"])
        elif r["edge"]:
            head = "[%d] %s" % (r["n"], r["label"].replace(cur + " ", "", 1) if cur else r["label"])
        elif r["coll"] == "Component":
            head = "[%d] Component %s (of %s)" % (r["n"], r["name"], r.get("of"))
        else:
            head = "[%d] %s %s%s" % (r["n"], r["coll"], r["name"], " (%s)" % r["type"] if r.get("type") else "")
        bits = [_mtext(a, m) for a, m in r["measures"].items()]
        line = ind + head + (": " + "; ".join(bits) if bits else "")
        if r["validations"] or r["updates"] or r["attention"]:
            line += " | accepted: %d validation(s), %d update(s), %d flag(s)" % (
                r["validations"], r["updates"], r["attention"])
        if r.get("provenance") == "evidence_accepted":
            line += " | added from evidence"
        out.append(line)
    head = ("Units: every figure is in the unit shown. Bands read 'nominal (lower to upper)'. "
            "Attribute tags (combat_radius_km, mtbf_hours, integration_status...) are what a proposal names.")
    return head + "\n" + "\n".join(out).strip()


def _row(rows, n):
    try:
        n = int(str(n).strip().strip("[]"))
    except (TypeError, ValueError):
        return None
    return rows[n - 1] if 1 <= n <= len(rows) else None


def _norm(s):
    return re.sub(r"[^a-z0-9]+", "", str(s or "").lower())


def _find_named(rows, coll, name):
    """An existing element of coll whose name matches: exact, then one name containing the
    other (the PL-15E is the PL-15). Returns (row, exact)."""
    n = _norm(name)
    if not n:
        return None, False
    cands = [r for r in rows if r["coll"] == coll and not r["edge"]]
    for r in cands:
        if _norm(r["name"]) == n:
            return r, True
    for r in cands:
        rn = _norm(r["name"])
        if len(rn) > 3 and len(n) > 3 and (rn in n or n in rn):
            return r, False
    return None, False


def _element_name(el):
    if el["coll"] in CATEGORY:
        return el["platforms"][0] if el["platforms"] else el["label"]
    return el["label"] if (el["edge"] or el["coll"] == "Component") else el["name"]


def _attr(row, a):
    """Accept an attribute tag or its label ('combat radius' -> combat_radius_km)."""
    if not row or not a:
        return None
    a = str(a).strip()
    if a in row["measures"]:
        return a
    low = a.lower().replace("_", " ")
    for tag in row["measures"]:
        if M.LABELS.get(tag, ("",))[0].lower() == low or tag.replace("_", " ") == low:
            return tag
    for tag in row["measures"]:
        if low and (low in tag.replace("_", " ") or low in M.LABELS.get(tag, ("",))[0].lower()):
            return tag
    return None


# ===================================================================== resolving
def _evid(r):
    ev = r.get("evidence") if isinstance(r.get("evidence"), dict) else None
    if ev is None:
        ev = {k: r.get(k) for k in ("value", "lower", "upper", "uom", "items", "text") if r.get(k) is not None}
    return ev or None


def _resolve_row(r, rows):
    """One comparison row: the catalog element, the model's figure (from the catalog, never
    from the LLM), the evidence in model units, and the computed verdict."""
    el = _row(rows, r.get("slot"))
    out = {"parameter": r.get("parameter"), "slot": r.get("slot"), "document": r.get("document")}
    if not el:
        out["verdict"] = "unknown"
        out["evidence"] = _evid(r)
        return out, None
    a = _attr(el, r.get("attribute"))
    out.update({"key": el["id"], "element": _element_name(el), "attribute": a, "platforms": el["platforms"]})
    ev_raw = _evid(r)
    if not a:
        out["verdict"] = "unknown"
        out["evidence"] = ev_raw
        out["note"] = "the catalog element has no attribute %r" % r.get("attribute")
        return out, el
    model = el["measures"].get(a)
    unit = (model or {}).get("uom") or M.LABELS.get(a, ("", ""))[1]
    ev = M.evidence(ev_raw, unit)
    if ev and ev_raw and ev_raw.get("uom") and ev.get("uom") != ev_raw.get("uom"):
        out["converted_from"] = ev_raw.get("uom")
    verdict, detail = M.judge(a, model, ev)
    out.update({"label": M.LABELS.get(a, (a,))[0], "unit": unit, "shape": (model or {}).get("shape"),
                "model": model, "evidence": ev, "evidence_raw": ev_raw, "verdict": verdict, "detail": detail})
    # the parameter is named by MICA (the measure), never by the agent's free text
    out["agent_parameter"] = out.get("parameter")
    out["parameter"] = out["label"][0].upper() + out["label"][1:]
    return out, el


def _title_clean(t):
    t = re.sub(r"^\s*(validate|validation|update|add new|new|analyst (review|attention)( of| on)?|needs analyst "
               r"attention( on)?)\s*[:\-–]?\s*", "", str(t or ""), flags=re.I).strip()
    return t[:1].upper() + t[1:] if t else t


def _auto_title(q):
    r = (q.get("rows") or [{}])[0]
    if q["op"] == "new":
        n = q.get("new") or {}
        return "%s %s" % (n.get("name") or "New element",
                          "on the %s" % n["platform"] if n.get("platform") else "under %s" % n.get("parent_label", ""))
    if not r.get("element"):
        return q.get("title") or q["op"]
    e = dict(r.get("evidence") or {})
    if e.get("lower") not in (None, "") and e.get("upper") not in (None, ""):
        e.pop("value", None)
    ev = M.text(e, signed=r.get("attribute") in M.SPEC)
    if q["op"] == "update":
        return "%s %s reaches %s" % (r["element"], r.get("label", ""), ev)
    if q["op"] == "validate":
        return "%s %s confirmed at %s" % (r["element"], r.get("label", ""), ev)
    return "%s %s at %s" % (r["element"], r.get("label", ""), ev)


def _far_question(r):
    m = r.get("model") or {}
    if (r.get("detail") or {}).get("spec"):
        return ("The document measures %s of %s, outside the %s acceptance tolerance of %s. Is this lot "
                "defective, or should the specification be reviewed?" % (
                    r.get("label"), M.text(r.get("evidence") or {}, True), r.get("element"), M.text(m, True)))
    if r.get("verdict") == "regresses":
        return ("The document gives %s %s as %s, behind the model's %s. Does it describe another variant, or did "
                "the status go backwards?" % (r.get("element"), r.get("label"), (r.get("evidence") or {}).get("text"),
                                              m.get("text")))
    return ("The document reports %s %s of %s, far outside the model's %s. A different variant or configuration, "
            "or an error?" % (r.get("element"), r.get("label"), M.text(r.get("evidence") or {}), M.text(m)))


def resolve(p, rows=None):
    """Complete an agent proposal against the catalog and work out what it really is.
    Returns a card, or None when nothing in it resolves."""
    rows = rows if rows is not None else catalog()
    op = str(p.get("op") or "").lower().strip()
    q = {k: v for k, v in p.items() if k not in ("rows", "compare")}
    q["op"] = op
    q["title"] = _title_clean(p.get("title"))
    ev_files = p.get("evidence")
    q["evidence"] = [x.strip() for x in (ev_files if isinstance(ev_files, list) else str(ev_files or "").split(";"))
                     if x and x.strip()]
    if op == "new":
        return _resolve_new(p, q, rows)
    if op == "attention" and not (p.get("rows") or p.get("compare")):
        targets = [_row(rows, t.get("slot") if isinstance(t, dict) else t) for t in (p.get("targets") or [])]
        targets = [t for t in targets if t]
        if not targets:
            return None
        q.update({"targets": [{"key": t["id"], "name": t["label"] if t["edge"] else t["name"]} for t in targets],
                  "rows": [], "platforms": sorted({x for t in targets for x in t["platforms"]}),
                  "question": p.get("question") or p.get("title") or ""})
        q["target_label"] = ", ".join(t["name"] for t in q["targets"][:5])
        return q
    q.pop("targets", None)                     # rebuilt from the rows below, never the agent's raw numbers
    resolved = []
    for r in (p.get("rows") or p.get("compare") or []):
        if isinstance(r, dict):
            rr, _ = _resolve_row(r, rows)
            if rr.get("key"):
                resolved.append(rr)
    # a row MICA cannot read (a status word outside the known ladder, an attribute the element
    # lacks) says nothing; keep it off the card rather than let it drive the kind
    readable = [r for r in resolved if r.get("verdict") != "unknown"]
    if readable:
        resolved = readable
    elif op != "attention":
        return None
    if not resolved:
        return None
    if len({_rowkey(r) for r in resolved}) < len(resolved):
        resolved = _collapse(resolved)
    q["rows"] = resolved
    q["platforms"] = sorted({x for r in resolved for x in r.get("platforms") or []})
    kind = M.kind_for([r["verdict"] for r in resolved])
    if op == "attention" and kind != "attention" and IDENTITY.search(" ".join(
            str(p.get(x) or "") for x in ("question", "title", "rationale", "value_text"))):
        # the agent's question is about identity or meaning (another variant? ordered or delivered?
        # a prospective operator?), which numbers cannot settle: keep it a question. An attention
        # raised only because the source is unconfirmed follows the numbers; the hedge is in its
        # confidence. The rows still show what the numbers say.
        kind = "attention"
    if kind and kind != op:
        q["converted_from"] = op
        q["op"] = op = kind
        q["check"] = {"validate": "Every value sits inside the model's limits, so this is a validation.",
                      "update": "A value reaches past the model's limits, so this is an update.",
                      "attention": "A value sits far outside the model's limits; MICA will not stretch them to it."
                      }[kind]
    if op == "attention" and q.get("question"):
        q["question_from_agent"] = True
    if op == "attention" and not q.get("question"):
        far = next((r for r in resolved if r["verdict"] in ("far", "regresses")), resolved[0])
        q["question"] = _far_question(far)
    if op == "attention":
        q["targets"] = [{"key": r["key"], "name": r["element"]} for r in resolved]
    q["target_label"] = ", ".join(sorted({r["element"] for r in resolved}))[:160]
    if not q.get("title") or q.get("converted_from"):
        q["title"] = _auto_title(q)
    return q


def _resolve_new(p, q, rows):
    n = p.get("new") if isinstance(p.get("new"), dict) else {}
    n = dict(n, **{k: p[k] for k in ("entity_type", "name", "parent_slot", "attributes", "edge", "platform")
                   if k in p and k not in n})
    et = TYPE_ALIASES.get(str(n.get("entity_type") or "").strip().lower(), n.get("entity_type"))
    if et not in NEW_PARENT:
        return None
    parent = _row(rows, n.get("parent_slot"))
    plat = _platform_of(rows, n.get("platform")) or (parent["platforms"][0] if parent and parent["platforms"] else None)
    pcoll, ecoll = NEW_PARENT[et]
    # a platform (or any of its nodes) named as the parent means that platform's category node for
    # this kind of element; category nodes share the platform's key (Armament/f_22a_raptor)
    if pcoll and (not parent or parent["coll"] != pcoll):
        pkey = next((x["key"] for x in rows if x["coll"] == "Platform" and x["name"] == plat), None)
        parent = next((r for r in rows if r["id"] == "%s/%s" % (pcoll, pkey)), None) if pkey else None
    if et == "Component" and (not parent or parent["coll"] not in ("Weapon", "DefensiveSystem", "RadarSystem",
                                                                    "Engine", "Sensor")):
        # the part belongs to something the model does not hold yet
        q.update({"op": "attention", "converted_from": "new", "rows": [], "platforms": [plat] if plat else [],
                  "targets": [], "target_label": n.get("name") or "a part",
                  "question": "The document reports the %s of %s, which the model does not hold yet. Add the parent "
                              "first, then the part?" % (n.get("name") or "part", n.get("parent_name") or
                                                         "a system"),
                  "check": "The part's parent is not in the model, so it cannot be placed."})
        q["title"] = q.get("title") or "%s of a system the model lacks" % (n.get("name") or "Part")
        return q
    if not parent:
        return None
    if et == "Component" and not (n.get("attributes") or {}):
        # a part named in passing ("a receiver update") with no figure is no evidence the model lacks it
        q["_drop"] = "a part with no reported figure is not evidence the model lacks it"
        return q
    attrs = {}
    for a, v in (n.get("attributes") or {}).items():
        unit = M.LABELS.get(a, ("", ""))[1]
        attrs[a] = M.evidence(v if isinstance(v, dict) else ({"items": v} if isinstance(v, list) else {"value": v}),
                              unit) if isinstance(v, (dict, list)) or M.num(v) is not None else {"text": str(v)}
    edge = dict(n.get("edge") or {})
    for k in ("integration_status", "qty_typical", "quantity_est", "since_year", "variant"):
        if k in n and k not in edge:
            edge[k] = n[k]
    target_coll = et
    if et == "Component":
        # parts are not shared: look for it among this system's own parts, never another system's
        # part that happens to share a name (several systems have a "gimbal drive")
        kids = [r for r in rows if r["coll"] == "Component" and r.get("parent") == parent["n"]]
        existing, exact = _find_named(kids, "Component", n.get("name"))
    else:
        existing, exact = _find_named(rows, target_coll, n.get("name"))
    q.update({"platforms": [plat] if plat else sorted(parent["platforms"]), "structural": True})
    if existing:
        # the model already holds it: already linked -> a comparison on the link; not linked -> link only
        link = None
        if ecoll in LINK_ROWS:
            link = next((r for r in rows if r["coll"] == ecoll and r.get("from") == parent["id"]
                         and r.get("to") == existing["id"]), None)
        elif et == "Component":
            link = existing if existing.get("parent") == parent["n"] else None
        elif plat and plat in existing["platforms"]:
            link = existing                     # a radar or defensive system this platform already has
        if link:
            cmp_rows = []
            src = edge if ecoll in LINK_ROWS else {a: v for a, v in attrs.items()}
            for a, v in src.items():
                if a in link["measures"]:
                    rr, _ = _resolve_row({"slot": link["n"], "attribute": a,
                                          "evidence": v if isinstance(v, dict) else {"value": v, "text": v}}, rows)
                    cmp_rows.append(rr)
            if not cmp_rows:
                cmp_rows = [{"key": link["id"], "element": link["label"] if link["edge"] else link["name"],
                             "verdict": "same", "label": "recorded", "parameter": "Already in the model",
                             "platforms": link["platforms"]}]
            kind = M.kind_for([r["verdict"] for r in cmp_rows]) or "validate"
            q.pop("new", None)
            q.update({"op": kind, "converted_from": "new", "rows": cmp_rows,
                      "target_label": link["label"] if link["edge"] else link["name"],
                      "check": "The model already holds %s%s, so this is not new." % (
                          existing["name"], " on the %s" % plat if plat and ecoll in LINK_ROWS else "")})
            q.pop("structural", None)
            if kind == "attention":
                q["question"] = _far_question(next(r for r in cmp_rows if r["verdict"] in ("far", "regresses")))
                q["targets"] = [{"key": r["key"], "name": r["element"]} for r in cmp_rows]
            q["title"] = _auto_title(q)
            return q
        q["new"] = {"entity_type": et, "name": existing["name"], "link_key": existing["id"], "link_only": True,
                    "parent_key": parent["id"], "parent_label": parent["label"], "edge_collection": ecoll,
                    "edge": edge, "attributes": {}, "platform": plat}
        if not exact:
            q["check"] = "The document names %s; MICA links the model's %s." % (n.get("name"), existing["name"])
    else:
        q["new"] = {"entity_type": et, "name": n.get("name") or "new element", "parent_key": parent["id"],
                    "parent_label": parent["label"], "edge_collection": ecoll, "edge": edge, "attributes": attrs,
                    "platform": plat, "type_detail": n.get("type_detail") or n.get("sensor_type")
                    or n.get("weapon_type") or n.get("radar_type") or n.get("system_type") or n.get("part_type"),
                    "region": n.get("region")}
        near = [r for r in rows if r["coll"] == et and not r["edge"] and plat and plat in r["platforms"]]
        if near:
            q["new"]["nearest"] = [{"name": r["name"], "measures": {a: M.text(m) for a, m in r["measures"].items()}}
                                   for r in near[:3]]
    q["rows"] = [{"parameter": a, "label": M.LABELS.get(a, (a,))[0], "attribute": a, "verdict": "no_model",
                  "evidence": v, "element": q["new"]["name"], "key": None, "platforms": q["platforms"]}
                 for a, v in (q["new"]["attributes"] or {}).items()]
    q["target_label"] = "%s under %s" % (q["new"]["name"], parent["label"])
    if not q.get("title"):
        q["title"] = _auto_title(q)
    return q


# ===================================================================== code rules
def _nums_held(text, numbers):
    have = M.numbers_in(text)
    have = have + [abs(x) for x in have]

    def near(v):
        return any(abs(h - v) <= max(abs(v) * 0.005, 0.06) for h in have)
    return all(near(abs(v)) for v in numbers)


def _card_numbers(q):
    out = []
    for r in q.get("rows") or []:
        raw = r.get("evidence_raw") or r.get("evidence") or {}
        for k in ("value", "lower", "upper"):
            v = M.num(raw.get(k))
            if v is not None and v != 0:
                out.append(v)
    for v in ((q.get("new") or {}).get("attributes") or {}).values():
        for k in ("value", "lower", "upper"):
            x = M.num((v or {}).get(k)) if isinstance(v, dict) else None
            if x is not None and x != 0:
                out.append(x)
    return out


def ground(cards):
    """A card's values must be in the document it cites (lesson 5). The retriever merges
    documents and the agent mis-cites: a card whose values all sit in one other document about
    the same platform moves there; a New card whose values are in no document is set aside;
    any other card keeps a warning. Returns (kept, dropped)."""
    kept, dropped = [], []
    for q in cards:
        nums = _card_numbers(q)
        files = q.get("evidence") or []
        if not nums or not corpus_store.documents():
            kept.append(q)
            continue
        good = [f for f in files if corpus_store.doc_text(f) and _nums_held(corpus_store.doc_text(f), nums)]
        if good:
            q["evidence"] = good + [f for f in files if f not in good]
            kept.append(q)
            continue
        pool = []
        for p in q.get("platforms") or []:
            pool += [r["filename"] for r in corpus_store.for_platform(p)]
        homes = [f for f in dict.fromkeys(pool) if f not in files and _nums_held(corpus_store.doc_text(f), nums)]
        if len(homes) == 1:
            q = dict(q, evidence=homes, reattributed="values found in %s, not in %s" % (
                homes[0], ", ".join(files) or "the cited document"))
            kept.append(q)
        elif q.get("op") == "new" and not homes:
            dropped.append({"title": q.get("title"), "op": "new",
                            "reason": "its values are not in %s or any other document about the platform"
                                      % (", ".join(files) or "the cited document")})
        else:
            q = dict(q, check=(q.get("check", "") + " " if q.get("check") else "") +
                     ("The cited document does not hold these values%s." % (
                         "; %s do" % ", ".join(homes[:3]) if homes else "")))
            kept.append(q)
    return kept, dropped


def _rowkey(r):
    return (r.get("key"), r.get("attribute"))


def _designators(name):
    """The words a document uses for an element: 'R-77-1 (RVV-SD)' -> ['r771', 'rvvsd'];
    'Khibiny-M (L175M)' -> ['khibinym', 'l175m']."""
    parts = re.split(r"[()/,]", str(name or ""))
    out = []
    for p in parts:
        w = p.strip().split(" ")[0] if p.strip() else ""
        n = _norm(w)
        if len(n) >= 3:
            out.append(n)
        full = _norm(p)
        if len(full) >= 3 and full not in out:
            out.append(full)
    return out


def _names_in(text, row, by_id=None):
    """Does a document name the element a catalog row is about? For a link, the thing linked
    (the weapon carried, the operating country, the sensor fitted)."""
    t = _norm(text)
    if row["coll"] in CATEGORY or row["coll"] == "Platform":
        return any(any(d in t for d in _designators(p)) for p in row["platforms"])
    if row["edge"]:
        far = (by_id or {}).get(row.get("to"))
        return True if not far else any(d in t for d in _designators(far["name"]))
    if row["coll"] == "Component":
        return _norm(row["name"]) in t or any(d in t for d in _designators(row.get("of")))
    return any(d in t for d in _designators(row["name"]))


def reslot(cards):
    """Each row's element must be named in the document it cites (lesson 5, by element): a range
    the agent hung on the R-77-1 from a document that only names the R-73 moves to the R-73 when
    exactly one element of that kind, with that figure, is named there; otherwise the card says so."""
    rows = catalog()
    by_id = {r["id"]: r for r in rows}
    for q in cards:
        files = q.get("evidence") or []
        text = " ".join(corpus_store.doc_text(f) for f in files[:3])
        if not text or q["op"] == "new":
            continue
        changed = []
        for r in q.get("rows") or []:
            el = by_id.get(r.get("key"))
            if not el or _names_in(text, el, by_id):
                continue
            cands = [x for x in rows if x["coll"] == el["coll"] and x["edge"] == el["edge"] and x["id"] != el["id"]
                     and r.get("attribute") in x["measures"] and _names_in(text, x, by_id)
                     and (not q.get("platforms") or set(x["platforms"]) & set(q["platforms"]))]
            if len(cands) == 1:
                new, _ = _resolve_row(dict(r.get("_raw") or {}, slot=cands[0]["n"], attribute=r.get("attribute"),
                                           evidence=r.get("evidence_raw") or r.get("evidence")), rows)
                changed.append((r, new, el["name"], cands[0]["name"]))
            else:
                q["check"] = ((q.get("check") + " ") if q.get("check") else "") + \
                    "%s does not name %s." % (", ".join(files) or "The cited document", el["name"])
        for old, new, a, b in changed:
            q["rows"] = [new if x is old else x for x in q["rows"]]
            q["reslotted"] = "MICA moved a figure from %s to %s, the element the document names." % (a, b)
        if changed:
            kind = M.kind_for([x["verdict"] for x in q["rows"]])
            if kind and q["op"] != "attention":
                q["op"] = kind
            if q["op"] == "attention" and not q.get("question_from_agent"):
                q["question"] = _far_question(next((x for x in q["rows"] if x["verdict"] in ("far", "regresses")),
                                                   q["rows"][0]))
            q["target_label"] = ", ".join(sorted({x["element"] for x in q["rows"]}))[:160]
            q["targets"] = [{"key": x["key"], "name": x["element"]} for x in q["rows"]] if q["op"] == "attention" else []
            q["title"] = _auto_title(q)
    return cards


def drop_redundant(cards):
    """A flag on an element another card from the same document already covers says nothing new."""
    covered = {}
    for q in cards:
        if q["op"] != "attention":
            for r in q.get("rows") or []:
                for f in q.get("evidence") or []:
                    covered.setdefault(f, set()).add(r.get("key"))
    added = set()
    for q in cards:
        if q["op"] == "new":
            added |= set(q.get("evidence") or [])
    out = []
    for q in cards:
        if q["op"] == "attention" and not q.get("rows") and not q.get("conflict"):
            keys = {t.get("key") for t in q.get("targets") or [] if isinstance(t, dict)}
            files = q.get("evidence") or []
            if keys and files and all(keys <= covered.get(f, set()) for f in files):
                continue
            if files and set(files) <= added:
                continue                   # the documents' element is already a New card
        out.append(q)
    return out


def separate(cards):
    """A figure that reaches past the model is an Update, never also a Validate: drop it from
    validate cards when an update card carries it (lesson 4.2)."""
    covered = {_rowkey(r) for q in cards if q["op"] in ("update", "attention") for r in q.get("rows") or []}
    out = []
    for q in cards:
        if q["op"] != "validate":
            out.append(q)
            continue
        keep = [r for r in q.get("rows") or [] if _rowkey(r) not in covered]
        if not keep:
            continue
        out.append(dict(q, rows=keep) if len(keep) != len(q.get("rows") or []) else q)
    return out


def _span(ev):
    lo = M.num((ev or {}).get("lower")) if (ev or {}).get("lower") not in (None, "") else M.num((ev or {}).get("value"))
    hi = M.num((ev or {}).get("upper")) if (ev or {}).get("upper") not in (None, "") else M.num((ev or {}).get("value"))
    return lo, hi


def _clashes(rows):
    by = {}
    for r in rows:
        by.setdefault(_rowkey(r), []).append(_span(r.get("evidence")))
    for spans in by.values():
        for i in range(len(spans)):
            for j in range(i + 1, len(spans)):
                a, b = spans[i], spans[j]
                if None not in a + b and (a[1] < b[0] or b[1] < a[0]):
                    return True
    return False


def _collapse(rows):
    """Rows for one figure from several documents become one row: the union of the reported
    spans, every document named, the verdict worked out again from the union."""
    by, order = {}, []
    for r in rows:
        k = _rowkey(r)
        if k not in by:
            by[k] = dict(r, documents=[r.get("document")] if r.get("document") else [])
            order.append(k)
            continue
        g = by[k]
        if r.get("document") and r["document"] not in g["documents"]:
            g["documents"].append(r["document"])
        (alo, ahi), (blo, bhi) = _span(g.get("evidence")), _span(r.get("evidence"))
        if None not in (alo, ahi, blo, bhi) and (alo, ahi) != (blo, bhi):
            ev = dict(g.get("evidence") or {}, lower=min(alo, blo), upper=max(ahi, bhi))
            if M.num(ev.get("value")) != M.num((r.get("evidence") or {}).get("value")):
                ev.pop("value", None)
            g["evidence"] = ev
            g["verdict"], g["detail"] = M.judge(g.get("attribute"), g.get("model"), ev)
    return [by[k] for k in order]


def merge(cards):
    """One card per finding, naming every document that supports it (lesson 4.3): cards with
    the same kind on the same figures merge. Two documents whose values for one figure cannot
    both be true become one attention card."""
    groups, order = {}, []
    for q in cards:
        if q["op"] == "new":
            k = ("new", _norm((q.get("new") or {}).get("name")), (q.get("new") or {}).get("parent_key"))
        elif q["op"] == "attention" and not q.get("rows"):
            k = ("attention", tuple(sorted(t["key"] for t in q.get("targets") or [])), _norm(q.get("question"))[:60])
        else:
            k = (q["op"], tuple(sorted(_rowkey(r) for r in q.get("rows") or [])))
        if k in groups:
            g = groups[k]
            g["evidence"] = list(dict.fromkeys((g.get("evidence") or []) + (q.get("evidence") or [])))
            g["merged"] = g.get("merged", 1) + 1
            have = {(_rowkey(r), r.get("document")) for r in g.get("rows") or []}
            g["rows"] = (g.get("rows") or []) + [
                dict(r, document=r.get("document") or (q.get("evidence") or [None])[0])
                for r in q.get("rows") or []
                if (_rowkey(r), r.get("document") or (q.get("evidence") or [None])[0]) not in have]
            if q.get("confidence") == "high":
                g["confidence"] = "high"
            continue
        q = dict(q, rows=[dict(r, document=r.get("document") or (q.get("evidence") or [None])[0])
                          for r in q.get("rows") or []])
        groups[k] = q
        order.append(k)
    out = []
    for k in order:
        q = groups[k]
        if q.get("merged") and q["op"] in ("validate", "update") and not _clashes(q["rows"]):
            q["rows"] = _collapse(q["rows"])
        if q["op"] == "update" and q.get("merged"):
            # two documents on the same figure: compatible values widen together, incompatible ones conflict
            by = {}
            for r in q["rows"]:
                by.setdefault(_rowkey(r), []).append(r)
            clash = []
            for rk, rs in by.items():
                spans = [(_span(r.get("evidence")), r) for r in rs]
                for i in range(len(spans)):
                    for j in range(i + 1, len(spans)):
                        (a, ra), (b, rb) = spans[i], spans[j]
                        if None not in a + b and (a[1] < b[0] or b[1] < a[0]) and ra.get("document") != rb.get("document"):
                            clash.append((ra, rb))
            if clash:
                ra, rb = clash[0]
                q = dict(q, op="attention", converted_from="update",
                         question="%s and %s disagree on %s %s (%s against %s). Which is right?" % (
                             ra.get("document"), rb.get("document"), ra.get("element"), ra.get("label"),
                             M.text(ra.get("evidence") or {}), M.text(rb.get("evidence") or {})),
                         targets=[{"key": ra["key"], "name": ra["element"]}],
                         check="Two documents report values for the same figure that cannot both be true.",
                         conflict=True)
                q["title"] = "Sources disagree on %s %s" % (ra.get("element"), ra.get("label"))
        out.append(q)
    return out


def split_kinds(q):
    """A card whose rows call for different kinds becomes one card per kind, so a matching figure is
    never 'set' to its own value just because it shared a card with a widening one."""
    rows = q.get("rows") or []
    if q["op"] not in ("validate", "update") or len(rows) < 2:
        return [q]
    by = {}
    for r in rows:
        by.setdefault(M.KIND_OF.get(r.get("verdict")) or q["op"], []).append(r)
    if len(by) == 1:
        return [q]
    out = []
    for kind, rs in by.items():
        c = dict(q, op=kind, rows=rs, converted_from=q.get("converted_from") or q["op"])
        c["target_label"] = ", ".join(sorted({r["element"] for r in rs}))[:160]
        if kind == "attention":
            c["question"] = _far_question(next((r for r in rs if r["verdict"] in ("far", "regresses")), rs[0]))
            c["targets"] = [{"key": r["key"], "name": r["element"]} for r in rs]
        else:
            c.pop("question", None)
            c.pop("targets", None)
        c.pop("check", None)
        c["title"] = _auto_title(c)
        out.append(c)
    return out


def finalize(cards, dropped=None):
    """The whole post-LLM pipeline on resolved cards; safe to run again on cached cards."""
    cards = [c for c in cards if c]
    dropped0 = [{"title": c.get("title"), "op": c.get("op"), "reason": c["_drop"]} for c in cards if c.get("_drop")]
    cards = [c for c in cards if not c.get("_drop")]
    cards = reslot(cards)
    cards, dropped2 = ground(cards)
    cards = merge(cards)
    cards = separate(cards)
    cards = drop_redundant(cards)
    dropped2 = dropped0 + dropped2
    for i, q in enumerate(cards):
        q.setdefault("id", "prop-%d" % i)
        q.setdefault("status", "pending")
        q["items"] = items(q)
    order = {"attention": 0, "update": 1, "new": 2, "validate": 3}
    cards.sort(key=lambda q: order.get(q["op"], 9))
    return cards, (dropped or []) + dropped2


# ===================================================================== items and diffs
def items(q):
    """The individual changes a card holds, each accepted or rejected on its own: one per
    comparison row for validate and update, one per target for attention, one for new."""
    if q["op"] == "new":
        n = q.get("new") or {}
        return [{"i": 0, "label": q.get("target_label"), "writes": "Adds %s %s under %s." % (
            "a link to" if n.get("link_only") else "the %s" % n.get("entity_type", "element"), n.get("name"),
            n.get("parent_label"))}]
    if q["op"] == "attention":
        ts = q.get("targets") or [{"key": None, "name": q.get("target_label")}]
        return [{"i": i, "label": t["name"], "key": t["key"], "writes": "Flags %s for review." % t["name"]}
                for i, t in enumerate(ts)]
    out = []
    for i, r in enumerate(q.get("rows") or []):
        if q["op"] == "validate":
            w = "Records corroboration on %s %s." % (r.get("element"), r.get("label"))
        else:
            after = _after(r)
            w = "Sets %s %s to %s (was %s)." % (r.get("element"), r.get("label"), M.text(after) if after else "?",
                                                M.text(r.get("model") or {}))
        out.append({"i": i, "label": "%s · %s" % (r.get("element"), r.get("label")), "key": r.get("key"),
                    "attribute": r.get("attribute"), "writes": w})
    return out


def _after(r):
    """What an update row makes the model's figure: band union, new point, appended set, new status."""
    m, ev = r.get("model") or {}, r.get("evidence") or {}
    shape = m.get("shape")
    if shape in ("band", "range"):
        lo, hi = _span(ev)
        if lo is None:
            return None
        return dict(m, lower=min(m["lower"], lo), upper=max(m["upper"], hi))
    if shape == "set":
        return dict(m, items=list(m["items"]) + [x for x in (ev.get("items") or []) if x.lower() not in
                                                 {y.lower() for y in m["items"]}])
    if shape in ("status", "text"):
        return dict(m, text=ev.get("text") or ev.get("value"))
    if shape == "point" or not shape:
        v = M.num(ev.get("value"))
        if v is None:
            lo, hi = _span(ev)
            v = (lo + hi) / 2 if lo is not None else None
        return {"value": v, "uom": m.get("uom") or r.get("unit"), "shape": "point"} if v is not None else None
    return None


def diff(q):
    """Field by field, what accepting each item writes: the element as the graph holds it now
    and what it becomes. Read live, mirrors apply()."""
    out = []
    keys = [r.get("key") for r in q.get("rows") or [] if r.get("key")]
    keys += [t.get("key") for t in q.get("targets") or [] if t.get("key")]
    docs = {}
    for k in dict.fromkeys(keys):
        try:
            docs[k] = _get(k)
        except Exception:                              # noqa: BLE001
            docs[k] = {}

    def recs(d, f):
        r = list((d or {}).get(f) or [])
        return "none" if not r else "%d on record" % len(r)
    for it in q.get("items") or items(q):
        rows = []
        if q["op"] == "new":
            n = q.get("new") or {}
            at = "; ".join("%s %s" % (M.LABELS.get(a, (a,))[0], M.text(v)) for a, v in (n.get("attributes") or {}).items())
            if not n.get("link_only"):
                rows.append({"element": n.get("name"), "field": "%s" % n.get("entity_type"), "before": "does not exist",
                             "after": "added" + (" with " + at if at else ""), "changed": True})
            rows.append({"element": n.get("parent_label"), "field": n.get("edge_collection"), "before": "no link",
                         "after": "+ %s%s" % (n.get("name"), " (%s)" % ", ".join("%s %s" % kv for kv in
                                                                               (n.get("edge") or {}).items())
                                              if n.get("edge") else ""), "changed": True})
        elif q["op"] == "attention":
            d = docs.get(it.get("key")) or {}
            rows.append({"element": it["label"], "field": "Analyst flags", "before": recs(d, "attention"),
                         "after": "+ %s" % (q.get("question") or "review"), "changed": True})
        else:
            r = (q.get("rows") or [])[it["i"]]
            d = docs.get(r.get("key")) or {}
            if q["op"] == "validate":
                rows.append({"element": r.get("element"), "field": r.get("label"),
                             "before": M.text(r.get("model") or {}), "after": "unchanged", "changed": False})
                rows.append({"element": r.get("element"), "field": "Validations", "before": recs(d, "validations"),
                             "after": "+ %s" % ", ".join(q.get("evidence") or ["this document"]), "changed": True})
            else:
                rows.append({"element": r.get("element"), "field": r.get("label"),
                             "before": M.text(r.get("model") or {}), "after": M.text(_after(r) or {}),
                             "changed": True})
                rows.append({"element": r.get("element"), "field": "Update history", "before": recs(d, "updates"),
                             "after": "+ old value kept", "changed": True})
        out.append({"label": it["label"], "rows": rows})
    return out


# ===================================================================== applying
def _get(rid):
    coll, key = rid.split("/", 1)
    rows, _ = arango.aql("RETURN DOCUMENT(@@c, @k)", {"@c": coll, "k": key})
    return rows[0] if rows else None


def _patch(rid, patch):
    """Merge `patch` into one vertex or edge; a None removes the field. Returns the old document."""
    coll, key = rid.split("/", 1)
    rows, _ = arango.aql("UPDATE @k WITH @p IN @@c OPTIONS {keepNull: false} RETURN OLD",
                         {"k": key, "p": patch, "@c": coll})
    return rows[0] if rows else {}


def _fields(a, coll, ev):
    """Model fields that hold an evidence figure, in the naming the collection uses."""
    out = {}
    lo, hi = _span(ev or {})
    if (ev or {}).get("items") is not None:
        return {a: list(ev["items"])}
    if (ev or {}).get("text") and lo is None:
        return {a: ev["text"]}
    nom = M.num((ev or {}).get("value"))
    if lo is not None and hi is not None and lo != hi:
        out["%s_min" % a], out["%s_max" % a] = lo, hi
        if nom is not None:
            out["%s_nominal" % a if a in NOMINAL_STYLE else a] = nom
    elif lo is not None:
        out["%s_nominal" % a if a in NOMINAL_STYLE else a] = lo
    return out


def _stamp(q, actor):
    return {"accepted_by": actor, "accepted_at": _now(), "evidence": q.get("evidence"),
            "confidence": q.get("confidence"), "proposal_title": q.get("title")}


def apply(q, item=None, actor="analyst"):
    """Write one item of a card (or every item when item is None). Returns {undo, result}."""
    its = q.get("items") or items(q)
    chosen = its if item is None else [its[int(item)]]
    undos, results = [], []
    stamp = _stamp(q, actor)
    for it in chosen:
        rid_hist = uuid.uuid4().hex[:12]        # one id per item, so undoing one item leaves the others
        op = q["op"]
        if op == "new":
            n = q["new"]
            made = []
            if n.get("link_only"):
                target = n["link_key"]
            else:
                coll = n["entity_type"]
                doc = {"node_type": coll, "name": n["name"], "provenance": "evidence_accepted", "structural": True}
                doc.update(stamp)
                if n.get("type_detail"):
                    doc[{"Weapon": "weapon_type", "Sensor": "sensor_type", "RadarSystem": "radar_type",
                         "DefensiveSystem": "system_type", "Component": "part_type"}.get(coll, "type")] = n["type_detail"]
                if coll == "Country":
                    doc["region"] = n.get("region") or ""
                if coll == "Component":
                    doc["parent"] = (_get(n["parent_key"]) or {}).get("name")
                for a, v in (n.get("attributes") or {}).items():
                    doc.update(_fields(a, coll, v))
                new = arango.create_vertex(coll, doc)
                target = "%s/%s" % (coll, new["_key"])
                made.append(target)
            attrs = {k: v for k, v in (n.get("edge") or {}).items() if v not in (None, "")}
            attrs.update({"provenance": "evidence_accepted"}, **stamp)
            e = arango.create_edge(n["edge_collection"], n["parent_key"], target, attrs)
            undos.append({"op": "delete", "edges": ["%s/%s" % (n["edge_collection"], e["_key"])], "vertices": made})
            results.append({"added": target, "linked_from": n["parent_key"]})
            continue
        if op == "attention":
            k = it.get("key")
            if not k:
                undos.append({"op": "noop"})
                continue
            d = _get(k) or {}
            rec = dict(stamp, id=rid_hist, question=q.get("question"))
            _patch(k, {"attention": list(d.get("attention") or []) + [rec]})
            undos.append({"op": "pop", "key": k, "field": "attention", "id": rid_hist})
            results.append({"flagged": k})
            continue
        r = q["rows"][it["i"]]
        k, a = r["key"], r["attribute"]
        d = _get(k) or {}
        if op == "validate":
            rec = dict(stamp, id=rid_hist, attribute=a, observed=M.text(r.get("evidence") or {}))
            _patch(k, {"validations": list(d.get("validations") or []) + [rec]})
            undos.append({"op": "pop", "key": k, "field": "validations", "id": rid_hist})
            results.append({"validated": k, "attribute": a})
            continue
        after = _after(r)
        if after is None:
            continue
        m = r.get("model") or {}
        coll = k.split("/", 1)[0]
        if m.get("shape") in ("band", "range"):
            patch = {"%s_min" % a: after["lower"], "%s_max" % a: after["upper"]}
        elif m.get("shape") == "set":
            patch = {a: after["items"]}
        elif m.get("shape") in ("status", "text"):
            patch = {a: after["text"]}
        else:
            patch = {("%s_nominal" % a) if "%s_nominal" % a in d else a: after["value"]}
        previous = {f: d.get(f) for f in patch}
        rec = dict(stamp, id=rid_hist, attribute=a, before=dict(previous), after=dict(patch),
                   observed=M.text(r.get("evidence") or {}))
        patch["updates"] = list(d.get("updates") or []) + [rec]
        patch["provenance_note"] = "updated from evidence"
        _patch(k, patch)
        undos.append({"op": "restore", "key": k, "previous": previous, "id": rid_hist,
                      "had_note": "provenance_note" in d, "coll": coll})
        results.append({"updated": k, "attribute": a, "to": {f: v for f, v in patch.items() if f != "updates"}})
    invalidate()
    return {"undo": {"op": "aircraft", "steps": undos}, "result": results}


def undo(u):
    for s in reversed(u.get("steps") or []):
        op = s.get("op")
        if op == "delete":
            for e in s.get("edges") or []:
                c, k = e.split("/", 1)
                arango.delete_edge(c, k)
            for v in s.get("vertices") or []:
                c, k = v.split("/", 1)
                arango.delete_vertex(c, k)
        elif op == "pop":
            d = _get(s["key"]) or {}
            _patch(s["key"], {s["field"]: [x for x in d.get(s["field"]) or [] if x.get("id") != s["id"]]})
        elif op == "restore":
            d = _get(s["key"]) or {}
            patch = dict(s["previous"])
            patch["updates"] = [x for x in d.get("updates") or [] if x.get("id") != s["id"]]
            if not s.get("had_note") and not patch["updates"]:
                patch["provenance_note"] = None
            _patch(s["key"], patch)
    invalidate()
    return True


def target_link(q):
    from agents.reconciler import _doc_url
    out = []
    if q.get("op") == "new":
        n = q.get("new") or {}
        if n.get("parent_key"):
            c, k = n["parent_key"].split("/", 1)
            out.append({"id": n.get("parent_label"), "url": _doc_url(c, k), "role": "the new element goes under this one"})
        return out
    seen = set()
    for r in (q.get("rows") or []) + (q.get("targets") or []):
        k = r.get("key")
        if k and k not in seen and "/" in k:
            seen.add(k)
            c, key = k.split("/", 1)
            out.append({"id": r.get("element") or r.get("name") or k, "url": _doc_url(c, key),
                        "role": {"validate": "corroboration recorded here", "update": "this value changes",
                                 "attention": "flagged for analyst review"}.get(q.get("op"), "")})
    return out


def anchor(q, undo=None):
    if q.get("op") == "new":
        for s in (undo or {}).get("steps") or []:
            if s.get("vertices"):
                return s["vertices"][0]
        return (q.get("new") or {}).get("link_key") or (q.get("new") or {}).get("parent_key")
    r = (q.get("rows") or q.get("targets") or [{}])[0]
    k = r.get("key") or ""
    if k.split("/", 1)[0] in LINK_ROWS:
        try:
            return (_get(k) or {}).get("_to")
        except Exception:                              # noqa: BLE001
            return None
    return k or None


# ===================================================================== prompts
RECONCILE_SYSTEM = """You are the steward of an aircraft capability model of record used by intelligence analysts.

You are given:
  (A) the result of querying the MODEL for the platform(s) in the question (may be empty or errored);
  (B) what a corpus of evidence documents says about the same subject. A corpus answer split into
      "## DOCUMENT:" sections reads one document per section;
  (C) the MODEL CATALOG: every element, numbered [n], with its figures. Bands read
      "nominal (lower to upper)". Links have their own numbers: "carries <weapon>", "operated by
      <country>", "equipped with <sensor>".

Sort what the documents report into four kinds and propose exactly those:
  validate   a reported figure that agrees with the model: inside a band, equal to a point value,
             a set member the model lists, or a link the model holds with the same status and load.
  update     a reported figure for something the model holds that differs: a band the evidence
             reaches past, a point value that changed, a status that moved forward, a radar mode or
             seeker variant the model does not list.
  new        something the model does not hold: a weapon a platform has not carried, a sensor, a
             radar, a defensive system, a part (component) of a system, an operator country. When
             the thing exists in the catalog but this platform is not linked to it, it is still
             new (a new link); name it exactly as the catalog does when you can.
  attention  what the analyst must decide because the evidence cannot be placed: a figure far
             outside the model's limits, a lot outside its acceptance tolerance, a status going
             backwards, a possible other variant, two documents that disagree, a prospective
             operator with no contract.

Rules:
- Work through every "## DOCUMENT:" section in turn and decide for each whether it bears on the
  question. Every figure, element or open question in scope gets a proposal: a figure in scope
  that you leave out is an error, and so is one from a document you skipped. A figure that agrees
  with the model is a validate, so "nothing changed" is never a reason to leave it out.
- Give numbers, never verdicts or model values. MICA reads the model's figure from the catalog
  and works out itself whether each reported value sits inside, reaches past or lies far from
  it, and corrects your kind when the numbers say otherwise. So for every figure give:
    {"slot": <catalog number of the element>, "attribute": "<tag as printed in the catalog>",
     "evidence": {"value": <nominal or single value>, "lower": <low end>, "upper": <high end>,
                  "uom": "<unit exactly as the document writes it>"},
     "parameter": "short name, e.g. Combat radius, Su-35S"}
  For a set give {"items": ["mode", ...]}; for a status or text {"text": "Replacement scheduled"}.
  Give the document's own numbers and units; MICA converts units. A variance stated as
  "-1.4 to +1.7 percent" is lower -1.4, upper 1.7.
- One proposal per finding. When several documents report the same figure, make ONE proposal
  and list every file in "evidence" (["a.md", "b.md"]). Never one proposal per document.
- Every proposal names its source: "evidence" is the filename(s) from the DOCUMENT section or
  citation the value comes from. Never cite a document for a value it does not contain.
- Answer the question asked, and only that. A question about one system gets proposals about
  that system. A question that names its subject as "X only" gets proposals about X alone.
- A hedge is not a kind. An unconfirmed, alleged, single-source or modelled figure is still a
  validate, update or new proposal, with low confidence. Never make it attention because of its
  hedge.
- Never present an unconfirmed claim as fact; carry the source's hedge into "confidence"
  (high for bulletins, notices and test summaries; medium for estimates and models; low for
  forum posts, single sources, alleged or unconfirmed claims).
- If (B) is unavailable or errored, say so in the summary and propose nothing.
- If (A) errored or returned no rows, the catalog (C) still holds the whole model: compare against
  the catalog and say in the summary that the model query failed.
- Validations already accepted on an element never stop you from proposing.
- Name catalog numbers only in proposals, never in prose; in prose name the element and value.
- Facts the model has no place for (a canopy's service life, landing gear or brake life, a
  corrosion rate, a sustainment cost, a software change with no figure) go in "outside_model",
  never into a proposal, not even attention. Attention is for evidence about something the
  catalog holds or a thing that would belong in it.
- Hang every figure on the element the document names. A range for the R-73 never goes on the
  R-77-1 row, even when both are carried by the platform.
- Zero proposals is a good answer.
- "title" is a short phrase, at most 8 words, naming what was found: "Khibiny-M amplifier
  replacement scheduled", "F-22A combat radius reaches 880 km". Never start it with the kind.

Proposal shapes:
  {"op":"validate"|"update", "rows":[...rows as above...], "evidence":["file.md"],
   "value_text":"what the document reports, one line", "title":"...", "rationale":"one sentence",
   "confidence":"high|medium|low"}
  {"op":"new", "new":{"entity_type":"Weapon|Sensor|RadarSystem|DefensiveSystem|Component|Country",
     "parent_slot":<n of the platform's Armament / Sensors / ElectronicWarfare / Operators node, or of
                   the system a Component belongs to>,
     "name":"as the document names it", "type_detail":"AAM-BVR | IRST | AESA | ACTUATOR ...",
     "attributes":{"<tag>":{"value":..,"lower":..,"upper":..,"uom":".."}},
     "edge":{"integration_status":"Planned|Testing|Integrated|Operational","qty_typical":<n>} or
            {"quantity_est":<n>,"since_year":<year>,"variant":"..."}},
   "evidence":["file.md"], "value_text":"...", "title":"...", "rationale":"...", "confidence":"..."}
   Attribute tags for new elements: Weapon range_km; Sensor and RadarSystem detection_range_km;
   Component mtbf_hours, shelf_life_years, inspection_interval_hours, service_life_hours,
   acceptance_tolerance_pct, thermal_margin_c.
  {"op":"attention", "targets":[<n>, ...], "rows":[...optional rows...], "question":"what the analyst
   must decide, as a question", "evidence":["file.md"], "value_text":"...", "title":"...",
   "confidence":"..."}

Respond with ONLY a JSON object:
{"summary":"2-4 sentences", "official":["what the model holds that bears on the question"],
 "conflicts":["documents that disagree, naming both"],
 "outside_model":{"count":<integer>, "examples":["up to five facts the model has no place for"]},
 "proposals":[...]}

Write the prose for a working analyst: active voice, no em dashes, no adverbs, no "not X but Y".
Name the document and the source for every finding."""

INTAKE_SYSTEM = RECONCILE_SYSTEM.replace(
    "(B) what a corpus of evidence documents says about the same subject. A corpus answer split into\n"
    "      \"## DOCUMENT:\" sections reads one document per section;",
    "(B) evidence documents nobody has reviewed yet, each in its own \"## DOCUMENT:\" section with\n"
    "      its full text;").replace(
    "- Answer the question asked, and only that. A question about one system gets proposals about\n"
    "  that system. A question that names its subject as \"X only\" gets proposals about X alone.\n",
    "- Propose everything these documents support about the model.\n").replace(
    '{"summary":"2-4 sentences", "official":["what the model holds that bears on the question"],',
    '{"summary":"2-3 sentences on what these documents add", "official":[],')

CORPUS_BRIEF = (
    "The model of record is not in this corpus, so do not judge whether the model has, matches, lacks or "
    "exceeds anything; another agent compares. Report what the documents say that bears on the question: "
    "for each document, named by its title and filename, every figure it reports with its value, range, "
    "unit and basis; the platform, system and part each figure belongs to; any weapon, sensor, part, radar or "
    "operator it introduces, with integration status and quantities; and the hedge it uses. Report every "
    "document that bears on the question, not only the ones that look unusual.")


def corpus_question(question):
    """What agent 2 sends the retriever: the corpus cannot see the model, and an absence question
    finds no statement of absence, so it is asked to describe and agent 3 compares (lesson 3.2)."""
    return "%s\n\n%s" % (question.strip(), CORPUS_BRIEF)


def proposals_from(data, rows=None):
    """Resolve and finalize the proposals in an agent's JSON answer. Returns (cards, dropped)."""
    rows = rows if rows is not None else catalog()
    cards, dropped = [], []
    for p in data.get("proposals") or []:
        if not isinstance(p, dict):
            continue
        try:
            q = resolve(copy.deepcopy(p), rows)
        except Exception as e:                         # noqa: BLE001
            dropped.append({"title": p.get("title"), "op": p.get("op"), "reason": "%s: %s" % (type(e).__name__, e)})
            continue
        if q:
            for part in split_kinds(q):
                part["_proposal"] = p
                cards.append(part)
        else:
            dropped.append({"title": p.get("title"), "op": p.get("op"),
                            "reason": "nothing in it resolves to the catalog"})
    return finalize(cards, dropped)


def recheck(cards):
    """Re-run the code rules on cached cards, so a rule fixed later applies to the cache (lesson 4.2)."""
    rows = catalog()
    fresh = []
    for q in cards or []:
        raw = q.get("_proposal")
        r = resolve(copy.deepcopy(raw), rows) if raw else q
        if r:
            for part in (split_kinds(r) if raw else [r]):
                part["_proposal"] = raw
                fresh.append(part)
    return finalize(fresh)[0]
