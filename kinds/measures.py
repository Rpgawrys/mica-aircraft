#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""How a model figure is read, compared with evidence, and judged.

The rule the whole app follows: an LLM never decides whether a value is inside
a limit. It reads numbers out of documents; this module does the comparison and
says what the comparison means.

A model element holds each figure in one of five shapes, recognised from the
field names alone, so the same code reads the v1 and the v2 graph:

    band     <attr>_nominal / _min / _max, or <attr> with <attr>_min / _max
    range    <attr>_min / _max with no nominal (frequency coverage)
    point    a bare number (a count, a rate, a year)
    set      a list of strings (radar modes, seeker variants)
    status   an ordered word (integration status, component status)

Verdicts, and the kind of change each one calls for:

    within     evidence inside the band             validate
    expands    overlaps the band and reaches past   update (widen)
    outside    no overlap, gap <= half the width    update (widen)
    far        no overlap, gap > half the width     attention
    matches    point within tolerance               validate
    differs    point outside tolerance              update (replace, old kept)
    holds      every item already in the set        validate
    adds       new items                            update (append)
    same / advances / regresses (status)            validate / update / attention
    no_model   the model has no value               update (record it)

An acceptance tolerance is a specification, not an estimate: a lot outside it
is a defect question for the analyst, never a reason to widen the limit.
"""

import re

STATUS_ORDER = {
    "integration_status": ["Planned", "Testing", "Integrated", "Operational"],
    "status": ["In service", "Upgrade planned", "Replacement scheduled", "Superseded"],
}

# attr -> (label, unit). The label reads after "the": "the combat radius".
LABELS = {
    "max_speed_kmh": ("maximum speed", "km/h"), "combat_radius_km": ("combat radius", "km"),
    "rcs_m2": ("frontal radar cross-section", "m²"), "cruise_speed_kmh": ("cruise speed", "km/h"),
    "service_ceiling_m": ("service ceiling", "m"), "ferry_range_km": ("ferry range", "km"),
    "supercruise_kmh": ("supercruise speed", "km/h"),
    "empty_weight_kg": ("empty weight", "kg"), "mtow_kg": ("maximum take-off weight", "kg"),
    "internal_fuel_kg": ("internal fuel", "kg"), "max_weapon_load_kg": ("maximum weapon load", "kg"),
    "fuel_consumption_cruise_kg_h": ("cruise fuel consumption", "kg/h"), "hardpoints": ("hardpoints", "stations"),
    "unit_cost_m_usd": ("unit cost", "USD million"), "cost_per_flight_hour_usd": ("cost per flight hour", "USD"),
    "units_produced": ("production aircraft delivered", "aircraft"),
    "production_rate_per_year": ("production rate", "aircraft per year"),
    "first_flight_year": ("first flight year", ""), "in_service_year": ("in-service year", ""),
    "thrust_per_engine_kn": ("maximum thrust per engine", "kN"), "engine_count": ("engine count", "engines"),
    "range_km": ("range", "km"), "seeker_range_km": ("seeker acquisition range", "km"),
    "warhead_kg": ("warhead mass", "kg"), "production_rate_per_month": ("production rate", "per month"),
    "seeker_variants": ("seeker variants", ""), "modes": ("radar modes", ""),
    "frequency_coverage_ghz": ("frequency coverage", "GHz"), "detection_range_km": ("detection range", "km"),
    "transmitter_power_kw": ("transmitter power", "kW"), "cartridge_capacity": ("cartridge capacity", "cartridges"),
    "mtbf_hours": ("mean time between failures", "h"), "shelf_life_years": ("shelf life", "years"),
    "inspection_interval_hours": ("inspection interval", "h"),
    "service_interval_months": ("servicing interval", "months"), "service_life_hours": ("service life", "h"),
    "acceptance_tolerance_pct": ("acceptance tolerance", "%"), "thermal_margin_c": ("cooling margin", "°C"),
    "status": ("status", ""), "integration_status": ("integration status", ""),
    "qty_typical": ("typical load", "rounds"), "quantity_est": ("aircraft in service", "aircraft"),
    "since_year": ("in service since", ""), "variant": ("variant", ""),
    "radar_score": ("radar score", ""), "ew_score": ("EW score", ""), "missile_score": ("missile score", ""),
    "number_of_operators": ("number of operators", "countries"),
}

# Comparable measures per collection, in the order the catalog prints them.
MEASURES = {
    "Performance": ["max_speed_kmh", "combat_radius_km", "cruise_speed_kmh", "service_ceiling_m", "ferry_range_km"],
    "Signature": ["rcs_m2"],
    "Airframe": ["empty_weight_kg", "mtow_kg", "internal_fuel_kg", "max_weapon_load_kg",
                 "fuel_consumption_cruise_kg_h", "hardpoints"],
    "Program": ["units_produced", "production_rate_per_year", "unit_cost_m_usd", "cost_per_flight_hour_usd",
                "first_flight_year", "in_service_year"],
    "Propulsion": ["thrust_per_engine_kn", "engine_count"],
    "Sensors": ["radar_score"], "ElectronicWarfare": ["ew_score"], "Armament": ["missile_score"],
    "Operators": ["number_of_operators"],
    "Engine": ["thrust_per_engine_kn"],
    "RadarSystem": ["detection_range_km", "modes"],
    "Weapon": ["range_km", "seeker_range_km", "warhead_kg", "production_rate_per_month", "seeker_variants"],
    "DefensiveSystem": ["frequency_coverage_ghz", "detection_range_km", "transmitter_power_kw", "cartridge_capacity"],
    "Sensor": ["detection_range_km"],
    "Component": ["mtbf_hours", "shelf_life_years", "inspection_interval_hours", "service_interval_months",
                  "service_life_hours", "acceptance_tolerance_pct", "thermal_margin_c", "status"],
    "Country": [], "Platform": [],
    "carries_weapon": ["integration_status", "qty_typical"],
    "operated_by": ["quantity_est", "since_year", "variant"],
    "equipped_sensor": ["integration_status"],
}

# relative tolerance for a point value to count as matching; 0 means exact
POINT_TOL = {"production_rate_per_year": 0.05, "production_rate_per_month": 0.05, "units_produced": 0.05,
             "quantity_est": 0.10, "transmitter_power_kw": 0.05, "thrust_per_engine_kn": 0.02,
             "internal_fuel_kg": 0.01, "range_km": 0.05, "warhead_kg": 0.05}
EXACT = {"qty_typical", "cartridge_capacity", "hardpoints", "engine_count", "since_year", "first_flight_year",
         "in_service_year", "number_of_operators"}
SPEC = {"acceptance_tolerance_pct"}

KIND_OF = {"within": "validate", "matches": "validate", "holds": "validate", "same": "validate",
           "expands": "update", "outside": "update", "differs": "update", "adds": "update",
           "advances": "update", "no_model": "update",
           "far": "attention", "regresses": "attention", "unknown": None}


def num(x):
    if isinstance(x, bool):
        return None
    try:
        return float(str(x).replace(",", "").strip())
    except (TypeError, ValueError):
        return None


def read(doc, attr):
    """The model's figure for attr on one document, in one of the five shapes, or None."""
    if not doc:
        return None
    lo, hi = num(doc.get(attr + "_min")), num(doc.get(attr + "_max"))
    nom = doc.get(attr + "_nominal", doc.get(attr))
    unit = LABELS.get(attr, ("", ""))[1]
    if lo is not None and hi is not None:
        return {"shape": "band" if num(nom) is not None else "range", "value": num(nom),
                "lower": lo, "upper": hi, "uom": unit}
    v = doc.get(attr)
    if isinstance(v, list):
        return {"shape": "set", "items": [str(x) for x in v]}
    if attr in STATUS_ORDER and v not in (None, ""):
        return {"shape": "status", "text": str(v)}
    if num(v) is not None:
        return {"shape": "point", "value": num(v), "uom": unit}
    if v not in (None, ""):
        return {"shape": "text", "text": str(v)}
    return None


