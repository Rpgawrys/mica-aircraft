# -*- coding: utf-8 -*-
"""Full-length rewrites of the 20 Su-35S Flanker-E evidence documents.

WHY: the originals were a title + one 49-89 word paragraph. Fine for testing entity
resolution, unconvincing the moment anyone opens one on screen during a demo.

HARD CONSTRAINT: every document's load-bearing claim - and its exact hedging level -
is preserved verbatim in substance. A source that said "alleged / not corroborated"
still says exactly that; a source that stated a program plainly still states it
plainly. Everything added is supporting detail (reference blocks, sample populations,
disposition, distribution), never a new claim and never a resolved hedge. This keeps
the yes / no / unresolved behaviour of the demo questions identical.

Entity linkage is strengthened, not weakened: the aircraft, parent system, and part
are each named explicitly in an APPLICABILITY block as well as in the body.

Block format consumed by render_su35s.py:
  ("title", str) ("meta", [(k, v)]) ("h", str) ("p", str)
  ("bullets", [str]) ("kv", [(k, v)]) ("quote", str) ("sig", str)
"""

FOOTER = ("SYNTHETIC DEMONSTRATION DATA — generated for knowledge-graph evaluation. "
          "Not derived from actual reporting and not representative of any real system.")

DOCS = {}

