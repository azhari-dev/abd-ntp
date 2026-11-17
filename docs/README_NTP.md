# README — Analisis Nilai Tukar Petani (NTP) Indonesia

**Mata kuliah:** Analisis Big Data (Semester 7)
**Mahasiswa:** Muhammad Azhari — NIM 23-098
**Topik:** Nilai Tukar Petani (NTP) sebagai indikator kesejahteraan petani Indonesia
**Sumber data:** Badan Pusat Statistik (BPS) & Kementerian Pertanian (Kementan)

---

## 1. Latar Belakang

**NTP (Nilai Tukar Petani)** mengukur **daya beli / kesejahteraan petani** dengan membandingkan
harga yang **diterima** petani dengan harga yang **dibayar** petani.

```
NTP  = (It / Ib) × 100
NTUP = (It / Ib-BPPBM) × 100
```

- **It** = indeks harga yang diterima petani (harga jual hasil pertanian).
- **Ib** = indeks harga yang dibayar petani, mencakup konsumsi rumah tangga (Ib-KRT) dan
  biaya produksi/penambahan barang modal (Ib-BPPBM: bibit, pupuk, pestisida, sewa alat).
- **NTUP** = Nilai Tukar Usaha Petani (fokus pada biaya produksi).
- **Tahun dasar: 2018 = 100.**

| Nilai | Arti |
|---|---|
| NTP > 100 | Surplus — daya beli petani naik dibanding tahun dasar |
| NTP = 100 | Impas |
| NTP < 100 | Defisit — daya beli petani turun |

Data NTP dihasilkan BPS melalui **Survei Harga Perdesaan** yang dipublikasikan **setiap bulan**
(rilis nasional dan 38 provinsi).

---

## 2. Rumusan Masalah / Tujuan

1. Membuktikan dataset NTP memenuhi kriteria **4V (Volume, Velocity, Variety, Veracity)**.
2. Membangun **pipeline ETL** dari sumber resmi menjadi dataset siap analisis.
3. Menguji bahwa data NTP **dapat diintegrasikan** dengan data BPS lain (inflasi, harga beras).
4. Menghasilkan **insight visual** tentang tren, disparitas antarprovinsi, pola musiman, dan
   perbandingan subsektor.

---

## 3. Sumber Data (resmi, terverifikasi)

| Sumber | URL | Data yang diambil | Hasil |
|---|---|---|---|
| Basis Data NTP Kementan | `11ap.pertanian.go.id/ntp` | NTP provinsi **bulanan** 2020–2025 (It, Ib, NTP, NTUP) | 2.964 baris |
| Basis Data NTP Kementan | `11ap.pertanian.go.id/ntp` | NTP provinsi **tahunan** 2018–2025 | 304 baris |
| Basis Data NTP Kementan | `11ap.pertanian.go.id/ntp` | NTP **nasional bulanan** 2018–2026 | 468 baris |
| Tabel Statistik BPS | `bps.go.id/id/statistics-table` | NTP provinsi × **subsektor** 2026 (Jan–Sep) | 2.736 baris |
| Tabel Statistik BPS | `bps.go.id/id/statistics-table` | **Inflasi YoY** 38 provinsi + Indonesia 2026 | 351 baris |
| Tabel Statistik BPS | `bps.go.id/id/statistics-table` | Harga beras penggilingan 2023 (3 kualitas) | 36 baris |
| Tabel Statistik BPS | `bps.go.id/id/statistics-table` | Harga beras grosir nasional 2026 | 9 baris |
| Publikasi BPS | *Statistik Nilai Tukar Petani 2025* (No. 06200.26007, ISSN 1829-8834) | Metodologi & angka pembanding | — |

> **Catatan teknis:** BPS Web API (`webapi.bps.go.id`) memerlukan API key, sehingga data BPS
> diambil dengan **mem-parsing payload RSC** (`datacontent`) pada halaman Tabel Statistik.
> Seluruh pengambilan data dilakukan **terprogram** (Python `requests`), bukan mengetik ulang.

---

## 4. Struktur Folder

```
PROJEK/
├── data/
│   ├── source/       # dokumen sumber (PDF publikasi, dsb.)
│   ├── raw/          # HTML/JSON mentah hasil unduhan
│   └── processed/    # dataset hasil olahan (CSV)
├── notebooks/        # EDA_NTP.ipynb (notebook EDA, sudah tereksekusi)
├── output/figures/   # fig01 … fig10 (PNG)
├── docs/             # README_NTP.md + 4V_Analisis_Big_Data.md
├── presentasi/       # PPTX + PDF + preview PNG per slide
└── _dev/             # skrip ETL, parsing, EDA, build PPT (internal)
```

---

## 5. Pipeline & Cara Menjalankan

Semua skrip dijalankan dari **akar projek** (`D:\KULIAH\SEMESTER 7\ANALISIS BIG DATA`)
dengan PowerShell:

