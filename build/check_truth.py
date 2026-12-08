#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ask the badge questions through a running MICA and score the cards against the
ground truth written from the documents (corpus/v2/ground_truth.json).

    python3 build/check_truth.py                       # every platform, every badge
    python3 build/check_truth.py --platform "Su-35S Flanker-E" --question parts
    python3 build/check_truth.py --cached-only         # score what demo mode already holds

Per question, every expected finding about that platform and in the question's scope
is one of: found (right kind on the right element), wrong kind, or missed. Cards that
match no expected finding are counted as extras. Answers go through demo mode, so a
scored run also fills the demo cache (lesson 5.4: cache, then score against truth).
"""

import argparse
import json
import re
import sys
import time
from pathlib import Path

import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from demo_questions import QUESTIONS  # noqa: E402

TRUTH = json.loads((HERE.parent / "corpus" / "v2" / "ground_truth.json").read_text(encoding="utf-8"))


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", str(s or "").lower())


def edge_ids(base, platform):
    """catalog edge id -> 'carries_weapon:<platform key>><weapon key>' (the truth's naming)."""
    rows = requests.get(base + "/api/catalog", params={"platform": platform}, timeout=120).json()["rows"]
    out = {}
    for r in rows:
        if r.get("edge") and r.get("from") and r.get("to"):
            out[r["id"]] = "%s:%s>%s" % (r["coll"], r["from"].split("/", 1)[1], r["to"].split("/", 1)[1])
    return out


ENDS = {"carries_weapon": ("Armament", "Weapon"), "operated_by": ("Operators", "Country"),
        "equipped_sensor": ("Sensors", "Sensor")}


def _with_ends(eid):
    """A link touches its two ends too: 'operated_by:su_35s>country_egypt' also touches
    Operators/su_35s and Country/country_egypt (how the truth names an attention's subject)."""
    out = {eid}
    if ":" in eid and ">" in eid:
        coll, rest = eid.split(":", 1)
        a, b = rest.split(">", 1)
        if coll in ENDS:
            out |= {"%s/%s" % (ENDS[coll][0], a), "%s/%s" % (ENDS[coll][1], b)}
    return out


def card_hits(c, edges):
    """Every (element, attr) a card touches, in the truth's naming, and the new names it adds."""
    els, names = set(), set()
    for r in c.get("rows") or []:
        k = r.get("key")
        if k:
            els.add((edges.get(k, k), r.get("attribute")))
            els.add((edges.get(k, k), None))
    for t in c.get("targets") or []:
        if isinstance(t, dict) and t.get("key"):
            els.add((edges.get(t["key"], t["key"]), None))
    for e, _ in list(els):
        for x in _with_ends(e):
            els.add((x, None))
    n = c.get("new") or {}
    if n:
        names.add(norm(n.get("name")))
        if n.get("link_key") and n.get("parent_key"):
            ec = n.get("edge_collection")
            els.add(("%s:%s>%s" % (ec, n["parent_key"].split("/", 1)[1], n["link_key"].split("/", 1)[1]), None))
    if c.get("op") == "attention" and not n:
        names.add(norm(c.get("target_label")))
    return els, names


def matches(x, els, names):
    el, attr = x.get("element") or "", x.get("attr")
    if el.startswith("new:"):
        want = norm(el[4:])
        return any(want and (want in nm or nm in want) for nm in names if nm)
    if x.get("claim") == "attention":
        related = set(el.split(";"))
        return any(e in related for e, _ in els)
    if (el, attr) in els:
        return True
    return attr is None and (el, None) in els


def score(answer, platform, q, edges):
    cards = ((answer.get("reconciliation") or {}).get("proposals")) or []
    expected = []
    conflict_els = {(c["element"], c["attr"]) for c in TRUTH.get("conflicts") or []}
    for fn, d in TRUTH["documents"].items():
        if platform_key(platform) not in d["platforms"]:
            continue
        for x in d["expected"]:
            if x["kind"] == "none" or not q["match"](x):
                continue
            expected.append(dict(x, document=fn))
    # one expected finding per element+attr (two documents on one figure are one finding)
    seen, uniq = set(), []
    for x in expected:
        k = (x["element"], x.get("attr"), x["kind"] if x["element"].startswith("new:") else None)
        if k in seen:
            continue
        seen.add(k)
        uniq.append(x)
    hits = [card_hits(c, edges) for c in cards]
    found, wrong, missed, used = [], [], [], set()
    for x in uniq:
        ok_kinds = {x["kind"]}
        if (x["element"], x.get("attr")) in conflict_els:
            ok_kinds.add("attention")
        if x.get("claim") == "new_component":
            ok_kinds.add("attention")              # a part whose parent is new cannot be placed yet
        m = [i for i, (els, nms) in enumerate(hits) if matches(x, els, nms)]
        if not m:
            missed.append(x)
            continue
        good = [i for i in m if cards[i]["op"] in ok_kinds]
        used.update(m)
        (found if good else wrong).append(dict(x, got=sorted({cards[i]["op"] for i in m})))
    extra = [c for i, c in enumerate(cards) if i not in used]
    return {"expected": len(uniq), "found": found, "wrong_kind": wrong, "missed": missed, "extra": extra,
            "cards": len(cards)}


_PK = {}


def platform_key(name):
    return _PK.get(name, name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8000")
    ap.add_argument("--platform", action="append")
    ap.add_argument("--question", action="append", help="badge key: " + ", ".join(q["key"] for q in QUESTIONS))
    ap.add_argument("--cached-only", action="store_true")
    ap.add_argument("--out", default=str(HERE / "logs" / "truth_report.json"))
    a = ap.parse_args()
    plats = requests.get(a.base + "/api/platforms", timeout=60).json()
    for p in plats:
        _PK[p["name"]] = p["key"]
    names = a.platform or [p["name"] for p in plats]
    qs = [q for q in QUESTIONS if not a.question or q["key"] in a.question]
    if not a.cached_only:
        requests.put(a.base + "/api/demo", json={"mode": "on"}, timeout=30)
    report, tot = [], {"expected": 0, "found": 0, "wrong_kind": 0, "missed": 0, "extra": 0}
    for name in names:
        edges = edge_ids(a.base, name)
        for q in qs:
            t0 = time.time()
            ans = requests.post(a.base + "/api/ask", json={"platform": name, "question": q["text"]},
                                timeout=1800).json()
            s = score(ans, name, q, edges)
            secs = time.time() - t0
            for k in ("found", "wrong_kind", "missed", "extra"):
                tot[k] += len(s[k])
            tot["expected"] += s["expected"]
            print("%-22s %-12s %3d expected  %3d found  %2d wrong kind  %2d missed  %2d extra  %5.0fs%s" % (
                name[:22], q["key"], s["expected"], len(s["found"]), len(s["wrong_kind"]), len(s["missed"]),
                len(s["extra"]), secs, "  cached" if ans.get("cached") else ""))
            for x in s["wrong_kind"]:
                print("      wrong kind: %s (%s) expected %s, got %s" % (x.get("label"), x["document"], x["kind"],
                                                                         ",".join(x["got"])))
            for x in s["missed"]:
                print("      missed: %s %s (%s)" % (x["kind"], x.get("label"), x["document"]))
            report.append({"platform": name, "question": q["key"], "seconds": round(secs),
                           "expected": s["expected"], "found": len(s["found"]), "wrong_kind": s["wrong_kind"],
                           "missed": s["missed"], "extra": [{"op": c["op"], "title": c.get("title"),
                                                             "evidence": c.get("evidence")} for c in s["extra"]]})
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps({"totals": tot, "runs": report}, indent=1), encoding="utf-8")
    if tot["expected"]:
        print("\nTOTAL %d expected: %d found (%.0f%%), %d wrong kind, %d missed, %d extra cards" % (
            tot["expected"], tot["found"], 100.0 * tot["found"] / tot["expected"], tot["wrong_kind"],
            tot["missed"], tot["extra"]))


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
