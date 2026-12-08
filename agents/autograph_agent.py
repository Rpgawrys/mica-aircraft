#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""AGENT 2 - the unstructured-corpus agent.

Asks the SAME question of the ArangoDB GraphRAG Retriever service, which is built
over the unstructured source documents. It never touches the structured model -
the contrast with agent 1 is the point.

API contract taken from the AutoGraph e2e demo notebook (AutoGraph v0.0.12 /
GraphRAG Retriever v0.0.17):

    service URL = {BASE}/graphrag/retriever/{last 5 chars of service id}
    endpoints   = GET  /v1/health
                  POST /v1/graphrag-query
                  POST /v1/graphrag-query-stream
    auth        = Authorization: Bearer <ArangoDB JWT>
    body        = {"query": str, "query_type": int, ...}
                  query_type: GLOBAL=1 LOCAL=2 UNIFIED=3 CUSTOM=4

Env:
    AUTOGRAPH_RETRIEVER_ID    e.g. arangodb-graphrag-retriever-gh6vy
    AUTOGRAPH_RETRIEVER_URL   full service URL, overrides the derived one
    AUTOGRAPH_DB              informational only (the service is bound to its db)
"""

import json
import re
import os
import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent.parent))
import arango_client as arango  # noqa: E402

RETRIEVER_ID = os.environ.get("AUTOGRAPH_RETRIEVER_ID", "").strip()
RETRIEVER_URL = os.environ.get("AUTOGRAPH_RETRIEVER_URL", "").strip().rstrip("/")
AUTOGRAPH_DB = os.environ.get("AUTOGRAPH_DB", "Aircraft KG Strong")
CORPUS_PREFIX = os.environ.get("CORPUS_PREFIX", "Aircraft-corpus")    # set by profiles.apply()
ROUTE_PREFIX = os.environ.get("AUTOGRAPH_ROUTE_PREFIX", "graphrag/retriever")
TIMEOUT = int(os.environ.get("AUTOGRAPH_TIMEOUT", "300"))

QUERY_TYPES = {"GLOBAL": 1, "LOCAL": 2, "UNIFIED": 3, "CUSTOM": 4}

# The retriever answers in its own voice by default: "The Context says ...", bold
# on every noun. `response_instructions` is honoured per query (verified against
# the success retriever: the same question went from "The Context says" to naming
# "Electronic Warfare Systems Bulletin 2026-16"). These are MICA's writing rules,
# the same ones agents 3 and 4 already follow, so agent 2 stops being the one
# voice on the page that reads differently. The service still imposes its own
# section headings; the UI renders those fine, so they are left alone.
RESPONSE_INSTRUCTIONS = os.environ.get("AUTOGRAPH_RESPONSE_INSTRUCTIONS", "").strip() or (
    "Write for a working intelligence analyst. Answer directly in plain prose. Never "
    "refer to 'the context', 'the provided context', 'the documents provided' or the "
    "retrieval process; state findings as findings and name the source document when "
    "you can. Active voice. No em dashes, no adverbs, no bold. Keep every hedge the "
    "source itself uses: if a document says alleged or unconfirmed, say so.")

# What the analyst picks in "Corpus strategy". The platform's own web UI maps its
# "deep-search" onto query_type 2, the same type as local, so the two differ only
# in whether citations come back. Keeping both is deliberate: deep search trades
# the citation list for a less constrained answer.
STRATEGIES = {
    "deep":    {"query_type": 2, "show_citations": False,
                "label": "Deep search", "note": "no citations"},
    "local":   {"query_type": 2, "show_citations": True,
                "label": "Local", "note": "entity neighbourhood"},
    "unified": {"query_type": 3, "show_citations": True,
                "label": "Unified", "note": "local plus global"},
    "global":  {"query_type": 1, "show_citations": True,
                "label": "Global", "note": "community summaries"},
}
DEFAULT_STRATEGY = os.environ.get("CORPUS_STRATEGY", "unified").strip().lower()
if DEFAULT_STRATEGY not in STRATEGIES:
    DEFAULT_STRATEGY = "unified"


def service_url():
    """{BASE}/graphrag/retriever/{last5} - the notebook's derivation."""
    if RETRIEVER_URL:
        return RETRIEVER_URL
    if not RETRIEVER_ID or len(RETRIEVER_ID) < 5:
        return None
    return "%s/%s/%s" % (arango.URL.rstrip("/"), ROUTE_PREFIX, RETRIEVER_ID[-5:])


def _headers():
    return {"Authorization": "Bearer %s" % arango.jwt(),
            "Content-Type": "application/json"}


