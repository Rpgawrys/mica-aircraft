#!/usr/bin/env python3
"""Parse fighter_aircraft_dataset_v10.csv into Aircraft vertex documents.

Real, unmodified base data (no synthetic content here) — every one of the 47
rows becomes one `Aircraft` doc. Radar is kept as a plain attribute
(`radar_type`, `radar_model`, `radar_score`); this demo does not model radar
as its own vertex type (that depth of modeling belongs to the sibling
`radar-kg-demo/`).

Three numeric fields get a synthesized `{nominal,min,max}` tolerance band
instead of a bare point value, so incoming Evidence can be classified against
them with the same interval-overlap rule used in radar-kg-demo:
  - rcs_m2            +/-15% (RCS estimates are the least certain figure here —
                        often modeled/estimated rather than measured)
  - combat_radius_km   +/-10%
  - max_speed_kmh      +/-5%

Usage:
    python3 load_csv.py [path/to/csv]   # defaults to the copy beside this script
Prints the resulting Aircraft doc count and dumps them as JSON to stdout when
run directly, for ad-hoc inspection; ingest.py imports `load_aircraft()`.
"""

import csv
import json
import re
import sys
from pathlib import Path

# Kaggle "Military Aircraft Dataset" (OXCART, CC0), shipped beside this script.
DEFAULT_CSV = Path(__file__).parent / "fighter_aircraft_dataset_v10.csv"

BAND_PCT = {
    "rcs_m2": 0.15,
    "combat_radius_km": 0.10,
    "max_speed_kmh": 0.05,
}


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    return slug


def to_number(value: str):
    if value is None or value == "":
        return None
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        try:
            return float(value)
        except ValueError:
            return value


def to_bool(value: str):
    return value.strip().lower() == "yes"


def with_band(nominal, pct):
    if nominal is None:
        return None
    lo = round(nominal * (1 - pct), 6)
    hi = round(nominal * (1 + pct), 6)
    return {"nominal": nominal, "min": lo, "max": hi}


def load_aircraft(csv_path: Path = DEFAULT_CSV):
    docs = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row["Aircraft"].strip()
            key = slugify(name)

            rcs = to_number(row["RCS_m2"])
            combat_radius = to_number(row["Combat_Radius_km"])
            max_speed = to_number(row["Max_Speed_kmh"])

            doc = {
                "_key": key,
                "name": name,
                "manufacturer": row["Manufacturer"].strip(),
                "origin_country": row["Country"].strip(),
                "generation": row["Generation"].strip(),
                "role": row["Role"].strip(),
                "first_flight_year": to_number(row["First_Flight"]),
                "in_service_year": to_number(row["In_Service"]),
                "status": row["Status"].strip(),
                # Performance
                "max_speed_kmh": with_band(max_speed, BAND_PCT["max_speed_kmh"]),
                "cruise_speed_kmh": to_number(row["Cruise_Speed_kmh"]),
                "supercruise_kmh": to_number(row["Supercruise_kmh"]),
                "supercruise_capable": to_bool(row["Supercruise_Capable"]),
                "service_ceiling_m": to_number(row["Service_Ceiling_m"]),
                "combat_radius_km": with_band(combat_radius, BAND_PCT["combat_radius_km"]),
                "ferry_range_km": to_number(row["Ferry_Range_km"]),
                # Weight / weapons carriage
                "empty_weight_kg": to_number(row["Empty_Weight_kg"]),
                "mtow_kg": to_number(row["MTOW_kg"]),
                "hardpoints": to_number(row["Hardpoints"]),
                "max_weapon_load_kg": to_number(row["Max_Weapon_Load_kg"]),
                "internal_weapons_bay": to_bool(row["Internal_Weapons_Bay"]),
                # Signature
                "rcs_m2": with_band(rcs, BAND_PCT["rcs_m2"]),
                # Radar — plain attributes, no separate vertex (see module docstring)
                "radar_type": row["Radar_Type"].strip(),
                "radar_model": row["Radar_Model"].strip(),
                "radar_score": to_number(row["Radar_Score"]),
                # Propulsion
                "engine_count": to_number(row["Engine_Count"]),
                "engine_model": row["Engine_Model"].strip(),
                "thrust_per_engine_kn": to_number(row["Thrust_per_Engine_kN"]),
                "thrust_vectoring": to_bool(row["Thrust_Vectoring"]),
                "internal_fuel_kg": to_number(row["Internal_Fuel_kg"]),
                "fuel_consumption_cruise_kg_h": to_number(row["Fuel_Consumption_Cruise_kg_h"]),
                # Program / cost
                "units_produced": to_number(row["Units_Produced"]),
                "unit_cost_m_usd": to_number(row["Unit_Cost_M_USD"]),
                "cost_per_flight_hour_usd": to_number(row["Cost_per_Flight_Hour_USD"]),
                "number_of_operators": to_number(row["Number_of_Operators"]),
                # Composite scores (as provided by the source dataset)
                "missile_score": to_number(row["Missile_Score"]),
                "ew_score": to_number(row["EW_Score"]),
                # Combat record
                "combat_kills_a2a": to_number(row["Combat_Kills_A2A"]),
                "combat_losses_a2a": to_number(row["Combat_Losses_A2A"]),
                "combat_status": row["Combat_Status"].strip(),
                "kill_ratio": to_number(row["Kill_Ratio"]),
                "combat_sorties_estimated": to_number(row["Combat_Sorties_Estimated"]),
            }
            docs.append(doc)
    return docs


def main():
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV
    docs = load_aircraft(csv_path)
    print(f"Parsed {len(docs)} Aircraft docs from {csv_path}", file=sys.stderr)
    print(json.dumps(docs, indent=2))


if __name__ == "__main__":
    main()
