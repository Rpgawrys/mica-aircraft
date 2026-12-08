# -*- coding: utf-8 -*-
"""Explicit filename -> (aircraft list, parent system, part) linkage map.

Reconstructed from aircraft-kg-demo/ANSWER_KEY.md (the ground-truth mapping authored
alongside the original 180-document set). Used by build_augmented_evidence.py to inject
an explicit, unambiguous linkage sentence into every document - naming the aircraft (and
system/part chain) directly instead of requiring AutoGraph to infer it via a weapon name
lookup against the xlsx. This is the whole point of the Dod_KG_Aircraft rebuild: same
topics, same document count, deliberately obvious entity resolution instead of deliberately
hidden.

aircraft: list of exact Aircraft_Name strings as they appear in the xlsx.
system: the Weapon/DefensiveSystem/engine_model/radar_model name, or None for aircraft-tier docs.
part: the sub-component name, or None for aircraft/subcomponent-tier docs.
"""

F22 = "F-22A Raptor"
F35 = "F-35A Lightning II"
F16 = "F-16C Fighting Falcon"
SU57 = "Su-57 Felon"
SU35 = "Su-35S Flanker-E"
J20 = "J-20 Mighty Dragon"
JF17 = "JF-17 Block 3 Thunder"
TYPHOON = "Eurofighter Typhoon"
RAFALE = "Dassault Rafale"

