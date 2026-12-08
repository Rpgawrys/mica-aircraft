#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Demo mode: whole answers cached per deployment profile and question.

    off    every question runs live (the default)
    on     a question asked before is answered from the cache at once; a new one
           runs live and is added

A cached answer is never served as it was stored: the code rules
(kinds.aircraft.recheck) run again on its cards, so a rule fixed after the
answer was cached still applies (LESSONS_FOR_AIRCRAFT.md 4.2, 5.4). Answers can
be scored against corpus/v2/ground_truth.json with build/check_cache.py.

Files: data/demo_cache/answers__<profile>.json, data/runtime_settings.json.
"""

import hashlib
import json
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIR = HERE / "data" / "demo_cache"
SETTINGS = HERE / "data" / "runtime_settings.json"
_lock = threading.Lock()


def _settings():
    try:
        return json.loads(SETTINGS.read_text(encoding="utf-8"))
    except Exception:                                  # noqa: BLE001
        return {}


def mode():
    return _settings().get("demo_mode", "off")


def set_mode(m):
    m = m if m in ("off", "on") else "off"
    with _lock:
        s = _settings()
        s["demo_mode"] = m
        SETTINGS.parent.mkdir(parents=True, exist_ok=True)
        SETTINGS.write_text(json.dumps(s, indent=1), encoding="utf-8")
    return m


def _file(profile):
    DIR.mkdir(parents=True, exist_ok=True)
    return DIR / ("answers__%s.json" % profile)


def key(platform, question, aql_backend, strategy):
    s = "|".join([str(platform or "").strip().lower(), " ".join(str(question or "").lower().split()),
                  str(aql_backend or "").lower(), str(strategy or "").lower()])
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:16]


def _load(profile):
    try:
        return json.loads(_file(profile).read_text(encoding="utf-8"))
    except Exception:                                  # noqa: BLE001
        return {}


def get(profile, k):
    return _load(profile).get(k)


def put(profile, k, platform, question, answer):
    with _lock:
        data = _load(profile)
        data[k] = {"platform": platform, "question": question, "cached_at": time.strftime("%Y-%m-%d %H:%M"),
                   "answer": answer}
        f = _file(profile)
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, default=str), encoding="utf-8")
        tmp.replace(f)


def listing(profile):
    """Which questions are cached, for the dots on the example badges."""
    return [{"key": k, "platform": v.get("platform"), "question": v.get("question"), "cached_at": v.get("cached_at")}
            for k, v in _load(profile).items()]


def clear(profile):
    try:
        _file(profile).unlink()
    except FileNotFoundError:
        pass
