"""Bangun laporan akhir UAS NTP dalam format DOCX.

Angka metrik diambil dari metadata hasil pelatihan; contoh prediksi/klasifikasi
diambil dari API yang sedang berjalan (jika tersedia). Screenshot diambil dari
output/screenshots yang sudah dibuat terpisah.
"""

from __future__ import annotations

import json
from pathlib import Path

import requests
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parents[1]
META = json.loads((BASE / "backend" / "models" / "metadata.json").read_text(encoding="utf-8"))
SHOT = BASE / "output" / "screenshots"
OUT = BASE / "docs" / "230411100098_Muhammad Azhari_NTP_UAS.docx"
API = "http://127.0.0.1:8000"


def api_get(path: str, args: dict | None = None):
    try:
        r = requests.get(API + path, params=args or {}, timeout=20)
        return r.json() if r.ok else None
    except Exception:
        return None


def api_post(path: str, body: dict):
    try:
        r = requests.post(API + path, json=body, timeout=20)
        return r.json() if r.ok else None
    except Exception:
        return None


def tambah_judul(doc: Document, teks: str, level: int = 1):
    p = doc.add_heading(teks, level=level)
    for run in p.runs:
        run.font.color.rgb = RGBColor(15, 23, 42)
    return p


def tambah_tabel(doc: Document, header: list[str], baris: list[list[str]]):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Light Grid Accent 1"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(header):
        t.rows[0].cells[i].text = h
    for b in baris:
        sel = t.add_row().cells
        for i, v in enumerate(b):
            sel[i].text = str(v)
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9)
    return t


def tambah_gambar(doc: Document, nama: str, caption: str):
    path = SHOT / nama
    if not path.exists():
        return
    doc.add_picture(str(path), width=Cm(16.0))
    p = doc.paragraphs[-1]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = doc.add_paragraph(caption)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in c.runs:
        run.italic = True
        run.font.size = Pt(9)