# --------------------------------------------------------------- units
# Every conversion happens here, never in a prompt (LLMs botch unit math).
_UNIT = {
    "km": ("km", 1), "kilometres": ("km", 1), "kilometers": ("km", 1), "nm": ("km", 1.852),
    "nmi": ("km", 1.852), "mi": ("km", 1.609344), "miles": ("km", 1.609344),
    "m": ("m", 1), "ft": ("m", 0.3048), "feet": ("m", 0.3048),
    "kg": ("kg", 1), "t": ("kg", 1000), "tonnes": ("kg", 1000), "lb": ("kg", 0.45359237), "lbs": ("kg", 0.45359237),
    "kn": ("kN", 1), "lbf": ("kN", 0.00444822), "kgf": ("kN", 0.00980665),
    "km/h": ("km/h", 1), "kmh": ("km/h", 1), "kt": ("km/h", 1.852), "kts": ("km/h", 1.852), "mph": ("km/h", 1.609344),
    "ghz": ("GHz", 1), "mhz": ("GHz", 0.001),
    "h": ("h", 1), "hr": ("h", 1), "hours": ("h", 1), "fh": ("h", 1),
    "years": ("years", 1), "yr": ("years", 1), "months": ("years", 1 / 12.0),
    "kw": ("kW", 1), "w": ("kW", 0.001),
    "m2": ("m²", 1), "m²": ("m²", 1), "sqm": ("m²", 1), "ft2": ("m²", 0.092903),
}


