"""Regenerasi fig01-fig10 EDA agar terbaca pada lebar satu kolom paper.

Paper memakai kolom selebar 8,9 cm, sehingga figur EDA dibuat pada kanvas
3,35 inci (8,5 cm) dengan font 6-7 pt. Data dan perhitungan sama dengan
notebook EDA_NTP.ipynb; hanya ukuran kanvas, font, dan kepadatan label yang
disesuaikan. Hasil disimpan di output/paper_figures/eda/.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import MaxNLocator

BASE = Path(__file__).resolve().parents[1]
PROC = BASE / "data" / "processed"
FIG = BASE / "output" / "paper_figures" / "eda"
FIG.mkdir(parents=True, exist_ok=True)

W = 3.35  # lebar kolom paper (inci)

mpl.rcParams.update({
    "figure.dpi": 320,
    "savefig.dpi": 320,
    "font.size": 6.5,
    "axes.titlesize": 7,
    "axes.titleweight": "bold",
    "axes.labelsize": 6.5,
    "xtick.labelsize": 6,
    "ytick.labelsize": 6,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linewidth": 0.5,
    "axes.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "legend.fontsize": 5.5,
    "legend.frameon": False,
})

PALET = dict(nasional="#1b6ca8", tinggi="#c0392b", rendah="#27ae60")

BULAN_ORDER = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
               "Agustus", "September", "Oktober", "November", "Desember"]


def simpan(fig, nama):
    path = FIG / nama
    fig.tight_layout(pad=0.3)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.03, facecolor="white")
    plt.close(fig)
    print("   ->", nama, path.stat().st_size // 1024, "KB")


bulan = pd.read_csv(PROC / "kementan_ntp_prov_bulanan.csv")
tahun = pd.read_csv(PROC / "master_ntp_prov_tahunan.csv")
nas = pd.read_csv(PROC / "ntp_nasional_bulanan.csv")
bps_ntp = pd.read_csv(PROC / "master_bps_ntp_prov_2026.csv")
bps_inf = pd.read_csv(PROC / "master_bps_inflasi_yoy_2026.csv")

# ===================================================== 1. Tren nasional
nas_ntp = nas[nas["indikator"] == "3. Nilai Tukar Petani"].copy()
nas_ntp["bulan_no"] = nas_ntp["bulan"].map({b: i + 1 for i, b in enumerate(BULAN_ORDER)})
nas_ntp = nas_ntp[nas_ntp["bulan_no"].notna()]
nas_ntp["periode"] = pd.to_datetime(dict(year=nas_ntp["tahun"], month=nas_ntp["bulan_no"], day=1))
nas_ntp = nas_ntp[nas_ntp["tahun"] <= 2025].sort_values("periode")

fig, ax = plt.subplots(figsize=(W, 2.3))
ax.plot(nas_ntp["periode"], nas_ntp["nilai"], color=PALET["nasional"], lw=1.1)
ax.axhline(100, color="#c0392b", ls="--", lw=0.6, label="NTP = 100")
ax.set_title("NTP Nasional Bulanan 2018-2025")
ax.set_ylabel("NTP")
ax.legend(loc="lower right")
imaks = nas_ntp["nilai"].idxmax()
ax.annotate(f"{nas_ntp.loc[imaks, 'nilai']:.2f}",
            xy=(nas_ntp.loc[imaks, "periode"], nas_ntp.loc[imaks, "nilai"]),
            xytext=(0, 4), textcoords="offset points", ha="center",
            fontsize=5.5, color=PALET["nasional"], fontweight="bold")
simpan(fig, "fig01_tren_nasional.png")

# ===================================================== 2. Spaghetti provinsi
pv = tahun.pivot_table(index="tahun", columns="provinsi", values="NTP")
fig, ax = plt.subplots(figsize=(W, 2.4))
for c in pv.columns:
    ax.plot(pv.index, pv[c], color="#95a5a6", lw=0.4, alpha=0.7)
rata = pv.mean(axis=1)
ax.plot(rata.index, rata, color=PALET["nasional"], lw=1.6, label="Rata-rata provinsi")
for prov, warna in [("JAWA BARAT", PALET["tinggi"]), ("PAPUA PEGUNUNGAN", "#8e44ad")]:
    if prov in pv.columns:
        ax.plot(pv.index, pv[prov], lw=1.1, label=prov.title(), color=warna)
ax.set_title("NTP Antarprovinsi 2018-2025")
ax.set_ylabel("NTP")
ax.set_xlabel("Tahun")
ax.legend(loc="upper left")
ax.xaxis.set_major_locator(MaxNLocator(integer=True))
simpan(fig, "fig02_ntp_antarprovinsi.png")

# ===================================================== 3. Top/bottom 2025
last = tahun[tahun["tahun"] == 2025].dropna(subset=["NTP"]).sort_values("NTP")
bawah, atas = last.head(8), last.tail(8).iloc[::-1]
fig, axes = plt.subplots(2, 1, figsize=(W, 4.1), gridspec_kw={"hspace": 0.45})
axes[0].barh(atas["provinsi"].str.title(), atas["NTP"], color=PALET["tinggi"], height=0.7)
axes[0].set_title("NTP tertinggi 2025")
axes[1].barh(bawah["provinsi"].str.title(), bawah["NTP"], color=PALET["rendah"], height=0.7)
axes[1].set_title("NTP terendah 2025")
batas = max(atas["NTP"].max(), bawah["NTP"].max()) * 1.18
for ax, d in [(axes[0], atas), (axes[1], bawah)]:
    ax.set_xlim(0, batas)
    for y, v in enumerate(d["NTP"]):
        ax.text(v + 2, y, f"{v:.1f}", va="center", fontsize=5.3)
    ax.tick_params(labelsize=5.3)
    ax.grid(axis="y", visible=False)
simpan(fig, "fig03_top_bottom_2025.png")

# ===================================================== 4. Heatmap musiman
hm = bulan[(bulan["bulan"].isin(BULAN_ORDER)) & (bulan["tahun"] == 2025)]
mat = hm.pivot_table(index="provinsi", columns="bulan", values="NTP")[BULAN_ORDER]
mat = mat.loc[mat.mean(axis=1).sort_values(ascending=False).index]

singkat = {
    "PAPUA PEGUNUNGAN": "Papua Peg.",
    "PAPUA BARAT DAYA": "Papua BD",
    "KEPULAUAN BANGKA BELITUNG": "Babel",
    "KEPULAUAN RIAU": "Kepri",
    "NUSA TENGGARA TIMUR": "NTT",
    "NUSA TENGGARA BARAT": "NTB",
    "SULAWESI TENGGARA": "Sultra",
    "SULAWESI TENGAH": "Sulteng",
    "SULAWESI SELATAN": "Sulsel",
    "SULAWESI BARAT": "Sulbar",
    "SULAWESI UTARA": "Sulut",
    "KALIMANTAN TENGAH": "Kalteng",
    "KALIMANTAN SELATAN": "Kalsel",
    "KALIMANTAN TIMUR": "Kaltim",
    "KALIMANTAN UTARA": "Kaltara",
    "KALIMANTAN BARAT": "Kalbar",
    "SUMATERA SELATAN": "Sumsel",
    "SUMATERA UTARA": "Sumut",
    "SUMATERA BARAT": "Sumbar",
    "DI YOGYAKARTA": "DIY",
    "DKI JAKARTA": "DKI",
}
label = [singkat.get(p, p.title()) for p in mat.index]

fig, ax = plt.subplots(figsize=(W, 4.2))
im = ax.imshow(mat.values, aspect="auto", cmap="RdYlGn",
               vmin=np.nanmin(mat.values), vmax=np.nanmax(mat.values))
ax.set_xticks(range(len(mat.columns)))
ax.set_xticklabels([b[:3] for b in mat.columns], fontsize=5.2)
ax.set_yticks(range(len(mat.index)))
ax.set_yticklabels(label, fontsize=4.8)
for lbl in ax.get_yticklabels():
    lbl.set_linespacing(0.9)
ax.set_title("NTP Provinsi x Bulan, 2025", fontsize=7)
cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
cb.ax.tick_params(labelsize=4.8)
cb.set_label("NTP", fontsize=5.5)
ax.grid(False)
simpan(fig, "fig04_heatmap_prov_bulan_2025.png")

# ===================================================== 5. Boxplot per tahun
piv = tahun.pivot_table(index="tahun", columns="provinsi", values="NTP")
fig, ax = plt.subplots(figsize=(W, 2.3))
bp = ax.boxplot([piv.loc[y].dropna().values for y in piv.index], positions=piv.index,
                widths=0.6, patch_artist=True, showmeans=True,
                meanprops=dict(marker="D", markersize=2.4, markerfacecolor="#c0392b",
                               markeredgecolor="#c0392b"),
                boxprops=dict(linewidth=0.6), medianprops=dict(linewidth=0.7),
                whiskerprops=dict(linewidth=0.6), capprops=dict(linewidth=0.6),
                flierprops=dict(markersize=1.6))
for patch in bp["boxes"]:
    patch.set_facecolor("#aed6f1")
    patch.set_edgecolor("#2874a6")
ax.set_title("Sebaran NTP Antarprovinsi per Tahun")
ax.set_xlabel("Tahun")
ax.set_ylabel("NTP")
ax.xaxis.set_major_locator(MaxNLocator(integer=True))
simpan(fig, "fig05_boxplot_tahunan.png")

# ===================================================== 6. It vs Ib
fig, ax = plt.subplots(figsize=(W, 2.3))
for ind, warna, lbl in [("1. Indeks Harga Diterima Petani", "#c0392b", "It (diterima)"),
                        ("2. Indeks Harga Dibayar Petani", "#2874a6", "Ib (dibayar)")]:
    sub = nas[nas["indikator"] == ind].copy()
    sub["bulan_no"] = sub["bulan"].map({b: i + 1 for i, b in enumerate(BULAN_ORDER)})
    sub = sub[sub["bulan_no"].notna() & (sub["tahun"] <= 2025)]
    sub["periode"] = pd.to_datetime(dict(year=sub["tahun"], month=sub["bulan_no"], day=1))
    sub = sub.sort_values("periode")
    ax.plot(sub["periode"], sub["nilai"], color=warna, lw=1.0, label=lbl)
ax.set_title("Indeks Diterima (It) vs Dibayar (Ib)")
ax.set_ylabel("Indeks (2018=100)")
ax.legend(loc="upper left")
simpan(fig, "fig06_it_vs_ib.png")

# ===================================================== 7. Subsektor BPS 2026
bulan_sub = bps_ntp[bps_ntp["periode"].isin(BULAN_ORDER)].copy()
bulan_sub["kategori2"] = bulan_sub["kategori"].astype(str).str.strip()
ringkas = (bulan_sub[bulan_sub["kategori2"] != "Petani"]
           .groupby("kategori2")["nilai"].mean().sort_values())
fig, ax = plt.subplots(figsize=(W, 2.4))
warna = ["#8e44ad", "#16a085", "#2980b9", "#e67e22", "#c0392b", "#7f8c8d", "#f1c40f"][:len(ringkas)]
ax.barh(ringkas.index.str.title(), ringkas.values, color=warna, height=0.65)
for i, v in enumerate(ringkas.values):
    ax.text(v + 0.6, i, f"{v:.1f}", va="center", fontsize=5.3)
ax.set_title("NTP menurut Subsektor, Jan-Sep 2026")
ax.set_xlabel("NTP")
ax.tick_params(labelsize=5.3)
ax.grid(axis="y", visible=False)
simpan(fig, "fig07_subsektor_2026.png")

# ===================================================== 8. Scatter NTP vs inflasi
petani = bps_ntp[
    (bps_ntp["kategori"].astype(str).str.strip() == "Petani")
    & (bps_ntp["periode"].isin(BULAN_ORDER))
]
p = petani.groupby("wilayah")["nilai"].mean()
inf = bps_inf[bps_inf["periode"].isin(BULAN_ORDER)].groupby("wilayah")["nilai"].mean()
gab = pd.concat([p.rename("NTP"), inf.rename("Inflasi")], axis=1).dropna()
fig, ax = plt.subplots(figsize=(W, 2.6))
ax.scatter(gab["Inflasi"], gab["NTP"], s=9, color="#1b6ca8", alpha=0.85, edgecolor="white",
           linewidth=0.3)
for w, r in gab.iterrows():
    if (r["NTP"] > gab["NTP"].quantile(0.9) or r["NTP"] < gab["NTP"].quantile(0.1)
            or r["Inflasi"] > gab["Inflasi"].quantile(0.9)):
        ax.annotate(w.title(), (r["Inflasi"], r["NTP"]), fontsize=4.6,
                    xytext=(2, 1), textcoords="offset points")
korel = gab.corr().iloc[0, 1]
ax.set_title(f"NTP vs Inflasi YoY 2026 (r = {korel:.2f})")
ax.set_xlabel("Inflasi YoY (%)")
ax.set_ylabel("NTP")
simpan(fig, "fig08_scatter_ntp_inflasi_2026.png")

# ===================================================== 9. Uji veracity
cek = bulan.dropna(subset=["IT", "IB", "NTP"]).copy()
cek["hitung"] = cek["IT"] / cek["IB"] * 100
selisih = (cek["hitung"] - cek["NTP"]).abs()
fig, ax = plt.subplots(figsize=(W, 2.2))
ax.hist(selisih, bins=30, color="#2874a6")
ax.set_title("Uji Veracity: |(It/Ib x 100) - NTP|")
ax.set_xlabel("Selisih nilai")
ax.set_ylabel("Frekuensi")
print("   veracity: n =", len(selisih), "| mean", round(selisih.mean(), 4),
      "| max", round(selisih.max(), 3))
simpan(fig, "fig09_uji_veracity.png")

# ===================================================== 10. Volume data
master = pd.read_csv(PROC / "master_long.csv")
d_volume = pd.DataFrame({
    "Dataset": ["NTP prov\nbulanan", "NTP prov\ntahunan", "NTP nas\nbulanan",
                "Prov x\nsubsektor", "Inflasi\nYoY", "Master\nlong"],
    "Baris": [len(bulan), len(tahun), len(nas), len(bps_ntp), len(bps_inf), len(master)],
})
fig, ax = plt.subplots(figsize=(W, 2.3))
ax.bar(d_volume["Dataset"], d_volume["Baris"],
       color=["#2874a6"] * 3 + ["#16a085"] * 2 + ["#c0392b"], width=0.65)
for i, v in enumerate(d_volume["Baris"]):
    ax.text(i, v * 1.02, f"{v:,}", ha="center", fontsize=4.9)
ax.set_ylim(0, d_volume["Baris"].max() * 1.18)
ax.set_title("Volume Data per Dataset")
ax.set_ylabel("Jumlah baris")
ax.tick_params(axis="x", labelsize=4.9)
print("   volume:", d_volume["Baris"].tolist())
simpan(fig, "fig10_volume.png")

print("SELESAI. Figur kolom ada di", FIG)
