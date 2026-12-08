#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Propagate the expanded Su-35S documents into BOTH corpora, then rebuild both zips.

  STRONG  -> Dod_KG_Aircraft/autograph_package/evidence/      (names the aircraft)
  WEAK    -> aircraft-kg-demo/autograph_package/evidence/     (never names it)
  standalone -> Su-35S_Flanker-E_Documents/                   (strong variant)

The weak corpus previously carried four of these 20 under _ru filenames (they were
Russian before the strong-set translation). Both corpora now use the same 20
filenames so the A/B can run the same question against each; the stale _ru
duplicates are removed so the weak corpus does not end up with 24 Su-35S files.

Usage: python3 propagate_su35s.py
"""

import pathlib
import shutil
import subprocess

from render_su35s import build_pdf, build_txt
from su35s_expanded import DOCS as STRONG
from su35s_weak_variant import DOCS as WEAK

ROOT = pathlib.Path(__file__).parent.parent
STRONG_DIR = ROOT / "Dod_KG_Aircraft" / "autograph_package" / "evidence"
WEAK_DIR = ROOT / "aircraft-kg-demo" / "autograph_package" / "evidence"
STANDALONE = ROOT / "Su-35S_Flanker-E_Documents"

# filenames the weak corpus used before the strong set dropped the _ru suffix
STALE_WEAK = [
    "su35s_fuel_tank_forum_note_ru.txt",
    "su35s_delivery_schedule_bulletin_ru.pdf",
    "app50_dispenser_capacity_note_su35s_ru.pdf",
    "khibiny_cooling_unit_note_ru.pdf",
]


def write_set(docs, target, label):
    if not target.exists():
        raise SystemExit("missing target dir: %s" % target)
    n = 0
    for name, blocks in docs.items():
        dest = target / name
        if name.endswith(".pdf"):
            build_pdf(dest, blocks)
        else:
            build_txt(dest, blocks)
        n += 1
    print("  %-10s wrote %d docs -> %s" % (label, n, target.relative_to(ROOT)))


def main():
    print("Propagating expanded Su-35S documents:")
    write_set(STRONG, STRONG_DIR, "STRONG")
    write_set(WEAK, WEAK_DIR, "WEAK")
    write_set(STRONG, STANDALONE, "standalone")

    removed = 0
    for stale in STALE_WEAK:
        p = WEAK_DIR / stale
        if p.exists():
            p.unlink()
            removed += 1
    print("  removed %d stale _ru duplicates from the weak corpus" % removed)

    for pkg_dir, zip_path in [
        (ROOT / "Dod_KG_Aircraft" / "autograph_package",
         ROOT / "Dod_KG_Aircraft" / "Dod_KG_Aircraft_autograph_package.zip"),
        (ROOT / "aircraft-kg-demo" / "autograph_package",
         ROOT / "aircraft-kg-demo" / "aircraft_kg_autograph_package.zip"),
    ]:
        if zip_path.exists():
            zip_path.unlink()
        xlsx = pkg_dir / "aircraft_kg_base_data.xlsx"
        ev = pkg_dir / "evidence"
        from zipfile import ZipFile
        with ZipFile(zip_path, "w") as zf:
            zf.write(xlsx, arcname=xlsx.name)
            for f in sorted(ev.iterdir()):
                zf.write(f, arcname="evidence/%s" % f.name)
        n = len(list(ev.iterdir())) + 1
        print("  rebuilt %s (%d files)" % (zip_path.name, n))

    # standalone zip
    sz = ROOT / "Su-35S_Flanker-E_Documents.zip"
    if sz.exists():
        sz.unlink()
    subprocess.run(["zip", "-qr", sz.name, STANDALONE.name], cwd=ROOT, check=True)
    print("  rebuilt %s" % sz.name)


if __name__ == "__main__":
    main()
