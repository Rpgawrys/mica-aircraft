#!/usr/bin/env python3
"""Build the AutoGraph .xlsx workbook: the 9 curated/enriched aircraft only.

Reuses the same underlying data as the earlier ArangoDB pipeline (load_csv.py's
CSV parse, synthetic_data.json's hand-authored Weapon/DefensiveSystem/Country
layer) but repackaged as a single Excel workbook for ArangoDB's AutoGraph
file-upload feature, instead of Python/AQL scripts. Combat-record fields are
dropped (kills/losses/combat_status/kill_ratio/sorties) - out of scope per the
2026-07 rescoping: the demo now focuses on characteristics/performance/
subcomponents, not combat record, and evidence documents (separate PDF/txt
files) are what AutoGraph will use to build relationships, not this workbook.

Countries sheet only includes CONFIRMED operators (source == "original_dataset"
or "synthetic" in the baseline operates edges) - NOT Argentina, which in the old
design only ever existed via an Evidence "introduces" claim, never a confirmed
operator. That kind of not-yet-confirmed claim now belongs in an evidence
document, not the baseline workbook.

Usage:
    python3 build_xlsx.py
Writes: autograph_package/aircraft_kg_base_data.xlsx
"""

import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from load_csv import load_aircraft

HERE = Path(__file__).parent
OUT_DIR = HERE / "autograph_package"
OUT_FILE = OUT_DIR / "aircraft_kg_base_data.xlsx"
SYNTHETIC_DATA_FILE = HERE / "synthetic_data.json"

CURATED_KEYS = [
    "f_22a_raptor",
    "f_35a_lightning_ii",
    "f_16c_fighting_falcon",
    "su_57_felon",
    "su_35s_flanker_e",
    "j_20_mighty_dragon",
    "jf_17_block_3_thunder",
    "eurofighter_typhoon",
    "dassault_rafale",
]

HEADER_FILL = PatternFill(start_color="1F2937", end_color="1F2937", fill_type="solid")
HEADER_FONT = Font(color="FFFFFF", bold=True)


def add_sheet(wb, title, headers, rows):
    ws = wb.create_sheet(title)
    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
    for row in rows:
        ws.append(row)
    # Reasonable column widths
    for col_idx, header in enumerate(headers, start=1):
        width = max(12, min(40, len(str(header)) + 4))
        ws.column_dimensions[get_column_letter(col_idx)].width = width
    ws.freeze_panes = "A2"
    return ws


