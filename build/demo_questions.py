#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The badge questions, and which ground-truth findings each one is answerable for.

A question's scope is in its wording ("... only"), never in code (lesson 4.3); the
filter here only says which expected findings the checker counts against it.
The same wording is in static/index.html (EXAMPLES_ONE).
"""

PERF = {"max_speed_kmh", "combat_radius_km", "cruise_speed_kmh", "service_ceiling_m", "ferry_range_km",
        "rcs_m2", "empty_weight_kg", "mtow_kg", "internal_fuel_kg", "max_weapon_load_kg",
        "fuel_consumption_cruise_kg_h", "thrust_per_engine_kn"}
PARTS = {"mtbf_hours", "shelf_life_years", "inspection_interval_hours", "service_interval_months",
         "service_life_hours", "acceptance_tolerance_pct", "thermal_margin_c", "status"}


def _el(x):
    return str(x.get("element") or "")


QUESTIONS = [
    {"key": "performance",
     "text": "Performance, signature, weight and engine thrust figures only: does any reporting confirm or move the model's limits?",
     "match": lambda x: x.get("attr") in PERF},
    {"key": "systems",
     "text": "Radar, sensors and EW systems only: what does reporting confirm, change or add?",
     "match": lambda x: _el(x).split("/")[0] in ("RadarSystem", "Sensor", "DefensiveSystem")
     or _el(x).startswith("equipped_sensor") or x.get("claim") in ("new_sensor", "new_radar")
     or (x.get("claim") == "attention" and any(k in _el(x) for k in ("RadarSystem", "DefensiveSystem", "Sensors",
                                                                    "ElectronicWarfare")))},
    {"key": "parts",
     "text": "Parts only: what does reporting say about the components of its systems, including reliability, service life, replacement, and parts the model does not list?",
     "match": lambda x: _el(x).startswith("Component/") or x.get("claim") == "new_component"},
    {"key": "weapons",
     "text": "Weapons only: what does reporting say about the weapons it carries, including loadout, integration status, and the weapons' own range, seeker and production figures?",
     "match": lambda x: _el(x).startswith(("Weapon/", "carries_weapon")) or x.get("claim") == "new_weapon"},
    {"key": "operators",
     "text": "Operators and production only: who flies it, how many, and how fast are they built?",
     "match": lambda x: _el(x).startswith(("operated_by", "Program/")) or x.get("claim") == "new_operator"
     or (x.get("claim") == "attention" and ("Operators" in _el(x) or "Country" in _el(x)))},
]
