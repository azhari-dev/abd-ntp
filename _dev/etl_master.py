# -*- coding: utf-8 -*-
"""Bangun dataset master NTP (Kementan + BPS) di PROJEK/data/processed.

Menghasilkan:
- master_long.csv                 : format panjang lintas sumber
- master_prov_tahunan.csv         : matriks provinsi x tahun (wide) NTP
- master_prov_bulanan_wide.csv    : matriks provinsi x bulan
- integrasi_provinsi_2026.csv     : NTP x Inflasi (cross-section 2026)
- integrasi_nasional_bulanan.csv  : NTP nasional x harga beras x inflasi
"""
import os
import re
import json
import glob
import pandas as pd
import numpy as np

RAW = os.path.join("PROJEK", "data", "raw")
PROC = os.path.join("PROJEK", "data", "processed")


# -------------------------------------------------------------- normalisasi nama
def norm(s):
    if not isinstance(s, str):
        return s
    t = s.upper()
    t = re.sub(r"^PROV(INSI)?\s+", "", t)
    t = t.replace(".", "").replace(",", "")
    t = re.sub(r"\s+", " ", t).strip()
    t = t.replace("KEPULAUAN", "KEP").replace("KEP ", "KEP.")
    t = t.replace("SUMATERA", "SUMATERA").replace("DI YOGYAKARTA", "DI YOGYAKARTA")
    return t


BULAN = {"Januari": 1, "Februari": 2, "Maret": 3, "April": 4, "Mei": 5, "Juni": 6,
         "Juli": 7, "Agustus": 8, "September": 9, "Oktober": 10, "November": 11,
         "Desember": 12}

long_rows = []


def tambah(sumber, wilayah, tahun, bulan, indikator, nilai, jenis="provinsi"):
    long_rows.append({"sumber": sumber, "jenis": jenis, "wilayah": wilayah,
                      "tahun": tahun, "bulan": bulan, "indikator": indikator,
                      "nilai": nilai})


# -------------------------------------------------------------- A. Kementan bulanan prov
d = pd.read_csv(os.path.join(PROC, "ntp_prov_bulanan.csv"))
for _, r in d.iterrows():
    for ind in ["IT", "IB", "NTP", "NTUP"]:
        tambah("Kementan", norm(r["provinsi"]), int(r["tahun"]), r["bulan"], ind, r[ind])
print("A. bulanan prov:", d.shape)

# wide
d_wide = d[d["bulan"] != "Rata-rata"].pivot_table(
    index="provinsi", columns=["tahun", "bulan"], values="NTP", aggfunc="mean")
d_long = d.copy()
d_long["bulan_no"] = d_long["bulan"].map(BULAN)
d_long.to_csv(os.path.join(PROC, "kementan_ntp_prov_bulanan.csv"), index=False, encoding="utf-8-sig")

# -------------------------------------------------------------- B. Kementan tahunan prov
b = pd.read_csv(os.path.join(PROC, "ntp_prov_tahunan.csv"))
for _, r in b.iterrows():
    for ind in ["IT", "IB", "NTP", "NTUP"]:
        v = r[ind]
        if pd.notna(v):
            tambah("Kementan", norm(r["provinsi"]), int(r["tahun"]), "", ind, v)
print("B. tahunan prov:", b.shape)
b.to_csv(os.path.join(PROC, "master_ntp_prov_tahunan.csv"), index=False, encoding="utf-8-sig")

# -------------------------------------------------------------- C. nasional bulanan
c = pd.read_csv(os.path.join(PROC, "ntp_nasional_bulanan.csv"))
c["wilayah"] = "INDONESIA"
c.to_csv(os.path.join(PROC, "master_ntp_nasional_bulanan.csv"), index=False, encoding="utf-8-sig")
print("C. nasional bulanan:", c.shape)

# -------------------------------------------------------------- D. BPS NTP prov 2026
if os.path.exists(os.path.join(PROC, "bps_ntp_provinsi_2026.csv")):
    e = pd.read_csv(os.path.join(PROC, "bps_ntp_provinsi_2026.csv"))
    e.to_csv(os.path.join(PROC, "master_bps_ntp_prov_2026.csv"), index=False, encoding="utf-8-sig")
    print("D. BPS NTP prov 2026:", e.shape)

# -------------------------------------------------------------- E. BPS inflasi
if os.path.exists(os.path.join(PROC, "bps_inflasi_yoy_38prov.csv")):
    f = pd.read_csv(os.path.join(PROC, "bps_inflasi_yoy_38prov.csv"))
    f.to_csv(os.path.join(PROC, "master_bps_inflasi_yoy_2026.csv"), index=False, encoding="utf-8-sig")
    print("E. BPS inflasi:", f.shape)

# -------------------------------------------------------------- long
dl = pd.DataFrame(long_rows)
dl.to_csv(os.path.join(PROC, "master_long.csv"), index=False, encoding="utf-8-sig")
print("master_long:", dl.shape)
print(dl.head(8).to_string())
print("\nsebaran indikator:", dl["indikator"].value_counts().to_dict())
