# -*- coding: utf-8 -*-
"""Rakit notebook EDA statis: PROJEK/notebooks/EDA_NTP.ipynb"""
import os
import nbformat as nbf

OUT = os.path.join("PROJEK", "notebooks", "EDA_NTP.ipynb")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

nb = nbf.v4.new_notebook()
c = []


def md(t):
    c.append(nbf.v4.new_markdown_cell(t))


def code(t):
    c.append(nbf.v4.new_code_cell(t))


md("""# EDA — Nilai Tukar Petani (NTP) Indonesia 2018–2025

**Mata kuliah:** Analisis Big Data (Semester 7)
**Mahasiswa:** Muhammad Azhari — NIM 230411100098
**Sumber data:** Basis Data NTP Kementerian Pertanian (`11ap.pertanian.go.id/ntp`) dan Badan Pusat Statistik (`bps.go.id`)

Tahun dasar NTP: **2018 = 100**. NTP = (It / Ib) x 100; NTUP = (It / Ib-BPPBM) x 100.

Notebook ini memuat ringkasan pipeline ETL dan EDA. Versi skrip lengkap ada di
`PROJEK/_dev/etl_kementan.py`, `PROJEK/_dev/etl_master.py`, dan `PROJEK/_dev/eda_ntp.py`.
""")

md("## 0. Impor & konfigurasi")
code("""import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Cari akar projek (dua level di atas folder notebooks/)
AKAR = os.path.abspath(os.path.join(os.getcwd(), "..", ".."))
if not os.path.isdir(os.path.join(AKAR, "PROJEK")):
    AKAR = os.path.abspath(os.path.join(os.getcwd(), ".."))
PROC = os.path.join(AKAR, "PROJEK", "data", "processed")
FIG = os.path.join(AKAR, "PROJEK", "output", "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"figure.dpi": 120, "font.size": 10})
print("PROC =", PROC)
print("FIG  =", FIG)
""")

md("""## 1. Muat dataset master

Tiga blok data utama:
1. **Kementan** — NTP provinsi bulanan (2020–2025) dan tahunan (2018–2025).
2. **BPS** — NTP provinsi x subsektor (2026) dan inflasi YoY provinsi (2026).
3. **Nasional** — NTP nasional bulanan (2018–2025).
""")
code("""bulan = pd.read_csv(os.path.join(PROC, "kementan_ntp_prov_bulanan.csv"))
tahun = pd.read_csv(os.path.join(PROC, "master_ntp_prov_tahunan.csv"))
nas = pd.read_csv(os.path.join(PROC, "ntp_nasional_bulanan.csv"))
bps_ntp = pd.read_csv(os.path.join(PROC, "master_bps_ntp_prov_2026.csv"))
bps_inf = pd.read_csv(os.path.join(PROC, "master_bps_inflasi_yoy_2026.csv"))

for nama, df in [("bulanan provinsi", bulan), ("tahunan provinsi", tahun),
                 ("nasional bulanan", nas), ("BPS NTP 2026", bps_ntp),
                 ("BPS inflasi 2026", bps_inf)]:
    print(f"{nama:22s} {str(df.shape):>12}")
bulan.head()
""")

md("""## 2. Uji Veracity — identitas NTP

Jika data konsisten, maka `It / Ib x 100` harus sama dengan kolom NTP.
Selisih rata-rata diharapkan mendekati 0.""")

code("""cek = bulan.dropna(subset=["IT", "IB", "NTP"]).copy()
cek["hitung"] = cek["IT"] / cek["IB"] * 100
selisih = (cek["hitung"] - cek["NTP"]).abs()
print("jumlah observasi :", len(cek))
print("selisih rata-rata:", round(selisih.mean(), 4))
print("selisih maksimum :", round(selisih.max(), 4))
""")

md("""## 2b. Cek integrasi antar sumber

Kunci integrasi: **nama provinsi** dan **waktu (tahun, bulan)**.
NTP (BPS) digabung dengan Inflasi YoY (BPS) pada level provinsi.""")