def convert(value, from_uom, to_uom):
    """value in from_uom expressed in to_uom, or value unchanged when either unit is unknown
    or they measure different things."""
    v = num(value)
    if v is None or not from_uom or not to_uom:
        return v
    a = _UNIT.get(str(from_uom).strip().lower())
    b = _UNIT.get(str(to_uom).strip().lower())
    if not a or not b or a[0] != b[0]:
        return v
    return v * a[1] / b[1]


def evidence(ev, model_uom=None):
    """Normalise an evidence dict {value, lower, upper, uom, items, text} into model units."""
    if ev is None:
        return None
    if not isinstance(ev, dict):
        ev = {"value": ev}
    out = dict(ev)
    uom = ev.get("uom")
    for k in ("value", "lower", "upper"):
        if ev.get(k) not in (None, ""):
            v = convert(ev[k], uom, model_uom) if model_uom else num(ev[k])
            if v is not None and num(ev[k]) is not None and v != num(ev[k]):
                v = float("%.4g" % v)           # a converted figure carries no false precision
            out[k] = v
    if uom and model_uom and _UNIT.get(str(uom).lower()) and _UNIT.get(str(model_uom).lower()):
        out["uom"] = model_uom
    return out


def _span(ev):
    lo = num(ev.get("lower")) if ev.get("lower") not in (None, "") else num(ev.get("value"))
    hi = num(ev.get("upper")) if ev.get("upper") not in (None, "") else num(ev.get("value"))
    if lo is not None and hi is not None and lo > hi:
        lo, hi = hi, lo
    return lo, hi


