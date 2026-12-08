#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Transform the original 180-document evidence set (aircraft-kg-demo/evidence_content.py)
into the Dod_KG_Aircraft version: same topics, same document count, but every document now
explicitly names its aircraft (and system/part chain) instead of requiring inference through
a weapon/radar name lookup against the xlsx. Also reduces Russian-language documents from 11
to 2 (the rest translated to English), and for the 2 kept, aircraft names are glossed in
English and technical designators kept in Latin script so cross-script matching isn't the
only path to resolution.

Usage:
    python3 build_augmented_evidence.py
Writes: evidence_content.py (in this directory)
"""

import copy
import sys
from pathlib import Path

# The original hidden-aircraft evidence set is not part of this repository.
# Point ORIGINAL_EVIDENCE_DIR at a folder holding its evidence_content.py to rerun.
import os  # noqa: E402
sys.path.insert(0, os.environ.get("ORIGINAL_EVIDENCE_DIR",
                                  str(Path(__file__).parent.parent / "aircraft-kg-demo")))
from evidence_content import EVIDENCE as ORIGINAL_EVIDENCE  # noqa: E402

from linkage_map import LINKAGE  # noqa: E402

# Documents kept in Russian, revised for easier resolution: aircraft glossed in English,
# radar designators kept in Latin script instead of transliterated to Cyrillic.
KEPT_RUSSIAN_OVERRIDES = {
    "su57_radar_upgrade_bulletin_ru.pdf": {
        "title": "Обновление программного обеспечения РЛС Sh121 MIRES (Су-57 / Su-57 Felon)",
        "doc_type": "Технический бюллетень",
        "source_name": "Технический бюллетень производителя, вып. 2026-07",
        "body": (
            "Согласно техническому бюллетеню, радиолокационная станция Sh121 MIRES, "
            "устанавливаемая на истребителях Су-57 (Su-57 Felon), получила обновление "
            "программного обеспечения, расширяющее дальность обнаружения целей с малой "
            "эффективной площадью рассеяния. Официального подтверждения о серийном внедрении "
            "данного обновления на строевых машинах пока не поступало."
        ),
    },
    "su35s_radar_intercept_fragment_ru.pdf": {
        "title": "Фрагмент перехваченного радиообмена технического персонала (Су-35С / Su-35S Flanker-E)",
        "doc_type": "Перехват радиообмена (фрагмент)",
        "source_name": "SIGINT Collection 2026-06-30",
        "body": (
            "В ходе перехваченного радиообмена технический персонал упомянул, что на "
            "нескольких истребителях Су-35С (Su-35S Flanker-E) установлена радиолокационная "
            "станция Irbis-E2 — модернизированная версия штатной станции Irbis-E N035. По "
            "словам говорящих, дальность обнаружения воздушных целей заметно увеличилась по "
            "сравнению с базовой версией станции. Источник — фрагмент радиообмена; окончательная "
            "достоверность информации не установлена."
        ),
    },
}

# The remaining 9 Russian documents, translated to English and renamed (dropping the "_ru"
# suffix, and disambiguating the two APP-50 filenames that previously both ended "_ru").
RUSSIAN_TO_ENGLISH = {
    "su57_max_speed_bulletin_ru.pdf": {
        "filename": "su57_max_speed_bulletin.pdf",
        "doc_type": "Flight Test Summary",
        "title": "Updated Maximum Speed Figures - Su-57 Felon Flight Test Program",
        "source_name": "Flight Test Program Summary, Su-57 Felon, Rev. 2",
        "body": (
            "Flight testing conducted in 2026 on the Su-57 Felon indicates that maximum speed "
            "at high altitude may slightly exceed previously published figures under certain "
            "external-stores configurations. These results have not yet been independently "
            "confirmed and require further verification."
        ),
    },
    "su35s_fuel_tank_forum_note_ru.txt": {
        "filename": "su35s_fuel_tank_forum_note.txt",
        "doc_type": "Aviation OSINT Tracker Note",
        "title": "New external fuel tank configuration observed on Su-35S Flanker-E",
        "source_name": "Open-source aviation tracking community, post #2216",
        "body": (
            "A contributor to a specialized aviation forum reported observing Su-35S Flanker-E "
            "fighters fitted with additional external fuel tanks of increased volume, which the "
            "poster suggested may indicate an increase in combat radius beyond previously "
            "published figures. The information is unconfirmed by official sources and is based "
            "solely on visual observation."
        ),
    },
    "su57_production_schedule_bulletin_ru.pdf": {
        "filename": "su57_production_schedule_bulletin.pdf",
        "doc_type": "Production Bulletin",
        "title": "Delivery Schedule Adjustment - Su-57 Felon Production",
        "source_name": "Manufacturer Production Bulletin, No. 2026-09",
        "body": (
            "According to a manufacturer production bulletin, the delivery schedule for "
            "serial-production Su-57 Felon fighters has been adjusted due to changes in the "
            "supply chain for several onboard systems. The overall annual delivery volume has "
            "not significantly changed."
        ),
    },
    "su57_weapons_management_forum_note_ru.txt": {
        "filename": "su57_weapons_management_forum_note.txt",
        "doc_type": "Aviation Forum Note",
        "title": "Possible weapons management system update for Su-57 Felon",
        "source_name": "Specialized aviation forum, post #2340",
        "body": (
            "A contributor to an aviation forum, citing unofficial sources, reported a possible "
            "software update to the Su-57 Felon's weapons management system said to improve "
            "simultaneous target allocation across multiple missiles. The information is not "
            "confirmed by official sources."
        ),
    },
    "app50_dispenser_capacity_note_ru.pdf": {
        "filename": "app50_dispenser_capacity_note_su57.pdf",
        "doc_type": "Maintenance Technical Note",
        "title": "Increased Cartridge Capacity Option - APP-50 Dispenser (Su-57 Felon)",
        "source_name": "Maintenance Technical Note, Iss. 2026-11",
        "body": (
            "According to a maintenance technical note, the APP-50 passive countermeasure "
            "dispenser cartridges installed on the Su-57 Felon can be configured with increased "
            "capacity under certain external-stores configurations, extending the duration "
            "self-protection countermeasures can be employed during extended sorties."
        ),
    },
    "r37m_control_fin_actuator_note_ru.pdf": {
        "filename": "r37m_control_fin_actuator_note.pdf",
        "doc_type": "Quality Control Technical Note",
        "title": "Control-Fin Actuator Instability - R-37M Inventory Sample",
        "source_name": "Quality Control Technical Note QC-2026-062",
        "body": (
            "During a sampled inspection of a batch of R-37M long-range air-to-air missiles, "
            "intermittent instability was identified in the control-fin actuator unit during "
            "bench testing under a simulated flight profile. The impact on operational "
            "reliability has not yet been confirmed."
        ),
    },
    "su35s_delivery_schedule_bulletin_ru.pdf": {
        "filename": "su35s_delivery_schedule_bulletin.pdf",
        "doc_type": "Production Bulletin",
        "title": "Delivery Schedule Adjustment - Su-35S Flanker-E Production",
        "source_name": "Manufacturer Production Bulletin, No. 2026-12",
        "body": (
            "According to a manufacturer production bulletin, the delivery schedule for Su-35S "
            "Flanker-E (generation 4++) fighters has been adjusted due to reallocation of "
            "production capacity across several aircraft types. The overall annual delivery "
            "volume has not significantly changed."
        ),
    },
    "app50_dispenser_capacity_note_su35s_ru.pdf": {
        "filename": "app50_dispenser_capacity_note_su35s.pdf",
        "doc_type": "Maintenance Technical Note",
        "title": "Increased Cartridge Capacity Option - APP-50 Dispenser (Su-35S Flanker-E)",
        "source_name": "Maintenance Technical Note, Iss. 2026-14",
        "body": (
            "According to a maintenance technical note, the APP-50 passive countermeasure "
            "dispenser cartridges installed on the Su-35S Flanker-E can be configured with "
            "increased capacity under certain external-stores configurations, extending the "
            "duration self-protection countermeasures can be employed."
        ),
    },
    "khibiny_cooling_unit_note_ru.pdf": {
        "filename": "khibiny_cooling_unit_note.pdf",
        "doc_type": "Maintenance Technical Note",
        "title": "Cooling Insufficiency - Khibiny-M Power Amplifier Unit (Su-35S Flanker-E)",
        "source_name": "Maintenance Technical Note, Iss. 2026-16",
        "body": (
            "During maintenance of the Khibiny-M (L175M) active jamming pod carried by the "
            "Su-35S Flanker-E, intermittent cooling insufficiency was identified in the power "
            "amplifier unit during sustained operation at maximum power. A cooling system "
            "modification is under development."
        ),
    },
}


def join_aircraft(names):
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return f"{names[0]} and {names[1]}"
    return ", ".join(names[:-1]) + f", and {names[-1]}"


def build_suffix(tier, aircraft, system, part):
    aircraft_join = join_aircraft(aircraft)
    if tier == "aircraft":
        return f" This finding concerns the {aircraft_join}."
    if tier == "subcomponent":
        return f" The {system} discussed here is used on the {aircraft_join}."
    if tier == "subsubcomponent":
        return (
            f" The {part} discussed here is a component of the {system}, "
            f"which is used on the {aircraft_join}."
        )
    raise ValueError(f"unknown tier {tier!r}")


def main():
    new_evidence = []
    for entry in ORIGINAL_EVIDENCE:
        old_filename = entry["filename"]
        aircraft, system, part = LINKAGE[old_filename]
        new_entry = copy.deepcopy(entry)

        if old_filename in KEPT_RUSSIAN_OVERRIDES:
            new_entry.update(KEPT_RUSSIAN_OVERRIDES[old_filename])
            # Aircraft/system already explicitly glossed in-body; no suffix needed.
        elif old_filename in RUSSIAN_TO_ENGLISH:
            override = RUSSIAN_TO_ENGLISH[old_filename]
            new_entry["filename"] = override["filename"]
            new_entry["language"] = "en"
            new_entry["doc_type"] = override["doc_type"]
            new_entry["title"] = override["title"]
            new_entry["source_name"] = override["source_name"]
            new_entry["body"] = override["body"] + build_suffix(
                new_entry["tier"], aircraft, system, part
            )
        else:
            new_entry["body"] = entry["body"] + build_suffix(
                new_entry["tier"], aircraft, system, part
            )

        new_evidence.append(new_entry)

    out_path = Path(__file__).parent / "evidence_content.py"
    with open(out_path, "w", encoding="utf-8") as f:
        f.write('# -*- coding: utf-8 -*-\n')
        f.write('"""Dod_KG_Aircraft evidence set: same 180 documents, same topics, as\n')
        f.write("aircraft-kg-demo's evidence_content.py, but every document now explicitly\n")
        f.write("names its aircraft (and system/part chain) for easier entity resolution, and\n")
        f.write("Russian-language documents are reduced from 11 to 2. Generated by\n")
        f.write('build_augmented_evidence.py - do not hand-edit, edit that script and rerun.\n"""\n\n')
        f.write("EVIDENCE = ")
        f.write(repr(new_evidence))
        f.write("\n\nAIRCRAFT_ORDER = [\n")
        f.write(
            '    "F-22A Raptor", "F-35A Lightning II", "F-16C Fighting Falcon", "Su-57 Felon",\n'
            '    "Su-35S Flanker-E", "J-20 Mighty Dragon", "JF-17 Block 3 Thunder",\n'
            '    "Eurofighter Typhoon", "Dassault Rafale",\n'
        )
        f.write("]\n")

    print(f"Wrote {len(new_evidence)} entries to {out_path}")
    langs = {}
    for e in new_evidence:
        langs[e["language"]] = langs.get(e["language"], 0) + 1
    print("Languages:", langs)


if __name__ == "__main__":
    main()