code("""def norm(s):
    import re
    t = str(s).upper()
    t = re.sub(r"^PROV(INSI)?\\s+", "", t)
    t = t.replace(".", "").replace("KEPULAUAN", "KEP")
    t = re.sub(r"\\s+", " ", t).strip()
    return t

tur = bps_ntp["kategori"].astype(str).str.strip()
ntp26 = bps_ntp[tur == "Petani"].groupby("wilayah")["nilai"].mean()
inf26 = bps_inf.groupby("wilayah")["nilai"].mean()

gab = pd.DataFrame({"NTP_2026": ntp26, "Inflasi_YoY_2026": inf26})
gab.index = [norm(i) for i in gab.index]
gab = gab.groupby(level=0).mean()
print("hasil join (provinsi match):", gab.dropna().shape[0], "dari", gab.shape[0])
print("korelasi NTP vs Inflasi   :", round(gab.dropna().corr().iloc[0, 1], 3))
gab.dropna().head(8)
""")

md("""## 3. Dataset Kementan: struktur & cakupan""")

code("""print("Provinsi bulanan :", bulan["provinsi"].nunique())
print("Tahun bulanan    :", sorted(bulan["tahun"].unique()))
print("Bulan tersedia   :", [b for b in bulan["bulan"].unique() if b != "Rata-rata"])
print("Provinsi tahunan :", tahun["provinsi"].nunique())
print("Tahun tahunan    :", sorted(tahun["tahun"].unique()))
print()
print("Contoh Aceh (tahunan):")
print(tahun[tahun["provinsi"] == "ACEH"].to_string(index=False))
""")

md("""## 4. Tren NTP nasional

NTP nasional selalu > 100 (surplus) dan cenderung meningkat sejak 2021,
mengindikasikan daya beli petani membaik dibanding tahun dasar 2018.""")

code("""nas_ntp = (nas[nas["indikator"] == "3. Nilai Tukar Petani"]
           .assign(bulan_no=lambda d: pd.to_datetime(d["bulan"].str[:3], format="%b", errors="coerce").dt.month)
           .dropna(subset=["bulan_no"]))
ringkas = nas_ntp.groupby("tahun")["nilai"].agg(["mean", "min", "max"]).round(2)
print(ringkas)
""")

md("""## 5. Disparitas antarprovinsi (2025)""")

code("""d25 = tahun[(tahun["tahun"] == 2025)].dropna(subset=["NTP"]).sort_values("NTP")
print("5 terendah:"); print(d25.head(5)[["provinsi", "NTP"]].to_string(index=False))
print("5 tertinggi:"); print(d25.tail(5)[["provinsi", "NTP"]].to_string(index=False))
print("rentang    :", round(d25["NTP"].max() - d25["NTP"].min(), 2))
""")

md("""## 6. Subsektor (BPS 2026)

BPS mempublikasikan NTP menurut subsektor. Bandingkan rata-rata tiap subsektor.""")

code("""(bps_ntp.groupby("kategori")["nilai"].mean().round(2).sort_values(ascending=False)
 .rename("NTP rata-rata 2026"))
""")

md("""## 7. Kesimpulan singkat

- Struktur & konsistensi data kuat (NTP = It/Ib x 100, selisih < 0,02).
- Integrasi antarsumber bisa dilakukan lewat kunci **provinsi + waktu**.
- NTP nasional > 100 dan naik; disparitas antarprovinsi lebar.
- Seluruh figur EDA: `PROJEK/output/figures/fig01..fig10`.
""")

nb["cells"] = c
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3"}
nb["metadata"]["language_info"] = {"name": "python", "version": "3.10.11"}

with open(OUT, "w", encoding="utf-8") as f:
    nbf.write(nb, f)
print("Notebook tersimpan:", OUT, os.path.getsize(OUT), "byte")
