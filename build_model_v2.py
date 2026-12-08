#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the v2 model of record: the v1 graph plus corpus/v2/model_v2.py.

v1 is left exactly as it was. This script reuses build_graph_model.build() and
layers on bands for every estimated figure, the extra measures the v2 evidence
talks about, and two new vertex collections:

    Component  --has_component-->   from Weapon, DefensiveSystem, RadarSystem,
                                     Engine and Sensor
    Sensor     <--equipped_sensor--  from a platform's Sensors node

Writes data/graph_model_v2.json and data/schema_v2.json (the shape the live
schema document is rendered from when the v2 profile is active).

Usage:
    python3 build_model_v2.py            # emit + validate only
    python3 build_model_v2.py --load     # also load into ArangoDB
Env for --load: ARANGO_CLOUD_URL / _USER / _PASSWORD, and STRUCTURED_DB_NAME
(default aircraft_model_v2). The loader truncates the model collections first.
"""

import json
import os
import sys
from pathlib import Path

import build_graph_model as B

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE / "corpus" / "v2"))
import model_v2 as M  # noqa: E402

GRAPH_NAME = "aircraft_model"
VERTEX_COLLECTIONS = B.VERTEX_COLLECTIONS + ["Sensor", "Component"]
EDGE_DEFINITIONS = B.EDGE_DEFINITIONS + [
    ("equipped_sensor", ["Sensors"], ["Sensor"]),
    ("has_component", ["Weapon", "DefensiveSystem", "RadarSystem", "Engine", "Sensor"], ["Component"]),
]
EDGE_COLLECTIONS = [e[0] for e in EDGE_DEFINITIONS]
REF = B.BASE_SYN


def _r(x):
    """Round a band edge to something a document would print."""
    if x is None:
        return None
    a = abs(x)
    nd = 0 if a >= 100 else 1 if a >= 10 else 2 if a >= 1 else 6
    v = round(x, nd)
    return int(v) if nd == 0 else v


def _band_into(doc, field, band):
    lo, nom, hi = band
    doc["%s_nominal" % field] = nom
    doc["%s_min" % field] = lo
    doc["%s_max" % field] = hi


def build():
    V1, E1 = B.build()
    V = {c: {d["_key"]: dict(d) for d in V1.get(c, [])} for c in VERTEX_COLLECTIONS}
    E = {c: [dict(e) for e in E1.get(c, [])] for c in EDGE_COLLECTIONS}

    # 1. bands on every estimated figure: keep the field as the nominal and add _min/_max
    for (coll, field), pct in M.BAND_PCT.items():
        for d in V[coll].values():
            v = d.get(field)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and v:
                d["%s_min" % field] = _r(v * (1 - pct))
                d["%s_max" % field] = _r(v * (1 + pct))

    for pk, rate in M.PROGRAM_RATE.items():
        V["Program"][pk]["production_rate_per_year"] = rate

    for wk, extra in M.WEAPON_EXTRA.items():
        d = V["Weapon"][wk]
        for f, v in extra.items():
            if isinstance(v, tuple):
                _band_into(d, f, v)
            else:
                d[f] = v

    for dk, extra in M.DEFSYS_EXTRA.items():
        d = V["DefensiveSystem"][dk]
        for f, v in extra.items():
            if isinstance(v, tuple) and len(v) == 2:
                d["%s_min" % f], d["%s_max" % f] = v
            elif isinstance(v, tuple):
                _band_into(d, f, v)
            else:
                d[f] = v

    for rk, extra in M.RADAR_EXTRA.items():
        d = V["RadarSystem"][rk]
        _band_into(d, "detection_range_km", extra["detection_range_km"])
        d["modes"] = list(extra["modes"])

    # 2. non-radar sensors, reached from each platform's Sensors node
    for sk, (name, stype, plats, status, band) in M.SENSORS.items():
        doc = {"_key": sk, "node_type": "Sensor", "name": name, "sensor_type": stype, "provenance": REF}
        if band:
            _band_into(doc, "detection_range_km", band)
        V["Sensor"][sk] = doc
        for pk in plats:
            E["equipped_sensor"].append({"_from": "Sensors/%s" % pk, "_to": "Sensor/%s" % sk,
                                         "integration_status": status, "provenance": REF})

    # 3. components, reached from the system they belong to
    for ck, (name, ptype, pcoll, pkey, measures) in M.COMPONENTS.items():
        parent = V[pcoll][pkey]
        doc = {"_key": ck, "node_type": "Component", "name": name, "part_type": ptype,
               "parent": parent["name"], "provenance": REF}
        for f, v in measures.items():
            if isinstance(v, tuple):
                _band_into(doc, f, v)
            else:
                doc[f] = v
        V["Component"][ck] = doc
        E["has_component"].append({"_from": "%s/%s" % (pcoll, pkey), "_to": "Component/%s" % ck,
                                   "provenance": REF})

    return {c: list(v.values()) for c, v in V.items()}, E


def _attrs(docs):
    seen = {}
    for d in docs:
        for k, v in d.items():
            if not k.startswith("_"):
                seen.setdefault(k, type(v).__name__)
    return seen


def shape(V, E):
    return {"graph": GRAPH_NAME,
            "vertex_collections": {c: {"count": len(V[c]), "attributes": _attrs(V[c]),
                                       "example_key": V[c][0]["_key"] if V[c] else None}
                                   for c in VERTEX_COLLECTIONS},
            "edge_collections": {n: {"count": len(E[n]), "from": f, "to": t,
                                     "attributes": _attrs(E[n]) or {"provenance": "str"}}
                                 for n, f, t in EDGE_DEFINITIONS}}


def main():
    V, E = build()
    errs = B.validate(V, E)
    for c in VERTEX_COLLECTIONS:
        print("   %-20s %4d" % (c, len(V[c])))
    for c in EDGE_COLLECTIONS:
        print("   %-28s %4d" % (c, len(E[c])))
    print("total vertices: %d   total edges: %d" % (sum(map(len, V.values())), sum(map(len, E.values()))))
    print("referential errors:", errs or "NONE")
    if errs:
        raise SystemExit(1)
    (HERE / "data" / "graph_model_v2.json").write_text(
        json.dumps({"vertices": V, "edges": E}, indent=1), encoding="utf-8")
    (HERE / "data" / "schema_v2.json").write_text(json.dumps(shape(V, E), indent=1), encoding="utf-8")
    print("wrote data/graph_model_v2.json and data/schema_v2.json")
    if "--load" in sys.argv:
        load(V, E)


def load(V, E):
    from arango import ArangoClient
    url = os.environ.get("ARANGO_CLOUD_URL", "http://localhost:8529")
    user = os.environ.get("ARANGO_CLOUD_USER", "root")
    pw = os.environ.get("ARANGO_CLOUD_PASSWORD", "")
    dbname = os.environ.get("STRUCTURED_DB_NAME", "aircraft_model_v2")
    if dbname == "aircraft_model" and "--force-v1-name" not in sys.argv:
        raise SystemExit("refusing to load the v2 model over the v1 database 'aircraft_model'")
    client = ArangoClient(hosts=url)
    sys_db = client.db("_system", username=user, password=pw)
    if not sys_db.has_database(dbname):
        sys_db.create_database(dbname)
        print("created database", dbname)
    db = client.db(dbname, username=user, password=pw)
    for c in VERTEX_COLLECTIONS:
        if not db.has_collection(c):
            db.create_collection(c)
    for c in EDGE_COLLECTIONS:
        if not db.has_collection(c):
            db.create_collection(c, edge=True)
    defs = [{"edge_collection": n, "from_vertex_collections": f, "to_vertex_collections": t}
            for n, f, t in EDGE_DEFINITIONS]
    if not db.has_graph(GRAPH_NAME):
        db.create_graph(GRAPH_NAME, edge_definitions=defs)
        print("created graph", GRAPH_NAME)
    else:
        g = db.graph(GRAPH_NAME)
        have = {d["edge_collection"] for d in g.edge_definitions()}
        for d in defs:
            if d["edge_collection"] in have:
                g.replace_edge_definition(**d)
            else:
                g.create_edge_definition(**d)
    for c in VERTEX_COLLECTIONS:
        col = db.collection(c)
        col.truncate()
        if V[c]:
            col.import_bulk(V[c], on_duplicate="replace")
    for c in EDGE_COLLECTIONS:
        col = db.collection(c)
        col.truncate()
        if E[c]:
            col.import_bulk(E[c], on_duplicate="replace")
    print("loaded %d vertices, %d edges into %s" % (sum(map(len, V.values())), sum(map(len, E.values())), dbname))


if __name__ == "__main__":
    main()
