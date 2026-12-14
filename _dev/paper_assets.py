"""Buat aset gambar untuk PAPER.docx pada lebar satu kolom jurnal (8,5 cm).

Paper memakai tata letak dua kolom dengan lebar kolom 8,9 cm. Semua diagram
karena itu digambar pada kanvas 3,35 inci (8,5 cm) agar teks tetap terbaca
ketika gambar ditampilkan 8,4 cm. Angka confusion matrix diambil dari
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

# Lebar kanvas = lebar kolom paper (3,35 inci = 8,5 cm).
W = 3.35

BIRU = "#2F5597"
BIRU_MUDA = "#EAF2FB"
HIJAU = "#1E7B4F"
HIJAU_MUDA = "#E7F6EE"
ORANGE = "#B45309"
ORANGE_MUDA = "#FDF1E3"
MERAH = "#B91C1C"
MERAH_MUDA = "#FDE8E8"
ABU = "#44546A"
ABU_MUDA = "#F4F6FA"


def canvas(h: float):
    fig, ax = plt.subplots(figsize=(W, h), dpi=320)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, fc=BIRU_MUDA, ec=BIRU, fs=6.8, bold=False, tc="#10233F"):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.3,rounding_size=1.4",
            linewidth=0.9, edgecolor=ec, facecolor=fc,
        )
    )
    artist = ax.text(
        x + w / 2, y + h / 2, text,
        ha="center", va="center", fontsize=fs, linespacing=1.35,
        fontweight="bold" if bold else "normal", color=tc,
    )
    _KOTAK.append((ax, x, y, w, h, text, fs, artist))


# Daftar kotak yang digambar, dipakai pemeriksa luapan teks di simpan().
_KOTAK: list = []
MASALAH: list[str] = []


def _cek_luapan(nama: str, fig) -> None:
    """Pastikan tidak ada teks yang keluar dari kotak pembungkus/kanvas."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ax, x, y, w, h, text, fs, _ in _KOTAK:
        if ax.figure is not fig:
            continue
        inv = ax.transData.inverted()
        for baris in text.split("\n"):
            if not baris.strip():
                continue
            sementara = ax.text(0, 0, baris, fontsize=fs)
            bb = sementara.get_window_extent(renderer)
            lebar = abs(inv.transform((bb.x1, 0))[0] - inv.transform((bb.x0, 0))[0])
            sementara.remove()
            if lebar > w - 1.0:
                MASALAH.append(f"{nama}: teks {baris!r} lebar {lebar:.1f} > kotak {w}")
        n_baris = max(len(text.split("\n")), 1)
        tinggi = n_baris * fs * 1.35 / (fig.get_size_inches()[1] * 72) * 100
        if tinggi > h - 1.0:
            MASALAH.append(f"{nama}: tinggi teks {tinggi:.1f} > kotak {h} (fs={fs})")

    # Teks bebas (judul/ catatan) tidak boleh melewati kanvas 0-100.
    for ax in fig.axes:
        inv = ax.transData.inverted()
        for t in ax.texts:
            bb = t.get_window_extent(renderer)
            xs, ys = [], []
            for px, py in ((bb.x0, bb.y0), (bb.x1, bb.y0), (bb.x0, bb.y1), (bb.x1, bb.y1)):
                px_d, py_d = inv.transform((px, py))
                xs.append(px_d)
                ys.append(py_d)
            if min(xs) < -0.5 or max(xs) > 100.5 or min(ys) < -1 or max(ys) > 100.5:
                MASALAH.append(
                    f"{nama}: teks {t.get_text().splitlines()[0][:30]!r} keluar kanvas "
                    f"({min(xs):.1f}-{max(xs):.1f})"
                )
    _KOTAK.clear()


def diamond(ax, cx, cy, w, h, text, fs=6.8):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, linewidth=0.9, edgecolor=ORANGE, facecolor=ORANGE_MUDA))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, color="#10233F")


def arrow(ax, p1, p2, color=ABU, lw=0.9, dashed=False, style="-|>"):
    ax.add_patch(
        FancyArrowPatch(
            p1, p2, arrowstyle=style, mutation_scale=8, linewidth=lw,
            color=color, linestyle="--" if dashed else "-", shrinkA=1, shrinkB=1,
        )
    )


