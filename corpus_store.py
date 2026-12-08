#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The active corpus's documents, read from disk.

Agent 2 needs to know which documents are about the platform in the question,
and agent 3's code rules need each document's full text to check that a value
on a card is really in the document the card cites. Both come from here.

Two corpora are known:
    v2      corpus/v2/manifest.json and corpus/v2/docs/<platform>/<file>.md
    legacy  the v1 documents, rebuilt from corpus/evidence_content.py and
            corpus/linkage_map.py (their rendered PDFs are not text on disk)

profiles.apply() picks one. Nothing here touches the database.
"""

import importlib.util
import json
import re
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
_lock = threading.Lock()
_state = {"kind": "legacy", "rows": None, "text": {}}


def configure(kind):
    """kind: 'v2' or 'legacy'. Called on every profile switch."""
    with _lock:
        _state.update({"kind": kind if kind in ("v2", "legacy") else "legacy", "rows": None, "text": {}})


def kind():
    return _state["kind"]


def _load(name):
    s = importlib.util.spec_from_file_location(name, HERE / "corpus" / (name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def _legacy_rows():
    ev = _load("evidence_content").EVIDENCE
    link = _load("linkage_map").LINKAGE
    names = {}
    try:
        g = json.loads((HERE / "data" / "graph_model.json").read_text(encoding="utf-8"))
        names = {d["name"]: d["_key"] for d in g["vertices"]["Platform"]}
    except Exception:                                  # noqa: BLE001
        pass
    rows = []
    for d in ev:
        ac, system, part = link.get(d["filename"]) or ([], None, None)
        rows.append({"filename": d["filename"], "title": d["title"], "platforms": [names[a] for a in ac if a in names],
                     "platform_names": list(ac), "system": system, "part": part, "doc_type": d["doc_type"],
                     "source": d["source_name"], "date": d["date"], "language": d.get("language"),
                     "_text": "# %s\n\n%s" % (d["title"], d["body"])})
    return rows


def documents():
    with _lock:
        if _state["rows"] is None:
            if _state["kind"] == "v2":
                m = json.loads((HERE / "corpus" / "v2" / "manifest.json").read_text(encoding="utf-8"))
                _state["rows"] = m["documents"]
            else:
                _state["rows"] = _legacy_rows()
        return _state["rows"]


def row(filename):
    f = _base(filename)
    return next((r for r in documents() if _base(r["filename"]) == f), None)


def _base(f):
    return str(f or "").strip().split("/")[-1]


def doc_text(filename):
    """The full text of one document, or '' when this corpus does not have it."""
    f = _base(filename)
    if f in _state["text"]:
        return _state["text"][f]
    r = row(f)
    text = ""
    if r:
        if r.get("_text"):
            text = r["_text"]
        elif _state["kind"] == "v2":
            p = HERE / "corpus" / "v2" / "docs" / r["category"] / r["filename"]
            text = p.read_text(encoding="utf-8") if p.is_file() else ""
    _state["text"][f] = text
    return text


def for_platform(platform):
    """Documents about one platform, by name or key."""
    if not platform:
        return []
    p = str(platform).strip().lower()
    return [r for r in documents()
            if p in [x.lower() for x in r.get("platforms") or []]
            or p in [x.lower() for x in r.get("platform_names") or []]]


def title(filename):
    r = row(filename)
    return (r or {}).get("title") or _base(filename)


def section(text, heading):
    """One '## heading' section of a Markdown document, without its heading."""
    m = re.search(r"(?ms)^##\s+%s[^\n]*\n(.*?)(?=^##\s|\Z)" % re.escape(heading), text or "")
    return m.group(1).strip() if m else ""


def reported_numbers(filename):
    """The numbers in a document's 'Reported values' table: what a good description of the
    document has to carry. Falls back to every number in the document."""
    from kinds.measures import numbers_in
    text = doc_text(filename)
    vals = section(text, "Reported values")
    rows = [l for l in vals.splitlines() if l.startswith("|") and "---" not in l][1:]
    cells = " ".join(l.split("|")[2] for l in rows if len(l.split("|")) > 3)
    nums = numbers_in(cells) if cells else []
    return {round(abs(x), 6) for x in nums if x not in (0,)}