# ---------------------------------------------------------------- 1
DOCS["su35s_service_ceiling_modeling_brief.pdf"] = [
    ("title", "Service Ceiling Reassessment Under Representative Combat Loadout"),
    ("meta", [("Brief", "APAG-2026-014"), ("Date", "2026-01-19"),
              ("Prepared by", "Aerospace Performance Analysis Group"),
              ("Subject platform", "Su-35S Flanker-E (Sukhoi, 4++ generation)"),
              ("Distribution", "Analytic staff; performance modelling working group")]),
    ("h", "1. OBJECTIVE"),
    ("p", "To reassess the sustained-flight service ceiling of the Su-35S Flanker-E "
          "under a representative air-to-air combat loadout, and to compare that figure "
          "against the clean-configuration value commonly cited in open reference "
          "material."),
    ("h", "2. METHOD"),
    ("p", "A generic twin-engine aerodynamic model was configured to published Su-35S "
          "planform, empty weight, and thrust figures. Sustained ceiling was solved as "
          "the altitude at which available thrust equals drag in level 1-g flight at "
          "best-climb Mach, with loadout drag increments applied for a notional four "
          "beyond-visual-range and two short-range missile fit plus wingtip stores."),
    ("bullets", [
        "Loadout drag increments derived from generic store-carriage coefficients, not "
        "platform-specific wind-tunnel data.",
        "Engine performance modelled from published static thrust with a standard "
        "altitude lapse schedule.",
        "Atmospheric conditions per International Standard Atmosphere; no allowance for "
        "off-standard day performance.",
    ]),
    ("h", "3. RESULT"),
    ("p", "Modelled sustained service ceiling under the representative combat loadout "
          "falls modestly below the commonly cited clean-configuration value for the "
          "type. The delta is consistent in sign and approximate magnitude across the "
          "loadout variations examined."),
    ("h", "4. LIMITATIONS"),
    ("p", "This modelling rests on generic aerodynamic assumptions rather than "
          "platform-specific flight-test data. The absolute figures should therefore be "
          "treated as indicative of the direction and rough scale of the loadout "
          "penalty, not as a validated replacement for the published ceiling. Any use "
          "in planning products should carry that qualification."),
    ("h", "5. APPLICABILITY"),
    ("kv", [("Platform", "Su-35S Flanker-E"),
            ("Parameter assessed", "Service ceiling (sustained, 1-g level flight)"),
            ("Confidence", "Low-to-moderate; model-derived, not measured")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 2 (Russian)
DOCS["su35s_radar_intercept_fragment_ru.pdf"] = [
    ("title", "Фрагмент перехваченного радиообмена технического персонала "
              "(Су-35С / Su-35S Flanker-E)"),
    ("meta", [("Отчёт", "SIGINT Collection 2026-06-30"),
              ("Дата перехвата", "2026-06-30"),
              ("Длительность записи", "около 4 минут 20 секунд"),
              ("Качество записи", "среднее; отдельные участки неразборчивы"),
              ("Число говорящих", "не менее трёх (обозначены Г-1, Г-2, Г-3)")]),
    ("h", "1. ОБСТОЯТЕЛЬСТВА ПЕРЕХВАТА"),
    ("p", "Перехвачен фрагмент служебного радиообмена между техническим персоналом на "
          "аэродроме базирования. Обмен носит рутинный характер и касается регламентных "
          "работ на нескольких истребителях Су-35С (Su-35S Flanker-E). Полная запись "
          "содержит значительные пропуски; ниже приведены только те участки, где "
          "содержание восстановлено с приемлемой уверенностью."),
    ("h", "2. ВЫДЕРЖКА ИЗ РАСШИФРОВКИ"),
    ("quote", "Г-1: ...на этих машинах уже не Irbis-E N035, там Irbis-E2 стоит.\n"
              "Г-2: С какого борта начали?\n"
              "Г-1: [неразборчиво] с новых, которые с завода пришли.\n"
              "Г-2: По дальности разница есть?\n"
              "Г-1: Говорят, заметно дальше берёт по воздушным целям. Сам я "
              "формуляры не смотрел.\n"
              "Г-3: [неразборчиво, около 8 секунд]\n"
              "Г-1: ...по документации потом уточним."),
    ("h", "3. СОДЕРЖАНИЕ СООБЩЕНИЯ"),
    ("p", "Говорящий Г-1 утверждает, что на нескольких истребителях Су-35С установлена "
          "радиолокационная станция Irbis-E2 — по его словам, модернизированная версия "
          "штатной станции Irbis-E N035. Указано, что дальность обнаружения воздушных "
          "целей заметно увеличилась по сравнению с базовой версией станции."),
    ("h", "4. ОЦЕНКА ДОСТОВЕРНОСТИ"),
    ("p", "Источник — фрагмент радиообмена; окончательная достоверность информации не "
          "установлена. Следует учитывать, что говорящий сам оговаривается, что не "
          "изучал формуляры и передаёт сведения со слов третьих лиц. Обозначение "
          "«Irbis-E2» в других материалах не подтверждено. Данный фрагмент не может "
          "служить основанием для изменения учётных данных по типу станции."),
    ("h", "5. ПРИВЯЗКА"),
    ("kv", [("Платформа", "Су-35С / Su-35S Flanker-E"),
            ("Штатная станция по учёту", "Irbis-E N035 (ПФАР / PESA)"),
            ("Заявленная станция", "Irbis-E2 (не подтверждено)"),
            ("Статус", "Требует дополнительной проверки")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 3
DOCS["khibiny_frequency_expansion_note.txt"] = [
    ("title", "Frequency coverage expansion reported for Khibiny-M jamming pod"),
    ("meta", [("Publication", "Electronic Warfare Industry Digest, Issue 121"),
              ("Section", "Programmes & Fielding"),
              ("Date", "2026-05-18"),
              ("Word count", "Trade note")]),
    ("h", "REPORTED DEVELOPMENT"),
    ("p", "Industry sources describe a claimed frequency-coverage expansion for the "
          "Khibiny-M (L175M) wingtip jamming pod carried by the Su-35S Flanker-E, "
          "intended to address newly fielded Western fire-control radar bands. The "
          "expansion is characterised by those sources as a receiver and technique-"
          "generator update rather than a change to the pod's transmit hardware or its "
          "external dimensions."),
    ("h", "WHAT WOULD FOLLOW IF ACCURATE"),
    ("p", "A coverage expansion of the kind described would principally affect the "
          "pod's utility against newer airborne fire-control emitters, rather than its "
          "effectiveness against the surface-based threat set it was originally fielded "
          "against. It would not, on the account given, alter the pod's carriage "
          "arrangement or its compatibility with existing Su-35S wingtip stations."),
    ("h", "SOURCING AND CAVEATS"),
    ("p", "The claim originates from a single industry-adjacent newsletter and has not "
          "been independently corroborated. No manufacturer statement, programme "
          "announcement, or test documentation supporting the claim has been located. "
          "Attempts to obtain confirmation through a second industry channel were "
          "unsuccessful prior to publication."),
    ("p", "Readers are cautioned that claims of this type circulate periodically in "
          "trade coverage of the Khibiny family and have in past instances not been "
          "borne out. This note records the claim; it does not endorse it."),
    ("h", "SUBJECT SYSTEM"),
    ("kv", [("System", "Khibiny-M (L175M) — wingtip electronic warfare pod"),
            ("Carried by", "Su-35S Flanker-E"),
            ("Claim status", "Single source, uncorroborated")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 4
DOCS["su35s_fuel_tank_forum_note.txt"] = [
    ("title", "New external fuel tank configuration observed on Su-35S Flanker-E"),
    ("meta", [("Forum", "Specialized aviation tracking community"),
              ("Thread", "Flanker-family external stores — sightings thread"),
              ("Post", "#2216"), ("Date", "2026-04-14"),
              ("Verification status", "Unverified — visual observation only")]),
    ("h", "ORIGINAL POST"),
    ("p", "A contributor reported observing Su-35S Flanker-E fighters fitted with "
          "additional external fuel tanks of increased volume, which the poster "
          "suggested may indicate an increase in combat radius beyond previously "
          "published figures. The observation was described as made from a public "
          "vantage point during a period of visible flight activity, across what the "
          "poster believed to be three separate airframes on two occasions."),
    ("p", "The poster noted that the tanks appeared longer than the pattern they were "
          "accustomed to seeing on the type, and that they were carried on inboard "
          "stations. No photographs of sufficient resolution to confirm dimensions were "
          "provided with the original post."),
    ("h", "THREAD REPLIES"),
    ("bullets", [
        "One respondent noted that apparent tank length is easily misjudged at "
        "distance and from off-axis viewing angles, and asked for a comparison shot "
        "against a known reference.",
        "A second respondent observed that a tank fit alone would not establish a "
        "combat-radius figure, since radius depends on profile, reserves, and stores "
        "drag rather than fuel volume in isolation.",
        "The original poster acknowledged both points and did not press the "
        "combat-radius inference further.",
    ]),
    ("h", "ARCHIVIST NOTE"),
    ("p", "The information is unconfirmed by official sources and is based solely on "
          "visual observation. It is retained in the thread archive because the "
          "reported configuration would be worth confirming if better imagery becomes "
          "available, not because the observation is considered established. The "
          "combat-radius implication is the poster's own inference and is not supported "
          "by any measurement in the thread."),
    ("h", "SUBJECT"),
    ("kv", [("Platform", "Su-35S Flanker-E"),
            ("Observed item", "External fuel tanks, reportedly increased volume"),
            ("Claim status", "Unconfirmed, single observer, no usable imagery")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 5  (the clean YES)
DOCS["khibiny_amplifier_module_bulletin.pdf"] = [
    ("title", "Traveling-Wave Amplifier Module Replacement — Khibiny-M Pod Inventory"),
    ("meta", [("Bulletin", "Electronic Warfare Systems Bulletin 2026-16"),
              ("Date", "2026-03-12"),
              ("Category", "Scheduled replacement — depot level"),
              ("Supersedes", "None"),
              ("Compliance", "Rolled into standard depot maintenance cycles")]),
    ("h", "1. PURPOSE"),
    ("p", "This bulletin describes a scheduled replacement program for the "
          "traveling-wave amplifier module used within Khibiny-M (L175M) jamming pods, "
          "following identification of gradual output degradation in units exceeding a "
          "defined service-hour threshold."),
    ("h", "2. BACKGROUND"),
    ("p", "Routine output verification of pods returned for scheduled maintenance "
          "identified a consistent downward trend in measured transmit output on units "
          "with high accumulated service hours. The trend was gradual rather than "
          "abrupt, and was not associated with any single fault indication reportable "
          "by the pod's own built-in test. Because the degradation develops slowly and "
          "remains within the pod's self-test tolerance for an extended period, it is "
          "not reliably detected at unit level."),
    ("p", "Bench characterisation of returned modules attributed the trend to normal "
          "cumulative wear of the traveling-wave amplifier module rather than to any "
          "manufacturing defect, handling error, or installation practice. No safety-of-"
          "flight concern is associated with the condition."),
    ("h", "3. AFFECTED UNITS"),
    ("kv", [("Item", "Traveling-wave amplifier module"),
            ("Next higher assembly", "Khibiny-M (L175M) jamming pod"),
            ("Installed on", "Su-35S Flanker-E"),
            ("Selection basis", "Accumulated service hours above defined threshold"),
            ("Lot restriction", "None — condition is wear-related, not lot-related")]),
    ("h", "4. ACTION"),
    ("p", "Replacement is being rolled into standard depot maintenance cycles. Pods "
          "presenting for scheduled maintenance are to have accumulated service hours "
          "on the amplifier module verified against the threshold, and the module "
          "replaced where the threshold is met or exceeded. Pods below the threshold "
          "require no action beyond normal output verification."),
    ("bullets", [
        "No unscheduled recall, grounding, or out-of-cycle induction is directed.",
        "Replaced modules are to be returned for continued trend characterisation.",
        "Output verification results are to be recorded against the pod serial to "
        "extend the wear dataset.",
    ]),
    ("h", "5. LOGISTICS"),
    ("p", "Replacement modules are being supplied through the established spares "
          "channel. Depot planners should expect module demand to track the population "
          "of high-service-hour pods rather than the total pod inventory."),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 6
DOCS["r77_igniter_batch_depot_notice.pdf"] = [
    ("title", "Rocket Motor Igniter Batch Flagged — R-77-1 Inventory"),
    ("meta", [("Notice", "Munitions Depot Quality Notice DQ-2026-0299"),
              ("Date", "2026-02-04"),
              ("Inspection authority", "Munitions depot quality function"),
              ("Disposition", "Expanded sampling directed; no restriction imposed")]),
    ("h", "1. SCOPE"),
    ("p", "A scheduled acceptance inspection was conducted on rocket motor igniters "
          "drawn from R-77-1 (RVV-SD) missile inventory. This notice records the "
          "finding, the assessment applied to it, and the resulting disposition."),
    ("h", "2. SAMPLE"),
    ("kv", [("Item inspected", "Rocket motor igniter"),
            ("Next higher assembly", "R-77-1 (RVV-SD) beyond-visual-range missile"),
            ("Carried by", "Su-35S Flanker-E and Su-57 Felon"),
            ("Sampling basis", "Single production batch, routine acceptance draw"),
            ("Test method", "Bench acceptance firing sequence")]),
    ("h", "3. FINDING"),
    ("p", "A minor ignition-delay variance was observed during bench acceptance "
          "testing. The variance appeared in a subset of the sampled igniters and did "
          "not present uniformly across the batch. Measured delay values fell within "
          "historically observed tolerance ranges for the item."),
    ("h", "4. ASSESSMENT"),
    ("p", "The observed variance is within the range recorded for prior production "
          "batches of the same item and is not assessed as indicating a departure from "
          "established manufacturing practice. No in-service incident has been linked "
          "to the flagged batch. The finding is recorded for trend purposes rather than "
          "as a defect determination."),
    ("h", "5. DISPOSITION"),
    ("bullets", [
        "The flagged batch is retained in inventory without restriction.",
        "Expanded sampling of the same batch is directed to confirm the variance "
        "distribution.",
        "Batch identity is to be carried forward in the trend record so that any "
        "recurrence in later batches can be correlated.",
        "No notification to operating units is required at this time.",
    ]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 7
DOCS["su35s_rcs_maintenance_condition_study.pdf"] = [
    ("title", "Maintenance-Condition RCS Sensitivity Study"),
    ("meta", [("Study", "ASAG-2026-031"), ("Date", "2026-06-11"),
              ("Prepared by", "Aerospace Signature Analysis Group"),
              ("Subject platform", "Su-35S Flanker-E"),
              ("Classification of estimate", "Model-derived sensitivity analysis")]),
    ("h", "1. OBJECTIVE"),
    ("p", "To model the sensitivity of frontal-aspect radar cross-section to "
          "accumulated coating wear and panel-seam degradation on the Su-35S Flanker-E, "
          "and to express the result as an operational band rather than a single "
          "figure."),
    ("h", "2. APPROACH"),
    ("p", "A physical-optics treatment of the airframe was run across a range of "
          "assumed surface conditions, from newly-delivered finish through progressive "
          "coating erosion and panel-seam gapping representative of extended field "
          "service. Each condition was evaluated at frontal aspect across the band of "
          "interest and aggregated into a distribution."),
    ("bullets", [
        "Degradation states are parametric assumptions, not measurements taken from "
        "in-service airframes.",
        "No access to fleet inspection records or coating-condition surveys was "
        "available to the study team.",
        "Aspect coverage is limited to the frontal sector; no all-aspect claim is made.",
    ]),
    ("h", "3. RESULT"),
    ("p", "The modelling estimates a modestly wider operational RCS band than the "
          "figure typically cited for a newly-produced airframe, with the upper portion "
          "of the band driven by the more advanced coating-wear states. The lower bound "
          "remains consistent with the commonly cited new-production value."),
    ("h", "4. LIMITATIONS"),
    ("p", "The analysis relies on generic degradation assumptions rather than "
          "fleet-specific inspection data. It should be read as an indication that "
          "maintenance condition is a material driver of operational signature for this "
          "airframe, not as a revised signature figure. Substituting the modelled band "
          "for the baseline value in any product would overstate what this study "
          "supports."),
    ("h", "5. APPLICABILITY"),
    ("kv", [("Platform", "Su-35S Flanker-E"),
            ("Parameter assessed", "Frontal-aspect radar cross-section"),
            ("Basis", "Parametric model, generic degradation states"),
            ("Confidence", "Low; sensitivity analysis only")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 8
DOCS["su35s_landing_gear_brake_life_bulletin.pdf"] = [
    ("title", "Brake and Wheel Assembly Service-Life Revision"),
    ("meta", [("Bulletin", "Airframe Sustainment Bulletin AS-2026-037"),
              ("Date", "2026-02-16"),
              ("Category", "Service-life revision — extension"),
              ("Applicability", "Su-35S Flanker-E, all in-service airframes"),
              ("Compliance", "Effective at next scheduled inspection")]),
    ("h", "1. PURPOSE"),
    ("p", "This bulletin documents a revised brake and wheel-assembly service-life "
          "interval for the Su-35S Flanker-E, based on accumulated fleet wear data."),
    ("h", "2. BASIS FOR REVISION"),
    ("p", "The original interval was set conservatively at type introduction, in the "
          "absence of fleet wear history. Accumulated data now available from returned "
          "assemblies shows measured wear consistently below the rate the original "
          "interval assumed, for airframes whose operating history is dominated by "
          "long-runway basing."),
    ("p", "Analysis of the returned population indicates the dominant wear driver is "
          "the number of high-energy stops rather than total landings, which accounts "
          "for the difference between basing profiles."),
    ("h", "3. REVISED INTERVAL"),
    ("p", "The interval is extended for airframes operating primarily from long-runway "
          "bases relative to the original conservative estimate. Airframes with an "
          "operating history including a significant proportion of short-field or "
          "high-energy-stop operations remain on the original interval."),
    ("bullets", [
        "Eligibility is determined from the individual airframe's recorded operating "
        "history, not from unit assignment.",
        "Assemblies already beyond the original interval at the time of this bulletin "
        "are to be inspected before the extension is applied.",
        "The extension applies to the brake and wheel assembly only; no other landing "
        "gear interval is affected.",
    ]),
    ("h", "4. APPLICABILITY"),
    ("kv", [("Platform", "Su-35S Flanker-E"),
            ("Assembly", "Main landing gear brake and wheel assembly"),
            ("Change", "Service-life interval extended, conditional on basing profile")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 9
DOCS["su35s_delivery_schedule_bulletin.pdf"] = [
    ("title", "Delivery Schedule Adjustment — Su-35S Flanker-E Production"),
    ("meta", [("Bulletin", "Manufacturer Production Bulletin, No. 2026-12"),
              ("Date", "2026-03-27"),
              ("Subject", "Su-35S Flanker-E (generation 4++) delivery schedule"),
              ("Effect on annual volume", "Not significantly changed")]),
    ("h", "1. SUMMARY"),
    ("p", "The delivery schedule for Su-35S Flanker-E fighters has been adjusted due to "
          "reallocation of production capacity across several aircraft types. The "
          "overall annual delivery volume has not significantly changed."),
    ("h", "2. NATURE OF THE ADJUSTMENT"),
    ("p", "The adjustment redistributes deliveries within the production year rather "
          "than altering the total. Individual lot completion dates shift, with earlier "
          "lots moving later and later lots moving correspondingly earlier as capacity "
          "is rebalanced between types sharing the same final-assembly resources."),
    ("bullets", [
        "No change to the total number of airframes scheduled for delivery in the "
        "production year.",
        "No change to the airframe configuration or standard being delivered.",
        "Reallocation is between aircraft types at the same facility; it is not a "
        "supplier-driven interruption.",
    ]),
    ("h", "3. WHAT THIS BULLETIN DOES NOT ADDRESS"),
    ("p", "This bulletin addresses delivery sequencing only. It makes no statement "
          "about production capacity limits, component availability, or any technical "
          "issue affecting the type. Readers should not infer a constraint on the type "
          "from a schedule reallocation of this kind."),
    ("h", "4. APPLICABILITY"),
    ("kv", [("Platform", "Su-35S Flanker-E"),
            ("Item", "Serial production delivery schedule"),
            ("Annual volume", "Substantially unchanged")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 10
DOCS["su35s_internal_fuel_capacity_note.pdf"] = [
    ("title", "Internal Fuel Capacity Figure Correction"),
    ("meta", [("Notice", "Fleet Technical Data Correction TDC-2026-118"),
              ("Date", "2026-05-01"),
              ("Type", "Administrative correction — reference data"),
              ("Applicability", "Su-35S Flanker-E reference documentation")]),
    ("h", "1. PURPOSE"),
    ("p", "This notice corrects a minor discrepancy in previously published internal "
          "fuel capacity figures for the Su-35S Flanker-E."),
    ("h", "2. NATURE OF THE DISCREPANCY"),
    ("p", "Two reference sources in circulation quote internal fuel capacity figures "
          "that differ slightly. The difference is attributed to a measurement-"
          "methodology difference between those sources rather than to any hardware "
          "change, modification, or configuration difference between airframes."),
    ("p", "Specifically, the sources differ in whether unusable and system-retained "
          "fuel is counted within the stated internal capacity. Neither figure is "
          "incorrect within its own convention; the discrepancy arises from the two "
          "conventions being quoted interchangeably."),
    ("h", "3. CORRECTION"),
    ("bullets", [
        "A single convention is adopted going forward for all fleet reference "
        "documentation, and the figure is restated accordingly.",
        "The correction is administrative. No airframe has been modified and no "
        "capability figure changes as a result.",
        "Derived figures that depend on internal fuel — range and endurance "
        "calculations — are unaffected, as those were computed from usable fuel "
        "throughout.",
    ]),
    ("h", "4. APPLICABILITY"),
    ("kv", [("Platform", "Su-35S Flanker-E"),
            ("Parameter", "Internal fuel capacity"),
            ("Change type", "Documentation convention, not hardware")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 11
DOCS["al41f1s_thrust_output_revision.pdf"] = [
    ("title", "AL-41F1S — Maximum Afterburner Thrust Calibration Revision"),
    ("meta", [("Bulletin", "Propulsion Systems Bulletin 2026-29"),
              ("Date", "2026-01-17"),
              ("Engine", "Saturn AL-41F1S"),
              ("Installed on", "Su-35S Flanker-E"),
              ("Change type", "Measurement refinement — not a performance change")]),
    ("h", "1. PURPOSE"),
    ("p", "This bulletin describes a modest maximum-afterburner thrust revision for the "
          "Saturn AL-41F1S engine following updated test-stand calibration procedures."),
    ("h", "2. BASIS"),
    ("p", "Test-stand instrumentation and correction procedures were reviewed and "
          "updated to current practice. The revised procedure applies corrected inlet "
          "and ambient compensation, producing a slightly different reported figure for "
          "the same physical engine performance."),
    ("h", "3. IMPORTANT QUALIFICATION"),
    ("p", "The revision reflects measurement refinement rather than a hardware or "
          "software performance change. No engine has been modified. An engine tested "
          "under the previous procedure and the revised procedure delivers identical "
          "thrust; only the reported figure differs."),
    ("bullets", [
        "No change to engine hardware, control software, or operating limits.",
        "No change to installed aircraft performance.",
        "Previously published figures are not erroneous under the procedure in force "
        "when they were generated.",
    ]),
    ("h", "4. ACTION"),
    ("p", "Reference documentation quoting maximum afterburner thrust for this engine "
          "should be updated to the revised figure, with a note recording that the "
          "change is calibration-derived. No fleet action is required."),
    ("h", "5. APPLICABILITY"),
    ("kv", [("Engine", "Saturn AL-41F1S"),
            ("Installed on", "Su-35S Flanker-E"),
            ("Parameter", "Maximum afterburner thrust (reported)")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 12
DOCS["ols35_irst_detection_range_claim.pdf"] = [
    ("title", "OLS-35 IRST — Detection Range Assessment"),
    ("meta", [("Report", "Regional Sensor Systems Technical Assessment, Vol. 6"),
              ("Date", "2026-03-21"),
              ("Subject system", "OLS-35 electro-optical / infrared search-and-track"),
              ("Carried by", "Su-35S Flanker-E"),
              ("Basis", "Comparative sensor-class analysis")]),
    ("h", "1. OBJECTIVE"),
    ("p", "To estimate the passive infrared detection range of the OLS-35 electro-"
          "optical/infrared search-and-track system carried by the Su-35S Flanker-E, "
          "against a representative afterburning target signature."),
    ("h", "2. METHOD"),
    ("p", "In the absence of measured performance data, the estimate was derived by "
          "comparison against sensor classes of broadly similar aperture, detector "
          "generation, and spectral band. A representative afterburning target "
          "signature was assumed, and detection range scaled from the comparison set."),
    ("bullets", [
        "Aperture and detector generation inferred from published imagery and general "
        "descriptions, not from specification data.",
        "Atmospheric transmission modelled for clear-air conditions; no degraded-"
        "weather case evaluated.",
        "Target signature is a generic afterburning fighter, not a specific type.",
    ]),
    ("h", "3. ESTIMATE"),
    ("p", "The analysis yields a detection-range estimate against the representative "
          "afterburning target. Non-afterburning detection range would be materially "
          "shorter, and the estimate should not be applied to that case."),
    ("h", "4. CONFIDENCE"),
    ("p", "Substantial uncertainty applies to the estimate. It rests on comparative "
          "sensor-class analysis rather than direct measurement, and the dominant "
          "uncertainty terms — actual detector performance and true target signature — "
          "are both unmeasured. The figure is suitable for order-of-magnitude framing "
          "only and should carry that qualification wherever it is cited."),
    ("h", "5. APPLICABILITY"),
    ("kv", [("System", "OLS-35 IRST/EO"), ("Carried by", "Su-35S Flanker-E"),
            ("Parameter", "Passive IR detection range, afterburning target"),
            ("Confidence", "Low; comparative estimate")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 13
DOCS["app50_dispenser_capacity_note_su35s.pdf"] = [
    ("title", "Increased Cartridge Capacity Option — APP-50 Dispenser "
              "(Su-35S Flanker-E)"),
    ("meta", [("Note", "Maintenance Technical Note, Iss. 2026-14"),
              ("Date", "2026-04-30"),
              ("System", "APP-50 passive countermeasure dispenser family"),
              ("Installed on", "Su-35S Flanker-E"),
              ("Type", "Configuration option — no hardware modification")]),
    ("h", "1. PURPOSE"),
    ("p", "To record that APP-50 passive countermeasure dispenser cartridges installed "
          "on the Su-35S Flanker-E can be configured with increased capacity under "
          "certain external-stores configurations, extending the duration self-"
          "protection countermeasures can be employed."),
    ("h", "2. BASIS"),
    ("p", "The increased-capacity arrangement uses existing dispenser hardware in an "
          "alternative cartridge layout. It becomes available only where the external-"
          "stores configuration leaves the relevant volume unoccupied, which is why it "
          "is expressed as a configuration option rather than a standard fit."),
    ("h", "3. CONSTRAINTS"),
    ("bullets", [
        "Availability depends on the external-stores configuration flown; the option "
        "is not available in all fits.",
        "No dispenser hardware modification is required or authorised by this note.",
        "Aircraft handling and stores clearance are unaffected, as no new external "
        "item is carried.",
        "Selection is a loadout planning decision, made per sortie rather than per "
        "airframe.",
    ]),
    ("h", "4. PLANNING NOTE"),
    ("p", "Where mission duration or expected threat density makes countermeasure "
          "expenditure the limiting factor, planners may elect the increased-capacity "
          "layout in compatible configurations. Where the stores fit precludes it, no "
          "alternative means of extending capacity is offered by this note."),
    ("h", "5. APPLICABILITY"),
    ("kv", [("System", "APP-50 dispenser family"),
            ("Installed on", "Su-35S Flanker-E and Su-57 Felon"),
            ("This note addresses", "Su-35S Flanker-E installation")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 14
DOCS["r73_environmental_qualification_note.txt"] = [
    ("title", "R-73 — Extended Environmental Qualification Campaign"),
    ("meta", [("Report", "Environmental Qualification Test Summary ET-2026-112"),
              ("Date", "2026-05-19"),
              ("Item", "R-73 (AA-11 Archer) short-range air-to-air missile"),
              ("Carried by", "Su-35S Flanker-E and Su-57 Felon"),
              ("Outcome", "All tested units met specification")]),
    ("h", "1. PURPOSE"),
    ("p", "To report results of an extended captive-carry environmental qualification "
          "campaign for the R-73 short-range air-to-air missile, evaluating performance "
          "under extreme temperature and vibration profiles."),
    ("h", "2. TEST MATRIX"),
    ("bullets", [
        "Low-temperature soak followed by captive-carry vibration at profile limit.",
        "High-temperature soak with solar loading representative of ramp standing.",
        "Thermal cycling across the full qualification range, repeated to the extended "
        "cycle count.",
        "Combined temperature and vibration exposure at the corner of the envelope.",
    ]),
    ("h", "3. RESULTS"),
    ("p", "All tested units met specification. Post-exposure functional checks showed "
          "no degradation attributable to the environmental exposure, and no unit "
          "exhibited a functional discrepancy at any point in the campaign. Seeker "
          "cooling, guidance section, and control actuation all remained within "
          "specification limits following exposure."),
    ("h", "4. ASSESSMENT"),
    ("p", "The campaign extended exposure beyond the original qualification cycle count "
          "without producing a failure. On the evidence of this campaign, no design "
          "change is recommended and no revision to storage or carriage limits is "
          "indicated."),
    ("h", "5. APPLICABILITY"),
    ("kv", [("Item", "R-73 (AA-11 Archer)"),
            ("Carried by", "Su-35S Flanker-E and Su-57 Felon"),
            ("Campaign result", "Pass — no discrepancies")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 15
DOCS["r37m_production_rate_note_su35s.txt"] = [
    ("title", "Production capacity increase reported for R-37M"),
    ("meta", [("Publication", "Precision Munitions Industry Digest, Issue 73"),
              ("Section", "Industrial base"), ("Date", "2026-06-02"),
              ("Item", "R-37M long-range air-to-air missile")]),
    ("h", "REPORTED DEVELOPMENT"),
    ("p", "Trade press reports an increase in monthly production capacity for the R-37M "
          "long-range air-to-air missile, attributed to expanded seeker-assembly "
          "manufacturing capacity. The R-37M is carried by the Su-35S Flanker-E and the "
          "Su-57 Felon."),
    ("h", "NATURE OF THE CHANGE"),
    ("p", "The increase is described as a supply-chain development, not a design "
          "revision. On the account given, seeker assembly had been the constraining "
          "step in the production flow, and additional capacity at that step raises "
          "achievable monthly output without any change to the missile itself."),
    ("bullets", [
        "No change to the missile's design, configuration, or performance is reported.",
        "The reported constraint was industrial throughput at one assembly step, not a "
        "technical problem with the item.",
        "No delivery figures, contract values, or unit numbers are given in the "
        "source.",
    ]),
    ("h", "SOURCING"),
    ("p", "The report is trade press coverage and carries the usual limitations of that "
          "channel: the underlying figures are not published, and the account is not "
          "independently confirmed. Capacity and actual output are distinct, and the "
          "source addresses only the former."),
    ("h", "SUBJECT"),
    ("kv", [("Item", "R-37M"),
            ("Carried by", "Su-35S Flanker-E and Su-57 Felon"),
            ("Claim type", "Industrial capacity, trade press, unconfirmed")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 16
DOCS["al41f1s_fuel_pump_wear_notice.pdf"] = [
    ("title", "High-Pressure Fuel Pump Wear — AL-41F1S Sample"),
    ("meta", [("Notice", "Propulsion Depot Quality Notice PQ-2026-089"),
              ("Date", "2026-02-25"),
              ("Item", "High-pressure fuel pump assembly"),
              ("Next higher assembly", "Saturn AL-41F1S engine"),
              ("Installed on", "Su-35S Flanker-E")]),
    ("h", "1. SCOPE"),
    ("p", "A depot inspection was conducted on high-pressure fuel pump assemblies drawn "
          "from Saturn AL-41F1S engines presenting for scheduled maintenance. This "
          "notice records the finding and the resulting disposition."),
    ("h", "2. SAMPLE"),
    ("kv", [("Item inspected", "High-pressure fuel pump assembly"),
            ("Parent engine", "Saturn AL-41F1S"),
            ("Aircraft", "Su-35S Flanker-E"),
            ("Selection basis", "Engines exceeding a defined operating-hour threshold"),
            ("Method", "Teardown inspection with dimensional check")]),
    ("h", "3. FINDING"),
    ("p", "Elevated wear was identified on the high-pressure fuel pump assembly within "
          "the sampled group of engines exceeding the defined operating-hour threshold. "
          "Wear was concentrated at the expected load-bearing surfaces and was "
          "progressive with accumulated hours rather than randomly distributed across "
          "the sample."),
    ("h", "4. ASSESSMENT"),
    ("p", "The wear pattern is consistent with cumulative service exposure rather than "
          "a manufacturing or material defect. No engine in the sample had experienced "
          "an in-service fuel delivery discrepancy, and no unit was found outside "
          "serviceable limits at the point of inspection. The significance of the "
          "finding is that the current inspection interval may not provide the intended "
          "margin at high accumulated hours."),
    ("h", "5. DISPOSITION"),
    ("bullets", [
        "A revised inspection interval is under evaluation for engines above the "
        "threshold.",
        "No fleet restriction, grounding, or out-of-cycle induction is directed.",
        "Sampled assemblies are retained for continued wear characterisation.",
        "Interval revision, if adopted, will be issued separately.",
    ]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 17
DOCS["ols35_gimbal_fault_note.txt"] = [
    ("title", "Gimbal-Drive Fault — OLS-35 Installations"),
    ("meta", [("Advisory", "Sensor Systems Sustainment Advisory SS-2026-022"),
              ("Date", "2026-04-14"),
              ("Item", "Gimbal drive"),
              ("Next higher assembly", "OLS-35 electro-optical / IRST system"),
              ("Installed on", "Su-35S Flanker-E")]),
    ("h", "1. SYMPTOM"),
    ("p", "An intermittent gimbal-drive fault has been reported within a subset of "
          "OLS-35 electro-optical/infrared search-and-track system installations on the "
          "Su-35S Flanker-E, occasionally resulting in brief tracking interruption "
          "during high-slew-rate maneuvers."),
    ("h", "2. CHARACTERISATION"),
    ("p", "The interruption is brief and self-recovering; the system resumes track "
          "without operator action in the reported cases. Occurrence correlates with "
          "high commanded slew rate rather than with ambient temperature, altitude, or "
          "accumulated operating hours, which points to the drive rather than to the "
          "sensor head or its cooling path."),
    ("bullets", [
        "Reported occurrence is intermittent and not reproducible on demand at unit "
        "level.",
        "No total loss of sensor function has been reported.",
        "Built-in test does not consistently record the event, complicating fault "
        "isolation.",
    ]),
    ("h", "3. INTERIM GUIDANCE"),
    ("p", "Crews should be aware that a brief track interruption at high slew rate may "
          "occur and does not by itself indicate sensor failure. Occurrences should be "
          "recorded with the commanded slew condition where known, to support fault "
          "isolation."),
    ("h", "4. STATUS"),
    ("kv", [("Item", "Gimbal drive"), ("Parent system", "OLS-35 IRST/EO"),
            ("Aircraft", "Su-35S Flanker-E"),
            ("Disposition", "Under investigation; no restriction imposed")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 18
DOCS["khibiny_cooling_unit_note.pdf"] = [
    ("title", "Cooling Insufficiency — Khibiny-M Power Amplifier Unit "
              "(Su-35S Flanker-E)"),
    ("meta", [("Note", "Maintenance Technical Note, Iss. 2026-16"),
              ("Date", "2026-05-23"),
              ("Item", "Power amplifier cooling unit"),
              ("Next higher assembly", "Khibiny-M (L175M) jamming pod"),
              ("Installed on", "Su-35S Flanker-E")]),
    ("h", "1. FINDING"),
    ("p", "During maintenance of the Khibiny-M (L175M) active jamming pod carried by "
          "the Su-35S Flanker-E, intermittent cooling insufficiency was identified in "
          "the power amplifier unit during sustained operation at maximum power."),
    ("h", "2. CONDITIONS"),
    ("p", "The condition appears only under sustained maximum-power operation. At "
          "reduced power settings, and during intermittent operation at maximum power, "
          "cooling performance remained within specification throughout the "
          "observations recorded. The onset is gradual, presenting as a rising "
          "temperature trend rather than an abrupt threshold exceedance."),
    ("bullets", [
        "No automatic shutdown or protective derate was triggered in the observed "
        "cases.",
        "No degradation of jamming output was measured concurrently with the "
        "temperature trend.",
        "The condition was identified during maintenance observation, not reported "
        "from operational use.",
    ]),
    ("h", "3. ASSESSMENT"),
    ("p", "The observations indicate the cooling provision for the power amplifier unit "
          "has less margin at sustained maximum power than the design intent allows "
          "for. The absence of any measured output degradation suggests the condition "
          "has not yet had a functional consequence."),
    ("h", "4. ACTION"),
    ("p", "A cooling system modification is under development. Pending its "
          "availability, no operating restriction is imposed; maintenance personnel are "
          "to record amplifier unit temperatures observed during any sustained "
          "maximum-power ground run to extend the dataset."),
    ("h", "5. APPLICABILITY"),
    ("kv", [("Item", "Power amplifier cooling unit"),
            ("Parent system", "Khibiny-M (L175M) jamming pod"),
            ("Aircraft", "Su-35S Flanker-E"),
            ("Status", "Modification under development")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 19
DOCS["r77_control_fin_actuator_note.txt"] = [
    ("title", "Control-fin actuator reliability improvement alleged for R-77-1"),
    ("meta", [("Publication", "Precision Munitions Industry Digest, Issue 74"),
              ("Section", "Component news"), ("Date", "2026-06-16"),
              ("Item", "Control-fin actuator"),
              ("Next higher assembly", "R-77-1 (RVV-SD)")]),
    ("h", "REPORTED CLAIM"),
    ("p", "Trade press describes an alleged control-fin actuator reliability "
          "improvement for the R-77-1 (RVV-SD) missile, attributed to a revised "
          "actuator seal material. The R-77-1 is carried by the Su-35S Flanker-E and "
          "the Su-57 Felon."),
    ("h", "TECHNICAL ACCOUNT AS GIVEN"),
    ("p", "On the account given, the revised seal material offers improved retention "
          "under repeated thermal cycling, addressing a wear mode said to develop "
          "during extended captive carriage rather than during flight. The change is "
          "described as a material substitution within the existing actuator design, "
          "not a redesign of the actuator or the control section."),
    ("h", "SOURCING AND CAVEATS"),
    ("p", "Figures cited are manufacturer test-range results and are not independently "
          "verified. No test methodology, sample size, or comparison baseline is given "
          "in the source, which limits any assessment of how much improvement the "
          "claimed figures would represent in service."),
    ("bullets", [
        "Single-channel trade coverage; no corroborating source located.",
        "Manufacturer-supplied figures, methodology not disclosed.",
        "No statement on retrofit of existing inventory versus new production only.",
    ]),
    ("h", "SUBJECT"),
    ("kv", [("Item", "Control-fin actuator"), ("Parent item", "R-77-1 (RVV-SD)"),
            ("Carried by", "Su-35S Flanker-E and Su-57 Felon"),
            ("Claim status", "Alleged; manufacturer figures, unverified")]),
    ("sig", FOOTER),
]

# ---------------------------------------------------------------- 20
DOCS["r37m_thermal_battery_advisory.pdf"] = [
    ("title", "Thermal Battery Shelf-Life Revision — R-37M"),
    ("meta", [("Advisory", "Munitions Sustainment Advisory MS-2026-053"),
              ("Date", "2026-06-29"),
              ("Item", "Thermal battery"),
              ("Next higher assembly", "R-37M long-range air-to-air missile"),
              ("Carried by", "Su-35S Flanker-E and Su-57 Felon")]),
    ("h", "1. PURPOSE"),
    ("p", "This advisory revises the recommended shelf-life interval for the thermal "
          "battery component used in the R-37M long-range air-to-air missile, based on "
          "accelerated-aging test data."),
    ("h", "2. BASIS"),
    ("p", "Accelerated-aging testing shows capacity margin narrowing faster than "
          "originally specified under high-humidity storage conditions. Units aged "
          "under controlled low-humidity conditions tracked the original specification; "
          "the divergence appears only in the high-humidity case, which indicates a "
          "storage-environment sensitivity rather than a defect in the item."),
    ("h", "3. REVISED INTERVAL"),
    ("bullets", [
        "The recommended shelf-life interval is shortened for inventory held in "
        "high-humidity storage.",
        "Inventory held in controlled low-humidity storage remains on the original "
        "interval.",
        "The revision applies to the thermal battery only; no other R-37M component "
        "interval changes.",
    ]),
    ("h", "4. ASSESSMENT"),
    ("p", "Capacity margin remained above the functional minimum throughout the test "
          "campaign; no tested unit failed to deliver required output. The revision is "
          "precautionary, intended to preserve the intended margin rather than to "
          "respond to a functional failure. No in-service failure has been attributed "
          "to this component."),
    ("h", "5. ACTION"),
    ("p", "Storage facilities are to identify inventory held under high-humidity "
          "conditions and apply the revised interval. Where humidity control can be "
          "established, the original interval may be retained from the point control "
          "begins."),
    ("sig", FOOTER),
]
