#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The v2 baseline layer: what the model of record holds beyond the v1 graph.

v1 carried a tolerance band on three figures only (max speed, combat radius,
RCS). Every other number was a bare point, so evidence could only "match" or
"differ" and nothing could be checked against a typical limit. v2 gives every
estimated figure a band, adds the measures the evidence actually talks about
(EW frequency coverage, sensor detection range, production rate, radar modes),
and models two things v1 had nowhere to put:

  Component  parts of a weapon, defensive system, radar, engine or sensor
             (a guidance computer, a thermal battery, a turbine blade stage),
             reached by has_component
  Sensor     non-radar sensors (IRST, DAS, targeting pods, helmet displays,
             datalink terminals), reached from a platform's Sensors node by
             equipped_sensor

Some parts and sensors are deliberately held back from the baseline so that
evidence documents can introduce them: those become New cards. Everything here
is fictional demo data layered on the Kaggle base set.
"""

# relative half-width of the band given to each figure (nominal * (1 +/- pct))
BAND_PCT = {
    ("Performance", "cruise_speed_kmh"): 0.05,
    ("Performance", "service_ceiling_m"): 0.04,
    ("Performance", "ferry_range_km"): 0.08,
    ("Airframe", "empty_weight_kg"): 0.03,
    ("Airframe", "mtow_kg"): 0.02,
    ("Airframe", "internal_fuel_kg"): 0.03,
    ("Airframe", "max_weapon_load_kg"): 0.05,
    ("Airframe", "fuel_consumption_cruise_kg_h"): 0.08,
    ("Program", "unit_cost_m_usd"): 0.10,
    ("Program", "cost_per_flight_hour_usd"): 0.15,
    ("Propulsion", "thrust_per_engine_kn"): 0.03,
    ("Engine", "thrust_per_engine_kn"): 0.03,
    ("Weapon", "range_km"): 0.10,
}

# annual production rate the program office plans against (aircraft per year)
PROGRAM_RATE = {
    "f_35a_lightning_ii": 135, "f_16c_fighting_falcon": 48, "su_57_felon": 12,
    "su_35s_flanker_e": 14, "j_20_mighty_dragon": 50, "jf_17_block_3_thunder": 18,
    "eurofighter_typhoon": 31, "dassault_rafale": 20,
}

# Weapon extras. seeker_range_km is a band (lower, nominal, upper);
# production_rate_per_month and seeker_variants are point and set values.
WEAPON_EXTRA = {
    "weapon_aim120c7": {"production_rate_per_month": 95, "seeker_range_km": (18, 21, 24)},
    "weapon_gbu31": {"production_rate_per_month": 900},
    "weapon_r77m": {"production_rate_per_month": 40},
    "weapon_r37m": {"production_rate_per_month": 8},
    "weapon_pl15": {"production_rate_per_month": 30, "seeker_range_km": (30, 35, 40)},
    "weapon_sd10": {"production_rate_per_month": 20, "seeker_range_km": (12, 15, 18)},
    "weapon_asraam": {"production_rate_per_month": 25},
    "weapon_kh38": {"seeker_variants": ["laser", "active radar"]},
    "weapon_mica": {"seeker_variants": ["active radar", "imaging infrared"]},
}

# DefensiveSystem extras. frequency_coverage_ghz is a (lower, upper) band with
# no nominal; detection_range_km a (lower, nominal, upper) band.
DEFSYS_EXTRA = {
    "def_alr94_ale52": {"frequency_coverage_ghz": (0.5, 18), "detection_range_km": (250, 275, 300)},
    "def_alq239": {"frequency_coverage_ghz": (2, 18)},
    "def_alq184": {"frequency_coverage_ghz": (6, 18), "transmitter_power_kw": 1.0},
    "def_khibiny_l175m": {"frequency_coverage_ghz": (2, 18), "transmitter_power_kw": 1.2},
    "def_l402_himalayas": {"frequency_coverage_ghz": (1, 18)},
    "def_j20_ews": {"frequency_coverage_ghz": (2, 18)},
    "def_kg600": {"frequency_coverage_ghz": (4, 18), "transmitter_power_kw": 0.8},
    "def_praetorian_dass": {"frequency_coverage_ghz": (2, 20)},
    "def_spectra": {"frequency_coverage_ghz": (2, 40)},
    "def_ale47": {"cartridge_capacity": 30},
    "def_app50": {"cartridge_capacity": 32},
    "def_bmkz": {"cartridge_capacity": 40},
}

# RadarSystem extras: detection range against a 1 m2 target, and the modes the
# mission software runs.
RADAR_EXTRA = {
    "an_apg_77": {"detection_range_km": (190, 210, 230),
                  "modes": ["air-to-air search", "track-while-scan", "low probability of intercept search"]},
    "an_apg_81": {"detection_range_km": (140, 155, 170),
                  "modes": ["air-to-air search", "track-while-scan", "SAR ground mapping",
                            "ground moving target indication"]},
    "an_apg_68": {"detection_range_km": (90, 100, 110),
                  "modes": ["air-to-air search", "track-while-scan", "ground mapping"]},
    "sh121_mires": {"detection_range_km": (150, 170, 190),
                    "modes": ["air-to-air search", "track-while-scan", "ground mapping"]},
    "irbis_e_n035": {"detection_range_km": (180, 200, 220),
                     "modes": ["air-to-air search", "track-while-scan", "ground mapping"]},
    "type_1475_klj_5": {"detection_range_km": (160, 180, 200),
                        "modes": ["air-to-air search", "track-while-scan"]},
    "klj_7a": {"detection_range_km": (100, 115, 130),
               "modes": ["air-to-air search", "track-while-scan", "ground mapping"]},
    "captor_e": {"detection_range_km": (170, 190, 210),
                 "modes": ["air-to-air search", "track-while-scan", "SAR ground mapping"]},
    "rbe2_aa": {"detection_range_km": (140, 155, 170),
                "modes": ["air-to-air search", "track-while-scan", "terrain following", "ground mapping"]},
}

# Non-radar sensors the baseline holds: key -> (name, sensor_type, platforms,
# integration_status, detection band or None). AN/AAR-56, the JF-17 helmet
# cueing system, the Rafale's upgraded targeting pod and the MIDS-JTRS
# terminal are absent on purpose: the evidence introduces them.
SENSORS = {
    "sensor_das": ("Distributed Aperture System (DAS)", "IR_DAS", ["f_35a_lightning_ii"],
                   "Operational", (80, 100, 120)),
    "sensor_sniper_atp": ("AN/AAQ-33 Sniper Advanced Targeting Pod", "EO_TARGETING_POD",
                          ["f_16c_fighting_falcon"], "Operational", (45, 50, 55)),
    "sensor_mids_lvt": ("MIDS-LVT Link 16 terminal", "DATALINK", ["f_16c_fighting_falcon"],
                        "Operational", None),
    "sensor_51_40e": ("51-40E IRST/EO system", "IRST", ["su_57_felon"], "Operational", (90, 105, 120)),
    "sensor_ols35": ("OLS-35 IRST/EO system", "IRST", ["su_35s_flanker_e"], "Operational", (80, 90, 100)),
    "sensor_eots31": ("EOTS-31 electro-optical/IRST system", "IRST", ["j_20_mighty_dragon"],
                      "Operational", (80, 95, 110)),
    "sensor_pirate": ("PIRATE IRST system", "IRST", ["eurofighter_typhoon"], "Operational", (100, 120, 145)),
    "sensor_striker2": ("Striker II helmet-mounted display", "HMD", ["eurofighter_typhoon"],
                        "Integrated", None),
    "sensor_osf": ("OSF (Optronique Secteur Frontal)", "IRST", ["dassault_rafale"], "Operational",
                   (80, 95, 110)),
}

# Components: key -> (name, part_type, parent collection, parent key, measures).
# Bands are (lower, nominal, upper). Units: mtbf_hours h, shelf_life_years yr,
# inspection_interval_hours h, service_interval_months mo, service_life_hours h,
# acceptance_tolerance_pct % (the +/- limit lot acceptance allows),
# thermal_margin_c degC. Parts held back on purpose (the evidence introduces
# them): R-37M control-fin actuator, Khibiny-M power amplifier cooling unit,
# BM/KZ cartridge ejector, PL-21 datalink antenna, the JF-17 HMCS display
# processor.
COMPONENTS = {
    "cmp_aim120_guidance": ("guidance computer", "ELECTRONICS", "Weapon", "weapon_aim120c7",
                            {"mtbf_hours": (2100, 2400, 2700)}),
    "cmp_aim120_motor": ("rocket motor", "ROCKET_MOTOR", "Weapon", "weapon_aim120c7",
                         {"acceptance_tolerance_pct": (-3, 0, 3)}),
    "cmp_aim9x_battery": ("thermal battery", "BATTERY", "Weapon", "weapon_aim9x",
                          {"shelf_life_years": (9, 10, 11)}),
    "cmp_aim9x_actuator": ("wing/fin actuator", "ACTUATOR", "Weapon", "weapon_aim9x",
                           {"mtbf_hours": (2600, 3000, 3400)}),
    "cmp_aim9x_thruster": ("reaction control thruster", "ACTUATOR", "Weapon", "weapon_aim9x",
                           {"service_interval_months": (32, 36, 40)}),
    "cmp_gbu31_fuze": ("fuze", "FUZE", "Weapon", "weapon_gbu31",
                       {"acceptance_tolerance_pct": (-2, 0, 2)}),
    "cmp_gbu39_arming": ("arming device", "FUZE", "Weapon", "weapon_gbu39",
                         {"acceptance_tolerance_pct": (-2, 0, 2)}),
    "cmp_alq239_processor": ("processor module", "ELECTRONICS", "DefensiveSystem", "def_alq239",
                             {"mtbf_hours": (1500, 1800, 2100)}),
    "cmp_alq184_twt": ("traveling-wave tube amplifier", "AMPLIFIER", "DefensiveSystem", "def_alq184",
                       {"service_life_hours": (1800, 2000, 2200), "status": "In service"}),
    "cmp_r37m_guidance": ("guidance electronics module", "ELECTRONICS", "Weapon", "weapon_r37m",
                          {"mtbf_hours": (1700, 2000, 2300)}),
    "cmp_r37m_battery": ("thermal battery", "BATTERY", "Weapon", "weapon_r37m",
                         {"shelf_life_years": (7, 8, 9)}),
    "cmp_r73_propellant": ("rocket motor propellant", "ROCKET_MOTOR", "Weapon", "weapon_r73",
                           {"acceptance_tolerance_pct": (-4, 0, 4)}),
    "cmp_khibiny_twt": ("traveling-wave amplifier module", "AMPLIFIER", "DefensiveSystem",
                        "def_khibiny_l175m",
                        {"service_life_hours": (1350, 1500, 1650), "status": "In service"}),
    "cmp_r77_igniter": ("rocket motor igniter", "ROCKET_MOTOR", "Weapon", "weapon_r77m",
                        {"acceptance_tolerance_pct": (-5, 0, 5)}),
    "cmp_r77_actuator": ("control-fin actuator", "ACTUATOR", "Weapon", "weapon_r77m",
                         {"mtbf_hours": (2500, 2800, 3100)}),
    "cmp_pl10_motor": ("rocket motor", "ROCKET_MOTOR", "Weapon", "weapon_pl10",
                       {"acceptance_tolerance_pct": (-3, 0, 3)}),
    "cmp_pl10_battery": ("thermal battery", "BATTERY", "Weapon", "weapon_pl10",
                         {"shelf_life_years": (9, 10, 11)}),
    "cmp_bmkz_psu": ("power supply unit", "POWER", "DefensiveSystem", "def_bmkz",
                     {"mtbf_hours": (1000, 1200, 1400)}),
    "cmp_pl5e_guidance": ("guidance computer", "ELECTRONICS", "Weapon", "weapon_pl5e",
                          {"mtbf_hours": (1300, 1500, 1700)}),
    "cmp_pl5e_battery": ("thermal battery", "BATTERY", "Weapon", "weapon_pl5e",
                         {"shelf_life_years": (7, 8, 9)}),
    "cmp_asraam_cooling": ("seeker cooling system", "COOLING", "Weapon", "weapon_asraam",
                           {"thermal_margin_c": (6, 8, 10)}),
    "cmp_asraam_actuator": ("wing/fin actuator", "ACTUATOR", "Weapon", "weapon_asraam",
                            {"mtbf_hours": (2800, 3200, 3600)}),
    "cmp_praetorian_receiver": ("receiver module", "ELECTRONICS", "DefensiveSystem",
                                "def_praetorian_dass", {"mtbf_hours": (1900, 2200, 2500)}),
    "cmp_praetorian_psu": ("power supply unit", "POWER", "DefensiveSystem", "def_praetorian_dass",
                           {"mtbf_hours": (2300, 2600, 2900)}),
    "cmp_mica_guidance": ("guidance computer", "ELECTRONICS", "Weapon", "weapon_mica",
                          {"mtbf_hours": (1750, 2000, 2250)}),
    "cmp_mica_datalink": ("datalink antenna", "ANTENNA", "Weapon", "weapon_mica",
                          {"acceptance_tolerance_pct": (-2, 0, 2)}),
    "cmp_spectra_amplifier": ("power amplifier module", "AMPLIFIER", "DefensiveSystem", "def_spectra",
                              {"mtbf_hours": (2200, 2500, 2800)}),
    "cmp_spectra_antenna": ("antenna element", "ANTENNA", "DefensiveSystem", "def_spectra",
                            {"mtbf_hours": (3500, 4000, 4500)}),
    "cmp_meteor_motor": ("booster rocket motor", "ROCKET_MOTOR", "Weapon", "weapon_meteor",
                         {"acceptance_tolerance_pct": (-3, 0, 3)}),
    "cmp_meteor_datalink": ("datalink antenna", "ANTENNA", "Weapon", "weapon_meteor",
                            {"acceptance_tolerance_pct": (-2, 0, 2)}),
    "cmp_f119_nozzle": ("augmentor fuel nozzle", "ENGINE_PART", "Engine", "pratt_whitney_f119_pw_100",
                        {"inspection_interval_hours": (900, 1000, 1100)}),
    "cmp_ale47_ejector": ("cartridge ejector mechanism", "MECHANISM", "DefensiveSystem", "def_ale47",
                          {"mtbf_hours": (4400, 5000, 5600)}),
    "cmp_apg77_trm": ("transmit/receive module", "ELECTRONICS", "RadarSystem", "an_apg_77",
                      {"mtbf_hours": (10500, 12000, 13500)}),
    "cmp_f135_bleed": ("bleed air valve", "ENGINE_PART", "Engine", "pratt_whitney_f135_pw_100",
                       {"inspection_interval_hours": (1350, 1500, 1650)}),
    "cmp_apg81_psu": ("power supply unit", "POWER", "RadarSystem", "an_apg_81",
                      {"mtbf_hours": (2600, 3000, 3400)}),
    "cmp_das_cooling": ("sensor-head cooling", "COOLING", "Sensor", "sensor_das",
                        {"thermal_margin_c": (8, 10, 12)}),
    "cmp_f110_nozzle": ("afterburner fuel nozzle", "ENGINE_PART", "Engine", "general_electric_f110_ge_100",
                        {"inspection_interval_hours": (1080, 1200, 1320)}),
    "cmp_sniper_gimbal": ("sensor-head gimbal", "COOLING", "Sensor", "sensor_sniper_atp",
                          {"thermal_margin_c": (7, 9, 11)}),
    "cmp_al41f1_blades": ("first-stage turbine blades", "ENGINE_PART", "Engine", "saturn_al_41f1",
                          {"inspection_interval_hours": (720, 800, 880)}),
    "cmp_51_40e_cooling": ("sensor-head cooling", "COOLING", "Sensor", "sensor_51_40e",
                           {"thermal_margin_c": (6, 8, 10)}),
    "cmp_kh38_datalink": ("datalink antenna", "ANTENNA", "Weapon", "weapon_kh38",
                          {"acceptance_tolerance_pct": (-2, 0, 2)}),
    "cmp_l402_antenna": ("antenna element", "ANTENNA", "DefensiveSystem", "def_l402_himalayas",
                         {"mtbf_hours": (3100, 3500, 3900)}),
    "cmp_al41f1s_pump": ("high-pressure fuel pump", "ENGINE_PART", "Engine", "saturn_al_41f1s",
                         {"inspection_interval_hours": (900, 1000, 1100)}),
    "cmp_ols35_gimbal": ("gimbal drive", "MECHANISM", "Sensor", "sensor_ols35",
                         {"mtbf_hours": (1750, 2000, 2250)}),
    "cmp_ws15_blades": ("first-stage turbine blades", "ENGINE_PART", "Engine", "ws_15",
                        {"inspection_interval_hours": (540, 600, 660)}),
    "cmp_eots31_gimbal": ("gimbal drive", "MECHANISM", "Sensor", "sensor_eots31",
                          {"mtbf_hours": (1550, 1800, 2050)}),
    "cmp_j20ews_processor": ("processor module", "ELECTRONICS", "DefensiveSystem", "def_j20_ews",
                             {"mtbf_hours": (1400, 1600, 1800)}),
    "cmp_rd93_bleed": ("bleed air valve", "ENGINE_PART", "Engine", "klimov_rd_93",
                       {"inspection_interval_hours": (900, 1000, 1100)}),
    "cmp_klj7a_trm": ("transmit/receive module", "ELECTRONICS", "RadarSystem", "klj_7a",
                      {"mtbf_hours": (7000, 8000, 9000)}),
    "cmp_kg600_amplifier": ("power amplifier module", "AMPLIFIER", "DefensiveSystem", "def_kg600",
                            {"mtbf_hours": (1200, 1400, 1600)}),
    "cmp_sd10_actuator": ("control-fin actuator", "ACTUATOR", "Weapon", "weapon_sd10",
                          {"acceptance_tolerance_pct": (-5, 0, 5)}),
    "cmp_ej200_blades": ("first-stage turbine blades", "ENGINE_PART", "Engine", "eurojet_ej200",
                         {"inspection_interval_hours": (1080, 1200, 1320)}),
    "cmp_pirate_gimbal": ("gimbal drive", "MECHANISM", "Sensor", "sensor_pirate",
                          {"mtbf_hours": (2100, 2400, 2700)}),
    "cmp_striker2_processor": ("display processor", "ELECTRONICS", "Sensor", "sensor_striker2",
                               {"acceptance_tolerance_pct": (-10, 0, 10)}),
    "cmp_m88_pump": ("high-pressure fuel pump", "ENGINE_PART", "Engine", "snecma_m88_2",
                     {"inspection_interval_hours": (990, 1100, 1210)}),
    "cmp_osf_cooling": ("sensor-head cooling", "COOLING", "Sensor", "sensor_osf",
                        {"thermal_margin_c": (7, 9, 11)}),
    "cmp_rbe2_trm": ("transmit/receive module", "ELECTRONICS", "RadarSystem", "rbe2_aa",
                     {"mtbf_hours": (8800, 10000, 11200)}),
}
# units for every measure the model carries, used by the renderer and the catalog
UNITS = {
    "max_speed_kmh": "km/h", "combat_radius_km": "km", "rcs_m2": "m2", "cruise_speed_kmh": "km/h",
    "service_ceiling_m": "m", "ferry_range_km": "km", "empty_weight_kg": "kg", "mtow_kg": "kg",
    "internal_fuel_kg": "kg", "max_weapon_load_kg": "kg", "fuel_consumption_cruise_kg_h": "kg/h",
    "unit_cost_m_usd": "USD million", "cost_per_flight_hour_usd": "USD", "thrust_per_engine_kn": "kN",
    "range_km": "km", "seeker_range_km": "km", "production_rate_per_month": "per month",
    "production_rate_per_year": "per year", "frequency_coverage_ghz": "GHz", "detection_range_km": "km",
    "transmitter_power_kw": "kW", "cartridge_capacity": "cartridges", "mtbf_hours": "h",
    "shelf_life_years": "years", "inspection_interval_hours": "h", "service_interval_months": "months",
    "service_life_hours": "h", "acceptance_tolerance_pct": "%", "thermal_margin_c": "degC",
    "units_produced": "aircraft", "quantity_est": "aircraft", "qty_typical": "rounds",
    "warhead_kg": "kg", "hardpoints": "stations", "engine_count": "engines",
}