def health():
    url = service_url()
    if not url:
        return {"ok": False, "error": "no retriever configured"}
    try:
        r = requests.get("%s/v1/health" % url, headers=_headers(), timeout=30)
        return {"ok": r.status_code == 200, "status": r.status_code,
                "url": url, "body": r.text[:200]}
    except Exception as e:
        return {"ok": False, "url": url, "error": "%s: %s" % (type(e).__name__, e)}


PER_DOCUMENT = os.environ.get("CORPUS_PER_DOCUMENT", "1").strip().lower() not in ("0", "false", "no", "off")
WORKERS = int(os.environ.get("CORPUS_PER_DOCUMENT_WORKERS", "8"))


def _meta(body):
    meta = body.get("metadata") or {}
    if isinstance(meta, str):
        try:
            meta = json.loads(meta)
        except ValueError:
            meta = {}
    return meta


def _nrm(t):
    return " ".join(str(t or "").split())


def _documents_holding(text):
    """The corpus documents a citation was cut from. Unified and local citations carry the
    chunk's text but no file name; the chunk is a verbatim slice of one uploaded document, so
    the document whose text holds it is the source (lesson 3.2). Read from the local copies:
    the corpus's own _Documents.file_name is not trustworthy (it disagreed with its content on
    157 of 180 rows in the v1 import)."""
    import corpus_store
    if not text:
        return []
    docs = [(r["filename"], _nrm(corpus_store.doc_text(r["filename"]))) for r in corpus_store.documents()]
    whole = _nrm(text)
    hits = [f for f, t in docs if whole and whole in t]
    if hits:
        return hits
    cand = None
    for line in sorted({_nrm(x) for x in str(text).splitlines() if len(_nrm(x)) >= 25}, key=len, reverse=True)[:12]:
        have = {f for f, t in docs if line in t}
        if have:
            cand = have if cand is None else (cand & have or cand)
            if len(cand) == 1:
                break
    return sorted(cand or [])


def _citations(meta):
    import corpus_store
    out = []
    for k, v in list((meta.get("citation_mapping") or {}).items())[:16]:
        if isinstance(v, dict):
            text = v.get("content") or ""
            src = v.get("source") or v.get("file_name") or ""
        elif isinstance(v, str):
            text, src = v, ""
        else:
            continue
        files = [src.split("/")[-1]] if src else _documents_holding(text)
        c = {"id": str(k), "excerpt": text[:260], "source": ", ".join(files)}
        if len(files) == 1:
            c["title"] = corpus_store.title(files[0])
        out.append(c)
    return out


def _query(url, query, cfg, partition=None):
    payload = {"query": query, "query_type": cfg["query_type"], "include_metadata": True,
               "show_citations": cfg["show_citations"]}
    if partition:
        payload["partition_ids"] = [partition]
    if RESPONSE_INSTRUCTIONS:
        payload["response_instructions"] = RESPONSE_INSTRUCTIONS
    r = requests.post("%s/v1/graphrag-query" % url, json=payload, headers=_headers(), timeout=TIMEOUT)
    if r.status_code >= 400:
        raise RuntimeError("retriever HTTP %d: %s" % (r.status_code, r.text[:300]))
    if not r.headers.get("content-type", "").startswith("application/json"):
        raise RuntimeError("retriever answered with %s, not JSON" % r.headers.get("content-type"))
    body = r.json()
    ans = body.get("response") or body.get("global_context") or body.get("answer") or body.get("result") or ""
    return ans, _meta(body), body


def run(question, platform=None, strategy=None):
    """`strategy` is a key of STRATEGIES. Anything unrecognised falls back to the
    configured default rather than erroring, so a stale UI cannot break a demo.

    With a platform, the corpus is read one document at a time (run_per_document); a
    single query reaches only a handful of the platform's documents."""
    import corpus_store
    from kinds import aircraft as K
    strategy = (strategy or DEFAULT_STRATEGY).strip().lower()
    if strategy not in STRATEGIES:
        strategy = DEFAULT_STRATEGY
    if platform and PER_DOCUMENT and strategy != "deep" and corpus_store.for_platform(platform):
        return run_per_document(question, platform, strategy)
    cfg = STRATEGIES[strategy]
    url = service_url()
    out = {"agent": "unstructured", "question": question, "platform": platform,
           "strategy": strategy, "strategy_label": cfg["label"],
           "query_type": cfg["query_type"], "citations": cfg["show_citations"],
           "answer": None, "sources": [], "raw": None, "error": None,
           "configured": bool(url), "service_url": url}
    if not url:
        out["error"] = "No retriever is deployed for this corpus, so agent 3 reconciles the model on its own."
        return out
    scoped = "Regarding the %s: %s" % (platform, question) if platform else question
    query = K.corpus_question(scoped)
    out["corpus_query"] = query
    try:
        ans, meta, body = _query(url, query, cfg)
        out["raw"] = {k: body.get(k) for k in ("runId", "errorCode")}
        out["answer"] = ans
        out["metadata"] = {k: meta.get(k) for k in ("query_type", "tokens_used") if k in meta}
        out["sources"] = _citations(meta)
        if not ans:
            out["error"] = "unexpected response shape: %s" % list(body)[:8]
    except Exception as e:                             # noqa: BLE001
        out["error"] = "%s: %s" % (type(e).__name__, e)
    return out


