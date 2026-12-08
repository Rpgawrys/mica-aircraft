# -*- coding: utf-8 -*-
"""Derive the WEAK-entity-resolution variant of the 20 expanded Su-35S documents.

Controlled A/B: the weak and strong variants are identical in length, structure,
section headings, claims, and hedging. The ONLY difference is that the weak variant
never names the aircraft — it uses generic descriptors instead ("a Russian 4++
generation air superiority platform", "the platform", "Flanker-family fighters",
"two Russian fighter types").

Deliberately preserved in the weak variant:
  * the PARENT SYSTEM is still named (Khibiny-M, Irbis-E N035, AL-41F1S, OLS-35,
    APP-50, R-77-1, R-37M, R-73). The system -> aircraft hop must come from the
    xlsx, which is exactly the bridge weak resolution is being tested on.
  * the part -> parent-system statement stays intact; only the ", which is used on
    <aircraft>" clause is severed.
  * technical designators stay in Latin script in BOTH variants. Cross-script
    matching is a separate variable and bundling it here would confound the test.
    (Flip TRANSLITERATE_DESIGNATORS if you deliberately want that harder case.)
"""

import copy

from su35s_expanded import DOCS as STRONG_DOCS

TRANSLITERATE_DESIGNATORS = False

# applied to meta / kv VALUES, longest match first
FIELD_SUBS = [
    ("Su-35S Flanker-E (Sukhoi, 4++ generation)",
     "Russian 4++ generation air superiority platform (Sukhoi)"),
    ("Su-35S Flanker-E (generation 4++) delivery schedule",
     "Generation 4++ fighter delivery schedule"),
    ("Su-35S Flanker-E, all in-service airframes",
     "Russian 4++ generation air superiority platform, all in-service airframes"),
    ("Su-35S Flanker-E reference documentation",
     "Platform reference documentation"),
    ("Su-35S Flanker-E installation", "This platform's installation"),
    ("Su-35S Flanker-E and Su-57 Felon", "Two Russian fighter types"),
    ("Су-35С / Su-35S Flanker-E", "Истребитель тяжёлого класса (тип не указан)"),
    ("Su-35S Flanker-E", "Russian 4++ generation air superiority platform"),
]

# per-document prose / title rewrites: exact strings, applied in order
PROSE_SUBS = {
    "su35s_service_ceiling_modeling_brief.pdf": [
        ("the sustained-flight service ceiling of the Su-35S Flanker-E under",
         "the sustained-flight service ceiling of a Russian 4++ generation air "
         "superiority platform under"),
        ("configured to published Su-35S planform, empty weight, and thrust figures",
         "configured to the platform's published planform, empty weight, and thrust "
         "figures"),
    ],
    "su35s_radar_intercept_fragment_ru.pdf": [
        ("Фрагмент перехваченного радиообмена технического персонала "
         "(Су-35С / Su-35S Flanker-E)",
         "Фрагмент перехваченного радиообмена технического персонала"),
        ("касается регламентных работ на нескольких истребителях Су-35С "
         "(Su-35S Flanker-E).",
         "касается регламентных работ на нескольких истребителях."),
        ("на нескольких истребителях Су-35С установлена",
         "на нескольких машинах установлена"),
    ],
    "khibiny_frequency_expansion_note.txt": [
        ("Khibiny-M (L175M) wingtip jamming pod carried by the Su-35S Flanker-E, "
         "intended", "Khibiny-M (L175M) wingtip jamming pod, intended"),
        ("compatibility with existing Su-35S wingtip stations",
         "compatibility with existing wingtip stations"),
    ],
    "su35s_fuel_tank_forum_note.txt": [
        ("New external fuel tank configuration observed on Su-35S Flanker-E",
         "New external fuel tank configuration observed on Flanker-family fighters"),
        ("A contributor reported observing Su-35S Flanker-E fighters fitted with",
         "A contributor reported observing Flanker-family fighters fitted with"),
    ],
    "su35s_rcs_maintenance_condition_study.pdf": [
        ("panel-seam degradation on the Su-35S Flanker-E, and to express",
         "panel-seam degradation on a Russian 4++ generation air superiority "
         "platform, and to express"),
    ],
    "su35s_landing_gear_brake_life_bulletin.pdf": [
        ("service-life interval for the Su-35S Flanker-E, based on",
         "service-life interval for the platform, based on"),
    ],
    "su35s_delivery_schedule_bulletin.pdf": [
        ("Delivery Schedule Adjustment — Su-35S Flanker-E Production",
         "Delivery Schedule Adjustment — Serial Fighter Production"),
        ("The delivery schedule for Su-35S Flanker-E fighters has been adjusted",
         "The delivery schedule for generation 4++ fighters has been adjusted"),
    ],
    "su35s_internal_fuel_capacity_note.pdf": [
        ("internal fuel capacity figures for the Su-35S Flanker-E.",
         "internal fuel capacity figures for the platform."),
    ],
    "ols35_irst_detection_range_claim.pdf": [
        ("search-and-track system carried by the Su-35S Flanker-E, against",
         "search-and-track system, against"),
    ],
    "app50_dispenser_capacity_note_su35s.pdf": [
        ("Increased Cartridge Capacity Option — APP-50 Dispenser "
         "(Su-35S Flanker-E)",
         "Increased Cartridge Capacity Option — APP-50 Dispenser"),
        ("dispenser cartridges installed on the Su-35S Flanker-E can be configured",
         "dispenser cartridges can be configured"),
    ],
    "r37m_production_rate_note_su35s.txt": [
        ("The R-37M is carried by the Su-35S Flanker-E and the Su-57 Felon.",
         "The R-37M is carried by two Russian fighter types."),
    ],
    "ols35_gimbal_fault_note.txt": [
        ("system installations on the Su-35S Flanker-E, occasionally resulting",
         "system installations, occasionally resulting"),
    ],
    "khibiny_cooling_unit_note.pdf": [
        ("Cooling Insufficiency — Khibiny-M Power Amplifier Unit "
         "(Su-35S Flanker-E)",
         "Cooling Insufficiency — Khibiny-M Power Amplifier Unit"),
        ("active jamming pod carried by the Su-35S Flanker-E, intermittent",
         "active jamming pod, intermittent"),
    ],
    "r77_control_fin_actuator_note.txt": [
        ("The R-77-1 is carried by the Su-35S Flanker-E and the Su-57 Felon.",
         "The R-77-1 is carried by two Russian fighter types."),
    ],
}

CYRILLIC_DESIGNATORS = [("Irbis-E N035", "Ирбис-Е Н035"), ("Irbis-E2", "Ирбис-Е2")]


def _apply(s, subs):
    for a, b in subs:
        s = s.replace(a, b)
    return s


def build_weak():
    weak = {}
    for name, blocks in STRONG_DOCS.items():
        prose = PROSE_SUBS.get(name, [])
        out = []
        for kind, val in copy.deepcopy(blocks):
            if kind in ("title", "h", "p", "quote"):
                val = _apply(val, prose)
                val = _apply(val, FIELD_SUBS)
                if TRANSLITERATE_DESIGNATORS and name.endswith("_ru.pdf"):
                    val = _apply(val, CYRILLIC_DESIGNATORS)
            elif kind in ("meta", "kv"):
                val = [(k, _apply(str(v), FIELD_SUBS)) for k, v in val]
            out.append((kind, val))
        weak[name] = out
    return weak


DOCS = build_weak()