def judul(ax, teks, fs=8.2):
    ax.text(50, 97.5, teks, ha="center", va="top", fontsize=fs, fontweight="bold", color="#10233F")


def simpan(fig, nama):
    _cek_luapan(nama, fig)
    fig.savefig(OUT / nama, bbox_inches="tight", pad_inches=0.04, facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------------------
# 1. Alur NTP dan NTUP
# ---------------------------------------------------------------------------
def fig_ntp():
    fig, ax = canvas(3.9)
    judul(ax, "Alur Penyusun NTP dan NTUP")
    box(ax, 2, 70, 44, 13, "It\nHarga diterima petani", fs=6.6)
    box(ax, 2, 51, 44, 13, "Ib\nHarga dibayar petani\n(Ib-KRT + Ib-BPPBM)", fs=6.6)
    box(ax, 2, 32, 44, 13, "Ib-BPPBM\nBiaya produksi &\nbarang modal", fs=6.6)
    box(ax, 52, 61, 46, 22, "NTP = (It / Ib) x 100\nDaya beli umum", fc=HIJAU_MUDA, ec=HIJAU, fs=6.6)
    box(ax, 52, 27, 46, 22, "NTUP = (It / Ib-BPPBM)\nx 100\nDaya beli thd produksi",
        fc=ORANGE_MUDA, ec=ORANGE, fs=6.6)
    arrow(ax, (46, 77.5), (52, 73))
    arrow(ax, (46, 57.5), (52, 67))
    arrow(ax, (46, 38.5), (52, 38))
    arrow(ax, (24, 51), (24, 45), dashed=True)
    simpan(fig, "fig_ntp_alur.png")


# ---------------------------------------------------------------------------
# 2. Kerangka 4V
# ---------------------------------------------------------------------------
def fig_4v():
    fig, ax = canvas(3.1)
    judul(ax, "Kerangka 4V pada Data NTP")
    data = [
        ("Volume", "Jumlah baris,\ntabel, periode", BIRU_MUDA, BIRU, 2, 54),
        ("Velocity", "Pembaruan\nbulanan", HIJAU_MUDA, HIJAU, 51, 54),
        ("Variety", "Wilayah, waktu,\nindikator", ORANGE_MUDA, ORANGE, 2, 26),
        ("Veracity", "Sumber resmi,\nuji konsistensi", MERAH_MUDA, MERAH, 51, 26),
    ]
    for nama, ket, fc, ec, x, y in data:
        box(ax, x, y, 47, 24, f"{nama}\n{ket}", fc=fc, ec=ec, fs=6.6)
    box(ax, 6, 4, 88, 12, "Menjelaskan karakteristik dan tantangan\npengolahan data proyek",
        fc=ABU_MUDA, ec=ABU, fs=6.3)
    for x in (25.5, 74.5):
        arrow(ax, (x, 26), (x, 16.5), dashed=True)
    simpan(fig, "fig_4v.png")


# ---------------------------------------------------------------------------
# 3. Alur EDA
# ---------------------------------------------------------------------------
def fig_eda():
    fig, ax = canvas(4.3)
    judul(ax, "Alur Exploratory Data Analysis")
    langkah = [
        "Identifikasi sumber, struktur, tipe data",
        "Pemeriksaan nilai kosong, duplikat, outlier",
        "Statistik deskriptif dan distribusi",
        "Visualisasi tren, wilayah, subsektor",
        "Analisis hubungan antarvariabel",
        "Perumusan temuan awal",
    ]
    y = 80
    for i, teks in enumerate(langkah):
        box(ax, 4, y, 92, 9, teks, fs=6.3,
            fc=BIRU_MUDA if i % 2 == 0 else ABU_MUDA)
        if i < len(langkah) - 1:
            arrow(ax, (50, y), (50, y - 3.2))
        y -= 12.2
    simpan(fig, "fig_eda_alur.png")


# ---------------------------------------------------------------------------
# 4. Alur K-Means
# ---------------------------------------------------------------------------
def fig_kmeans():
    fig, ax = canvas(4.3)
    judul(ax, "Alur Algoritma K-Means")
    box(ax, 4, 79, 84, 9, "Tentukan K dan standardisasi (z-score)", fs=6.4)
    box(ax, 4, 65, 84, 9, "Inisialisasi centroid awal", fs=6.4)
    box(ax, 4, 51, 84, 9, "Hitung jarak, alokasikan ke centroid terdekat", fs=6.4)
    box(ax, 4, 37, 84, 9, "Perbarui posisi centroid", fs=6.4)
    diamond(ax, 46, 23, 52, 13, "Konvergen?")
    box(ax, 8, 4, 58, 9, "Cluster + evaluasi Silhouette", fc=HIJAU_MUDA, ec=HIJAU, fs=6.4)
    arrow(ax, (46, 79), (46, 74.4))
    arrow(ax, (46, 65), (46, 60.4))
    arrow(ax, (46, 51), (46, 46.4))
    arrow(ax, (46, 37), (46, 29.9))
    arrow(ax, (20, 23), (20, 13.3), color=HIJAU)
    ax.text(21.5, 18, "Ya", fontsize=6, color=HIJAU, fontweight="bold")
    arrow(ax, (72, 23), (92, 23), color=ORANGE)
    arrow(ax, (92, 23), (92, 69), color=ORANGE)
    arrow(ax, (92, 69), (88, 69), color=ORANGE)
    ax.text(93.5, 46, "Tidak", fontsize=6, color=ORANGE, rotation=90, va="center",
            fontweight="bold")
    simpan(fig, "fig_kmeans_alur.png")


# ---------------------------------------------------------------------------
# 5. Alur Random Forest
# ---------------------------------------------------------------------------
def fig_rf():
    fig, ax = canvas(4.3)
    judul(ax, "Alur Ensemble Random Forest")
    box(ax, 22, 80, 56, 9, "Data latih", fs=6.8, bold=True)
    for y in (62, 50, 38):
        box(ax, 2, y, 44, 8, "Bootstrap sample", fs=6.2, fc=ABU_MUDA)
        box(ax, 54, y, 44, 8, "Pohon keputusan", fs=6.2, fc=HIJAU_MUDA, ec=HIJAU)
        arrow(ax, (46, y + 4), (54, y + 4))
    arrow(ax, (50, 80), (24, 70.4))
    arrow(ax, (50, 80), (24, 58.4))
    arrow(ax, (50, 80), (24, 46.4))
    box(ax, 4, 20, 92, 11,
        "Agregasi: rata-rata (regresi)\natau voting (klasifikasi)",
        fc=ORANGE_MUDA, ec=ORANGE, fs=6.4)
    box(ax, 4, 4, 92, 10, "Prediksi nilai atau kelas arah NTP", fc=ABU_MUDA, ec=ABU, fs=6.4)
    for x in (24, 50, 76):
        arrow(ax, (x, 38), (x, 31.4))
    arrow(ax, (50, 20), (50, 14.4))
    simpan(fig, "fig_rf_alur.png")


# ---------------------------------------------------------------------------
# 6. Pipeline penelitian (snake 2 kolom)
# ---------------------------------------------------------------------------
def fig_pipeline_penelitian():
    fig, ax = canvas(4.3)
    judul(ax, "Tahapan Penelitian AGRIVISTA")
    tahap = [
        ("1. Pengumpulan data", BIRU_MUDA, BIRU, 2, 76, 6.2),
        ("2. Preprocessing", BIRU_MUDA, BIRU, 2, 60, 6.2),
        ("3. Integrasi (wide/long)", BIRU_MUDA, BIRU, 2, 44, 6.2),
        ("4. EDA dan analisis 4V", HIJAU_MUDA, HIJAU, 2, 28, 6.2),
        ("5. Rekayasa fitur", HIJAU_MUDA, HIJAU, 52, 28, 6.2),
        ("6. K-Means dan RF", ORANGE_MUDA, ORANGE, 52, 44, 6.2),
        # Font dikecilkan agar teks panjang tetap di dalam kotak 46.
        ("7. Evaluasi dan benchmark", ORANGE_MUDA, ORANGE, 52, 60, 5.7),
        ("8. Web AGRIVISTA", MERAH_MUDA, MERAH, 52, 76, 6.2),
    ]
    for teks, fc, ec, x, y, fs in tahap:
        box(ax, x, y, 46, 11, teks, fc=fc, ec=ec, fs=fs)
    for y in (76, 60, 44):
        arrow(ax, (25, y), (25, y - 5.4))
    arrow(ax, (48, 33.5), (52, 33.5))
    for y in (28, 44, 60):
        arrow(ax, (75, y + 11), (75, y + 16.4))
    box(ax, 4, 8, 92, 12, "Seluruh tahap memakai data resmi\nBPS dan Kementan (tanpa data sintetis)",
        fc=ABU_MUDA, ec=ABU, fs=6.1)
    arrow(ax, (50, 28), (50, 20.6))
    simpan(fig, "fig_pipeline_penelitian.png")


# ---------------------------------------------------------------------------
# 7. Fitur deret waktu
# ---------------------------------------------------------------------------
def fig_feature():
    fig, ax = canvas(4.0)
    judul(ax, "Fitur Deret Waktu dari Nilai NTP")
    baris1 = [("t-12", 2), ("t-6", 35), ("t-3", 68)]
    baris2 = [("t-2", 2), ("t-1", 26), ("t", 50), ("t+1", 74)]
    for teks, x in baris1:
        box(ax, x, 82, 30, 8, teks, fc=BIRU_MUDA, ec=BIRU, fs=6.6, bold=True)
    for teks, x in baris2:
        fc, ec = (MERAH_MUDA, MERAH) if teks == "t+1" else ((HIJAU_MUDA, HIJAU) if teks == "t" else (BIRU_MUDA, BIRU))
        box(ax, x, 70, 22, 8, teks, fc=fc, ec=ec, fs=6.6, bold=True)
    ax.text(50, 91, "periode historis dan target", ha="center", fontsize=5.8, color=ABU)
    ket = [
        ("ntp_lag_12, ntp_lag_6 = nilai t-12 dan t-6"),
        ("rolling3, rolling6 = rata-rata 3 dan 6 periode"),
        ("selisih_1, selisih_12 = perubahan NTP"),
        ("bulan_sin, bulan_cos = siklus musiman"),
    ]
    y = 54
    for teks in ket:
        box(ax, 2, y, 96, 9, teks, fc=ABU_MUDA, ec=ABU, fs=5.9)
        y -= 12
    arrow(ax, (50, 70), (50, 63.6), dashed=True)
    simpan(fig, "fig_feature_deret.png")


# ---------------------------------------------------------------------------
# 8. Pipeline ML
# ---------------------------------------------------------------------------
def fig_ml_pipeline():
    fig, ax = canvas(4.3)
    judul(ax, "Pipeline EDA, Pemodelan, Evaluasi")
    langkah = [
        ("Data terintegrasi master_long.csv", BIRU_MUDA, BIRU),
        ("EDA dan analisis 4V", HIJAU_MUDA, HIJAU),
        ("Feature table (lag, rolling, musiman)", HIJAU_MUDA, HIJAU),
        ("K-Means: clustering provinsi", ORANGE_MUDA, ORANGE),
        ("RF Regression: prediksi nilai NTP", ORANGE_MUDA, ORANGE),
        ("RF Classification: arah Naik/Turun", ORANGE_MUDA, ORANGE),
        ("Evaluasi, baseline, benchmark Spark", MERAH_MUDA, MERAH),
    ]
    y = 80
    for i, (teks, fc, ec) in enumerate(langkah):
        box(ax, 2, y, 96, 9, teks, fc=fc, ec=ec, fs=6.1)
        if i < len(langkah) - 1:
            arrow(ax, (50, y), (50, y - 3.1))
        y -= 12.1
    simpan(fig, "fig_ml_pipeline.png")


# ---------------------------------------------------------------------------
# 9. Arsitektur sistem
# ---------------------------------------------------------------------------
def fig_arsitektur():
    fig, ax = canvas(4.2)
    judul(ax, "Arsitektur Sistem AGRIVISTA")
    box(ax, 2, 74, 96, 14,
        "Frontend: React + Vite + TypeScript\nTailwind, Recharts, Leaflet (6 halaman)",
        fc=BIRU_MUDA, ec=BIRU, fs=6.2)
    box(ax, 2, 55, 96, 14,
        "Backend FastAPI\nmeta, tren, clusters, forecast,\nclassify, benchmark",
        fc=HIJAU_MUDA, ec=HIJAU, fs=6.0)
    box(ax, 2, 26, 47, 23,
        "Lapisan data\n\ndata/processed/*.csv\nmaster_long.csv,\nntp_*, feature_table",
        fc=ORANGE_MUDA, ec=ORANGE, fs=5.6)
    box(ax, 51, 26, 47, 23,
        "Lapisan model\n\nbackend/models/*.pkl\nmetadata.json,\nreference_bulanan.csv",
        fc=MERAH_MUDA, ec=MERAH, fs=5.6)
    arrow(ax, (50, 74), (50, 69.4), style="<|-|>")
    ax.text(51, 71.6, "HTTP/JSON", fontsize=5.4, color=ABU)
    arrow(ax, (25, 55), (25, 49.4), style="<|-|>")
    arrow(ax, (75, 55), (75, 49.4), style="<|-|>")
    ax.text(50, 19, "FastAPI juga menyajikan build frontend (dist)\nsehingga deploy cukup satu layanan.",
            ha="center", fontsize=5.4, color=ABU)
    simpan(fig, "fig_arsitektur.png")


# ---------------------------------------------------------------------------
# 10. Alur Google Colab
# ---------------------------------------------------------------------------
def fig_colab():
    fig, ax = canvas(4.2)
    judul(ax, "Alur Reproduksi Kode di Google Colab")
    langkah = [
        ("Buka Google Colab", BIRU_MUDA, BIRU),
        ("Clone repo / unggah data", BIRU_MUDA, BIRU),
        ("Pasang dependensi", HIJAU_MUDA, HIJAU),
        ("Jalankan notebook berurutan", ORANGE_MUDA, ORANGE),
        ("Ekspor gambar dan metrik", MERAH_MUDA, MERAH),
    ]
    y = 80
    for i, (teks, fc, ec) in enumerate(langkah):
        box(ax, 2, y, 96, 9, f"{i + 1}. {teks}", fc=fc, ec=ec, fs=6.3)
        if i < len(langkah) - 1:
            arrow(ax, (50, y), (50, y - 3.1))
        y -= 12.2
    box(ax, 4, 4, 92, 12,
        "Notebook: EDA_NTP, ML_NTP,\nBenchmark_Spark (di repositori)",
        fc=ABU_MUDA, ec=ABU, fs=6.1)
    arrow(ax, (50, 20), (50, 16.4))
    simpan(fig, "fig_colab_alur.png")


# ---------------------------------------------------------------------------
# 11. Confusion matrix
# ---------------------------------------------------------------------------
def fig_confusion():
    meta = json.loads((BASE / "backend" / "models" / "metadata.json").read_text(encoding="utf-8"))
    for nama, kunci, judul_cm in [
        ("fig_cm_nasional.png", "klasifikasi_nasional", "Confusion Matrix Nasional"),
        ("fig_cm_provinsi.png", "klasifikasi_provinsi", "Confusion Matrix Provinsi"),
    ]:
        info = meta["metrik"][kunci]
        cm = np.array(info["confusion_matrix"])
        labels = info["labels"]
        fig, ax = plt.subplots(figsize=(3.2, 2.9), dpi=320)
        im = ax.imshow(cm, cmap="Blues")
        ax.set_xticks(range(len(labels)))
        ax.set_yticks(range(len(labels)))
        ax.set_xticklabels([f"Pred. {x}" for x in labels], fontsize=6)
        ax.set_yticklabels([f"Aktual {x}" for x in labels], fontsize=6)
        for i in range(cm.shape[0]):
            for j in range(cm.shape[1]):
                ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                        fontsize=8, fontweight="bold",
                        color="white" if cm[i, j] > cm.max() / 2 else "#10233F")
        ax.set_title(judul_cm, fontsize=7, fontweight="bold", pad=6)
        cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
        cb.ax.tick_params(labelsize=5)
        fig.tight_layout()
        fig.savefig(OUT / nama, bbox_inches="tight", pad_inches=0.04)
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
    if MASALAH:
        print("\nPERINGATAN: ada teks yang keluar dari kotak/kanvas:")
        for m in MASALAH:
            print(" -", m)
        raise SystemExit(1)
    print("Pemeriksa luapan teks: bersih (0 pelanggaran).")
    print("Selesai. Aset ada di", OUT)
    for f in sorted(OUT.glob("*.png")):
        print(" -", f.name)