# ----------------------------------------------------------- one document at a time
PER_DOC_QUERY = (
    "From the document '{title}' (file {filename}) only, and no other document. Answer in plain lines, no "
    "headings, at most ten lines: one line per figure the document reports, written as 'platform / system / "
    "part: parameter = value or range with unit (basis; hedge)'; one line per weapon, sensor, part, radar or "
    "operator it introduces, with integration status and quantities; one line for any question it leaves "
    "open. Keep the hedge the document uses (alleged, unconfirmed, single source, estimate). Write nothing "
    "about what the document does not contain.")
_PER_DOC = {}
_DISK = {"loaded": None}
GOOD = 0.8


def _cache_file():
    from pathlib import Path
    import profiles
    d = Path(__file__).resolve().parent.parent / "data" / "demo_cache"
    d.mkdir(parents=True, exist_ok=True)
    return d / ("perdoc__%s.json" % profiles.active())


def _disk_load():
    f = _cache_file()
    if _DISK["loaded"] != str(f):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except Exception:                              # noqa: BLE001
            data = {}
        for k, v in data.items():
            _PER_DOC.setdefault(tuple(k.split("|", 1)), tuple(v))
        _DISK["loaded"] = str(f)


def _disk_save():
    import profiles
    f = _cache_file()
    prefix = profiles.active()
    try:
        data = {"%s|%s" % k: list(v) for k, v in _PER_DOC.items() if v[1]}
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(f)
    except Exception:                                  # noqa: BLE001
        pass
    return prefix


def clear_cache():
    _PER_DOC.clear()
    _DISK["loaded"] = None
    try:
        _cache_file().unlink()
    except Exception:                                  # noqa: BLE001
        pass


def _coverage(facts, answer):
    if not facts:
        return 1.0
    from kinds.measures import numbers_in
    have = [abs(x) for x in numbers_in(answer)]
    hit = sum(1 for v in facts if any(abs(h - v) <= max(abs(v) * 0.005, 0.06) for h in have))
    return hit / float(len(facts))


def _own_text(fn, ans, src):
    """The answer without sentences whose citations all point at another document: the retriever
    drew on a look-alike document (lesson 3.2). Returns (text, sentences dropped)."""
    others = {str(x.get("id")) for x in src if x.get("source") and fn not in str(x.get("source"))}
    if not others:
        return ans, 0
    lines, dropped = [], 0
    for line in (ans or "").strip().splitlines():
        kept = []
        for sent in re.split(r"(?<=[.!?\]])\s+(?=[A-Z])", line):
            cites = set(re.findall(r"\[(\d+)\]", sent))
            if cites and cites <= others:
                dropped += 1
                continue
            kept.append(sent)
        if kept or not line.strip():
            lines.append(" ".join(kept))
    return ("\n".join(lines), dropped) if dropped and any(l.strip() for l in lines) else (ans, 0)


def _partitions():
    """{filename: rag partition id}: each source records its module (category), and the project's
    partitions are named rag_<module>_<n>_<x>. Empty when the platform does not expose them."""
    try:
        rows, _ = arango.aql("FOR d IN @@s FILTER d.filename != null RETURN {f: d.filename, m: d.module}",
                             {"@s": "%s_sources" % CORPUS_PREFIX}, db=AUTOGRAPH_DB)
        parts, _ = arango.aql("FOR r IN @@r RETURN r._key", {"@r": "%s_rags" % CORPUS_PREFIX}, db=AUTOGRAPH_DB)
    except Exception:                                  # noqa: BLE001
        return {}
    out = {}
    for r in rows:
        hit = next((p[4:] for p in parts if r.get("m") and p.startswith("rag_%s_" % r["m"])), None)
        if hit:
            out[str(r["f"]).split("/")[-1]] = hit
    return out