def flatten_band(band):
    if not band:
        return (None, None, None)
    return (band.get("nominal"), band.get("min"), band.get("max"))


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    aircraft_docs = {d["_key"]: d for d in load_aircraft()}
    curated = [aircraft_docs[k] for k in CURATED_KEYS]

    synthetic = json.loads(SYNTHETIC_DATA_FILE.read_text())

    wb = Workbook()
    wb.remove(wb.active)  # drop default empty sheet

    # --- Aircraft ---------------------------------------------------------
    aircraft_headers = [
        "Aircraft_Name", "Manufacturer", "Origin_Country", "Generation", "Role",
        "First_Flight_Year", "In_Service_Year", "Status",
        "Max_Speed_kmh_Nominal", "Max_Speed_kmh_Min", "Max_Speed_kmh_Max",
        "Cruise_Speed_kmh", "Supercruise_kmh", "Supercruise_Capable",
        "Service_Ceiling_m",
        "Combat_Radius_km_Nominal", "Combat_Radius_km_Min", "Combat_Radius_km_Max",
        "Ferry_Range_km", "Empty_Weight_kg", "MTOW_kg", "Hardpoints",
        "Max_Weapon_Load_kg", "Internal_Weapons_Bay",
        "RCS_m2_Nominal", "RCS_m2_Min", "RCS_m2_Max",
        "Radar_Type", "Radar_Model", "Radar_Score",
        "Engine_Count", "Engine_Model", "Thrust_per_Engine_kN", "Thrust_Vectoring",
        "Internal_Fuel_kg", "Fuel_Consumption_Cruise_kg_h",
        "Units_Produced", "Unit_Cost_M_USD", "Cost_per_Flight_Hour_USD",
        "Number_of_Operators", "Missile_Score", "EW_Score",
    ]
    aircraft_rows = []
    for a in curated:
        speed_nom, speed_min, speed_max = flatten_band(a["max_speed_kmh"])
        radius_nom, radius_min, radius_max = flatten_band(a["combat_radius_km"])
        rcs_nom, rcs_min, rcs_max = flatten_band(a["rcs_m2"])
        aircraft_rows.append([
            a["name"], a["manufacturer"], a["origin_country"], a["generation"], a["role"],
            a["first_flight_year"], a["in_service_year"], a["status"],
            speed_nom, speed_min, speed_max,
            a["cruise_speed_kmh"], a["supercruise_kmh"], "Yes" if a["supercruise_capable"] else "No",
            a["service_ceiling_m"],
            radius_nom, radius_min, radius_max,
            a["ferry_range_km"], a["empty_weight_kg"], a["mtow_kg"], a["hardpoints"],
            a["max_weapon_load_kg"], "Yes" if a["internal_weapons_bay"] else "No",
            rcs_nom, rcs_min, rcs_max,
            a["radar_type"], a["radar_model"], a["radar_score"],
            a["engine_count"], a["engine_model"], a["thrust_per_engine_kn"], "Yes" if a["thrust_vectoring"] else "No",
            a["internal_fuel_kg"], a["fuel_consumption_cruise_kg_h"],
            a["units_produced"], a["unit_cost_m_usd"], a["cost_per_flight_hour_usd"],
            a["number_of_operators"], a["missile_score"], a["ew_score"],
        ])
    add_sheet(wb, "Aircraft", aircraft_headers, aircraft_rows)

    # --- Weapons ------------------------------------------------------------
    weapon_headers = ["Weapon_Name", "Type", "Guidance", "Range_km", "Warhead_kg", "Origin_Country"]
    weapon_rows = [
        [w["name"], w["type"], w["guidance"], w["range_km"], w["warhead_kg"], w["origin_country"]]
        for w in synthetic["Weapon"]
    ]
    add_sheet(wb, "Weapons", weapon_headers, weapon_rows)

    # --- Aircraft_Weapons (carries) ------------------------------------------
    key_to_name = {k: aircraft_docs[k]["name"] for k in CURATED_KEYS}
    weapon_key_to_name = {w["_key"]: w["name"] for w in synthetic["Weapon"]}
    aw_headers = ["Aircraft_Name", "Weapon_Name", "Integration_Status", "Qty_Typical"]
    aw_rows = []
    for edge in synthetic["carries"]:
        a_key = edge["_from"].split("/", 1)[1]
        w_key = edge["_to"].split("/", 1)[1]
        aw_rows.append([key_to_name[a_key], weapon_key_to_name[w_key], edge["integration_status"], edge["qty_typical"]])
    add_sheet(wb, "Aircraft_Weapons", aw_headers, aw_rows)

    # --- DefensiveSystems -----------------------------------------------------
    ds_headers = ["System_Name", "System_Type", "Description"]
    ds_rows = [[d["name"], d["system_type"], d["description"]] for d in synthetic["DefensiveSystem"]]
    add_sheet(wb, "DefensiveSystems", ds_headers, ds_rows)

    # --- Aircraft_DefensiveSystems (equipped_with) -----------------------------
    ds_key_to_name = {d["_key"]: d["name"] for d in synthetic["DefensiveSystem"]}
    ads_headers = ["Aircraft_Name", "System_Name"]
    ads_rows = []
    for edge in synthetic["equipped_with"]:
        a_key = edge["_from"].split("/", 1)[1]
        d_key = edge["_to"].split("/", 1)[1]
        ads_rows.append([key_to_name[a_key], ds_key_to_name[d_key]])
    add_sheet(wb, "Aircraft_DefensiveSystems", ads_headers, ads_rows)

    # --- Countries (confirmed operators only - no Argentina) -------------------
    country_key_to_doc = {c["_key"]: c for c in synthetic["Country"]}
    operate_edges = synthetic["operates"]
    used_country_keys = {e["_from"].split("/", 1)[1] for e in operate_edges}
    countries_headers = ["Country_Name", "Region"]
    countries_rows = [
        [country_key_to_doc[k]["name"], country_key_to_doc[k]["region"]]
        for k in sorted(used_country_keys, key=lambda k: country_key_to_doc[k]["name"])
    ]
    add_sheet(wb, "Countries", countries_headers, countries_rows)

    # --- Aircraft_Operators (operates) ------------------------------------------
    ao_headers = ["Country_Name", "Aircraft_Name", "Variant", "Quantity_Est", "Since_Year", "Source"]
    ao_rows = []
    for edge in operate_edges:
        c_key = edge["_from"].split("/", 1)[1]
        a_key = edge["_to"].split("/", 1)[1]
        ao_rows.append([
            country_key_to_doc[c_key]["name"], key_to_name[a_key],
            edge["variant"], edge["quantity_est"], edge["since_year"], edge["source"],
        ])
    add_sheet(wb, "Aircraft_Operators", ao_headers, ao_rows)

    wb.save(OUT_FILE)
    print(f"Wrote {OUT_FILE}")
    for ws in wb.worksheets:
        print(f"  {ws.title}: {ws.max_row - 1} rows")


if __name__ == "__main__":
    main()