def judge(attr, model, ev):
    """Verdict for one comparison row. `model` is read()'s output (or None), `ev` the
    evidence in model units. Returns (verdict, detail)."""
    if ev is None:
        return "unknown", {}
    if model is None:
        return "no_model", {}
    shape = model["shape"]
    if shape in ("band", "range"):
        lo, hi = model["lower"], model["upper"]
        ilo, ihi = _span(ev)
        if ilo is None:
            return "unknown", {}
        if ilo >= lo - 1e-9 and ihi <= hi + 1e-9:
            return "within", {}
        if ihi < lo or ilo > hi:
            gap = max(lo - ihi, ilo - hi)
            near = gap <= (hi - lo) / 2.0
            if attr in SPEC:
                return "far", {"gap": gap, "spec": True}
            return ("outside" if near else "far"), {"gap": gap}
        if attr in SPEC:
            return "far", {"spec": True}
        return "expands", {"new_lower": min(lo, ilo), "new_upper": max(hi, ihi)}
    if shape == "point":
        v = num(ev.get("value"))
        if v is None:
            ilo, ihi = _span(ev)
            v = (ilo + ihi) / 2.0 if ilo is not None else None
        if v is None:
            return "unknown", {}
        m = model["value"]
        tol = 0 if attr in EXACT else POINT_TOL.get(attr, 0.03)
        if abs(v - m) <= max(abs(m) * tol, 1e-9):
            return "matches", {}
        return "differs", {"new_value": v}
    if shape == "set":
        have = {x.lower() for x in model["items"]}
        got = [str(x) for x in (ev.get("items") or ([ev["text"]] if ev.get("text") else []))]
        add = [x for x in got if x.lower() not in have]
        return ("adds", {"added": add}) if add else ("holds", {})
    if shape == "status":
        order = [x.lower() for x in STATUS_ORDER.get(attr, [])]
        a, b = str(model["text"]).lower(), str(ev.get("text") or ev.get("value") or "").lower()
        if not b:
            return "unknown", {}
        if a == b:
            return "same", {}
        if a in order and b in order:
            return ("advances" if order.index(b) > order.index(a) else "regresses"), {}
        if order and b not in order:
            return "unknown", {}                  # not a status on this ladder ("carried"): nothing to judge
        return "differs", {"new_value": ev.get("text") or ev.get("value")}
    a, b = str(model.get("text") or "").lower(), str(ev.get("text") or ev.get("value") or "").lower()
    return ("matches" if a == b else "differs"), {}


def kind_for(verdicts):
    """The change a set of row verdicts calls for: attention wins, then update, then validate."""
    kinds = {KIND_OF.get(v) for v in verdicts}
    if "attention" in kinds:
        return "attention"
    if "update" in kinds:
        return "update"
    if "validate" in kinds:
        return "validate"
    return None


def fmt(x):
    v = num(x)
    if v is None:
        return str(x)
    if v != 0 and abs(v) < 0.01:
        return ("%.6f" % v).rstrip("0").rstrip(".")
    if abs(v) >= 1000:
        return "{:,.0f}".format(v) if v == int(v) else "{:,.1f}".format(v)
    return ("%g" % round(v, 3))


def text(m, signed=False):
    """A model or evidence figure as a person writes it: '683 to 835 km (nominal 759)'."""
    if not m:
        return "none"
    if m.get("items") is not None or m.get("shape") == "set":
        return ", ".join(m.get("items") or []) or "none"
    if m.get("text") and num(m.get("value")) is None and m.get("lower") in (None, ""):
        return str(m["text"])
    u = (" " + m["uom"]) if m.get("uom") else ""
    sg = (lambda v: ("+" if num(v) and num(v) > 0 else "") + fmt(v)) if signed else fmt
    if not m.get("uom") and num(m.get("value")) is not None and 1800 <= num(m["value"]) <= 2100 \
            and num(m["value"]) == int(num(m["value"])) and m.get("lower") in (None, ""):
        return str(int(num(m["value"])))          # a year, not a quantity
    lo, hi, v = m.get("lower"), m.get("upper"), m.get("value")
    if lo not in (None, "") and hi not in (None, ""):
        if num(lo) == num(hi):
            return "%s%s" % (sg(lo), u)
        s = "%s to %s%s" % (sg(lo), sg(hi), u)
        if v not in (None, "") and num(v) is not None and not signed:
            s += " (nominal %s)" % fmt(v)
        return s
    if v not in (None, ""):
        return "%s%s" % (sg(v), u)
    return "none"


_NUMRE = re.compile(r"[-+−]?\d[\d,]*(?:\.\d+)?")


def numbers_in(s):
    """Every number written in a piece of text, as floats ('1,250' -> 1250.0, '−3.1' -> -3.1)."""
    out = []
    for m in _NUMRE.finditer(str(s or "").replace("−", "-")):
        try:
            out.append(float(m.group(0).replace(",", "").replace("−", "-")))
        except ValueError:
            pass
    return out