def main() -> None:
    doc = Document()
    gaya = doc.styles["Normal"]
    gaya.font.name = "Calibri"
    gaya.font.size = Pt(11)
    for section in doc.sections:
        section.top_margin = Cm(2.2)
        section.bottom_margin = Cm(2.2)
        section.left_margin = Cm(2.4)
        section.right_margin = Cm(2.4)

    # Sampul
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("LAPORAN AKHIR UAS")
    r.bold = True
    r.font.size = Pt(16)
    r.font.color.rgb = RGBColor(180, 83, 9)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Analisis Nilai Tukar Petani (NTP)\nmelalui Website Machine Learning")
    r.bold = True
    r.font.size = Pt(22)

    doc.add_paragraph()
    tambah_tabel(doc, ["Keterangan", "Nilai"], [
        ["Mata kuliah", "Analisis Big Data (Semester 7)"],
        ["Mahasiswa", "Muhammad Azhari"],
        ["NIM", "230411100098"],
        ["Topik", "Nilai Tukar Petani (NTP) — BPS & Kementan"],
        ["Tanggal", "23 November 2026"],
    ])
    doc.add_page_break()

    tambah_judul(doc, "1. Pendahuluan", 1)
    doc.add_paragraph(
        "Nilai Tukar Petani (NTP) adalah indikator daya beli petani yang membandingkan indeks "
        "harga yang diterima petani dengan indeks harga yang dibayar petani. Projek ini "
        "melanjutkan hasil UTS berupa EDA dan presentasi menjadi aplikasi web yang memuat "
        "tiga fitur machine learning: clustering, prediksi, dan klasifikasi."
    )
    doc.add_paragraph("Rumusan masalah:", style="List Bullet")
    doc.add_paragraph("Bagaimana data NTP memenuhi karakteristik 4V Big Data?", style="List Bullet")
    doc.add_paragraph(
        "Bagaimana machine learning dapat memberikan ringkasan, perkiraan, dan klasifikasi "
        "yang berguna bagi analisis NTP?", style="List Bullet"
    )
    doc.add_paragraph(
        "Bagaimana hasil tersebut disajikan melalui website modern yang dapat diakses akhir?"
        , style="List Bullet"
    )

    tambah_judul(doc, "2. Data dan Karakteristik 4V", 1)
    tambah_tabel(doc, ["Dimensi", "Bukti pada projek"], [
        ["Volume", "12.902 baris master_long.csv; 2.544 baris feature table ML setelah feature engineering."],
        ["Velocity", "Data nasional bulanan 2018–2026; data provinsi bulanan 2020–2025."],
        ["Variety", "38 provinsi, 8 kategori subsektor, indikator It/Ib/NTP/NTUP, inflasi, dan harga beras."],
        ["Veracity", "Sumber resmi BPS & Kementan; identitas It/Ib×100=NTP terverifikasi pada 2.756 observasi."],
    ])
    doc.add_paragraph(
        "Sumber utama: basis data Kementerian Pertanian untuk NTP nasional dan provinsi; "
        "Tabel Statistik BPS untuk NTP subsektor 2026, inflasi YoY, dan harga beras. "
        "Seluruh angka diambil terprogram, bukan diketik manual."
    )

    tambah_judul(doc, "3. Metodologi", 1)
    tambah_judul(doc, "3.1 Arsitektur aplikasi", 2)
    doc.add_paragraph(
        "Frontend React (Vite, TypeScript, Tailwind, Recharts, Leaflet) berkomunikasi dengan "
        "backend FastAPI melalui endpoint /api. Model machine learning disimpan sebagai file "
        ".pkl dan dimuat saat backend startup. FastAPI juga menyajikan hasil build React, "
        "sehingga website dan API berjalan dalam satu layanan."
    )
    tambah_judul(doc, "3.2 Feature engineering", 2)
    doc.add_paragraph(
        "Fitur utama: ntp_lag_1/2/3/6/12, rolling3, rolling6, selisih_1, selisih_12, "
        "bulan_sin, dan bulan_cos. Klasifikasi menambah IT, IB, NTUP bulan berjalan. "
        "Model provinsi menggunakan one-hot provinsi. Split latih/uji memakai waktu "
        "(bukan acak) dengan batas 1 Januari 2025. Setelah evaluasi, model final dilatih "
        "ulang pada seluruh data agar mengenal periode terbaru."
    )
    tambah_judul(doc, "3.3 Model", 2)
    tambah_tabel(doc, ["Fitur", "Model", "Target", "Pembanding"], [
        ["Clustering", "K-Means (k=4)", "Profil NTP provinsi", "Silhouette score"],
        ["Prediksi", "Random Forest Regressor", "NTP bulan berikutnya", "Seasonal naive"],
        ["Klasifikasi", "Random Forest Classifier", "Arah Naik/Turun", "Kelas mayoritas"],
    ])

    tambah_judul(doc, "4. Hasil dan Pembahasan", 1)
    met = META["metrik"]
    tambah_judul(doc, "4.1 Clustering provinsi", 2)
    cl = META["cluster"]
    doc.add_paragraph(
        f"K-Means memilih k = {cl['k']} dengan silhouette score {cl['silhouette']}. "
        "Fitur mencakup rata-rata dan volatilitas NTP 2020–2025, slope tren, persentase bulan "
        "di bawah rata-rata nasional, serta profil subsektor dan inflasi 2026."
    )
    tambah_tabel(doc, ["Cluster", "Label", "Jumlah", "Rata-rata NTP"], [
        [c["cluster"], c["label"], c["jumlah"], c["rata_ntp"]] for c in cl["clusters"]
    ])

    tambah_judul(doc, "4.2 Prediksi NTP", 2)
    tambah_tabel(doc, ["Level", "MAE", "RMSE", "MAPE", "Baseline MAE"], [
        [
            "Nasional", met["regresi_nasional"]["mae"], met["regresi_nasional"]["rmse"],
            f"{met['regresi_nasional']['mape']}%", met["regresi_nasional"]["baseline_mae"],
        ],
        [
            "Provinsi", met["regresi_provinsi"]["mae"], met["regresi_provinsi"]["rmse"],
            f"{met['regresi_provinsi']['mape']}%", met["regresi_provinsi"]["baseline_mae"],
        ],
    ])
    doc.add_paragraph(
        "Model regresi mengungguli baseline seasonal naive pada kedua level. Rentang prediksi "
        "dihitung dari 1,96 kali residual standar hasil uji."
    )
    fc = api_get("/api/forecast", {"level": "nasional", "horizon": 6})
    if fc:
        doc.add_paragraph(
            "Contoh keluaran nasional: terakhir aktual "
            f"{fc['history']['ntp'][-1]} ({fc['history']['labels'][-1]}), forecast "
            + ", ".join(f"{v}" for v in fc["forecast"])
            + f" untuk {fc['labels'][0]}–{fc['labels'][-1]}."
        )

    tambah_judul(doc, "4.3 Klasifikasi arah NTP", 2)
    tambah_tabel(doc, ["Level", "Accuracy", "Precision", "Recall", "F1", "Baseline"], [
        [
            "Nasional", met["klasifikasi_nasional"]["accuracy"],
            met["klasifikasi_nasional"]["precision"], met["klasifikasi_nasional"]["recall"],
            met["klasifikasi_nasional"]["f1"], met["klasifikasi_nasional"]["baseline_accuracy"],
        ],
        [
            "Provinsi", met["klasifikasi_provinsi"]["accuracy"],
            met["klasifikasi_provinsi"]["precision"], met["klasifikasi_provinsi"]["recall"],
            met["klasifikasi_provinsi"]["f1"], met["klasifikasi_provinsi"]["baseline_accuracy"],
        ],
    ])
    doc.add_paragraph(
        "Catatan penting: klasifikasi arah Naik/Turun memiliki sinyal lemah. Pada data uji, "
        "model nasional belum mengungguli baseline kelas mayoritas, sedangkan model provinsi "
        "hanya sedikit di atasnya. Metrik ini sengaja ditampilkan apa adanya sebagai temuan, "
        "bukan disembunyikan atau direkayasa."
    )
    kls = api_post("/api/classify", {"level": "nasional", "bulan": "2026-09"})
    if kls:
        doc.add_paragraph(
            f"Contoh keluaran {kls['bulan']}: {kls['label']} dengan probabilitas "
            f"{kls['probabilitas']['Naik']:.1%} untuk Naik dan "
            f"{kls['probabilitas']['Turun']:.1%} untuk Turun."
        )

    tambah_judul(doc, "4.4 Tampilan website", 2)
    for nama, caption in [
        ("01_ringkasan.png", "Gambar 1. Halaman ringkasan 4V dan angka kunci."),
        ("02_eksplorasi.png", "Gambar 2. Halaman eksplorasi tren NTP/IT/IB/NTUP."),
        ("03_clustering.png", "Gambar 3. Peta clustering provinsi."),
        ("04_prediksi.png", "Gambar 4. Halaman prediksi dengan interval."),
        ("05_klasifikasi.png", "Gambar 5. Halaman klasifikasi arah NTP."),
    ]:
        tambah_gambar(doc, nama, caption)

    tambah_judul(doc, "5. Keterbatasan", 1)
    for teks in [
        "Data provinsi bulanan hanya tersedia 2020–2025, lebih pendek daripada data nasional.",
        "Random Forest tidak mengekstrapolasi di luar rentang latih, sehingga forecast jangka panjang cenderung kembali ke rata-rata.",
        "Klasifikasi arah pergerakan bulanan belum stabil mengalahkan baseline; disarankan studi lanjutan dengan model time series lain.",
        "Profil subsektor BPS yang dipakai clustering hanya tersedia untuk tahun 2026.",
    ]:
        doc.add_paragraph(teks, style="List Bullet")

    tambah_judul(doc, "6. Kesimpulan", 1)
    doc.add_paragraph(
        "Projek berhasil mengubah dataset NTP resmi menjadi aplikasi web dengan tiga fitur "
        "machine learning. Clustering memetakan 38 provinsi ke dalam 4 kelompok daya beli; "
        "prediksi mengungguli baseline seasonal naive; klasifikasi arah masih perlu "
        "perbaikan lebih lanjut. Seluruh hasil disajikan transparan melalui website, "
        "notebook reproduksi, dan dokumentasi API."
    )

    tambah_judul(doc, "7. Cara Menjalankan", 1)
    doc.add_paragraph(
        "python PROJEK\\backend\\train_models.py\n"
        "cd PROJEK\\frontend && npm install && npm run build && cd ..\n"
        "python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000"
    )
    doc.add_paragraph(
        "Website: http://127.0.0.1:8000 | Dokumentasi API: http://127.0.0.1:8000/docs"
    )

    doc.save(OUT)
    print("Laporan tersimpan:", OUT)


if __name__ == "__main__":
    main()
