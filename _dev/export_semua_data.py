# -*- coding: utf-8 -*-
"""Kemas semua data projek NTP menjadi Excel & ZIP.

Output:
- PROJEK/data/exports/NTP_Semua_Data.xlsx        (multi-sheet)
- PROJEK/data/exports/xlsx/<nama>.xlsx           (Excel terpisah per tabel)
- PROJEK/data/exports/NTP_semua_data.zip         (arsip semua data)
"""
import os
import re
import glob
import zipfile

import pandas as pd

BASE = os.path.join("PROJEK", "data")
OUT = os.path.join(BASE, "exports")
XLSX_DIR = os.path.join(OUT, "xlsx")
os.makedirs(XLSX_DIR, exist_ok=True)

# ---------------------------------------------------------------- kumpulkan CSV
csvs = sorted(glob.glob(os.path.join(BASE, "processed", "*.csv")))
print(f"Ditemukan {len(csvs)} CSV di processed/.")


def nama_sheet(teks, terpakai):
    """Excel: maks 31 char, tanpa []:*?/\\, harus unik."""
    s = re.sub(r"[\[\]:*?/\\]", "-", teks)[:31].strip() or "sheet"
    dasar = s
    i = 2
    while s in terpakai:
        sufiks = f"_{i}"
        s = dasar[: 31 - len(sufiks)] + sufiks
        i += 1
    terpakai.add(s)
    return s


# ---------------------------------------------------------------- 1) multi-sheet
terpakai = set()
ringkasan = []
with pd.ExcelWriter(os.path.join(OUT, "NTP_Semua_Data.xlsx"), engine="openpyxl") as xw:
    for path in csvs:
        nama = os.path.splitext(os.path.basename(path))[0]
        try:
            df = pd.read_csv(path)
        except Exception as e:
            print("  LEWAT", nama, str(e)[:70])
            continue
        sh = nama_sheet(nama, terpakai)
        df.to_excel(xw, sheet_name=sh, index=False)
        ringkasan.append((nama, df.shape[0], df.shape[1], sh))
        print(f"  {nama:38s} {df.shape[0]:>7} x {df.shape[1]:<3}  -> sheet '{sh}'")

print("\nSelesai multi-sheet: NTP_Semua_Data.xlsx")

# ---------------------------------------------------------------- 2) Excel terpisah
print("\nMembuat Excel terpisah...")
for path in csvs:
    nama = os.path.splitext(os.path.basename(path))[0]
    try:
        df = pd.read_csv(path)
        df.to_excel(os.path.join(XLSX_DIR, nama + ".xlsx"), index=False)
    except Exception as e:
        print("  LEWAT", nama, str(e)[:70])

# ---------------------------------------------------------------- 3) ZIP arsip
print("\nMembuat ZIP arsip...")
ZIP = os.path.join(OUT, "NTP_semua_data.zip")
with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    # semua data (processed + raw + source), KECUALI folder exports (agar tidak rekursif)
    out_abs = os.path.abspath(OUT).lower()
    for path in glob.glob(os.path.join(BASE, "**", "*"), recursive=True):
        if not os.path.isfile(path):
            continue
        if os.path.abspath(path).lower().startswith(out_abs):
            continue  # jangan masukkan hasil export ke dalam ZIP
        arc = os.path.relpath(path, os.path.join("PROJEK"))
        z.write(path, arc)
    # tambahkan hasil Excel
    for path in glob.glob(os.path.join(OUT, "*.xlsx")) + glob.glob(os.path.join(XLSX_DIR, "*.xlsx")):
        arc = os.path.join("data", "exports", os.path.relpath(path, OUT))
        z.write(path, arc)

print("\n=== RINGKASAN ===")
print("Multi-sheet :", os.path.join(OUT, "NTP_Semua_Data.xlsx"),
      round(os.path.getsize(os.path.join(OUT, "NTP_Semua_Data.xlsx")) / 1024, 1), "KB")
print("Excel satuan:", len(os.listdir(XLSX_DIR)), "file di", XLSX_DIR)
print("ZIP         :", ZIP, round(os.path.getsize(ZIP) / 1024, 1), "KB")
