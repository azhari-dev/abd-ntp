# -*- coding: utf-8 -*-
"""Bangun bukti integrasi lintas sumber (NTP x Inflasi x Harga Beras)."""
import os
import re
import sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse_bps  # noqa: E402

PROC = os.path.join("PROJEK", "data", "processed")
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
         "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
SINGKAT = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
NO_BULAN = {b: i + 1 for i, b in enumerate(BULAN)}
NO_SINGKAT = {b: i + 1 for i, b in enumerate(SINGKAT)}


def norm(s):
    t = str(s).upper()
    t = re.sub(r"^PROV(INSI)?\s+", "", t)
    t = t.replace(".", "").replace("KEPULAUAN", "KEP")
    return re.sub(r"\s+", " ", t).strip()


# ------------------------------------------------- 1. harga beras BPS -> CSV
for f, out in [("bps_harga_beras_penggilingan.json", "bps_harga_beras_penggilingan.csv"),
               ("bps_harga_beras_grosir.json", "bps_harga_beras_grosir.csv")]:
    df, meta = parse_bps.parse(f)
    df.to_csv(os.path.join(PROC, out), index=False, encoding="utf-8-sig")
    print(out, df.shape, "|", meta.get("var", [{}])[0].get("label"))

# ------------------------------------------------- 2. integrasi provinsi 2026
ntp = pd.read_csv(os.path.join(PROC, "master_bps_ntp_prov_2026.csv"))
ntp["k"] = ntp["kategori"].astype(str).str.strip()
ntp = ntp[ntp["periode"].isin(BULAN)].copy()
ntp["provinsi"] = ntp["wilayah"].map(norm)
piv = ntp.pivot_table(index="provinsi", columns="k", values="nilai", aggfunc="mean")

inf = pd.read_csv(os.path.join(PROC, "master_bps_inflasi_yoy_2026.csv"))
inf = inf[inf["periode"].isin(BULAN)].copy()
inf["provinsi"] = inf["wilayah"].map(norm)
inf = inf.groupby("provinsi")["nilai"].mean().rename("Inflasi_YoY_pct")

gab = piv.join(inf, how="outer")
gab.columns.name = None
gab = gab.reset_index().sort_values("provinsi")
gab.to_csv(os.path.join(PROC, "integrasi_provinsi_2026.csv"), index=False, encoding="utf-8-sig")
print("\nintegrasi_provinsi_2026.csv", gab.shape, "| kolom:", list(gab.columns))
print(gab.head(4).to_string(index=False))

# ------------------------------------------------- 3. integrasi nasional bulanan
SINGKAT_NO = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "Mei": 5, "Jun": 6,
              "Jul": 7, "Agu": 8, "Sep": 9, "Okt": 10, "Nov": 11, "Des": 12}
nas = pd.read_csv(os.path.join(PROC, "master_ntp_nasional_bulanan.csv"))
nas = nas[nas["bulan"].isin(SINGKAT)].copy()
nas["bulan_no"] = nas["bulan"].map(SINGKAT_NO)
nas = (nas.pivot_table(index=["tahun", "bulan_no"], columns="indikator", values="nilai")
       .reset_index())
nas = nas.rename(columns={"1. Indeks Harga Diterima Petani": "It",
                          "2. Indeks Harga Dibayar Petani": "Ib",
                          "3. Nilai Tukar Petani": "NTP",
                          "4. Nilai Tukar Usaha Pertanian": "NTUP"})
nas.columns.name = None

gr = pd.read_csv(os.path.join(PROC, "bps_harga_beras_grosir.csv"))
gr = gr[gr["periode"].isin(BULAN)].copy()
gr["bulan_no"] = gr["periode"].map(NO_BULAN)
gr = gr.groupby("bulan_no")["nilai"].mean().rename("Harga_Beras_Grosir_Rp")

pg = pd.read_csv(os.path.join(PROC, "bps_harga_beras_penggilingan.csv"))
pg = pg[pg["periode"].isin(BULAN)].copy()
pg["bulan_no"] = pg["periode"].map(NO_BULAN)
pg = pg.groupby("bulan_no")["nilai"].mean().rename("Harga_Beras_Penggilingan_Rp")

nas = nas.merge(gr, on="bulan_no", how="left").merge(pg, on="bulan_no", how="left")
nas.loc[nas["tahun"] != 2026, "Harga_Beras_Grosir_Rp"] = None
nas.loc[nas["tahun"] != 2023, "Harga_Beras_Penggilingan_Rp"] = None
nas.to_csv(os.path.join(PROC, "integrasi_nasional_bulanan.csv"), index=False, encoding="utf-8-sig")
print("\nintegrasi_nasional_bulanan.csv", nas.shape)
print(nas[nas["tahun"] == 2023].head(3).to_string(index=False))
print(nas[nas["tahun"] == 2026].head(3).to_string(index=False))
print("Harga_Beras_Penggilingan_Rp terisi:", int(nas["Harga_Beras_Penggilingan_Rp"].notna().sum()))
print("Harga_Beras_Grosir_Rp terisi        :", int(nas["Harga_Beras_Grosir_Rp"].notna().sum()))
