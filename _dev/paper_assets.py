"""Buat aset gambar untuk revisi PAPER.docx.

Menghasilkan flowchart, diagram arsitektur, alur Colab, dan confusion matrix
ke folder output/paper_figures. Semua angka confusion matrix berasal dari
backend/models/metadata.json sehingga tidak ada data sintetis.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "output" / "paper_figures"
OUT.mkdir(parents=True, exist_ok=True)

BIRU = "#2F5597"
BIRU_MUDA = "#EAF2FB"
HIJAU = "#1E7B4F"
HIJAU_MUDA = "#E7F6EE"
ORANGE = "#B45309"
ORANGE_MUDA = "#FDF1E3"
MERAH = "#B91C1C"
MERAH_MUDA = "#FDE8E8"
ABU = "#44546A"


def canvas(w: float, h: float):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fc=BIRU_MUDA, ec=BIRU, fs=10, bold=False, tc="#10233F"):
    patch = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.4,rounding_size=1.6",
        linewidth=1.4, edgecolor=ec, facecolor=fc,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fs,
        fontweight="bold" if bold else "normal", color=tc,
    )


def diamond(ax, cx, cy, w, h, text, fc=ORANGE_MUDA, ec=ORANGE, fs=9.5):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, linewidth=1.4, edgecolor=ec, facecolor=fc))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#10233F")


def arrow(ax, p1, p2, color=ABU, lw=1.6, dashed=False, style="-|>"):
    a = FancyArrowPatch(
        p1, p2, arrowstyle=style, mutation_scale=15, linewidth=lw,
        color=color, linestyle="--" if dashed else "-", shrinkA=2, shrinkB=2,
    )
    ax.add_patch(a)


def judul(ax, teks):
    ax.text(50, 97, teks, ha="center", va="top", fontsize=11.5,
            fontweight="bold", color="#10233F")


# ---------------------------------------------------------------------------
# 1. Alur NTP dan NTUP
# ---------------------------------------------------------------------------
def fig_ntp():
    fig, ax = canvas(9, 5.4)
    judul(ax, "Alur Hubungan Indeks Harga Penyusun NTP dan NTUP")
    box(ax, 4, 64, 30, 17,
        "It\nIndeks Harga Diterima Petani\n(harga hasil pertanian)", fs=9.5, bold=False)
    box(ax, 4, 36, 30, 17,
        "Ib\nIndeks Harga Dibayar Petani\n(konsumsi + biaya produksi)", fs=9.5)
    box(ax, 4, 8, 30, 17,
        "Ib-BPPBM\nBiaya Produksi & Penambahan\nBarang Modal", fs=9.5)
    box(ax, 58, 58, 38, 18,
        "NTP = (It / Ib) x 100\nDaya beli petani secara umum", fc=HIJAU_MUDA, ec=HIJAU, fs=10)
    box(ax, 58, 10, 38, 18,
        "NTUP = (It / Ib-BPPBM) x 100\nDaya beli terhadap biaya produksi",
        fc=ORANGE_MUDA, ec=ORANGE, fs=10)
    arrow(ax, (34, 72), (58, 70))
    arrow(ax, (34, 44), (58, 64))
    arrow(ax, (34, 20), (58, 19))
    arrow(ax, (34, 64), (34, 47), dashed=True, style="-|>")
    ax.text(35.5, 55, "komponen", fontsize=8.5, color=ABU, rotation=90, va="center")
    fig.savefig(OUT / "fig_ntp_alur.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 2. Kerangka 4V
# ---------------------------------------------------------------------------
def fig_4v():
    fig, ax = canvas(9.4, 4.6)
    judul(ax, "Kerangka Karakteristik 4V pada Data NTP")
    data = [
        ("Volume", "Jumlah baris, tabel,\ndan periode data", BIRU_MUDA, BIRU),
        ("Velocity", "Frekuensi pembaruan\nbulanan", HIJAU_MUDA, HIJAU),
        ("Variety", "Wilayah, waktu,\nsubsektor, indikator", ORANGE_MUDA, ORANGE),
        ("Veracity", "Sumber resmi dan\nuji konsistensi", MERAH_MUDA, MERAH),
    ]
    x = 2.5
    for nama, ket, fc, ec in data:
        box(ax, x, 28, 22, 34, f"{nama}\n\n{ket}", fc=fc, ec=ec, fs=10)
        x += 24
    arrow(ax, (13.5, 28), (13.5, 18), dashed=True)
    arrow(ax, (37.5, 28), (37.5, 18), dashed=True)
    arrow(ax, (61.5, 28), (61.5, 18), dashed=True)
    arrow(ax, (85.5, 28), (85.5, 18), dashed=True)
    box(ax, 10, 6, 80, 11,
        "Digunakan untuk menjelaskan karakteristik dan tantangan pengolahan data proyek",
        fc="#F4F6FA", ec=ABU, fs=10)
    fig.savefig(OUT / "fig_4v.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 3. Alur EDA
# ---------------------------------------------------------------------------
def fig_eda():
    fig, ax = canvas(6.6, 8.2)
    judul(ax, "Alur Exploratory Data Analysis (EDA)")
    langkah = [
        "Identifikasi sumber, struktur,\ndan tipe data",
        "Pemeriksaan nilai kosong,\nduplikat, dan outlier",
        "Statistik deskriptif dan\ndistribusi variabel",
        "Visualisasi tren waktu,\nwilayah, dan subsektor",
        "Analisis hubungan\nantarvariabel",
        "Perumusan temuan awal",
    ]
    y = 82
    for i, teks in enumerate(langkah):
        box(ax, 12, y, 76, 10, teks, fs=9.5,
            fc=BIRU_MUDA if i % 2 == 0 else "#F4F6FA")
        if i < len(langkah) - 1:
            arrow(ax, (50, y), (50, y - 3.2))
        y -= 13.2
    fig.savefig(OUT / "fig_eda_alur.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 4. Alur K-Means
# ---------------------------------------------------------------------------
def fig_kmeans():
    fig, ax = canvas(7.4, 8.0)
    judul(ax, "Alur Algoritma K-Means")
    box(ax, 16, 82, 68, 10, "Tentukan K dan standardisasi fitur (z-score)", fs=9.5)
    box(ax, 16, 67, 68, 10, "Inisialisasi centroid awal", fs=9.5)
    box(ax, 16, 52, 68, 10, "Hitung jarak dan alokasikan ke centroid terdekat", fs=9.5)
    box(ax, 16, 37, 68, 10, "Perbarui posisi centroid", fs=9.5)
    diamond(ax, 50, 21, 42, 16, "Konvergen?")
    box(ax, 12, 2, 44, 10, "Hasil cluster + evaluasi\nSilhouette Score", fc=HIJAU_MUDA, ec=HIJAU, fs=9)
    arrow(ax, (50, 82), (50, 77.4))
    arrow(ax, (50, 67), (50, 62.4))
    arrow(ax, (50, 52), (50, 47.4))
    arrow(ax, (50, 37), (50, 29.2))
    arrow(ax, (29, 21), (29, 12.2), color=HIJAU)
    ax.text(30.5, 16.5, "Ya", fontsize=9, color=HIJAU, fontweight="bold")
    arrow(ax, (71, 21), (86, 21), color=ORANGE)
    arrow(ax, (86, 21), (86, 57), color=ORANGE)
    arrow(ax, (86, 57), (84, 57), color=ORANGE)
    ax.text(87.5, 38, "Tidak", fontsize=9, color=ORANGE, rotation=90,
            va="center", fontweight="bold")
    fig.savefig(OUT / "fig_kmeans_alur.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 5. Alur Random Forest
# ---------------------------------------------------------------------------
def fig_rf():
    fig, ax = canvas(9.4, 5.8)
    judul(ax, "Alur Ensemble Random Forest")
    box(ax, 3, 40, 20, 20, "Data latih", fs=10.5, bold=True)
    for i, y in enumerate([70, 43, 16]):
        box(ax, 31, y, 22, 13, f"Bootstrap sample {i + 1}", fs=9, fc="#F4F6FA")
        arrow(ax, (23, 50), (31, y + 6.5))
    for i, y in enumerate([70, 43, 16]):
        box(ax, 60, y, 16, 13, f"Pohon {i + 1}", fs=9, fc=HIJAU_MUDA, ec=HIJAU)
        arrow(ax, (53, y + 6.5), (60, y + 6.5))
    box(ax, 82, 36, 15, 28,
        "Agregasi\n\nRegresi:\nrata-rata\n\nKlasifikasi:\nvoting", fs=8.5,
        fc=ORANGE_MUDA, ec=ORANGE)
    arrow(ax, (76, 76.5), (82, 58))
    arrow(ax, (76, 49.5), (82, 50))
    arrow(ax, (76, 22.5), (82, 42))
    box(ax, 26, 2, 48, 9,
        "Keluaran: prediksi nilai atau kelas arah NTP",
        fc="#F4F6FA", ec=ABU, fs=9.5)
    arrow(ax, (89, 36), (60, 11))
    fig.savefig(OUT / "fig_rf_alur.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 6. Pipeline penelitian
# ---------------------------------------------------------------------------
def fig_pipeline_penelitian():
    fig, ax = canvas(9.6, 6.3)
    judul(ax, "Arsitektur Desain dan Tahapan Penelitian AGRIVISTA")
    tahap = [
        ("1. Pengumpulan\nData", BIRU_MUDA, BIRU),
        ("2. Preprocessing\n& Pembersihan", BIRU_MUDA, BIRU),
        ("3. Integrasi Data\n(wide & long)", BIRU_MUDA, BIRU),
        ("4. EDA &\nAnalisis 4V", HIJAU_MUDA, HIJAU),
        ("5. Rekayasa\nFitur", HIJAU_MUDA, HIJAU),
        ("6. Pemodelan\nK-Means & RF", ORANGE_MUDA, ORANGE),
        ("7. Evaluasi &\nBenchmark", ORANGE_MUDA, ORANGE),
        ("8. Implementasi\nWeb AGRIVISTA", MERAH_MUDA, MERAH),
    ]
    pos = [
        (2, 64), (26.5, 64), (51, 64), (75.5, 64),
        (75.5, 30), (51, 30), (26.5, 30), (2, 30),
    ]
    for (teks, fc, ec), (x, y) in zip(tahap, pos):
        box(ax, x, y, 22.5, 17, teks, fc=fc, ec=ec, fs=9.5)
    arrow(ax, (24.5, 72.5), (26.5, 72.5))
    arrow(ax, (49, 72.5), (51, 72.5))
    arrow(ax, (73.5, 72.5), (75.5, 72.5))
    arrow(ax, (86.7, 64), (86.7, 47))
    arrow(ax, (75.5, 38.5), (73.5, 38.5))
    arrow(ax, (51, 38.5), (49, 38.5))
    arrow(ax, (26.5, 38.5), (24.5, 38.5))
    box(ax, 18, 6, 64, 12,
        "Semua tahap memakai data resmi BPS/Kementan tanpa data sintetis",
        fc="#F4F6FA", ec=ABU, fs=9.5)
    fig.savefig(OUT / "fig_pipeline_penelitian.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 7. Fitur deret waktu
# ---------------------------------------------------------------------------
def fig_feature():
    fig, ax = canvas(9.6, 4.8)
    judul(ax, "Pembentukan Fitur Deret Waktu dari Nilai NTP")
    bulan = ["t-12", "t-6", "t-3", "t-2", "t-1", "t", "t+1"]
    x0, w, gap = 4, 12, 1.6
    for i, b in enumerate(bulan):
        fc = MERAH_MUDA if b == "t+1" else (HIJAU_MUDA if b == "t" else BIRU_MUDA)
        ec = MERAH if b == "t+1" else (HIJAU if b == "t" else BIRU)
        box(ax, x0 + i * (w + gap), 55, w, 12, b, fc=fc, ec=ec, fs=10, bold=True)
    ax.text(4, 72, "Periode historis", fontsize=9.5, color=BIRU, fontweight="bold")
    ax.text(78, 72, "Target", fontsize=9.5, color=MERAH, fontweight="bold")
    ket = [
        ("ntp_lag_12", "nilai t-12", MERAH_MUDA, MERAH),
        ("ntp_lag_6", "nilai t-6", BIRU_MUDA, BIRU),
        ("rolling3 / rolling6", "rata-rata 3 dan 6 periode", HIJAU_MUDA, HIJAU),
        ("selisih_1 / selisih_12", "perubahan NTP", ORANGE_MUDA, ORANGE),
        ("bulan_sin / bulan_cos", "siklus musiman", "#F4F6FA", ABU),
    ]
    y = 38
    for i, (nama, arti, fc, ec) in enumerate(ket):
        box(ax, 4 + (i % 2) * 47, y, 44, 10, f"{nama} = {arti}", fc=fc, ec=ec, fs=9)
        if i % 2 == 1:
            y -= 14
    arrow(ax, (52, 55), (52, 42), dashed=True)
    fig.savefig(OUT / "fig_feature_deret.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 8. Pipeline ML
# ---------------------------------------------------------------------------
def fig_ml_pipeline():
    fig, ax = canvas(9.6, 6.2)
    judul(ax, "Pipeline EDA, Pemodelan, dan Evaluasi")
    box(ax, 34, 82, 32, 10, "Data terintegrasi\n(master_long.csv)", fs=9.5)
    box(ax, 34, 66, 32, 10, "EDA dan analisis 4V", fs=9.5, fc=HIJAU_MUDA, ec=HIJAU)
    box(ax, 34, 50, 32, 10, "Feature table\n(lag, rolling, musiman)", fs=9.5, fc=HIJAU_MUDA, ec=HIJAU)
    box(ax, 2, 27, 28, 14, "K-Means\n(clustering provinsi)", fs=9, fc=ORANGE_MUDA, ec=ORANGE)
    box(ax, 36, 27, 28, 14, "RF Regression\n(prediksi nilai NTP)", fs=9, fc=ORANGE_MUDA, ec=ORANGE)
    box(ax, 70, 27, 28, 14, "RF Classification\n(arah Naik/Turun)", fs=9, fc=ORANGE_MUDA, ec=ORANGE)
    box(ax, 18, 7, 64, 11,
        "Evaluasi metrik dan baseline + benchmark pandas vs Spark",
        fc=MERAH_MUDA, ec=MERAH, fs=9.5)
    arrow(ax, (50, 82), (50, 76))
    arrow(ax, (50, 66), (50, 60))
    arrow(ax, (44, 50), (16, 41))
    arrow(ax, (50, 50), (50, 41))
    arrow(ax, (56, 50), (84, 41))
    arrow(ax, (16, 27), (34, 18))
    arrow(ax, (50, 27), (50, 18))
    arrow(ax, (84, 27), (66, 18))
    fig.savefig(OUT / "fig_ml_pipeline.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 9. Arsitektur sistem
# ---------------------------------------------------------------------------
def fig_arsitektur():
    fig, ax = canvas(9.8, 6.4)
    judul(ax, "Arsitektur Sistem AGRIVISTA")
    box(ax, 4, 74, 92, 16,
        "Frontend (React + Vite + TypeScript + Tailwind CSS)\n"
        "Recharts untuk grafik, Leaflet untuk peta, 6 halaman analisis",
        fc=BIRU_MUDA, ec=BIRU, fs=9.5, bold=False)
    box(ax, 4, 47, 92, 16,
        "Backend FastAPI\n"
        "Router: meta, tren, clusters, forecast, classify, benchmark",
        fc=HIJAU_MUDA, ec=HIJAU, fs=9.5)
    box(ax, 4, 6, 43, 28,
        "Lapisan Data\n\ndata/processed/*.csv\nmaster_long, ntp_nasional_bulanan,\n"
        "ntp_prov_bulanan, integrasi_*, feature_table_ml",
        fc=ORANGE_MUDA, ec=ORANGE, fs=8.8)
    box(ax, 53, 6, 43, 28,
        "Lapisan Model\n\nbackend/models/*.pkl\nkmeans, rf_regresi_*, rf_klasifikasi_*\n"
        "metadata.json + reference_bulanan.csv",
        fc=MERAH_MUDA, ec=MERAH, fs=8.8)
    arrow(ax, (50, 74), (50, 63), style="<|-|>")
    ax.text(51, 68, "HTTP / JSON", fontsize=8.5, color=ABU)
    arrow(ax, (30, 47), (25, 34.5), style="<|-|>")
    arrow(ax, (70, 47), (75, 34.5), style="<|-|>")
    ax.text(8, 2.5, "FastAPI juga menyajikan hasil build frontend (dist) sehingga deploy cukup satu layanan.",
            fontsize=8.3, color=ABU)
    fig.savefig(OUT / "fig_arsitektur.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 10. Alur Google Colab
# ---------------------------------------------------------------------------
def fig_colab():
    fig, ax = canvas(9.6, 4.4)
    judul(ax, "Alur Reproduksi Kode di Google Colab")
    langkah = [
        ("Buka\nGoogle Colab", BIRU_MUDA, BIRU),
        ("Clone repo /\nunggah data", BIRU_MUDA, BIRU),
        ("Install\ndependensi", HIJAU_MUDA, HIJAU),
        ("Jalankan\nnotebook", ORANGE_MUDA, ORANGE),
        ("Ekspor hasil\ndan gambar", MERAH_MUDA, MERAH),
    ]
    x = 1.5
    for i, (teks, fc, ec) in enumerate(langkah):
        box(ax, x, 42, 17, 22, teks, fc=fc, ec=ec, fs=9.5)
        if i < len(langkah) - 1:
            arrow(ax, (x + 17, 53), (x + 19.3, 53))
        x += 19.3
    box(ax, 6, 8, 88, 20,
        "Notebook: EDA_NTP.ipynb, ML_NTP.ipynb, Benchmark_Spark.ipynb\n"
        "Data dan model disimpan di repositori agar hasil dapat direproduksi.",
        fc="#F4F6FA", ec=ABU, fs=9)
    fig.savefig(OUT / "fig_colab_alur.png", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


# ---------------------------------------------------------------------------
# 11. Confusion matrix
# ---------------------------------------------------------------------------
def fig_confusion():
    meta = json.loads((BASE / "backend" / "models" / "metadata.json").read_text(encoding="utf-8"))
    for nama, kunci, judul_cm in [
        ("fig_cm_nasional.png", "klasifikasi_nasional", "Confusion Matrix Klasifikasi Nasional"),
        ("fig_cm_provinsi.png", "klasifikasi_provinsi", "Confusion Matrix Klasifikasi Provinsi"),
    ]:
        info = meta["metrik"][kunci]
        cm = np.array(info["confusion_matrix"])
        labels = info["labels"]
        fig, ax = plt.subplots(figsize=(5.2, 4.4), dpi=200)
        im = ax.imshow(cm, cmap="Blues")
        ax.set_xticks(range(len(labels)))
        ax.set_yticks(range(len(labels)))
        ax.set_xticklabels([f"Prediksi {x}" for x in labels], fontsize=9)
        ax.set_yticklabels([f"Aktual {x}" for x in labels], fontsize=9)
        for i in range(cm.shape[0]):
            for j in range(cm.shape[1]):
                ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                        fontsize=13, fontweight="bold",
                        color="white" if cm[i, j] > cm.max() / 2 else "#10233F")
        ax.set_title(judul_cm, fontsize=11, fontweight="bold", pad=10)
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
        fig.tight_layout()
        fig.savefig(OUT / nama, bbox_inches="tight", pad_inches=0.15)
        plt.close(fig)
        print("confusion matrix", kunci, cm.tolist())


if __name__ == "__main__":
    fig_ntp()
    fig_4v()
    fig_eda()
    fig_kmeans()
    fig_rf()
    fig_pipeline_penelitian()
    fig_feature()
    fig_ml_pipeline()
    fig_arsitektur()
    fig_colab()
    fig_confusion()
    print("Selesai. Aset ada di", OUT)
    for f in sorted(OUT.glob("*.png")):
        print(" -", f.name)
