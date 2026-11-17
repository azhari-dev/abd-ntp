# -*- coding: utf-8 -*-
"""EDA NTP: buat figur ke PROJEK/output/figures.

Sumber: PROJEK/data/processed/*.csv
"""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.ticker import MaxNLocator

PROC = os.path.join("PROJEK", "data", "processed")
FIG = os.path.join("PROJEK", "output", "figures")
os.makedirs(FIG, exist_ok=True)

mpl.rcParams.update({
    "figure.dpi": 140, "savefig.dpi": 150, "font.size": 10,
    "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.labelsize": 10, "axes.grid": True, "grid.alpha": 0.3,
    "axes.spines.top": False, "axes.spines.right": False,
})
PALET = dict(nasional="#1b6ca8", tinggi="#c0392b", rendah="#27ae60",
             ptp="#e67e22", hort="#16a085", ppk="#8e44ad", ternak="#2980b9",
             lain="#7f8c8d")

BULAN_ORDER = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
               "Agustus", "September", "Oktober", "November", "Desember"]


def simpan(fig, nama):
    path = os.path.join(FIG, nama)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("   ->", nama, os.path.getsize(path) // 1024, "KB")


# ============================================================ muat data
bulan = pd.read_csv(os.path.join(PROC, "kementan_ntp_prov_bulanan.csv"))
tahun = pd.read_csv(os.path.join(PROC, "master_ntp_prov_tahunan.csv"))
nas = pd.read_csv(os.path.join(PROC, "ntp_nasional_bulanan.csv"))
bps_ntp = pd.read_csv(os.path.join(PROC, "master_bps_ntp_prov_2026.csv"))
bps_inf = pd.read_csv(os.path.join(PROC, "master_bps_inflasi_yoy_2026.csv"))

print("bulan:", bulan.shape, "| tahun:", tahun.shape, "| nas:", nas.shape)

# ============================================================ 1. Tren nasional
nas_ntp = nas[nas["indikator"] == "3. Nilai Tukar Petani"].copy()
nas_ntp["bulan_no"] = nas_ntp["bulan"].map({b: i + 1 for i, b in enumerate(BULAN_ORDER)})
nas_ntp = nas_ntp[nas_ntp["bulan_no"].notna()]
nas_ntp["periode"] = pd.to_datetime(dict(year=nas_ntp["tahun"], month=nas_ntp["bulan_no"], day=1))
nas_ntp = nas_ntp.sort_values("periode")

fig, ax = plt.subplots(figsize=(10, 4.2))
ax.plot(nas_ntp["periode"], nas_ntp["nilai"], color=PALET["nasional"], lw=2)
ax.axhline(100, color="#c0392b", ls="--", lw=1, label="NTP = 100 (impas)")
ax.set_title("NTP Nasional Bulanan, 2018–2025 (2018=100)")
ax.set_ylabel("NTP"); ax.set_xlabel("")
ax.legend(loc="lower right", frameon=False)
ax.annotate(f"{nas_ntp['nilai'].max():.2f}", xy=(nas_ntp.loc[nas_ntp.nilai.idxmax(), "periode"],
            nas_ntp["nilai"].max()), xytext=(0, 8), textcoords="offset points", ha="center",
            color=PALET["nasional"], fontweight="bold")
simpan(fig, "fig01_tren_nasional.png")

# ============================================================ 2. Spaghetti provinsi
pv = tahun.pivot_table(index="tahun", columns="provinsi", values="NTP")
fig, ax = plt.subplots(figsize=(10, 5))
for c in pv.columns:
    ax.plot(pv.index, pv[c], color="#95a5a6", lw=0.8, alpha=0.7)
rata = pv.mean(axis=1)
ax.plot(rata.index, rata, color=PALET["nasional"], lw=2.6, label="Rata-rata antarprovinsi")
for prov in ["JAWA BARAT", "PAPUA PEGUNUNGAN", "ACEH", "BALI"]:
    if prov in pv.columns:
        ax.plot(pv.index, pv[prov], lw=2, label=prov)
ax.set_title("NTP antarprovinsi, 2018–2025 (satu garis = satu provinsi)")
ax.set_ylabel("NTP"); ax.set_xlabel("Tahun")
ax.legend(frameon=False, fontsize=8, ncol=2)
ax.xaxis.set_major_locator(MaxNLocator(integer=True))
simpan(fig, "fig02_ntp_antarprovinsi.png")

# ============================================================ 3. Top/bottom 2025
last = tahun[tahun["tahun"] == 2025].dropna(subset=["NTP"]).sort_values("NTP")
bawah, atas = last.head(10), last.tail(10).iloc[::-1]
fig, axes = plt.subplots(1, 2, figsize=(12, 5), gridspec_kw={"wspace": 0.45})
axes[0].barh(atas["provinsi"].str.title(), atas["NTP"], color=PALET["tinggi"])
axes[0].set_title("10 NTP tertinggi (2025)")
axes[1].barh(bawah["provinsi"].str.title(), bawah["NTP"], color=PALET["rendah"])
axes[1].set_title("10 NTP terendah (2025)")
for ax, d in [(axes[0], atas), (axes[1], bawah)]:
    ax.set_xlim(0, max(atas["NTP"].max(), bawah["NTP"].max()) * 1.15)
    for y, v in enumerate(d["NTP"]):
        ax.text(v + 1, y, f"{v:.1f}", va="center", fontsize=8)
    ax.tick_params(labelsize=8)
simpan(fig, "fig03_top_bottom_2025.png")

# ============================================================ 4. Heatmap musiman
hm = bulan[bulan["bulan"].isin(BULAN_ORDER)]
hm = hm[hm["tahun"] == 2025]
mat = hm.pivot_table(index="provinsi", columns="bulan", values="NTP")
mat = mat[BULAN_ORDER]
# urutkan menurut rata-rata
mat = mat.loc[mat.mean(axis=1).sort_values(ascending=False).index]
fig, ax = plt.subplots(figsize=(9.5, 10))
im = ax.imshow(mat.values, aspect="auto", cmap="RdYlGn", vmin=np.nanmin(mat.values), vmax=np.nanmax(mat.values))
ax.set_xticks(range(len(mat.columns))); ax.set_xticklabels([b[:3] for b in mat.columns], fontsize=8)
ax.set_yticks(range(len(mat.index))); ax.set_yticklabels(mat.index.str.title(), fontsize=7)
ax.set_title("NTP Provinsi × Bulan, 2025")
fig.colorbar(im, ax=ax, shrink=0.6, label="NTP")
ax.grid(False)
simpan(fig, "fig04_heatmap_prov_bulan_2025.png")

# ============================================================ 5. Boxplot per tahun
piv = tahun.pivot_table(index="tahun", columns="provinsi", values="NTP")
fig, ax = plt.subplots(figsize=(9, 4.4))
bp = ax.boxplot([piv.loc[y].dropna().values for y in piv.index], positions=piv.index,
                widths=0.6, patch_artist=True, showmeans=True,
                meanprops=dict(marker="D", markerfacecolor="#c0392b", markeredgecolor="#c0392b"))
for patch in bp["boxes"]:
    patch.set_facecolor("#aed6f1"); patch.set_edgecolor("#2874a6")
ax.set_title("Sebaran NTP antarprovinsi per Tahun (2018–2025)")
ax.set_xlabel("Tahun"); ax.set_ylabel("NTP")
simpan(fig, "fig05_boxplot_tahunan.png")

# ============================================================ 6. IT vs IB nasional
fig, ax = plt.subplots(figsize=(10, 4.2))
for ind, warna in [("1. Indeks Harga Diterima Petani", "#c0392b"),
                   ("2. Indeks Harga Dibayar Petani", "#2874a6")]:
    sub = nas[nas["indikator"] == ind].copy()
    sub["bulan_no"] = sub["bulan"].map({b: i + 1 for i, b in enumerate(BULAN_ORDER)})
    sub = sub[sub["bulan_no"].notna()]
    sub["periode"] = pd.to_datetime(dict(year=sub["tahun"], month=sub["bulan_no"], day=1))
    sub = sub.sort_values("periode")
    ax.plot(sub["periode"], sub["nilai"], color=warna, lw=1.8,
            label="It – harga diterima" if "Diterima" in ind else "Ib – harga dibayar")
ax.set_title("Indeks Harga Diterima (It) vs Dibayar (Ib) Petani Nasional, 2018–2025")
ax.set_ylabel("Indeks (2018=100)"); ax.legend(frameon=False)
simpan(fig, "fig06_it_vs_ib.png")

# ================================================================================= subsektor BPS 2026
tur = bps_ntp["kategori"].astype(str).str.strip()
bps_petani = bps_ntp[tur == "Petani"].copy()
bulan_sub = bps_ntp[bps_ntp["periode"].isin(BULAN_ORDER)].copy()
bulan_sub["kategori2"] = bulan_sub["kategori"].astype(str).str.strip()
ringkas = bulan_sub[bulan_sub["kategori2"] != "Petani"].groupby("kategori2")["nilai"].mean().sort_values()
fig, ax = plt.subplots(figsize=(9, 4.6))
warna = ["#8e44ad", "#16a085", "#2980b9", "#e67e22", "#c0392b", "#7f8c8d", "#f1c40f"][:len(ringkas)]
ax.barh(ringkas.index.str.title(), ringkas.values, color=warna)
for i, v in enumerate(ringkas.values):
    ax.text(v + 0.5, i, f"{v:.1f}", va="center", fontsize=8)
ax.set_title("Rata-rata NTP menurut Subsektor, Jan–Sep 2026 (BPS)")
ax.set_xlabel("NTP")
simpan(fig, "fig07_subsektor_2026.png")

# ======================================================== scatter NTP vs inflasi 2026
p = bps_petani[bps_petani["periode"].isin(BULAN_ORDER)].groupby("wilayah")["nilai"].mean()
inf = bps_inf[bps_inf["periode"].isin(BULAN_ORDER)].groupby("wilayah")["nilai"].mean()
gab = pd.concat([p.rename("NTP"), inf.rename("Inflasi")], axis=1).dropna()
fig, ax = plt.subplots(figsize=(7.5, 5.2))
ax.scatter(gab["Inflasi"], gab["NTP"], s=45, color="#1b6ca8", alpha=0.8, edgecolor="white")
for w, r in gab.iterrows():
    if r["NTP"] > gab["NTP"].quantile(0.9) or r["NTP"] < gab["NTP"].quantile(0.1) or r["Inflasi"] > gab["Inflasi"].quantile(0.9):
        ax.annotate(w.title(), (r["Inflasi"], r["NTP"]), fontsize=7)
korel = gab.corr().iloc[0, 1]
ax.set_title(f"NTP vs Inflasi YoY per Provinsi (rata-rata 2026)  |  r = {korel:.2f}")
ax.set_xlabel("Inflasi YoY (%)"); ax.set_ylabel("NTP")
simpan(fig, "fig08_scatter_ntp_inflasi_2026.png")

# ======================================================== 10. konsistensi NTP=It/Ib
cek = bulan.dropna(subset=["IT", "IB", "NTP"]).copy()
cek["hitung"] = cek["IT"] / cek["IB"] * 100
selisih = (cek["hitung"] - cek["NTP"]).abs()
fig, ax = plt.subplots(figsize=(9, 4))
ax.hist(selisih, bins=40, color="#2874a6")
ax.set_title("Uji Veracity: |(It/Ib×100) − NTP| pada 38 provinsi × bulan (2020–2025)")
ax.set_xlabel("Selisih nilai"); ax.set_ylabel("Frekuensi")
print("   selisih: mean", round(selisih.mean(), 4), "max", round(selisih.max(), 3))
simpan(fig, "fig09_uji_veracity.png")

# ======================================================== 11. missing / volume
d_volume = pd.DataFrame({
    "Dataset": ["NTP prov bulanan\n(Kementan)", "NTP prov tahunan\n(Kementan)",
                "NTP nasional bulanan\n(Kementan)", "NTP prov × subsektor\n(BPS 2026)",
                "Inflasi YoY prov\n(BPS 2026)", "Master long"],
    "Baris": [len(bulan), len(tahun), len(nas), len(bps_ntp), len(bps_inf), 12996],
})
fig, ax = plt.subplots(figsize=(9, 4.2))
ax.bar(d_volume["Dataset"], d_volume["Baris"], color=["#2874a6", "#2874a6", "#2874a6", "#16a085", "#16a085", "#c0392b"])
for i, v in enumerate(d_volume["Baris"]):
    ax.text(i, v + 60, f"{v:,}", ha="center", fontsize=8)
ax.set_title("Volume Data (jumlah baris) per Dataset")
ax.set_ylabel("Baris")
simpan(fig, "fig10_volume.png")

print("SELESAI EDA")
