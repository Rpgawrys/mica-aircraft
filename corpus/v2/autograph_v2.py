#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the v2 aircraft corpus as its own AutoGraph project, over the platform API.

Adapted from MICA Radar's build/autograph.py: the same calls the AutoGraph UI
makes, so the result is an ordinary project the UI and retrievers see. A new
project beside the v1 one, never a change to it (LESSONS_FOR_AIRCRAFT.md 3.1:
experiments are new projects).

    all         create -> upload -> corpus build -> strategize -> patch types ->
                orchestrate -> retriever -> delete the build service
    create | upload | build | strategize | patch-types | orchestrate |
    retriever | delete-service | status

Credentials: ARANGO_SUCCESS_URL / _USER / _PASSWORD from the shell. Model keys
are never sent: the platform's secret profile is named by id instead.
"""

import argparse
import json
import mimetypes
import os
import sys
import time
from pathlib import Path

import requests

DB = os.environ.get("V2_CORPUS_DB", "Aircraft_KG_v2")
PROJECT = os.environ.get("V2_CORPUS_PROJECT", "Aircraft_KG_v2")
DOCS = Path(__file__).resolve().parent / "docs"
CATEGORIES = ["f22a", "f35a", "f16c", "su57", "su35s", "j20", "jf17", "typhoon", "rafale"]
# the platform secret profile holding the model provider key (its id, never the key itself)
SECRET_PROFILE = os.environ.get("GENAI_SECRET_PROFILE", "")
# what the extractor should pull out of an aircraft evidence document, so a
# platform's weapons, systems, parts and reported figures become entities a
# question can reach rather than numbers buried in a chunk
ENTITY_TYPES = ["AIRCRAFT_PLATFORM", "AIRCRAFT_VARIANT", "WEAPON", "MISSILE", "BOMB",
                "ELECTRONIC_WARFARE_SYSTEM", "JAMMING_POD", "COUNTERMEASURES_DISPENSER", "RADAR",
                "SENSOR", "ENGINE", "COMPONENT", "COUNTRY", "OPERATOR", "ORGANIZATION",
                "INTELLIGENCE_PRODUCT", "MEASUREMENT", "PERFORMANCE_PARAMETER", "PROGRAM",
                "INTEGRATION_STATUS"]


class Platform:
    def __init__(self):
        self.base = os.environ.get("ARANGO_SUCCESS_URL", "").rstrip("/")
        self._creds = (os.environ.get("ARANGO_SUCCESS_USER", "root"), os.environ.get("ARANGO_SUCCESS_PASSWORD"))
        if not self.base or not self._creds[1]:
            sys.exit("ARANGO_SUCCESS_URL / ARANGO_SUCCESS_PASSWORD not set")
        if not SECRET_PROFILE:
            sys.exit("GENAI_SECRET_PROFILE not set: the id of the platform secret profile with the model key")
        self.s = requests.Session()
        self._login()
        self._svc = None

    def _login(self):
        r = requests.post(self.base + "/_open/auth", timeout=30,
                          json={"username": self._creds[0], "password": self._creds[1]})
        r.raise_for_status()
        self.s.headers["Authorization"] = "Bearer " + r.json()["jwt"]

    def call(self, method, url, **kw):
        kw.setdefault("timeout", 120)
        r = None
        for attempt in range(5):
            try:
                r = self.s.request(method, url, **kw)
            except requests.RequestException:
                time.sleep(10)
                continue
            if r.status_code == 401 and attempt < 4:
                self._login()
                continue
            break
        if r is None:
            sys.exit("%s %s: no response" % (method, url))
        try:
            body = r.json()
        except ValueError:
            body = {"raw": r.text[:500]}
        if r.status_code >= 400:
            sys.exit("%s %s -> HTTP %d: %s" % (method, url, r.status_code, json.dumps(body)[:600]))
        return body

    # ------------------------------------------------------------ project
    def project(self):
        return self.call("GET", "%s/_platform/acp/v1/project_by_name/%s/%s" % (self.base, DB, PROJECT))

    @property
    def svc(self):
        if self._svc is None:
            meta = (self.project().get("projectMetadata") or {}).get("autographService") or {}
            url = meta.get("serviceUrl")
            if not url:
                sys.exit("project %s has no AutoGraph service; run create first" % PROJECT)
            self._svc = "%s/autograph/%s/v1" % (self.base, url.rstrip("/").rsplit("/", 1)[-1])
        return self._svc

    def create(self):
        r = requests.get(self.base + "/_api/database", auth=self._creds, timeout=30).json()
        if DB not in (r.get("result") or []):
            c = requests.post(self.base + "/_api/database", auth=self._creds, json={"name": DB}, timeout=60)
            print("  database %s: HTTP %d" % (DB, c.status_code))
        acp = self.base + "/_platform/acp/v1"
        existing = self.call("GET", "%s/all_projects/%s" % (acp, DB)).get("projects") or {}
        if PROJECT not in existing:
            r = self.call("POST", acp + "/project", json={
                "project_name": PROJECT, "project_type": "autograph", "project_db_name": DB,
                "project_description": "MICA aircraft v2: 197 fictional evidence documents with reported "
                                       "values, one category per platform"})
            print("  project created: %s" % r.get("projectName"))
        else:
            print("  project exists")
        meta = (self.project().get("projectMetadata") or {}).get("autographService") or {}
        if meta.get("serviceUrl"):
            print("  service exists: %s" % meta.get("serviceId"))
            return
        r = self.call("POST", acp + "/service", json={"service_name": "arangodb-autograph", "env": {
            "db_name": DB, "genai_project_name": PROJECT, "fps_recovery_username": "root",
            "chat_api_provider": "openai", "embedding_api_provider": "openai",
            "chat_model": "gpt-5", "embedding_model": "text-embedding-3-large",
            "chat_api_url": "https://api.openai.com/v1", "embedding_api_url": "https://api.openai.com/v1",
            "chat_secret_profile_id": SECRET_PROFILE, "embedding_secret_profile_id": SECRET_PROFILE}})
        print("  service created: %s" % json.dumps(r.get("serviceInfo")))
        self._svc = None

    def wait_healthy(self, limit=1800):
        t0 = time.time()
        while time.time() - t0 < limit:
            try:
                r = self.s.get(self.svc + "/health", timeout=20)
                if r.ok and str(r.json().get("status", "")).upper() in ("SERVING", "OK"):
                    print("  service healthy after %ds" % (time.time() - t0))
                    return
            except (requests.RequestException, ValueError):
                pass
            time.sleep(20)
        sys.exit("AutoGraph service not healthy after %ds (cluster capacity?)" % limit)

    # ------------------------------------------------------------ files
    def list_files(self, category=None):
        out, offset = [], 0
        while True:
            body = self.call("GET", "%s/_platform/filemanager/_db/%s/rag-input" % (self.base, DB),
                             params={"limit": 100, "offset": offset})
            out.extend(body.get("files", []))
            offset += 100
            if offset >= body.get("total", 0):
                break
        out = [f for f in out if (f.get("scope") or [None])[0] == PROJECT]
        if category:
            out = [f for f in out if (f.get("scope") or [None, None])[1:2] == [category]]
        return out

    def upload(self, category):
        paths = sorted((DOCS / category).glob("*.md"))
        have = {f["name"] for f in self.list_files(category)}
        todo = [p for p in paths if p.name not in have]
        print("  %s: %d files, %d uploaded, %d to upload" % (category, len(paths), len(have), len(todo)))
        for i in range(0, len(todo), 50):
            batch = todo[i:i + 50]
            files = [("files", (p.name, p.read_bytes(), mimetypes.guess_type(p.name)[0] or "text/markdown"))
                     for p in batch]
            manifest = json.dumps([{"file": n, "scope": [PROJECT, category], "name": p.name}
                                   for n, p in enumerate(batch)])
            r = self.s.post("%s/_platform/filemanager/_db/%s/rag-input/batch" % (self.base, DB),
                            files=files, data={"manifest": manifest}, timeout=600)
            if r.status_code not in (200, 207):
                sys.exit("batch upload failed: HTTP %d %s" % (r.status_code, r.text[:600]))
            res = r.json().get("results", [])
            bad = [x for x in res if x.get("status") != "ok"]
            print("    batch %d: %d ok, %d failed" % (i // 50 + 1, len(res) - len(bad), len(bad)))
            for x in bad:
                print("      %s: %s" % (x.get("name"), x.get("detail")))

    # ------------------------------------------------------------ phases
    def overview(self):
        return self.call("GET", "%s/projects/%s/overview" % (self.svc, PROJECT))

    def phases(self):
        ag = (self.project().get("projectMetadata") or {}).get("autographService") or {}
        return {k: ag.get(k) for k in ("corpusbuild", "ragstrategizer", "importerOrchestration")}

    def poll(self, phase, every=20, limit=5 * 3600, baseline=None):
        t0, last = time.time(), None
        stale = json.dumps(baseline, sort_keys=True) if baseline is not None else None
        while time.time() - t0 < limit:
            state = self.phases().get(phase) or {}
            line = json.dumps(state, sort_keys=True)
            if line != last:
                print("    [%5ds] %s" % (time.time() - t0, line[:400]))
                last = line
            if stale is not None and line == stale and time.time() - t0 < 300:
                time.sleep(every)
                continue
            st = str(state.get("status", "")).lower()
            if st == "failed":
                sys.exit("%s failed: %s" % (phase, str(state.get("message", ""))[:600]))
            if st == "completed":
                return state
            time.sleep(every)
        sys.exit("%s did not finish" % phase)

    def build(self):
        ov = self.overview()
        incremental = any(c.get("needsCorpusUpdate") for c in ov.get("categories", [])) and \
            ov.get("corpusGraph", {}).get("status") in ("failed", "ready")
        base = self.phases().get("corpusbuild")
        r = self.call("POST", self.svc + "/corpus/builds",
                      json={"project": PROJECT, "categories": CATEGORIES, "incremental": incremental})
        print("  corpus build started: %s" % json.dumps(r)[:300])
        self.poll("corpusbuild", baseline=base)

    def strategize(self, complexity="high"):
        base = self.phases().get("ragstrategizer")
        r = self.call("POST", self.svc + "/rag-strategizer/analyze",
                      json={"project": PROJECT, "complexity": complexity, "extractImagesDefault": False,
                            "categories": CATEGORIES})
        print("  strategizer started: %s" % json.dumps(r)[:300])
        self.poll("ragstrategizer", baseline=base)

    def patch_types(self):
        """Every cluster as FullGraphRAG with the aircraft entity types added to whatever the
        strategizer inferred (a one-document cluster comes back as VectorRAG with none)."""
        for s in self.call("GET", self.svc + "/rag-strategizer/strategy").get("strategies", []):
            have = list(s.get("entityTypes") or [])
            merged = have + [t for t in ENTITY_TYPES if t not in have]
            r = self.call("PATCH", "%s/rag-strategizer/strategy/%s" % (self.svc, s["clusterId"]),
                          json={"strategyType": "FullGraphRAG", "extractImages": False, "entityTypes": merged})
            print("  %s: %s -> FullGraphRAG, %d entity types" % (s["clusterId"], s.get("strategyType"),
                                                                 len(merged)))

    def orchestrate(self, replicas=2):
        base = self.phases().get("importerOrchestration")
        r = self.call("POST", self.svc + "/orchestrate", json={
            "project": PROJECT, "replicas": replicas, "maxRetries": 3, "categories": CATEGORIES,
            "chatSecretProfileIds": [SECRET_PROFILE], "embeddingSecretProfileId": SECRET_PROFILE})
        print("  orchestration started: %s" % json.dumps(r)[:300])
        if r.get("success") is False:
            sys.exit(r.get("message"))
        self.poll("importerOrchestration", every=60, baseline=base)
        print("  overview: %s" % json.dumps(self.overview())[:800])

    def retriever(self, chat_model="gpt-5.4-mini"):
        acp = self.base + "/_platform/acp/v1"
        mine = [x for x in self.call("POST", acp + "/list_services", json={}).get("services", [])
                if x.get("genaiProjectName") == PROJECT and "graphrag-retriever" in x.get("serviceId", "")]
        if mine:
            sid = mine[0]["serviceId"]
            print("  retriever exists: %s (%s)" % (sid, mine[0].get("status")))
        else:
            r = self.call("POST", acp + "/service", json={"service_name": "arangodb-graphrag-retriever", "env": {
                "db_name": DB, "genai_project_name": PROJECT,
                "chat_api_provider": "openai", "embedding_api_provider": "openai",
                "chat_model": chat_model, "embedding_model": "text-embedding-3-large",
                "chat_api_url": "https://api.openai.com/v1", "embedding_api_url": "https://api.openai.com/v1",
                "chat_secret_profile_id": SECRET_PROFILE, "embedding_secret_profile_id": SECRET_PROFILE,
                "embedding_dim": "512"}})
            sid = (r.get("serviceInfo") or {}).get("serviceId", "")
            print("  retriever created: %s" % sid)
        pod = sid.rsplit("-", 1)[-1]
        t0 = time.time()
        while pod and time.time() - t0 < 1800:
            try:
                h = self.s.get("%s/graphrag/retriever/%s/v1/health" % (self.base, pod), timeout=20)
                if h.ok and h.headers.get("content-type", "").startswith("application/json"):
                    print("  RETRIEVER_POD=%s healthy after %ds" % (pod, time.time() - t0))
                    return pod
            except requests.RequestException:
                pass
            time.sleep(20)
        print("  retriever %s not healthy yet (a Pending pod is cluster capacity)" % pod)
        return pod

    def delete_service(self):
        """The AutoGraph service is only needed to build; the retriever answers queries."""
        meta = (self.project().get("projectMetadata") or {}).get("autographService") or {}
        sid = meta.get("serviceId")
        if not sid:
            print("  no AutoGraph service to delete")
            return
        r = self.s.delete("%s/_platform/acp/v1/service/%s" % (self.base, sid), timeout=120)
        print("  DELETE %s: HTTP %d" % (sid, r.status_code))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["all", "create", "upload", "build", "strategize", "patch-types",
                                        "orchestrate", "retriever", "delete-service", "status"])
    ap.add_argument("--replicas", type=int, default=2)
    ap.add_argument("--keep-service", action="store_true")
    a = ap.parse_args()
    p = Platform()
    if a.command in ("all", "create"):
        print("== create"); p.create(); p.wait_healthy()
    if a.command in ("all", "upload"):
        print("== upload")
        for c in CATEGORIES:
            p.upload(c)
    if a.command in ("all", "build"):
        print("== corpus build"); p.build()
    if a.command in ("all", "strategize"):
        print("== strategize"); p.strategize()
    if a.command in ("all", "patch-types"):
        print("== patch entity types"); p.patch_types()
    if a.command in ("all", "orchestrate"):
        print("== orchestrate"); p.orchestrate(a.replicas)
    if a.command in ("all", "retriever"):
        print("== retriever"); p.retriever()
    if (a.command == "all" and not a.keep_service) or a.command == "delete-service":
        print("== delete build service"); p.delete_service()
    if a.command == "status":
        print(json.dumps(p.phases(), indent=1))
        print(json.dumps(p.overview(), indent=1)[:3000])


if __name__ == "__main__":
    sys.stdout.reconfigure(line_buffering=True)
    main()
