#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""What each v2 evidence document reports, as structured claims.

One entry per document. A claim names the model element it is about and the
values the document gives; build_corpus_v2.py renders the values into the
document text (a "Reported values" table and an assessment paragraph) and
works out, from the v2 baseline, what a correct analysis should propose:

    validate   the value sits inside the model's band, or matches its point value
    update     the value overlaps the band and reaches past it, or sits just
               outside it (within half the band's width), or a point value differs
    new        something the model does not hold: a weapon, sensor, component,
               radar, operator, or a link between a platform and an existing weapon
    attention  the analyst must decide: far outside the band, a lot outside its
               acceptance tolerance, an integration status going backwards, a
               variant or a conflict the evidence does not settle
    none       facts the model has no place for (outside the model)

The 180 v1 documents keep their topic, source, date and hedge; every claim
below was chosen to agree with what the v1 body already says ("slightly wider",
"within tolerance", "unconfirmed"). NEW_DOCS adds 17 behaviour documents.
All of it is fictional.
"""

F22, F35, F16 = "f_22a_raptor", "f_35a_lightning_ii", "f_16c_fighting_falcon"
S57, S35, J20 = "su_57_felon", "su_35s_flanker_e", "j_20_mighty_dragon"
JF, TY, RF = "jf_17_block_3_thunder", "eurofighter_typhoon", "dassault_rafale"


def band(coll, key, attr, lo, hi, nom=None, basis=""):
    return {"t": "measure", "coll": coll, "key": key, "attr": attr,
            "lower": lo, "upper": hi, "value": nom, "basis": basis}


def point(coll, key, attr, value, basis=""):
    return {"t": "measure", "coll": coll, "key": key, "attr": attr, "value": value, "basis": basis}


def items(coll, key, attr, values, basis=""):
    return {"t": "measure", "coll": coll, "key": key, "attr": attr, "items": list(values), "basis": basis}


def status(coll, key, attr, value, basis=""):
    return {"t": "measure", "coll": coll, "key": key, "attr": attr, "text": value, "basis": basis}


def carries(plat, weapon, status=None, qty=None, basis=""):
    return {"t": "carries", "platform": plat, "weapon": weapon, "status": status, "qty": qty, "basis": basis}


def sensor_status(plat, sensor, value, basis=""):
    return {"t": "sensor_status", "platform": plat, "sensor": sensor, "status": value, "basis": basis}


def operator(plat, country, qty=None, since=None, variant=None, basis=""):
    return {"t": "operator", "platform": plat, "country": country, "qty": qty, "since": since,
            "variant": variant, "basis": basis}


def new_weapon(plat, name, wtype, guidance, lo, hi, status, qty=None, basis=""):
    return {"t": "new_weapon", "platform": plat, "name": name, "weapon_type": wtype, "guidance": guidance,
            "lower": lo, "upper": hi, "status": status, "qty": qty, "basis": basis}


def new_sensor(plat, name, stype, status, band=None, basis=""):
    return {"t": "new_sensor", "platform": plat, "name": name, "sensor_type": stype, "status": status,
            "band": band, "basis": basis}


def new_component(parent_coll, parent, name, ptype, measures, basis=""):
    """parent is a model key, or the name of an element the evidence introduces."""
    return {"t": "new_component", "parent_coll": parent_coll, "parent": parent, "name": name,
            "part_type": ptype, "measures": measures, "basis": basis}


def new_radar(plat, name, rtype, band, basis=""):
    return {"t": "new_radar", "platform": plat, "name": name, "radar_type": rtype, "band": band, "basis": basis}


def new_operator(plat, country, region, qty, since, variant, basis=""):
    return {"t": "new_operator", "platform": plat, "country": country, "region": region, "qty": qty,
            "since": since, "variant": variant, "basis": basis}


def attention(question, related, statement, basis=""):
    """related: [(collection, key)] the analyst's question bears on."""
    return {"t": "attention", "question": question, "related": related, "statement": statement, "basis": basis}


def outside(label, value, basis=""):
    return {"t": "outside", "label": label, "value": value, "basis": basis}


# platforms a document applies to, where the v1 linkage map leaves it blank
APPLIES = {
    "su57_max_speed_bulletin": [S57], "su35s_fuel_tank_forum_note": [S35],
    "su57_production_schedule_bulletin": [S57], "su57_weapons_management_forum_note": [S57],
    "app50_dispenser_capacity_note_su57": [S57], "r37m_control_fin_actuator_note": [S57, S35],
    "su35s_delivery_schedule_bulletin": [S35], "app50_dispenser_capacity_note_su35s": [S35],
    "khibiny_cooling_unit_note": [S35],
}

CLAIMS = {
    # ------------------------------------------------------------- F-22A Raptor
    "f22a_rcs_modeling_brief": [band("Signature", F22, "rcs_m2", 0.00009, 0.00013, 0.00011,
                                     "physical-optics model with panel-seam and coating wear; upper-bound sensitivity")],
    "f22a_sortie_radius_tracker_note": [band("Performance", F22, "combat_radius_km", 800, 880, 840,
                                             "inferred from an external tank fit seen in photographs")],
    "aim9x_seeker_sensitivity_bulletin": [
        point("Weapon", "weapon_aim9x", "range_km", 35, "kinematic range unchanged by the software load"),
        outside("High off-boresight lock-on range gain", "12 percent in high-aspect engagements")],
    "alr94_receiver_recalibration_note": [band("DefensiveSystem", "def_alr94_ale52", "detection_range_km",
                                               300, 330, 315, "recalibrated signal-processing thresholds")],
    "aim120c7_guidance_section_reliability_notice": [band("Component", "cmp_aim120_guidance", "mtbf_hours",
                                                          1800, 2100, 1950, "bench test of the sampled lot")],
    # ------------------------------------------------------------- F-35A Lightning II
    "f35a_rf_signature_modeling_study": [band("Signature", F35, "rcs_m2", 0.0055, 0.0068, 0.006,
                                              "idealized geometric model; theoretical upper bound")],
    "f35a_combat_radius_tracker_note": [band("Performance", F35, "combat_radius_km", 1150, 1300, 1230,
                                             "inferred from a revised refuelling rendezvous")],
    "f35a_service_ceiling_program_brief": [band("Performance", F35, "service_ceiling_m", 14900, 15150, 15050,
                                                "high-altitude test campaign, representative loadout")],
    "alq239_bandwidth_expansion_notice": [band("DefensiveSystem", "def_alq239", "frequency_coverage_ghz", 0.5, 20,
                                               basis="mission-data and firmware update")],
    "gbu39_glide_range_industry_note": [band("Weapon", "weapon_gbu39", "range_km", 115, 130, 125,
                                             "manufacturer test-range data, high-altitude release")],
    "aim9x_reaction_thruster_note": [band("Component", "cmp_aim9x_thruster", "service_interval_months", 28, 32, 30,
                                          "recommended servicing interval from fleet seal-wear data")],
    "alq239_processor_module_advisory": [band("Component", "cmp_alq239_processor", "mtbf_hours", 800, 1000, 900,
                                              "affected serial ranges, sustainment data")],
    "gbu31_fuze_timing_depot_report": [band("Component", "cmp_gbu31_fuze", "acceptance_tolerance_pct", -1.4, 1.7,
                                            basis="arming-sequence timing variance, bench test")],
    # ------------------------------------------------------------- F-16C Fighting Falcon
    "f16_block7072_aim260_brochure": [new_weapon(F16, "AIM-260 JATM", "AAM-BVR",
                                                 "active radar homing, datalink-updated", 180, 220, "Planned",
                                                 basis="manufacturer capability brochure")],
    "f16_block7072_combat_radius_tracker_note": [band("Performance", F16, "combat_radius_km", 700, 780, 740,
                                                      "Block 70/72 with conformal tanks, from photographs")],
    "f16c_rcs_coating_trial_brief": [band("Signature", F16, "rcs_m2", 3.6, 4.4, 4.0,
                                          "modelled effect of a radar-absorbent coating trial")],
    "alq184_power_output_bulletin": [point("DefensiveSystem", "def_alq184", "transmitter_power_kw", 1.4,
                                           "upgraded transmitter amplifier, depot retrofit")],
    "aim9x_flare_rejection_software_note": [outside("Decoy flare rejection probability",
                                                    "0.91, up from 0.82, in manufacturer range trials")],
    "alq184_twt_replacement_notice": [
        status("Component", "cmp_alq184_twt", "status", "Replacement scheduled", "depot replacement program"),
        band("Component", "cmp_alq184_twt", "service_life_hours", 1600, 1900, 1750,
             "hours at which output degradation was found in aged units")],
    "aim120c7_rocket_motor_batch_note": [band("Component", "cmp_aim120_motor", "acceptance_tolerance_pct", -2.2, 2.6,
                                              basis="thrust-curve variance in acceptance testing")],
    # ------------------------------------------------------------- Su-57 Felon
    "su57_combat_radius_modeling_brief": [band("Performance", S57, "combat_radius_km", 1600, 1780, 1700,
                                               "modelled with a conformal tank configuration")],
    "su57_max_speed_bulletin": [band("Performance", S57, "max_speed_kmh", 2250, 2300, 2270,
                                     "2026 flight test, high altitude, certain external-stores fits")],
    "l402_himalayas_bandwidth_note": [band("DefensiveSystem", "def_l402_himalayas", "frequency_coverage_ghz", 1, 22,
                                           basis="single unverified industry-adjacent source")],
    "su57_radar_upgrade_bulletin_ru": [band("RadarSystem", "sh121_mires", "detection_range_km", 185, 210, 200,
                                            "software update, small-RCS targets, manufacturer bulletin")],
    "r37m_guidance_electronics_depot_notice": [band("Component", "cmp_r37m_guidance", "mtbf_hours", 1850, 2150, 2000,
                                                    "sampled inventory, bench testing")],
    "r73_propellant_batch_note": [band("Component", "cmp_r73_propellant", "acceptance_tolerance_pct", -3.1, 3.6,
                                       basis="burn-rate variance in acceptance testing")],
    # ------------------------------------------------------------- Su-35S Flanker-E
    "su35s_service_ceiling_modeling_brief": [band("Performance", S35, "service_ceiling_m", 17000, 17400, 17200,
                                                  "generic aerodynamic model, representative combat loadout")],
    "su35s_radar_intercept_fragment_ru": [attention(
        "Is Irbis-E2 a new radar fitted to later Su-35S airframes, or a misidentified Irbis-E N035?",
        [("RadarSystem", "irbis_e_n035"), ("Sensors", S35)],
        "Technical personnel say several new-build Su-35S carry an Irbis-E2 radar with a detection range of "
        "about 240 to 260 km against air targets. The speaker had not read the logbooks.",
        "intercepted radio exchange, fragmentary")],
    "khibiny_frequency_expansion_note": [band("DefensiveSystem", "def_khibiny_l175m", "frequency_coverage_ghz", 2, 22,
                                              basis="single industry-adjacent newsletter")],
    "su35s_fuel_tank_forum_note": [band("Performance", S35, "combat_radius_km", 1700, 1850, 1780,
                                        "inferred from larger external tanks seen on the type")],
    "khibiny_amplifier_module_bulletin": [
        status("Component", "cmp_khibiny_twt", "status", "Replacement scheduled", "scheduled depot replacement"),
        band("Component", "cmp_khibiny_twt", "service_life_hours", 1200, 1400, 1300,
             "service-hour threshold at which output degradation appears")],
    "r77_igniter_batch_depot_notice": [band("Component", "cmp_r77_igniter", "acceptance_tolerance_pct", -4.1, 4.8,
                                            basis="ignition-delay variance, bench acceptance")],
    "su35s_rcs_maintenance_condition_study": [band("Signature", S35, "rcs_m2", 2.7, 3.9, 3.2,
                                                   "coating wear and panel-seam degradation model")],
    # ------------------------------------------------------------- J-20 Mighty Dragon
    "j20_ew_suite_assessment": [attention(
        "Does a successor EW suite replace the Type 8607 on later-production J-20 airframes?",
        [("DefensiveSystem", "def_j20_ews"), ("ElectronicWarfare", J20)],
        "Later-production J-20 airframes are assessed to carry an upgraded distributed-aperture EW suite that "
        "supersedes the Type 8607. Its designation is not known.", "regional assessment, open sources")],
    "j20_conformal_tank_tracker_note": [band("Performance", J20, "combat_radius_km", 1180, 1320, 1250,
                                             "estimated from imagery of a conformal tank fit")],
    "pl15_seeker_detection_range_report": [band("Weapon", "weapon_pl15", "seeker_range_km", 35, 45, 40,
                                                "technology comparison, not measurement")],
    "type8607_frequency_coverage_note": [band("DefensiveSystem", "def_j20_ews", "frequency_coverage_ghz", 4, 16,
                                              basis="partial figures from unofficial comparisons")],
    "pl10_rocket_motor_quality_note": [band("Component", "cmp_pl10_motor", "acceptance_tolerance_pct", -2.4, 3.8,
                                            basis="thrust-curve deviation in a sampled batch")],
    "bmkz_power_supply_fault_note": [band("Component", "cmp_bmkz_psu", "mtbf_hours", 950, 1150, 1050,
                                          "single forum source")],
    # ------------------------------------------------------------- JF-17 Block 3 Thunder
    "jf17_argentina_procurement_tracker_note": [attention(
        "Should Argentina be recorded as a prospective JF-17 Block 3 operator before any contract is signed?",
        [("Operators", JF)],
        "Argentina is in advanced discussions for an initial batch of 12 JF-17 Block 3 aircraft. No contract or "
        "delivery date is confirmed.", "procurement tracker; discussions only")],
    "jf17_rcs_modeling_brief": [band("Signature", JF, "rcs_m2", 1.2, 1.8, 1.5,
                                     "assumes full application of an optional coating")],
    "kg600_power_output_bulletin": [point("DefensiveSystem", "def_kg600", "transmitter_power_kw", 1.1,
                                          "upgraded power amplifier stage, retrofit kit")],
    "sd10_seeker_range_tracker_note": [band("Weapon", "weapon_sd10", "seeker_range_km", 16, 20, 18,
                                            "unverified claim of a seeker software revision")],
    "pl5e_guidance_computer_depot_notice": [band("Component", "cmp_pl5e_guidance", "mtbf_hours", 1350, 1550, 1450,
                                                 "sampled lot, bench testing")],
    # ------------------------------------------------------------- Eurofighter Typhoon
    "typhoon_combat_radius_modeling_brief": [band("Performance", TY, "combat_radius_km", 1480, 1620, 1560,
                                                  "modelled with a conformal fuel tank trial fit")],
    "typhoon_radar_upgrade_tracker_note": [attention(
        "Is there a successor variant of the Captor-E, and does it belong on the Typhoon's record?",
        [("RadarSystem", "captor_e"), ("Sensors", TY)],
        "Trade-press speculation describes a successor to the Captor-E with a detection range of 220 to 240 km. "
        "No program statement confirms a designation.", "forum post citing trade-press speculation")],
    "meteor_ramjet_range_bulletin_typhoon": [band("Weapon", "weapon_meteor", "range_km", 210, 230, 220,
                                                  "manufacturer test-range data, refined sustainer schedule")],
    "praetorian_frequency_expansion_note": [band("DefensiveSystem", "def_praetorian_dass", "frequency_coverage_ghz",
                                                 1, 24, basis="single industry-adjacent source")],
    "asraam_seeker_cooling_depot_notice": [band("Component", "cmp_asraam_cooling", "thermal_margin_c", 6.2, 7.5, 6.8,
                                                "high-ambient bench conditions")],
    "praetorian_receiver_module_fault_note": [band("Component", "cmp_praetorian_receiver", "mtbf_hours", 1700, 2000,
                                                   1850, "single forum source")],
    # ------------------------------------------------------------- Dassault Rafale
    "rafale_f4_combat_radius_report": [band("Performance", RF, "combat_radius_km", 2000, 2100, 2050,
                                            "F4 standard with conformal tanks, limited flight-test sample")],
    "rafale_rcs_tracker_note": [band("Signature", RF, "rcs_m2", 0.80, 0.95, 0.88,
                                     "claimed effect of a coating refresh")],
    "rafale_service_ceiling_modeling_brief": [band("Performance", RF, "service_ceiling_m", 15000, 15300, 15150,
                                                   "generic aerodynamic model, air-to-air loadout")],
    "spectra_frequency_expansion_bulletin": [band("DefensiveSystem", "def_spectra", "frequency_coverage_ghz", 1, 40,
                                                  basis="firmware and mission-data update")],
    "mica_dual_seeker_industry_note": [items("Weapon", "weapon_mica", "seeker_variants",
                                             ["active radar", "imaging infrared"], "trade press, manufacturer data")],
    "meteor_ramjet_range_bulletin_rafale": [band("Weapon", "weapon_meteor", "range_km", 205, 225, 215,
                                                 "manufacturer test-range data")],
    "mica_guidance_computer_depot_notice": [band("Component", "cmp_mica_guidance", "mtbf_hours", 1800, 2050, 1920,
                                                 "sampled inventory, bench testing")],
    "spectra_amplifier_module_fault_note": [band("Component", "cmp_spectra_amplifier", "mtbf_hours", 1500, 1800, 1650,
                                                 "affected units, sustainment data")],
    "meteor_rocket_motor_batch_note": [band("Component", "cmp_meteor_motor", "acceptance_tolerance_pct", -2.0, 2.7,
                                            basis="thrust-curve variance in acceptance testing")],
    # ------------------------------------------------------------- F-22A, second batch
    "f22a_mtow_growth_note": [band("Airframe", F22, "empty_weight_kg", 19950, 20150, 20050, "depot overhaul records"),
                              band("Airframe", F22, "mtow_kg", 38500, 38900, 38700, "depot overhaul records")],
    "f22a_internal_fuel_capacity_note": [point("Airframe", F22, "internal_fuel_kg", 8165, "corrected rounding")],
    "f22a_canopy_life_extension_bulletin": [outside("Canopy transparency service life",
                                                    "2,000 flight hours, up from 1,600")],
    "f22a_mission_computer_software_update_note": [outside("Sensor-fusion track update latency",
                                                           "about 15 percent lower")],
    "f22a_unit_cost_revision_brief": [outside("Annual sustainment cost per aircraft",
                                              "USD 12.4 million, up from USD 11.1 million; sustainment only, "
                                              "not flyaway unit cost")],
    "f119_afterburner_reliability_bulletin": [
        point("Engine", "pratt_whitney_f119_pw_100", "thrust_per_engine_kn", 156, "rating unchanged"),
        outside("Delayed augmentor light-off rate", "0.6 per 1,000 cold-soak starts")],
    "apg77_cooling_system_note": [outside("Array coolant flow", "about 8 percent higher")],
    "aar56_missile_launch_detector_intro": [new_sensor(F22, "AN/AAR-56 Missile Launch Detector",
                                                       "MISSILE_LAUNCH_DETECTOR", "Planned",
                                                       basis="unconfirmed program-office commentary")],
    "aim9x_captive_carry_qualification_note": [outside("Captive-carry qualification envelope",
                                                       "-54 to +71 degC; all units met specification")],
    "ale47_reload_capacity_note_f22": [point("DefensiveSystem", "def_ale47", "cartridge_capacity", 30,
                                             "20 chaff and 10 flare; total unchanged")],
    "ecs_cooling_capacity_upgrade_note": [outside("Environmental control system cooling capacity",
                                                  "40 kW, up from 32 kW")],
    "f119_augmentor_nozzle_wear_notice": [band("Component", "cmp_f119_nozzle", "inspection_interval_hours", 750, 850,
                                               800, "proposed revised interval under evaluation")],
    "aim9x_thermal_battery_shelf_life_advisory": [band("Component", "cmp_aim9x_battery", "shelf_life_years", 8, 9,
                                                       8.5, "accelerated-aging test data")],
    "ale47_chaff_ejector_fault_note": [band("Component", "cmp_ale47_ejector", "mtbf_hours", 4000, 4600, 4300,
                                            "sampled dispenser units, bench testing")],
    "apg77_tr_module_attrition_study": [band("Component", "cmp_apg77_trm", "mtbf_hours", 11200, 12800, 12000,
                                             "depot return data")],
    # ------------------------------------------------------------- F-35A, second batch
    "f35a_mtow_weight_revision_note": [band("Airframe", F35, "empty_weight_kg", 13400, 13600, 13500,
                                            "consolidated modification weights"),
                                       band("Airframe", F35, "mtow_kg", 32300, 32700, 32500,
                                            "consolidated modification weights")],
    "f35a_landing_gear_life_extension_program": [outside("Main landing gear service life",
                                                         "10,000 cycles, up from 8,000")],
    "f35a_production_rate_schedule_update": [point("Program", F35, "production_rate_per_year", 156,
                                                   "trade-press figures, unofficial")],
    "f35a_corrosion_inspection_bulletin": [outside("Airframes needing coating rework",
                                                   "4 percent of 412 inspected")],
    "f135_fuel_consumption_revision_note": [band("Airframe", F35, "fuel_consumption_cruise_kg_h", 2600, 2700, 2650,
                                                 "manufacturer test-cell results")],
    "apg81_air_to_ground_mode_note": [items("RadarSystem", "an_apg_81", "modes", ["SAR spot mapping"],
                                            "mission-data software update")],
    "das_detection_range_claim": [band("Sensor", "sensor_das", "detection_range_km", 110, 140, 125,
                                       "sensor-class comparison, missile plume")],
    "aim120c7_production_rate_note": [point("Weapon", "weapon_aim120c7", "production_rate_per_month", 120,
                                            "trade press, expanded rocket-motor capacity")],
    "ale47_chaff_flare_capacity_revision_f35a": [point("DefensiveSystem", "def_ale47", "cartridge_capacity", 34,
                                                       "internal-carriage cartridge layout")],
    "f135_bleed_air_valve_fault_note": [band("Component", "cmp_f135_bleed", "inspection_interval_hours", 1200, 1300,
                                             1250, "revised interval under evaluation")],
    "apg81_power_supply_unit_note": [band("Component", "cmp_apg81_psu", "mtbf_hours", 2400, 2800, 2600,
                                          "line-replaceable unit returns")],
    "das_sensor_gimbal_cooling_note": [band("Component", "cmp_das_cooling", "thermal_margin_c", 8.5, 9.5, 9,
                                            "high-ambient bench conditions")],
    # ------------------------------------------------------------- F-16C, second batch
    "f16c_avionics_modernization_note": [outside("Mission computer processing throughput",
                                                 "about four times the legacy module")],
    "f16c_landing_gear_brake_life_bulletin": [outside("Brake and wheel assembly life", "550 landings, up from 400")],
    "f16c_wing_fatigue_life_study": [outside("Wing inspection threshold", "6,000 flight hours instead of 8,000")],
    "f16_block7072_delivery_schedule_update": [point("Program", F16, "production_rate_per_year", 48,
                                                     "delivery totals unchanged")],
    "f110_compressor_stall_rate_study": [outside("Compressor stall rate", "0.21 per 10,000 engine flight hours")],
    "sniper_atp_detection_range_note": [band("Sensor", "sensor_sniper_atp", "detection_range_km", 54, 62, 58,
                                             "manufacturer test-range data")],
    "link16_terminal_integration_note": [new_sensor(F16, "MIDS-JTRS Link 16 terminal", "DATALINK", "Testing",
                                                    basis="program office brief")],
    "gbu31_production_rate_note": [point("Weapon", "weapon_gbu31", "production_rate_per_month", 1100,
                                         "new tail-kit assembly line")],
    "ale47_reload_capacity_note_f16c": [point("DefensiveSystem", "def_ale47", "cartridge_capacity", 45,
                                              "optional high-capacity configuration")],
    "f110_afterburner_nozzle_wear_notice": [band("Component", "cmp_f110_nozzle", "inspection_interval_hours", 1100,
                                                 1250, 1180, "current interval found adequate; evaluation ongoing")],
    "gbu39_fuze_arming_device_note": [band("Component", "cmp_gbu39_arming", "acceptance_tolerance_pct", -1.6, 1.9,
                                           basis="arming-device timing variance, bench testing")],
    "sniper_atp_gimbal_cooling_note": [band("Component", "cmp_sniper_gimbal", "thermal_margin_c", 7.5, 8.5, 8,
                                            "high-ambient bench conditions")],
    "aim9x_wing_fin_actuator_note": [band("Component", "cmp_aim9x_actuator", "mtbf_hours", 3300, 3800, 3600,
                                          "manufacturer test-range results")],
    # ------------------------------------------------------------- Su-57, second batch
    "su57_mtow_weight_growth_note": [band("Airframe", S57, "empty_weight_kg", 18500, 18700, 18600,
                                          "consolidated production modification weights")],
    "su57_internal_fuel_capacity_note": [point("Airframe", S57, "internal_fuel_kg", 10350, "corrected methodology")],
    "su57_production_schedule_bulletin": [point("Program", S57, "production_rate_per_year", 12,
                                                "annual volume unchanged"),
                                          point("Program", S57, "units_produced", 38, "manufacturer bulletin")],
    "su57_weapons_management_forum_note": [outside("Simultaneous missile target allocation", "8, up from 6")],
    "al41f1_afterburner_reliability_bulletin": [point("Engine", "saturn_al_41f1", "thrust_per_engine_kn", 147,
                                                      "rating unchanged")],
    "ols51_40e_irst_detection_range_claim": [band("Sensor", "sensor_51_40e", "detection_range_km", 95, 115, 105,
                                                  "sensor-class comparison, afterburning target")],
    "app50_dispenser_capacity_note_su57": [point("DefensiveSystem", "def_app50", "cartridge_capacity", 48,
                                                 "increased-capacity cartridge option")],
    "kh38m_seeker_variant_note": [items("Weapon", "weapon_kh38", "seeker_variants",
                                        ["laser", "television", "active radar"], "trade press")],
    "r77_production_rate_note": [point("Weapon", "weapon_r77m", "production_rate_per_month", 55,
                                       "expanded seeker-assembly manufacturing")],
    "al41f1_turbine_blade_coating_wear_note": [band("Component", "cmp_al41f1_blades", "inspection_interval_hours",
                                                    620, 680, 650, "revised interval under evaluation")],
    "ols51_40e_cooling_system_note": [band("Component", "cmp_51_40e_cooling", "thermal_margin_c", 6, 7, 6.5,
                                           "high-ambient operation")],
    "kh38m_datalink_antenna_note": [band("Component", "cmp_kh38_datalink", "acceptance_tolerance_pct", -1.5, 1.8,
                                         basis="alignment variance, bench testing")],
    "r37m_control_fin_actuator_note": [new_component("Weapon", "weapon_r37m", "control-fin actuator", "ACTUATOR",
                                                     {"mtbf_hours": (1400, 1550, 1700)},
                                                     "sampled batch, bench testing")],
    "l402_himalayas_antenna_element_fault_note": [band("Component", "cmp_l402_antenna", "mtbf_hours", 2900, 3300,
                                                       3100, "installation fault returns")],
    # ------------------------------------------------------------- Su-35S, second batch
    "su35s_landing_gear_brake_life_bulletin": [outside("Brake and wheel assembly life", "650 landings, up from 500")],
    "su35s_delivery_schedule_bulletin": [point("Program", S35, "production_rate_per_year", 14,
                                               "annual volume unchanged")],
    "su35s_internal_fuel_capacity_note": [point("Airframe", S35, "internal_fuel_kg", 11380, "corrected methodology")],
    "al41f1s_thrust_output_revision": [point("Engine", "saturn_al_41f1s", "thrust_per_engine_kn", 144,
                                             "test-stand calibration revision")],
    "ols35_irst_detection_range_claim": [band("Sensor", "sensor_ols35", "detection_range_km", 85, 95, 90,
                                              "sensor-class comparison, afterburning target")],
    "app50_dispenser_capacity_note_su35s": [point("DefensiveSystem", "def_app50", "cartridge_capacity", 48,
                                                  "increased-capacity cartridge option")],
    "r73_environmental_qualification_note": [point("Weapon", "weapon_r73", "range_km", 30,
                                                   "qualification campaign; all units met specification")],
    "r37m_production_rate_note_su35s": [point("Weapon", "weapon_r37m", "production_rate_per_month", 12,
                                              "expanded seeker-assembly capacity")],
    "al41f1s_fuel_pump_wear_notice": [band("Component", "cmp_al41f1s_pump", "inspection_interval_hours", 800, 850, 825,
                                           "revised interval under evaluation")],
    "ols35_gimbal_fault_note": [band("Component", "cmp_ols35_gimbal", "mtbf_hours", 1500, 1800, 1650,
                                     "installation fault returns")],
    "khibiny_cooling_unit_note": [new_component("DefensiveSystem", "def_khibiny_l175m", "power amplifier cooling unit",
                                                "COOLING", {"thermal_margin_c": (2, 3, 4)},
                                                "maintenance finding at sustained maximum power")],
    "r77_control_fin_actuator_note": [band("Component", "cmp_r77_actuator", "mtbf_hours", 3000, 3400, 3200,
                                           "manufacturer test-range results")],
    "r37m_thermal_battery_advisory": [band("Component", "cmp_r37m_battery", "shelf_life_years", 6, 7, 6.5,
                                           "accelerated-aging test data")],
    # ------------------------------------------------------------- J-20, second batch
    "j20_mtow_weight_revision_note": [band("Airframe", J20, "empty_weight_kg", 17200, 17400, 17300,
                                           "consolidated production modification weights")],
    "j20_production_rate_increase_note": [point("Program", J20, "production_rate_per_year", 70,
                                                "imagery interpretation, unofficial")],
    "j20_internal_fuel_capacity_note": [point("Airframe", J20, "internal_fuel_kg", 12000,
                                              "described as a minor correction")],
    "j20_pl21_new_weapon_claim": [new_weapon(J20, "PL-21", "AAM-BVR", "active radar homing, two-way datalink",
                                             300, 400, "Testing", basis="unconfirmed open-source reporting")],
    "ws15_afterburner_reliability_bulletin": [outside("Afterburner light-off success rate",
                                                      "97.5 percent, alleged")],
    "eots31_detection_range_claim": [band("Sensor", "sensor_eots31", "detection_range_km", 100, 120, 110,
                                          "sensor-class comparison")],
    "type8607_cooling_requirement_note": [outside("Suite coolant flow requirement", "18 litres per minute")],
    "pl15_production_rate_note": [point("Weapon", "weapon_pl15", "production_rate_per_month", 40,
                                        "regional digest, unverified")],
    "ws15_turbine_blade_coating_wear_note": [band("Component", "cmp_ws15_blades", "inspection_interval_hours", 500,
                                                  560, 530, "revised interval under evaluation")],
    "eots31_gimbal_assembly_note": [band("Component", "cmp_eots31_gimbal", "mtbf_hours", 1600, 1900, 1750,
                                         "installation fault returns")],
    "pl21_datalink_antenna_note": [new_component("Weapon", "PL-21", "datalink antenna", "ANTENNA",
                                                 {"acceptance_tolerance_pct": (-2.5, 0, 2.5)},
                                                 "early-production sample")],
    "bmkz_cartridge_ejector_note_j20": [new_component("DefensiveSystem", "def_bmkz", "cartridge ejector mechanism",
                                                      "MECHANISM", {"mtbf_hours": (2200, 2600, 3000)},
                                                      "single forum source")],
    "pl10_thermal_battery_advisory": [band("Component", "cmp_pl10_battery", "shelf_life_years", 8, 9, 8.5,
                                           "accelerated-aging test data")],
    "type8607_processor_module_note": [band("Component", "cmp_j20ews_processor", "mtbf_hours", 1450, 1750, 1600,
                                            "installation fault returns")],
    # ------------------------------------------------------------- JF-17, second batch
    "jf17_mtow_weight_revision_note": [band("Airframe", JF, "empty_weight_kg", 6850, 6950, 6900,
                                            "consolidated production modification weights")],
    "jf17_block3_delivery_schedule_update": [point("Program", JF, "production_rate_per_year", 24,
                                                   "unofficial co-production figures")],
    "jf17_landing_gear_life_bulletin": [outside("Main landing gear service life", "7,500 landings, up from 6,000")],
    "jf17_internal_fuel_capacity_note": [point("Airframe", JF, "internal_fuel_kg", 2310, "corrected methodology")],
    "rd93_thrust_output_revision": [point("Engine", "klimov_rd_93", "thrust_per_engine_kn", 86,
                                          "test-stand calibration revision")],
    "klj7a_air_to_ground_mode_note": [items("RadarSystem", "klj_7a", "modes", ["SAR ground mapping"],
                                            "mission-data software update")],
    "jf17_hmcs_integration_note": [new_sensor(JF, "JF-17 helmet-mounted cueing system", "HMD", "Testing",
                                              basis="ground-based compatibility testing")],
    "bmkz_reload_capacity_note_jf17": [point("DefensiveSystem", "def_bmkz", "cartridge_capacity", 60,
                                             "optional high-capacity configuration")],
    "sd10_production_rate_note": [point("Weapon", "weapon_sd10", "production_rate_per_month", 28,
                                        "regional digest, unverified")],
    "rd93_bleed_air_valve_fault_note": [band("Component", "cmp_rd93_bleed", "inspection_interval_hours", 950, 1050,
                                             1000, "current interval confirmed while evaluation continues")],
    "klj7a_tr_module_note": [band("Component", "cmp_klj7a_trm", "mtbf_hours", 6200, 6800, 6500,
                                  "line-replaceable unit returns")],
    "jf17_hmcs_display_processor_note": [new_component("Sensor", "JF-17 helmet-mounted cueing system",
                                                       "display processor", "ELECTRONICS",
                                                       {"acceptance_tolerance_pct": (-12, 0, 12)},
                                                       "prototype units, bench testing")],
    "kg600_power_amplifier_module_note": [band("Component", "cmp_kg600_amplifier", "mtbf_hours", 1100, 1300, 1200,
                                               "pod unit returns")],
    "sd10_control_fin_actuator_note": [band("Component", "cmp_sd10_actuator", "acceptance_tolerance_pct", -3.8, 4.4,
                                            basis="response-time variance, bench testing")],
    "pl5e_thermal_battery_advisory": [band("Component", "cmp_pl5e_battery", "shelf_life_years", 6.5, 7.5, 7,
                                           "accelerated-aging test data")],
    # ------------------------------------------------------------- Typhoon, second batch
    "typhoon_mtow_weight_revision_note": [band("Airframe", TY, "empty_weight_kg", 11100, 11250, 11180,
                                               "consolidated production modification weights")],
    "typhoon_delivery_schedule_update": [point("Program", TY, "production_rate_per_year", 26,
                                               "unofficial consortium figures")],
    "typhoon_landing_gear_brake_life_bulletin": [outside("Brake and wheel assembly life", "600 landings, up from 450")],
    "ej200_thrust_output_revision": [point("Engine", "eurojet_ej200", "thrust_per_engine_kn", 93,
                                           "test-stand calibration revision")],
    "pirate_irst_detection_range_claim": [band("Sensor", "sensor_pirate", "detection_range_km", 135, 160, 150,
                                               "sensor-class comparison")],
    "striker2_hmd_integration_note": [sensor_status(TY, "sensor_striker2", "Testing",
                                                    "program brief on an upgraded Striker II")],
    "captore_cooling_system_note": [outside("Array coolant temperature rise", "4 degC lower at high duty cycle")],
    "asraam_production_rate_note": [point("Weapon", "weapon_asraam", "production_rate_per_month", 32,
                                          "expanded rocket-motor capacity")],
    "ej200_turbine_blade_coating_wear_note": [band("Component", "cmp_ej200_blades", "inspection_interval_hours", 1000,
                                                   1100, 1050, "revised interval under evaluation")],
    "pirate_gimbal_assembly_note": [band("Component", "cmp_pirate_gimbal", "mtbf_hours", 2200, 2500, 2350,
                                         "installation fault returns")],
    "striker2_display_processor_note": [band("Component", "cmp_striker2_processor", "acceptance_tolerance_pct", -6, 8,
                                             basis="latency variance, bench testing")],
    "meteor_datalink_antenna_note_typhoon": [band("Component", "cmp_meteor_datalink", "acceptance_tolerance_pct",
                                                  -1.2, 1.6, basis="alignment variance, bench testing")],
    "asraam_wing_fin_actuator_note": [band("Component", "cmp_asraam_actuator", "mtbf_hours", 3500, 4000, 3800,
                                           "manufacturer test-range results")],
    "praetorian_power_supply_unit_note": [band("Component", "cmp_praetorian_psu", "mtbf_hours", 2000, 2300, 2150,
                                               "installation fault returns")],
    # ------------------------------------------------------------- Rafale, second batch
    "rafale_mtow_weight_revision_note": [band("Airframe", RF, "empty_weight_kg", 10450, 10600, 10520,
                                              "consolidated production modification weights")],
    "rafale_delivery_schedule_update": [point("Program", RF, "production_rate_per_year", 21,
                                              "unofficial trade-press figures")],
    "m88_2_afterburner_reliability_bulletin": [point("Engine", "snecma_m88_2", "thrust_per_engine_kn", 75,
                                                     "rating unchanged")],
    "osf_irst_detection_range_claim": [band("Sensor", "sensor_osf", "detection_range_km", 90, 105, 98,
                                            "sensor-class comparison")],
    "rbe2aa_air_to_ground_mode_note": [items("RadarSystem", "rbe2_aa", "modes", ["SAR ground mapping"],
                                             "mission-data software update")],
    "pdlng_targeting_pod_integration_note": [new_sensor(RF, "TALIOS targeting pod", "EO_TARGETING_POD", "Testing",
                                                        (70, 80, 90), "program brief")],
    "m88_2_fuel_pump_wear_notice": [band("Component", "cmp_m88_pump", "inspection_interval_hours", 1000, 1150, 1080,
                                         "current interval confirmed while evaluation continues")],
    "osf_cooling_system_note": [band("Component", "cmp_osf_cooling", "thermal_margin_c", 7, 8, 7.5,
                                     "high-ambient operation")],
    "rbe2aa_tr_module_note": [band("Component", "cmp_rbe2_trm", "mtbf_hours", 9000, 10500, 9800,
                                   "line-replaceable unit returns")],
    "mica_datalink_antenna_note": [band("Component", "cmp_mica_datalink", "acceptance_tolerance_pct", -1.7, 1.9,
                                        basis="alignment variance, bench testing")],
    "spectra_antenna_element_note": [band("Component", "cmp_spectra_antenna", "mtbf_hours", 3200, 3700, 3450,
                                          "installation fault returns")],
}


# Behaviour documents v1 never had: loadouts, integration status, operators,
# conflicts between sources, and variant ambiguity.
NEW_DOCS = [
    {"file": "f35a_internal_loadout_note", "applies": [F35], "system": "AIM-120C-7 AMRAAM",
     "doc_type": "Program Office Brief", "date": "2026-07-08", "source": "Joint Program Office Weapons Integration Brief, Rev. C",
     "title": "Internal Air-to-Air Loadout Expansion - F-35A Block 4",
     "body": "This brief reports completion of ground and flight testing for an internal weapons-bay "
             "configuration that carries six AIM-120C-7 AMRAAM missiles on the F-35A, up from the four-missile "
             "internal load fielded to date. The configuration replaces the inboard air-to-ground stations with "
             "dual-rail adapters. The brief states the configuration is cleared for operational use.",
     "claims": [carries(F35, "weapon_aim120c7", "Operational", 6, "flight-test clearance")]},
    {"file": "f16_aim260_integration_progress", "applies": [F16], "system": "AIM-260 JATM",
     "doc_type": "Program Delivery Update", "date": "2026-08-19", "source": "F-16 Block 70/72 Program Status Update, Rev. 4",
     "title": "AIM-260 JATM Integration Enters Flight Test on Block 70/72",
     "body": "Integration of the AIM-260 Joint Air Tactical Missile on F-16 Block 70/72 aircraft moved from "
             "planning into flight test this quarter. Two captive-carry sorties and one separation test are "
             "complete. The update gives a reported range of 190 to 210 km for the missile and a typical load "
             "of four rounds. Operational clearance is not expected before 2028.",
     "claims": [new_weapon(F16, "AIM-260 JATM", "AAM-BVR", "active radar homing, datalink-updated", 190, 210,
                           "Testing", 4, "program status update")]},
    {"file": "su35s_r37m_integration_note", "applies": [S35], "system": "R-37M",
     "doc_type": "Regional Air Power Assessment", "date": "2026-07-14", "source": "Regional Air Power Assessment Supplement 2026-C",
     "title": "R-37M Carriage on Su-35S Still in Trials",
     "body": "This supplement assesses that R-37M carriage on the Su-35S Flanker-E remains in integration "
             "testing at a single test regiment, and that front-line Su-35S units do not yet employ the "
             "missile. Earlier reference material lists the R-37M as operational on the type. The assessment "
             "rests on two open-source observations and carries moderate confidence.",
     "claims": [carries(S35, "weapon_r37m", "Testing", None, "two open-source observations")]},
    {"file": "j20_pl15_side_bay_loadout", "applies": [J20], "system": "PL-15",
     "doc_type": "Technical Assessment Report", "date": "2026-07-22", "source": "Regional Missile Systems Technical Assessment, Vol. 7",
     "title": "Six-Missile PL-15 Internal Load Assessed on Later J-20 Airframes",
     "body": "Imagery of later-production J-20 airframes shows a revised main weapons bay with six PL-15 "
             "missiles carried in a staggered arrangement, up from four. The assessment rates the observation "
             "as probable. Short-range PL-10 carriage in the side bays appears unchanged at two rounds.",
     "claims": [carries(J20, "weapon_pl15", "Operational", 6, "imagery, probable"),
                carries(J20, "weapon_pl10", "Operational", 2, "imagery, probable")]},
    {"file": "rafale_meteor_loadout_note", "applies": [RF], "system": "MBDA Meteor",
     "doc_type": "Fleet Modernization Report", "date": "2026-08-02", "source": "Armee de l'Air Fleet Modernization Report 2026, Annex B",
     "title": "Rafale F4 Air-Superiority Loadout with Four Meteor",
     "body": "Rafale F4-standard aircraft now fly a standard air-superiority configuration of four MBDA "
             "Meteor and two MICA missiles, replacing the two-Meteor configuration used since initial "
             "integration. The annex describes the four-Meteor load as the fleet standard for quick-reaction "
             "alert.",
     "claims": [carries(RF, "weapon_meteor", "Operational", 4, "fleet standard configuration")]},
    {"file": "typhoon_meteor_loadout_check", "applies": [TY], "system": "MBDA Meteor",
     "doc_type": "Program Office Brief", "date": "2026-06-26", "source": "Typhoon Weapons Integration Summary, Rev. 9",
     "title": "Typhoon Meteor Carriage - Configuration Summary",
     "body": "This summary confirms that Eurofighter Typhoon aircraft carry four MBDA Meteor missiles in the "
             "semi-recessed fuselage stations as the standard beyond-visual-range load, with two ASRAAM on the "
             "outboard pylons. Both weapons are in operational service.",
     "claims": [carries(TY, "weapon_meteor", "Operational", 4, "integration summary"),
                carries(TY, "weapon_asraam", "Operational", 2, "integration summary")]},
    {"file": "egypt_su35s_delivery_status", "applies": [S35], "system": None,
     "doc_type": "Open-Source Procurement Tracker Note", "date": "2026-07-30", "source": "Open-source defense procurement tracker, entry 2026-07-30",
     "title": "Egyptian Su-35S Order - Delivery Status Unclear",
     "body": "Several open-source trackers now list Egypt's Su-35S order as suspended, and no Su-35S airframe "
             "has been confirmed in Egyptian service by imagery. Earlier reporting placed 24 aircraft in "
             "Egyptian service from 2024. The tracker cannot reconcile the two accounts.",
     "claims": [attention("Is Egypt a current Su-35S operator, given that no delivered airframe is confirmed?",
                          [("Operators", S35), ("Country", "country_egypt")],
                          "Trackers list the Egyptian order as suspended and no airframe is confirmed in service. "
                          "Earlier reporting gave 24 aircraft in service since 2024.", "open-source trackers")]},
    {"file": "indonesia_rafale_deliveries", "applies": [RF], "system": None,
     "doc_type": "Program Delivery Update", "date": "2026-09-04", "source": "Dassault Aviation Export Delivery Update, Q3 2026",
     "title": "Indonesian Rafale F4 Deliveries Reach 18 Aircraft",
     "body": "Dassault Aviation reports that 18 Rafale F4 aircraft are now in Indonesian Air Force service, "
             "following deliveries of a second and third batch during 2026. Indonesia received its first "
             "aircraft in 2026. The remaining aircraft of the 42-aircraft order are scheduled through 2028.",
     "claims": [operator(RF, "country_indonesia", 18, 2026, "Rafale F4", "manufacturer delivery update")]},
    {"file": "poland_f35_deliveries", "applies": [F35], "system": None,
     "doc_type": "Program Delivery Update", "date": "2026-06-11", "source": "F-35 Foreign Military Sales Delivery Summary, June 2026",
     "title": "Polish F-35A Fleet Status",
     "body": "Poland operates 32 F-35A aircraft, with the first delivered in 2024 for training in the United "
             "States. The summary lists no change to the Polish order since the previous edition.",
     "claims": [operator(F35, "country_poland", 32, 2024, "F-35A", "delivery summary")]},
    {"file": "iran_su35s_deliveries", "applies": [S35], "system": None,
     "doc_type": "Regional Air Power Assessment", "date": "2026-08-27", "source": "Regional Air Power Assessment Supplement 2026-D",
     "title": "Iranian Su-35S - Delivered Versus Ordered",
     "body": "The supplement assesses that Iran has received 6 of the 24 Su-35S aircraft it ordered, all at a "
             "single base. Reference material that lists 24 Iranian Su-35S counts the order, not the delivered "
             "fleet. Confidence is moderate.",
     "claims": [attention("Does the Iranian Su-35S entry count aircraft ordered or aircraft delivered?",
                          [("Operators", S35), ("Country", "country_iran")],
                          "Iran has received 6 of the 24 Su-35S it ordered. The model's 24 may count the order.",
                          "regional assessment, moderate confidence")]},
    {"file": "azerbaijan_jf17_contract", "applies": [JF], "system": None,
     "doc_type": "Open-Source Procurement Tracker Note", "date": "2026-05-28", "source": "Open-source defense procurement tracker, entry 2026-05-28",
     "title": "Azerbaijan Signs for JF-17 Block 3",
     "body": "Azerbaijan signed a contract in 2025 for 40 JF-17 Block 3 aircraft, and the first aircraft "
             "entered Azerbaijani service in 2026 according to official statements from both governments. "
             "Azerbaijan has not operated the type before.",
     "claims": [new_operator(JF, "Azerbaijan", "Caucasus", 40, 2026, "JF-17 Block 3", "official statements")]},
    {"file": "su57_deliveries_tracker", "applies": [S57], "system": None,
     "doc_type": "Aviation OSINT Tracker Note", "date": "2026-08-15", "source": "Open-source aviation tracking community, post #5120",
     "title": "Su-57 Production Count from Serial Tracking",
     "body": "Serial-number tracking by an open-source community counts 28 production Su-57 Felon airframes "
             "delivered to date. The count excludes prototypes and test aircraft. A manufacturer bulletin "
             "earlier this year gave a higher figure; the tracker could not confirm the additional airframes.",
     "claims": [point("Program", S57, "units_produced", 28, "serial-number tracking")]},
    {"file": "f16_apg83_retrofit_note", "applies": [F16], "system": "AN/APG-83 SABR",
     "doc_type": "Program Modernization Brief", "date": "2026-07-03", "source": "Avionics Modernization Program Brief, Rev. 12",
     "title": "AN/APG-83 SABR Fielded on Block 70/72 and Retrofit Aircraft",
     "body": "Block 70/72 production aircraft and retrofitted F-16C airframes carry the AN/APG-83 Scalable "
             "Agile Beam Radar, an AESA radar that replaces the mechanically scanned AN/APG-68. The brief gives "
             "a detection range of 150 to 175 km against a 1 square metre target. The AN/APG-68 remains on "
             "unmodified airframes.",
     "claims": [new_radar(F16, "AN/APG-83 SABR", "AESA", (150, 160, 175), "program modernization brief")]},
    {"file": "su35se_algeria_variant_note", "applies": [S35], "system": None,
     "doc_type": "Regional Air Power Assessment", "date": "2026-06-19", "source": "Regional Air Power Assessment Supplement 2026-B",
     "title": "Algerian Flankers - Su-35S or Export Su-35SE?",
     "body": "The supplement notes that Algeria's 14 aircraft are reported in some sources as Su-35SE, an "
             "export standard with a downgraded Irbis-E radar and a different EW fit. Other sources list them "
             "as Su-35S. The supplement cannot tell which designation is correct.",
     "claims": [attention("Are the Algerian aircraft the Su-35S, or an export Su-35SE variant the model does not hold?",
                          [("Operators", S35), ("Country", "country_algeria")],
                          "Algeria's 14 aircraft appear in some sources as an export Su-35SE with a downgraded "
                          "radar. Other sources list them as Su-35S.", "conflicting open sources")]},
    {"file": "f22a_loadout_confirmation", "applies": [F22], "system": None,
     "doc_type": "Program Sustainment Note", "date": "2026-07-25", "source": "Air Combat Command Configuration Summary, Rev. 6",
     "title": "F-22A Standard Air-to-Air Configuration",
     "body": "The summary confirms the F-22A standard air-to-air load of six AIM-120C-7 AMRAAM in the main "
             "bays and two AIM-9X Sidewinder Block II in the side bays. Both weapons are in operational service "
             "on the type. No change to the configuration is planned.",
     "claims": [carries(F22, "weapon_aim120c7", "Operational", 6, "configuration summary"),
                carries(F22, "weapon_aim9x", "Operational", 2, "configuration summary")]},
    {"file": "jf17_pl15e_integration", "applies": [JF], "system": "PL-15",
     "doc_type": "Manufacturer Capability Brochure", "date": "2026-04-16", "source": "PAC Kamra JF-17 Block 3 Capability Brochure 2026",
     "title": "JF-17 Block 3 Cleared for PL-15E",
     "body": "The brochure states that JF-17 Block 3 aircraft are integrated with the PL-15E, the export "
             "version of the PL-15 long-range missile, with a typical load of two rounds. Integration flight "
             "testing finished in 2025.",
     "claims": [carries(JF, "weapon_pl15", "Integrated", 2, "manufacturer brochure")]},
    {"file": "turkey_typhoon_contract", "applies": [TY], "system": None,
     "doc_type": "Open-Source Procurement Tracker Note", "date": "2026-08-08", "source": "Open-source defense procurement tracker, entry 2026-08-08",
     "title": "Turkey Joins the Typhoon Operators",
     "body": "Turkey received its first Eurofighter Typhoon aircraft in 2026 under a contract for 20 aircraft "
             "signed in 2025. The first aircraft came from existing production slots. Turkey already operates "
             "the F-16 and has not operated the Typhoon before.",
     "claims": [operator(TY, "country_turkey", 20, 2026, "Typhoon", "procurement tracker")]},
]