def run_per_document(question, platform, strategy=None):
    """Agent 2 one document at a time: a scoped question per document about the platform, in
    parallel, merged into DOCUMENT sections. A single query reached 3 or 4 of 11 documents in
    MICA Radar; this reads them all. The per-document answers do not depend on the analyst's
    question, so they are cached (in memory and on disk) and only the first question about a
    platform pays for them; agent 3 does the question-specific work."""
    from concurrent.futures import ThreadPoolExecutor
    import time
    import corpus_store
    import profiles
    strategy = strategy if strategy in STRATEGIES and strategy != "deep" else "unified"
    cfg = STRATEGIES[strategy]
    url = service_url()
    out = {"agent": "unstructured", "question": question, "platform": platform, "strategy": strategy,
           "strategy_label": cfg["label"] + " · per document", "query_type": cfg["query_type"],
           "citations": True, "answer": None, "sources": [], "raw": None, "error": None,
           "configured": bool(url), "service_url": url, "per_document": []}
    if not url:
        out["error"] = "No retriever is deployed for this corpus, so agent 3 reconciles the model on its own."
        return out
    _disk_load()
    docs = corpus_store.for_platform(platform)
    parts = _partitions()
    prof = profiles.active()
    t_all = time.time()

    def one(row):
        fn = row["filename"]
        key = ("%s:%s" % (prof, strategy), fn)
        if key in _PER_DOC and (_PER_DOC[key][0].get("coverage") or 0) >= GOOD:
            rec, ans, src = _PER_DOC[key]
            return dict(rec, cached=True), ans, src
        title = row.get("title") or fn
        rec = {"filename": fn, "title": title, "partition": parts.get(fn)}
        facts = corpus_store.reported_numbers(fn)
        tries = [(title, parts.get(fn)), (title, None), (fn, None)]
        t0, best, attempt = time.time(), None, 0
        for attempt, (name, partition) in enumerate(tries):
            if partition is None and attempt == 0:
                continue
            try:
                ans, meta, _ = _query(url, PER_DOC_QUERY.format(title=name, filename=fn), cfg, partition)
            except Exception as e:                     # noqa: BLE001
                rec["error"] = "%s: %s" % (type(e).__name__, e)
                continue
            src = _citations(meta)
            for x in src:
                files = [f.strip() for f in str(x.get("source") or "").split(",") if f.strip()]
                if fn in files and len(files) > 1:
                    x["source"] = fn                   # a shared chunk, asked about this document, is this one's
            own = any(fn in str(s.get("source")) for s in src) or not src
            ans, dropped = _own_text(fn, ans, src)
            cov = _coverage(facts, ans)
            if best is None or (own, cov) > (best[3], best[0]):
                best = (cov, ans, src, own)
                rec["trimmed"] = dropped or None
            if own and cov >= GOOD:
                break
        if best is None:
            return rec, None, []
        cov, ans, src, own = best
        rec.pop("error", None)
        rec.update({"chars": len(ans or ""), "seconds": round(time.time() - t0, 1), "coverage": round(cov, 2),
                    "attempts": attempt + 1, "facts": len(facts),
                    "cited": sorted({s.get("source") for s in src if s.get("source")})})
        if not own and cov < 0.3:
            rec["error"] = "the retriever did not find this document's own text"
            _PER_DOC[key] = (rec, None, [])
            return rec, None, []
        _PER_DOC[key] = (rec, ans, src)
        return rec, ans, src

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        results = list(pool.map(one, docs))
    _disk_save()
    sections, sources, n = [], [], 0
    for rec, ans, src in results:
        out["per_document"].append(rec)
        if not ans:
            continue
        remap = {}
        for s in src:
            n += 1
            remap[str(s.get("id"))] = str(n)
            sources.append(dict(s, id=str(n), document=rec["filename"]))
        body = re.sub(r"\[(\d+)\]", lambda m: "[%s]" % remap.get(m.group(1), m.group(1)), (ans or "").strip())
        body = re.sub(r"(?m)^#{1,6}\s+", "#### ", body)
        sections.append("## DOCUMENT: %s (%s)\n\n%s" % (rec["title"], rec["filename"], body))
    out["seconds"] = round(time.time() - t_all, 1)
    if not sections:
        out["error"] = "the retriever answered for none of the %d documents" % len(docs)
        return out
    out["answer"] = "\n\n".join(sections)
    out["sources"] = sources
    out["corpus_query"] = PER_DOC_QUERY.format(title="<each document's title>", filename="<file>")
    out["documents_read"] = len(sections)
    out["documents_total"] = len(docs)
    return out


if __name__ == "__main__":
    if "--health" in sys.argv:
        print(json.dumps(health(), indent=2)); sys.exit()
    q = sys.argv[1] if len(sys.argv) > 1 else \
        "Is there a scheduled replacement programme for any component inside the Khibiny-M jamming pod?"
    p = sys.argv[2] if len(sys.argv) > 2 else "Su-35S Flanker-E"
    print(json.dumps(run(q, p), indent=2)[:2500])