```powershell
$env:PYTHONIOENCODING="utf-8"
python "PROJEK\_dev\etl_kementan.py"        # NTP provinsi bulanan + tahunan (Kementan)
python "PROJEK\_dev\unduh_parse_nasbln.py"  # NTP nasional bulanan (Kementan)
python "PROJEK\_dev\parse_bps.py"           # NTP provinsi x subsektor + inflasi YoY (BPS)
python "PROJEK\_dev\etl_master.py"          # master long & wide + normalisasi provinsi
python "PROJEK\_dev\etl_integrasi.py"       # bukti integrasi (join) lintas sumber
python "PROJEK\_dev\eda_ntp.py"             # 10 figur EDA
python "PROJEK\_dev\build_notebook.py"      # rakit notebooks\EDA_NTP.ipynb
python -m nbconvert --to notebook --execute --inplace "PROJEK\notebooks\EDA_NTP.ipynb"
python "PROJEK\_dev\build_ppt.py"           # rakit presentasi\...pptx
python "PROJEK\_dev\export_ppt_png.py"      # ekspor PNG per slide + PDF (PowerPoint COM)
```

---

## 6. Kamus Data (dataset utama)

### 6.1 `data/processed/master_long.csv` — 12.902 baris
Format **long**, siap analisis lintas sumber.

| Kolom | Isi |
|---|---|
| `sumber` | `Kementan` / `BPS` |
| `jenis` | `provinsi` / `nasional` |
| `wilayah` | nama provinsi atau `INDONESIA` |
| `tahun` | tahun |
| `bulan` | label bulan (`Jan`…`Des`, `Rata-rata`) atau kosong |
| `indikator` | `IT`, `IB`, `NTP`, `NTUP`, dll. |
| `nilai` | angka |

### 6.2 Dataset pendukung (wide)

| Berkas | Baris | Isi |
|---|---|---|
| `kementan_ntp_prov_bulanan.csv` | 2.964 | 38 provinsi x 13 periode (12 bulan + Rata-rata) x 2020–2025 |
| `ntp_prov_bulanan.csv` | 2.964 | versi bersih (tanpa `bulan_no`) |
| `master_ntp_prov_tahunan.csv` / `ntp_prov_tahunan.csv` | 304 | 38 provinsi x 8 tahun (2018–2025) |
| `ntp_nasional_bulanan.csv` | 468 | 4 indikator x 13 periode x 9 tahun (2018–2026) |
| `master_bps_ntp_prov_2026.csv` | 2.736 | 38 provinsi x 8 subsektor x 9 bulan (Jan–Sep 2026) |
| `master_bps_inflasi_yoy_2026.csv` | 351 | 39 entitas (38 prov + Indonesia) x 9 bulan |

### 6.3 Bukti integrasi

| Berkas | Baris | Kunci join |
|---|---|---|
| `integrasi_provinsi_2026.csv` | 39 | `provinsi` — NTP petani + 8 subsektor + inflasi YoY |
| `integrasi_nasional_bulanan.csv` | 105 | `tahun` + `bulan_no` — It/Ib/NTP/NTUP nasional + harga beras |

---

## 7. Cakupan Data

| Dimensi | Cakupan |
|---|---|
| **Wilayah** | 38 provinsi + agregat nasional |
| **Waktu** | Bulanan 2020–2025 (provinsi), 2018–2026 (nasional); tahunan 2018–2025 |
| **Subsektor (BPS)** | 8 kategori: Petani, Tanaman Pangan, Hortikultura, Tanaman Perkebunan, Peternakan, Nelayan, Pembudidayaan Ikan, Nelayan+Pembudidayaan |
| **Indikator** | IT, IB, NTP, NTUP |

---

## 8. Temuan Utama (ringkas)

1. **Daya beli membaik.** Rata-rata NTP antarprovinsi naik dari **≈99 (2018)** ke **≈124 (2025)**.
2. **Disparitas melebar.** Rentang NTP 2025 mencapai **≈105 poin** (terendah ≈98, tertinggi ≈203);
   NTP tertinggi di sentra perkebunan (Bengkulu, Riau, Jambi), terendah di Indonesia timur
   (Maluku, Papua).
3. **Pola musiman.** NTP cenderung tertekan pada musim panen (Maret–Mei) dan naik pada akhir tahun.
4. **Subsektor tidak seragam.** Perkebunan (≈142) jauh di atas Pembudidayaan Ikan (≈102),
   selisih ≈40 poin.
5. **Veracity terbukti.** Identitas `It / Ib x 100 = NTP` konsisten pada **2.756 observasi**
   dengan **selisih rata-rata 0,0039** dan **maksimum 0,014**.

---

## 9. Hasil / Deliverable

| Berkas | Keterangan |
|---|---|
| `presentasi/23-098_Muhammad Azhari_NTP.pptx` | Deck presentasi UTS, 20 slide |
| `presentasi/23-098_Muhammad Azhari_NTP.pdf` | Versi PDF deck |
| `presentasi/_preview/slide01..20.png` | Pratinjau per slide |
| `notebooks/EDA_NTP.ipynb` | Notebook EDA (sudah tereksekusi) |
| `output/figures/fig01…fig10.png` | 10 figur EDA |
| `docs/README_NTP.md` | Dokumen ini |
| `docs/4V_Analisis_Big_Data.md` | Pembahasan Volume, Velocity, Variety, Veracity |

---

## 10. Referensi

- Badan Pusat Statistik. *Statistik Nilai Tukar Petani 2025* (No. 06200.26007). Jakarta: BPS.
- BPS. Tabel Statistik NTP & Inflasi. https://www.bps.go.id/id/statistics-table
- Kementerian Pertanian. Basis Data Nilai Tukar Petani. https://11ap.pertanian.go.id/ntp
