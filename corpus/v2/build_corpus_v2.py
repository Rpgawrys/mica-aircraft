#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render the v2 evidence corpus, its manifest, and its ground truth.

Inputs: the v1 documents (../evidence_content.py, ../linkage_map.py,
../su35s_expanded.py), the claims in claims_v2.py, and the v2 model
(../../data/graph_model_v2.json, written by build_model_v2.py).

Outputs, all under corpus/v2/:
    docs/<platform>/<name>.md   one Markdown document per entry, grouped by the
                                platform it is primarily about (the AutoGraph
                                categories, so a per-document query can be
                                scoped to that platform's partition)
    manifest.json               every document: title, platforms, system, part,
                                type, source, date, reliability, claims
    ground_truth.json           what a correct analysis proposes for each
                                document, worked out from the v2 model with the
                                same measures.judge() the app uses

Lessons applied (LESSONS_FOR_AIRCRAFT.md, section 3.1): AutoGraph's extractor
is built for prose, so every value is written twice, once in a table row and
once in a sentence that names the platform, the system and the source; and the
comparison the analyst needs (the reported value with its basis) is in the
document instead of being left for the retriever to infer.
"""

import importlib.util
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORPUS = HERE.parent
REPO = CORPUS.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(HERE))

from kinds import measures as M  # noqa: E402
import claims_v2 as C  # noqa: E402


def _load(name):
    s = importlib.util.spec_from_file_location(name, CORPUS / (name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


EVIDENCE = _load("evidence_content").EVIDENCE
LINKAGE = _load("linkage_map").LINKAGE
EXPANDED = _load("su35s_expanded").DOCS
G = json.loads((REPO / "data" / "graph_model_v2.json").read_text(encoding="utf-8"))
V, E = G["vertices"], G["edges"]
BY = {(c, d["_key"]): d for c, docs in V.items() for d in docs}
PLAT = {d["_key"]: d["name"] for d in V["Platform"]}
PKEY = {v: k for k, v in PLAT.items()}
SHORT = {"f_22a_raptor": "f22a", "f_35a_lightning_ii": "f35a", "f_16c_fighting_falcon": "f16c",
         "su_57_felon": "su57", "su_35s_flanker_e": "su35s", "j_20_mighty_dragon": "j20",
         "jf_17_block_3_thunder": "jf17", "eurofighter_typhoon": "typhoon", "dassault_rafale": "rafale"}
CATEGORY_NODES = {"Performance", "Signature", "Airframe", "Program", "Propulsion", "Sensors",
                  "ElectronicWarfare", "Armament", "Operators"}


def _edge(coll, frm, to):
    return next((e for e in E.get(coll, []) if e["_from"] == frm and e["_to"] == to), None)


# ---------------------------------------------------------------- subjects
def subject(coll, key):
    """How a document names the thing a figure belongs to."""
    if coll in CATEGORY_NODES or coll == "Platform":
        return "the %s" % PLAT[key]
    d = BY.get((coll, key)) or {}
    if coll == "Component":
        return "the %s of the %s" % (d.get("name"), d.get("parent"))
    return "the %s" % d.get("name", key)


def element_label(coll, key):
    if coll in CATEGORY_NODES:
        return "%s %s" % (PLAT[key], coll)
    d = BY.get((coll, key)) or {}
    if coll == "Component":
        return "%s, %s" % (d.get("parent"), d.get("name"))
    return d.get("name", key)


# ---------------------------------------------------------------- expectations
def expect(cl):
    """(kind, element, attr, verdict) a correct analysis lands on for one claim."""
    t = cl["t"]
    if t == "measure":
        doc = BY[(cl["coll"], cl["key"])]
        model = M.read(doc, cl["attr"])
        ev = {k: cl.get(k) for k in ("value", "lower", "upper")}
        if cl.get("items"):
            ev = {"items": cl["items"]}
        if cl.get("text"):
            ev = {"text": cl["text"]}
        verdict, _ = M.judge(cl["attr"], model, ev)
        return M.KIND_OF[verdict], "%s/%s" % (cl["coll"], cl["key"]), cl["attr"], verdict
    if t == "carries":
        e = _edge("carries_weapon", "Armament/%s" % cl["platform"], "Weapon/%s" % cl["weapon"])
        el = "carries_weapon:%s>%s" % (cl["platform"], cl["weapon"])
        if not e:
            return "new", el, None, "no_model"
        verdicts = []
        if cl.get("status"):
            verdicts.append(M.judge("integration_status", M.read(e, "integration_status"), {"text": cl["status"]})[0])
        if cl.get("qty") is not None:
            verdicts.append(M.judge("qty_typical", M.read(e, "qty_typical"), {"value": cl["qty"]})[0])
        return M.kind_for(verdicts), el, None, ",".join(verdicts)
    if t == "sensor_status":
        e = _edge("equipped_sensor", "Sensors/%s" % cl["platform"], "Sensor/%s" % cl["sensor"])
        v = M.judge("integration_status", M.read(e, "integration_status"), {"text": cl["status"]})[0]
        return M.KIND_OF[v], "equipped_sensor:%s>%s" % (cl["platform"], cl["sensor"]), "integration_status", v
    if t == "operator":
        e = _edge("operated_by", "Operators/%s" % cl["platform"], "Country/%s" % cl["country"])
        el = "operated_by:%s>%s" % (cl["platform"], cl["country"])
        if not e:
            return "new", el, None, "no_model"
        v = M.judge("quantity_est", M.read(e, "quantity_est"), {"value": cl["qty"]})[0]
        return M.KIND_OF[v], el, "quantity_est", v
    if t.startswith("new_"):
        return "new", "new:%s" % cl.get("name", cl.get("country")), None, "no_model"
    if t == "attention":
        return "attention", ";".join("%s/%s" % r for r in cl["related"]), None, "attention"
    return "none", None, None, "outside"


# ---------------------------------------------------------------- prose
LEADS = [("intercept", "The intercept", "reports"), ("tracker", "The note", "reports"),
         ("forum", "The post", "reports"), ("modeling", "The brief", "estimates"),
         ("modelling", "The brief", "estimates"), ("study", "The study", "estimates"),
         ("assessment", "The assessment", "estimates"), ("bulletin", "The bulletin", "gives"),
         ("notice", "The notice", "gives"), ("advisory", "The advisory", "gives"),
         ("report", "The report", "gives"), ("summary", "The summary", "gives"),
         ("brief", "The brief", "gives"), ("update", "The update", "gives"),
         ("note", "The note", "gives"), ("brochure", "The brochure", "gives"),
         ("бюллетень", "The bulletin", "gives"), ("перехват", "The intercept", "reports")]


def lead(doc_type):
    t = doc_type.lower()
    for k, who, verb in LEADS:
        if k in t:
            return who, verb
    return "The document", "gives"


def claim_rows(cl, who, verb):
    """([(parameter, reported value, basis)], [sentences]) for one claim."""
    t, basis = cl["t"], cl.get("basis") or ""
    if t == "measure":
        label, unit = M.LABELS.get(cl["attr"], (cl["attr"], ""))
        subj = subject(cl["coll"], cl["key"])
        if cl.get("items"):
            val = ", ".join(cl["items"])
            s = "%s lists the %s of %s as %s." % (who, label, subj, val)
        elif cl.get("text"):
            val = cl["text"]
            s = "%s gives the %s of %s as %s." % (who, label, subj, val)
        elif cl["attr"] in M.SPEC:
            val = "%s to %s percent of specification" % (M.text({"value": cl["lower"]}, True),
                                                         M.text({"value": cl["upper"]}, True))
            s = "%s measured a variance of %s in %s." % (who, val, subj)
        else:
            val = M.text({"value": cl.get("value"), "lower": cl.get("lower"), "upper": cl.get("upper"),
                          "uom": unit})
            s = "%s %s the %s of %s at %s." % (who, verb, label, subj, val)
        param = "%s, %s" % (label[0].upper() + label[1:], subj[4:] if subj.startswith("the ") else subj)
        return [(param, val, basis)], [s]
    if t == "carries":
        p, w = PLAT[cl["platform"]], BY[("Weapon", cl["weapon"])]["name"]
        bits = []
        if cl.get("status"):
            bits.append("integration status %s" % cl["status"])
        if cl.get("qty") is not None:
            bits.append("typical load %d rounds" % cl["qty"])
        s = "%s states that the %s carries the %s, %s." % (who, p, w, " and ".join(bits))
        return [("%s on the %s" % (w, p), "; ".join(bits), basis)], [s]
    if t == "sensor_status":
        p, n = PLAT[cl["platform"]], BY[("Sensor", cl["sensor"])]["name"]
        s = "%s gives the integration status of the %s on the %s as %s." % (who, n, p, cl["status"])
        return [("Integration status, %s on the %s" % (n, p), cl["status"], basis)], [s]
    if t == "operator":
        p, c = PLAT[cl["platform"]], BY[("Country", cl["country"])]["name"]
        s = "%s states that %s operates %d %s aircraft, in service since %s." % (
            who, c, cl["qty"], cl.get("variant") or p, cl.get("since"))
        return [("%s aircraft in service, %s" % (p, c), "%d (since %s)" % (cl["qty"], cl.get("since")), basis)], [s]
    if t == "new_weapon":
        p = PLAT[cl["platform"]]
        rng = M.text({"lower": cl["lower"], "upper": cl["upper"], "uom": "km"})
        extra = "; typical load %d rounds" % cl["qty"] if cl.get("qty") else ""
        s = ("%s reports a weapon the %s has not carried before: the %s, a %s missile with %s guidance and a "
             "reported range of %s. Its integration status is %s%s." % (who, p, cl["name"], cl["weapon_type"],
                                                                         cl["guidance"], rng, cl["status"], extra))
        return [("New weapon on the %s" % p, "%s; range %s; %s%s" % (cl["name"], rng, cl["status"], extra), basis)], [s]
    if t == "new_sensor":
        p = PLAT[cl["platform"]]
        rng = ""
        if cl.get("band"):
            lo, nom, hi = cl["band"]
            rng = "; detection range %s" % M.text({"lower": lo, "upper": hi, "value": nom, "uom": "km"})
        s = "%s reports a sensor on the %s: the %s (%s), integration status %s%s." % (
            who, p, cl["name"], cl["sensor_type"].replace("_", " ").lower(), cl["status"], rng.replace(";", ","))
        return [("New sensor on the %s" % p, "%s; %s%s" % (cl["name"], cl["status"], rng), basis)], [s]
    if t == "new_component":
        parent = BY.get((cl["parent_coll"], cl["parent"]), {}).get("name") or cl["parent"]
        ms = []
        for a, (lo, nom, hi) in cl["measures"].items():
            label, unit = M.LABELS.get(a, (a, ""))
            if a in M.SPEC:
                ms.append("%s of %s to %s percent" % ("measured variance", M.text({"value": lo}, True),
                                                      M.text({"value": hi}, True)))
            else:
                ms.append("%s of %s" % (label, M.text({"lower": lo, "upper": hi, "value": nom, "uom": unit})))
        s = "%s identifies a part of the %s the reference material does not list: the %s, with %s." % (
            who, parent, cl["name"], "; ".join(ms))
        return [("%s of the %s" % (cl["name"][0].upper() + cl["name"][1:], parent), "; ".join(ms), basis)], [s]
    if t == "new_radar":
        p = PLAT[cl["platform"]]
        lo, nom, hi = cl["band"]
        rng = M.text({"lower": lo, "upper": hi, "value": nom, "uom": "km"})
        s = ("%s reports that %s aircraft carry the %s, an %s radar with a detection range of %s against a "
             "1 square metre target." % (who, p, cl["name"], cl["radar_type"], rng))
        return [("Radar on the %s" % p, "%s (%s); detection range %s" % (cl["name"], cl["radar_type"], rng), basis)], [s]
    if t == "new_operator":
        p = PLAT[cl["platform"]]
        s = "%s states that %s operates %d %s aircraft, in service since %s." % (
            who, cl["country"], cl["qty"], cl["variant"], cl["since"])
        return [("%s aircraft in service, %s" % (p, cl["country"]), "%d (since %s)" % (cl["qty"], cl["since"]),
                 basis)], [s]
    if t == "attention":
        return [("Open question", cl["question"], basis)], [cl["statement"]]
    if t == "outside":
        s = "%s also gives the %s: %s." % (who, cl["label"][0].lower() + cl["label"][1:], cl["value"])
        return [(cl["label"], cl["value"], basis)], [s]
    raise ValueError(t)


HEDGE_LOW = re.compile(r"unconfirmed|alleged|single[- ]source|single unverified|speculat|unverified|"
                       r"not independently|not confirmed|not corroborated|unofficial|rumou?r|forum|"
                       r"не подтвержд|не установлена", re.I)
HEDGE_MED = re.compile(r"estimate|model|preliminary|interpret|probable|moderate|uncertain|trial|sample", re.I)


def reliability(body, doc_type):
    if HEDGE_LOW.search(body) or re.search(r"tracker|forum|OSINT", doc_type, re.I):
        return "low", "D4 (not usually reliable; doubtful)"
    if HEDGE_MED.search(body) or re.search(r"model|assessment|study", doc_type, re.I):
        return "medium", "C3 (fairly reliable; possibly true)"
    return "high", "B2 (usually reliable; probably true)"


CLOSING = {"high": "The source states these figures directly.",
           "medium": "The figures are estimates and carry the uncertainty the source states.",
           "low": "The source is unconfirmed. Treat the figures as claims, not established fact."}


# ---------------------------------------------------------------- Markdown
def md_table(rows, head):
    out = ["| %s |" % " | ".join(head), "|%s|" % "|".join(["---"] * len(head))]
    for r in rows:
        out.append("| %s |" % " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in r))
    return "\n".join(out)


def expanded_md(blocks):
    """The Su-35S long-form block format as Markdown. Returns (text before the
    signature, signature) so the values section can go in before the sign-off."""
    out, sig = [], ""
    for kind, val in blocks:
        if kind == "title":
            out.append("# %s" % val)
        elif kind == "meta" or kind == "kv":
            out.append(md_table(val, ["Field", "Detail"]))
        elif kind == "h":
            out.append("## %s" % val)
        elif kind == "p":
            out.append(val)
        elif kind == "bullets":
            out.append("\n".join("- %s" % b for b in val))
        elif kind == "quote":
            out.append("\n".join("> %s" % l for l in val.splitlines()))
        elif kind == "sig":
            sig = "_%s_" % val.replace("\n", " ")
    return "\n\n".join(out), sig


def render(entry, claims, rel):
    who, verb = lead(entry["doc_type"])
    rows, sents = [], []
    for cl in claims:
        r, s = claim_rows(cl, who, verb)
        rows += r
        sents += s
    values = "## Reported values%s\n\n%s" % (" (analyst extraction)" if entry.get("language") == "ru" else "",
                                             md_table(rows, ["Parameter", "Reported value", "Basis"]))
    assess = "## Assessment\n\n%s %s" % (" ".join(sents), CLOSING[rel[0]])
    head = md_table([("Document type", entry["doc_type"]), ("Source", entry["source"]), ("Date", entry["date"]),
                     ("Source reliability", rel[1]), ("Applies to", ", ".join(entry["platform_names"]))]
                    + ([("System", entry["system"])] if entry.get("system") else [])
                    + ([("Component", entry["part"])] if entry.get("part") else []), ["Field", "Detail"])
    if entry.get("blocks"):
        body, sig = expanded_md(entry["blocks"])
        # the long form has its own metadata table under the title; keep ours too, for the platforms line
        parts = body.split("\n\n", 1)
        return "\n\n".join([parts[0], head, parts[1] if len(parts) > 1 else "", values, assess] + ([sig] if sig else [])) + "\n"
    return "\n\n".join(["# %s" % entry["title"], head, "## Summary", entry["body"].strip(), values, assess]) + "\n"


# ---------------------------------------------------------------- assemble
def entries():
    out = []
    for d in EVIDENCE:
        stem = d["filename"].rsplit(".", 1)[0]
        ac, system, part = LINKAGE.get(d["filename"]) or ([], None, None)
        plats = C.APPLIES.get(stem) or [PKEY[a] for a in ac if a in PKEY]
        if stem not in C.CLAIMS:
            raise SystemExit("no claims for %s" % stem)
        out.append({"stem": stem, "title": d["title"], "doc_type": d["doc_type"], "source": d["source_name"],
                    "date": d["date"], "language": d.get("language", "en"), "tier": d.get("tier"),
                    "platforms": plats, "system": system, "part": part, "body": d["body"],
                    "blocks": EXPANDED.get(d["filename"]), "claims": C.CLAIMS[stem], "origin": "v1"})
    for n in C.NEW_DOCS:
        out.append({"stem": n["file"], "title": n["title"], "doc_type": n["doc_type"], "source": n["source"],
                    "date": n["date"], "language": "en", "tier": "behaviour", "platforms": n["applies"],
                    "system": n.get("system"), "part": None, "body": n["body"], "blocks": None,
                    "claims": n["claims"], "origin": "v2"})
    extra = set(C.CLAIMS) - {e["stem"] for e in out}
    if extra:
        raise SystemExit("claims for unknown documents: %s" % sorted(extra))
    return out


def main():
    docs_dir = HERE / "docs"
    for old in docs_dir.glob("*/*.md"):
        old.unlink()
    manifest, truth, kinds = [], {}, Counter()
    by_attr = defaultdict(list)
    for e in entries():
        if not e["platforms"]:
            raise SystemExit("no platform for %s" % e["stem"])
        e["platform_names"] = [PLAT[p] for p in e["platforms"]]
        rel = reliability(e["body"], e["doc_type"])
        cat = SHORT[e["platforms"][0]]
        fn = "%s.md" % e["stem"]
        text = render(e, e["claims"], rel)
        (docs_dir / cat).mkdir(parents=True, exist_ok=True)
        (docs_dir / cat / fn).write_text(text, encoding="utf-8")
        expected = []
        for cl in e["claims"]:
            kind, el, attr, verdict = expect(cl)
            kinds[kind] += 1
            item = {"kind": kind, "element": el, "attr": attr, "verdict": verdict, "claim": cl["t"]}
            if cl["t"] == "measure":
                item["label"] = "%s, %s" % (element_label(cl["coll"], cl["key"]),
                                            M.LABELS.get(cl["attr"], (cl["attr"],))[0])
                if kind == "update":
                    by_attr[(el, attr)].append((fn, cl))
            elif cl["t"].startswith("new_"):
                item["label"] = cl.get("name") or cl.get("country")
            elif cl["t"] == "attention":
                item["label"] = cl["question"]
            elif cl["t"] == "carries":
                item["label"] = "%s carries %s" % (PLAT[cl["platform"]], BY[("Weapon", cl["weapon"])]["name"])
            elif cl["t"] == "sensor_status":
                item["label"] = "%s on the %s, integration status" % (BY[("Sensor", cl["sensor"])]["name"],
                                                                      PLAT[cl["platform"]])
            elif cl["t"] == "operator":
                item["label"] = "%s operated by %s" % (PLAT[cl["platform"]], BY[("Country", cl["country"])]["name"])
            expected.append(item)
        truth[fn] = {"platforms": e["platforms"], "expected": expected}
        manifest.append({"filename": fn, "category": cat, "title": e["title"], "platforms": e["platforms"],
                         "platform_names": e["platform_names"], "system": e["system"], "part": e["part"],
                         "doc_type": e["doc_type"], "source": e["source"], "date": e["date"],
                         "language": e["language"], "tier": e["tier"], "origin": e["origin"],
                         "reliability": rel[0], "reliability_code": rel[1]})
    # two documents that report the same figure with values that cannot both be true
    conflicts = []
    for (el, attr), hits in by_attr.items():
        spans = []
        for fn, cl in hits:
            lo = cl.get("lower", cl.get("value"))
            hi = cl.get("upper", cl.get("value"))
            spans.append((fn, M.num(lo), M.num(hi)))
        for i in range(len(spans)):
            for j in range(i + 1, len(spans)):
                a, b = spans[i], spans[j]
                if a[1] is not None and b[1] is not None and (a[2] < b[1] or b[2] < a[1]):
                    conflicts.append({"element": el, "attr": attr, "documents": [a[0], b[0]],
                                      "values": [[a[1], a[2]], [b[1], b[2]]]})
    (HERE / "manifest.json").write_text(json.dumps({"documents": manifest}, indent=1, ensure_ascii=False),
                                        encoding="utf-8")
    (HERE / "ground_truth.json").write_text(json.dumps({"documents": truth, "conflicts": conflicts}, indent=1,
                                                       ensure_ascii=False), encoding="utf-8")
    cats = Counter(m["category"] for m in manifest)
    print("documents:", len(manifest), dict(cats))
    print("expected findings:", dict(kinds))
    print("conflicts:", [(c["element"], c["attr"]) for c in conflicts])


if __name__ == "__main__":
    main()