LINKAGE = {
    # ---------------------------------------------------------------- F-22A Raptor
    "f22a_rcs_modeling_brief.pdf": ([F22], None, None),
    "f22a_sortie_radius_tracker_note.txt": ([F22], None, None),
    "aim9x_seeker_sensitivity_bulletin.pdf": ([F22, F35, F16], "AIM-9X Sidewinder Block II", None),
    "alr94_receiver_recalibration_note.txt": ([F22], "AN/ALR-94 / AN/ALE-52 Integrated EW Suite", None),
    "aim120c7_guidance_section_reliability_notice.pdf": ([F22, F35, F16], "AIM-120C-7 AMRAAM", "guidance computer"),
    "f22a_mtow_growth_note.pdf": ([F22], None, None),
    "f22a_internal_fuel_capacity_note.pdf": ([F22], None, None),
    "f22a_canopy_life_extension_bulletin.pdf": ([F22], None, None),
    "f22a_mission_computer_software_update_note.txt": ([F22], None, None),
    "f22a_unit_cost_revision_brief.pdf": ([F22], None, None),
    "f119_afterburner_reliability_bulletin.pdf": ([F22], "F119-PW-100 engine", None),
    "apg77_cooling_system_note.txt": ([F22], "AN/APG-77 radar", None),
    "aar56_missile_launch_detector_intro.txt": ([F22], "AN/AAR-56 Missile Launch Detector", None),
    "aim9x_captive_carry_qualification_note.pdf": ([F22, F35, F16], "AIM-9X Sidewinder Block II", None),
    "ale47_reload_capacity_note_f22.pdf": ([F22], "AN/ALE-47 CMDS", None),
    "ecs_cooling_capacity_upgrade_note.txt": ([F22], "Environmental Control System (ECS)", None),
    "f119_augmentor_nozzle_wear_notice.pdf": ([F22], "F119-PW-100 engine", "augmentor fuel nozzle"),
    "aim9x_thermal_battery_shelf_life_advisory.txt": ([F22, F35, F16], "AIM-9X Sidewinder Block II", "thermal battery"),
    "ale47_chaff_ejector_fault_note.pdf": ([F22], "AN/ALE-47 CMDS", "cartridge ejector mechanism"),
    "apg77_tr_module_attrition_study.pdf": ([F22], "AN/APG-77 radar", "transmit/receive module"),

    # ---------------------------------------------------------- F-35A Lightning II
    "f35a_rf_signature_modeling_study.pdf": ([F35], None, None),
    "f35a_combat_radius_tracker_note.txt": ([F35], None, None),
    "f35a_service_ceiling_program_brief.pdf": ([F35], None, None),
    "alq239_bandwidth_expansion_notice.pdf": ([F35], "AN/ALQ-239 Barracuda", None),
    "gbu39_glide_range_industry_note.txt": ([F35, F16], "GBU-39 Small Diameter Bomb", None),
    "aim9x_reaction_thruster_note.pdf": ([F22, F35, F16], "AIM-9X Sidewinder Block II", None),
    "alq239_processor_module_advisory.txt": ([F35], "AN/ALQ-239 Barracuda", "processor module"),
    "gbu31_fuze_timing_depot_report.pdf": ([F35, F16], "GBU-31 JDAM", "fuze"),
    "f35a_mtow_weight_revision_note.pdf": ([F35], None, None),
    "f35a_landing_gear_life_extension_program.pdf": ([F35], None, None),
    "f35a_production_rate_schedule_update.txt": ([F35], None, None),
    "f35a_corrosion_inspection_bulletin.pdf": ([F35], None, None),
    "f135_fuel_consumption_revision_note.txt": ([F35], "F135-PW-100 engine", None),
    "apg81_air_to_ground_mode_note.pdf": ([F35], "AN/APG-81 radar", None),
    "das_detection_range_claim.pdf": ([F35], "Distributed Aperture System (DAS)", None),
    "aim120c7_production_rate_note.txt": ([F22, F35, F16], "AIM-120C-7 AMRAAM", None),
    "ale47_chaff_flare_capacity_revision_f35a.pdf": ([F35], "AN/ALE-47 CMDS", None),
    "f135_bleed_air_valve_fault_note.pdf": ([F35], "F135-PW-100 engine", "bleed air valve"),
    "apg81_power_supply_unit_note.txt": ([F35], "AN/APG-81 radar", "power supply unit"),
    "das_sensor_gimbal_cooling_note.pdf": ([F35], "Distributed Aperture System (DAS)", "sensor gimbal"),

    # -------------------------------------------------------- F-16C Fighting Falcon
    "f16_block7072_aim260_brochure.pdf": ([F16], "AIM-260 JATM", None),
    "f16_block7072_combat_radius_tracker_note.txt": ([F16], None, None),
    "f16c_rcs_coating_trial_brief.pdf": ([F16], None, None),
    "alq184_power_output_bulletin.pdf": ([F16], "AN/ALQ-184", None),
    "aim9x_flare_rejection_software_note.txt": ([F22, F35, F16], "AIM-9X Sidewinder Block II", None),
    "alq184_twt_replacement_notice.pdf": ([F16], "AN/ALQ-184", "traveling-wave tube amplifier"),
    "aim120c7_rocket_motor_batch_note.txt": ([F22, F35, F16], "AIM-120C-7 AMRAAM", "rocket motor"),
    "f16c_avionics_modernization_note.pdf": ([F16], None, None),
    "f16c_landing_gear_brake_life_bulletin.pdf": ([F16], None, None),
    "f16c_wing_fatigue_life_study.txt": ([F16], None, None),
    "f16_block7072_delivery_schedule_update.pdf": ([F16], None, None),
    "f110_compressor_stall_rate_study.pdf": ([F16], "F110-GE-100 engine", None),
    "sniper_atp_detection_range_note.txt": ([F16], "AN/AAQ-33 Sniper Advanced Targeting Pod", None),
    "link16_terminal_integration_note.pdf": ([F16], "Link 16 datalink terminal", None),
    "gbu31_production_rate_note.txt": ([F35, F16], "GBU-31 JDAM", None),
    "ale47_reload_capacity_note_f16c.pdf": ([F16], "AN/ALE-47 CMDS", None),
    "f110_afterburner_nozzle_wear_notice.pdf": ([F16], "F110-GE-100 engine", "afterburner fuel nozzle"),
    "gbu39_fuze_arming_device_note.txt": ([F35, F16], "GBU-39 Small Diameter Bomb", "arming device"),
    "sniper_atp_gimbal_cooling_note.pdf": ([F16], "AN/AAQ-33 Sniper Advanced Targeting Pod", "sensor-head gimbal"),
    "aim9x_wing_fin_actuator_note.txt": ([F22, F35, F16], "AIM-9X Sidewinder Block II", "wing/fin actuator"),

    # ------------------------------------------------------------------- Su-57 Felon
    "su57_combat_radius_modeling_brief.pdf": ([SU57], None, None),
    "su57_max_speed_bulletin_ru.pdf": ([SU57], None, None),
    "l402_himalayas_bandwidth_note.txt": ([SU57], "L402 Himalayas", None),
    "su57_radar_upgrade_bulletin_ru.pdf": ([SU57], "Sh121 MIRES radar", None),
    "r37m_guidance_electronics_depot_notice.pdf": ([SU57, SU35], "R-37M", "guidance electronics module"),
    "r73_propellant_batch_note.txt": ([SU57, SU35], "R-73 (AA-11 Archer)", "rocket motor propellant"),
    "su57_mtow_weight_growth_note.pdf": ([SU57], None, None),
    "su57_internal_fuel_capacity_note.pdf": ([SU57], None, None),
    "su57_production_schedule_bulletin_ru.pdf": ([SU57], None, None),
    "su57_weapons_management_forum_note_ru.txt": ([SU57], None, None),
    "al41f1_afterburner_reliability_bulletin.pdf": ([SU57], "Saturn AL-41F1 engine", None),
    "ols51_40e_irst_detection_range_claim.pdf": ([SU57], "51-40E IRST/EO system", None),
    "app50_dispenser_capacity_note_ru.pdf": ([SU57, SU35], "APP-50 dispenser family", None),
    "kh38m_seeker_variant_note.txt": ([SU57], "Kh-38M", None),
    "r77_production_rate_note.txt": ([SU57, SU35], "R-77-1 (RVV-SD)", None),
    "al41f1_turbine_blade_coating_wear_note.pdf": ([SU57], "Saturn AL-41F1 engine", "first-stage turbine blades"),
    "ols51_40e_cooling_system_note.txt": ([SU57], "51-40E IRST/EO system", "sensor-head cooling"),
    "kh38m_datalink_antenna_note.pdf": ([SU57], "Kh-38M", "datalink antenna"),
    "r37m_control_fin_actuator_note_ru.pdf": ([SU57, SU35], "R-37M", "control-fin actuator unit"),
    "l402_himalayas_antenna_element_fault_note.txt": ([SU57], "L402 Himalayas", "antenna element"),

    # -------------------------------------------------------------- Su-35S Flanker-E
    "su35s_service_ceiling_modeling_brief.pdf": ([SU35], None, None),
    "su35s_radar_intercept_fragment_ru.pdf": ([SU35], "Irbis-E N035 radar", None),
    "khibiny_frequency_expansion_note.txt": ([SU35], "Khibiny-M (L175M)", None),
    "su35s_fuel_tank_forum_note_ru.txt": ([SU35], None, None),
    "khibiny_amplifier_module_bulletin.pdf": ([SU35], "Khibiny-M (L175M)", "traveling-wave amplifier module"),
    "r77_igniter_batch_depot_notice.pdf": ([SU57, SU35], "R-77-1 (RVV-SD)", "rocket motor igniter"),
    "su35s_rcs_maintenance_condition_study.pdf": ([SU35], None, None),
    "su35s_landing_gear_brake_life_bulletin.pdf": ([SU35], None, None),
    "su35s_delivery_schedule_bulletin_ru.pdf": ([SU35], None, None),
    "su35s_internal_fuel_capacity_note.pdf": ([SU35], None, None),
    "al41f1s_thrust_output_revision.pdf": ([SU35], "Saturn AL-41F1S engine", None),
    "ols35_irst_detection_range_claim.pdf": ([SU35], "OLS-35 IRST/EO system", None),
    "app50_dispenser_capacity_note_su35s_ru.pdf": ([SU35, SU57], "APP-50 dispenser family", None),
    "r73_environmental_qualification_note.txt": ([SU57, SU35], "R-73 (AA-11 Archer)", None),
    "r37m_production_rate_note_su35s.txt": ([SU57, SU35], "R-37M", None),
    "al41f1s_fuel_pump_wear_notice.pdf": ([SU35], "Saturn AL-41F1S engine", "high-pressure fuel pump"),
    "ols35_gimbal_fault_note.txt": ([SU35], "OLS-35 IRST/EO system", "gimbal drive"),
    "khibiny_cooling_unit_note_ru.pdf": ([SU35], "Khibiny-M (L175M)", "power-amplifier cooling unit"),
    "r77_control_fin_actuator_note.txt": ([SU57, SU35], "R-77-1 (RVV-SD)", "control-fin actuator"),
    "r37m_thermal_battery_advisory.pdf": ([SU57, SU35], "R-37M", "thermal battery"),

    # ------------------------------------------------------------- J-20 Mighty Dragon
    "j20_ew_suite_assessment.pdf": ([J20], "Type 8607 Integrated EW Suite", None),
    "j20_conformal_tank_tracker_note.txt": ([J20], None, None),
    "pl15_seeker_detection_range_report.pdf": ([J20], "PL-15", None),
    "type8607_frequency_coverage_note.txt": ([J20], "Type 8607 Integrated EW Suite", None),
    "pl10_rocket_motor_quality_note.txt": ([J20], "PL-10", "rocket motor"),
    "bmkz_power_supply_fault_note.txt": ([J20, JF17], "BM/KZ dispenser series", "power supply unit"),
    "j20_mtow_weight_revision_note.pdf": ([J20], None, None),
    "j20_production_rate_increase_note.txt": ([J20], None, None),
    "j20_internal_fuel_capacity_note.pdf": ([J20], None, None),
    "j20_pl21_new_weapon_claim.pdf": ([J20], "PL-21", None),
    "ws15_afterburner_reliability_bulletin.txt": ([J20], "WS-15 engine", None),
    "eots31_detection_range_claim.pdf": ([J20], "EOTS-31 electro-optical/IRST system", None),
    "type8607_cooling_requirement_note.txt": ([J20], "Type 8607 Integrated EW Suite", None),
    "pl15_production_rate_note.pdf": ([J20], "PL-15", None),
    "ws15_turbine_blade_coating_wear_note.pdf": ([J20], "WS-15 engine", "first-stage turbine blades"),
    "eots31_gimbal_assembly_note.txt": ([J20], "EOTS-31 electro-optical/IRST system", "gimbal drive"),
    "pl21_datalink_antenna_note.pdf": ([J20], "PL-21", "datalink antenna"),
    "bmkz_cartridge_ejector_note_j20.txt": ([J20, JF17], "BM/KZ dispenser series", "cartridge ejector mechanism"),
    "pl10_thermal_battery_advisory.pdf": ([J20], "PL-10", "thermal battery"),
    "type8607_processor_module_note.pdf": ([J20], "Type 8607 Integrated EW Suite", "processor module"),

    # --------------------------------------------------------- JF-17 Block 3 Thunder
    "jf17_argentina_procurement_tracker_note.txt": ([JF17], None, None),
    "jf17_rcs_modeling_brief.pdf": ([JF17], None, None),
    "kg600_power_output_bulletin.pdf": ([JF17], "KG600 jamming pod", None),
    "sd10_seeker_range_tracker_note.txt": ([JF17], "SD-10 (PL-12 export)", None),
    "pl5e_guidance_computer_depot_notice.pdf": ([JF17], "PL-5E II", "guidance computer"),
    "jf17_mtow_weight_revision_note.pdf": ([JF17], None, None),
    "jf17_block3_delivery_schedule_update.txt": ([JF17], None, None),
    "jf17_landing_gear_life_bulletin.pdf": ([JF17], None, None),
    "jf17_internal_fuel_capacity_note.pdf": ([JF17], None, None),
    "rd93_thrust_output_revision.txt": ([JF17], "Klimov RD-93 engine", None),
    "klj7a_air_to_ground_mode_note.pdf": ([JF17], "KLJ-7A radar", None),
    "jf17_hmcs_integration_note.txt": ([JF17], "helmet-mounted cueing system", None),
    "bmkz_reload_capacity_note_jf17.pdf": ([JF17, J20], "BM/KZ dispenser series", None),
    "sd10_production_rate_note.txt": ([JF17], "SD-10 (PL-12 export)", None),
    "rd93_bleed_air_valve_fault_note.pdf": ([JF17], "Klimov RD-93 engine", "bleed air valve"),
    "klj7a_tr_module_note.txt": ([JF17], "KLJ-7A radar", "transmit/receive module"),
    "jf17_hmcs_display_processor_note.pdf": ([JF17], "helmet-mounted cueing system", "display processor"),
    "kg600_power_amplifier_module_note.txt": ([JF17], "KG600 jamming pod", "power amplifier module"),
    "sd10_control_fin_actuator_note.pdf": ([JF17], "SD-10 (PL-12 export)", "control-fin actuator"),
    "pl5e_thermal_battery_advisory.txt": ([JF17], "PL-5E II", "thermal battery"),

    # ------------------------------------------------------------ Eurofighter Typhoon
    "typhoon_combat_radius_modeling_brief.pdf": ([TYPHOON], None, None),
    "typhoon_radar_upgrade_tracker_note.txt": ([TYPHOON], "Captor-E radar", None),
    "meteor_ramjet_range_bulletin_typhoon.pdf": ([TYPHOON, RAFALE], "MBDA Meteor", None),
    "praetorian_frequency_expansion_note.txt": ([TYPHOON], "Praetorian DASS", None),
    "asraam_seeker_cooling_depot_notice.pdf": ([TYPHOON], "MBDA ASRAAM", "seeker cooling system"),
    "praetorian_receiver_module_fault_note.txt": ([TYPHOON], "Praetorian DASS", "receiver module"),
    "typhoon_mtow_weight_revision_note.pdf": ([TYPHOON], None, None),
    "typhoon_delivery_schedule_update.txt": ([TYPHOON], None, None),
    "typhoon_landing_gear_brake_life_bulletin.pdf": ([TYPHOON], None, None),
    "ej200_thrust_output_revision.txt": ([TYPHOON], "Eurojet EJ200 engine", None),
    "pirate_irst_detection_range_claim.pdf": ([TYPHOON], "PIRATE IRST system", None),
    "striker2_hmd_integration_note.txt": ([TYPHOON], "Striker II helmet-mounted display", None),
    "captore_cooling_system_note.pdf": ([TYPHOON], "Captor-E radar", None),
    "asraam_production_rate_note.txt": ([TYPHOON], "MBDA ASRAAM", None),
    "ej200_turbine_blade_coating_wear_note.pdf": ([TYPHOON], "Eurojet EJ200 engine", "first-stage turbine blades"),
    "pirate_gimbal_assembly_note.txt": ([TYPHOON], "PIRATE IRST system", "gimbal drive"),
    "striker2_display_processor_note.pdf": ([TYPHOON], "Striker II helmet-mounted display", "display processor"),
    "meteor_datalink_antenna_note_typhoon.txt": ([TYPHOON, RAFALE], "MBDA Meteor", "datalink antenna"),
    "asraam_wing_fin_actuator_note.pdf": ([TYPHOON], "MBDA ASRAAM", "wing/fin actuator"),
    "praetorian_power_supply_unit_note.txt": ([TYPHOON], "Praetorian DASS", "power supply unit"),

    # ---------------------------------------------------------------- Dassault Rafale
    "rafale_f4_combat_radius_report.pdf": ([RAFALE], None, None),
    "rafale_rcs_tracker_note.txt": ([RAFALE], None, None),
    "rafale_service_ceiling_modeling_brief.pdf": ([RAFALE], None, None),
    "spectra_frequency_expansion_bulletin.pdf": ([RAFALE], "SPECTRA", None),
    "mica_dual_seeker_industry_note.txt": ([RAFALE], "MBDA MICA", None),
    "meteor_ramjet_range_bulletin_rafale.pdf": ([TYPHOON, RAFALE], "MBDA Meteor", None),
    "mica_guidance_computer_depot_notice.pdf": ([RAFALE], "MBDA MICA", "guidance computer"),
    "spectra_amplifier_module_fault_note.txt": ([RAFALE], "SPECTRA", "power amplifier module"),
    "meteor_rocket_motor_batch_note.txt": ([TYPHOON, RAFALE], "MBDA Meteor", "rocket motor"),
    "rafale_mtow_weight_revision_note.pdf": ([RAFALE], None, None),
    "rafale_delivery_schedule_update.txt": ([RAFALE], None, None),
    "m88_2_afterburner_reliability_bulletin.pdf": ([RAFALE], "Snecma M88-2 engine", None),
    "osf_irst_detection_range_claim.pdf": ([RAFALE], "OSF (Optronique Secteur Frontal)", None),
    "rbe2aa_air_to_ground_mode_note.txt": ([RAFALE], "RBE2 AA radar", None),
    "pdlng_targeting_pod_integration_note.pdf": ([RAFALE], "upgraded targeting pod", None),
    "m88_2_fuel_pump_wear_notice.txt": ([RAFALE], "Snecma M88-2 engine", "high-pressure fuel pump"),
    "osf_cooling_system_note.pdf": ([RAFALE], "OSF (Optronique Secteur Frontal)", "sensor-head cooling"),
    "rbe2aa_tr_module_note.txt": ([RAFALE], "RBE2 AA radar", "transmit/receive module"),
    "mica_datalink_antenna_note.pdf": ([RAFALE], "MBDA MICA", "datalink antenna"),
    "spectra_antenna_element_note.txt": ([RAFALE], "SPECTRA", "antenna element"),
}
