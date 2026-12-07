# AGRIVISTA — Dokumentasi Teknis Projek NTP

**Nama projek:** AGRIVISTA (Agricultural Value Insight & Analytics)  
**Mata kuliah:** Analisis Big Data (Semester 7)  
**Topik:** Nilai Tukar Petani (NTP) sebagai indikator kesejahteraan petani Indonesia  
**Sumber data:** Badan Pusat Statistik (BPS) & Kementerian Pertanian (Kementan)

**Anggota kelompok:**
1. M. Thoriqul Huda — NIM `230411100148`
2. Muhammad Azhari — NIM `230411100098`
3. Firmansyah Fairuz Shihab — NIM `230411100012`
4. Fajar Ali Hamzah — NIM `230411100106`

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
| `presentasi/230411100098_Muhammad Azhari_NTP.pptx` | Deck presentasi UTS, 20 slide |
| `presentasi/230411100098_Muhammad Azhari_NTP.pdf` | Versi PDF deck |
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

---

## 11. Website & Machine Learning (tahap UAS)

Website AGRIVISTA dibangun sebagai **satu layanan**: React (Vite + TypeScript + Tailwind) di `frontend/`,
FastAPI di `backend/`, dan model disimpan di `backend/models/`. FastAPI menyajikan hasil build
React (`frontend/dist`), sehingga cukup satu proses untuk demo maupun deploy.

### 11.1 Tiga model yang dipakai

| Fitur | Model | Target | Evaluasi |
|---|---|---|---|
| Clustering | K-Means (k terbaik dipilih dari 3–5) | profil NTP provinsi 2020–2025 + subsektor/inflasi 2026 | Silhouette |
| Prediksi | Random Forest Regressor | NTP bulan berikutnya, forecast recursive 3/6/12 bulan | MAE, RMSE, MAPE vs *seasonal naive* |
| Klasifikasi | Random Forest Classifier | arah NTP bulan berikutnya: `Naik` / `Turun` | Accuracy, precision, recall, F1 vs kelas mayoritas |

### 11.2 Feature engineering

- Fitur utama: `ntp_lag_1/2/3/6/12`, `rolling3`, `rolling6`, `selisih_1`, `selisih_12`,
  `bulan_sin`, `bulan_cos`.
- Klasifikasi menambah konteks bulan berjalan: `IT`, `IB`, `NTUP`.
- Model provinsi memakai one-hot provinsi; model nasional tidak.
- **Split latih/uji berbasis waktu** (bukan acak). Setelah metrik dihitung, model final
  dilatih ulang pada seluruh data agar mengenal periode terbaru.

### 11.3 Metrik yang dihasilkan

| Model | Metrik utama | Baseline | Catatan |
|---|---|---|---|
| Regresi nasional | MAE 3,233 · RMSE 4,088 · MAPE 2,549% | MAE 4,107 | Mengungguli baseline |
| Regresi provinsi | MAE 4,232 · RMSE 10,559 · MAPE 3,552% | MAE 8,431 | Mengungguli baseline |
| Klasifikasi nasional | Accuracy 0,55 · F1 0,667 | 0,60 | **Belum** mengungguli baseline |
| Klasifikasi provinsi | Accuracy 0,49 · F1 0,612 | 0,481 | Sedikit di atas baseline |
| Clustering | k = 4 · Silhouette 0,214 | — | 38 provinsi terpetakan |

> Klasifikasi arah Naik/Turun sengaja ditampilkan apa adanya. Sinyal pergerakan bulanan NTP
> lemah, sehingga model belum konsisten mengalahkan baseline. Ini menjadi **temuan ilmiah**,
> bukan angka yang disembunyikan atau direkayasa.

### 11.4 Endpoint API

| Endpoint | Fungsi |
|---|---|
| `GET /api/meta` | daftar provinsi, subsektor, tahun, sumber data |
| `GET /api/tren` | deret NTP/IT/IB/NTUP nasional atau provinsi |
| `GET /api/clusters` | hasil K-Means + data peta |
| `GET /api/forecast` | prediksi NTP dengan horizon 3/6/12 bulan |
| `POST /api/classify` | probabilitas arah Naik/Turun |
| `GET /api/benchmark` | benchmark waktu komputasi pandas vs PySpark (ETL/agregasi) |


### 11.6 Benchmark pandas vs Apache Spark

Sesuai revisi projek, AGRIVISTA menyertakan perbandingan waktu komputasi **apple-to-apple** untuk operasi ETL/agregasi pada dataset yang sama (`ntp_nasional_bulanan.csv` dan `ntp_prov_bulanan.csv`).

- **Pandas**: baca CSV, parsing tanggal, filter NTP valid, agregasi tahun/provinsi, join ringkasan nasional, fitur lag/rolling/yoy.
- **PySpark**: operasi DataFrame yang setara dalam mode lokal (`local[*]`).
- **Metrik**: median/rata-rata/min/max dari beberapa run; startup session Spark dicatat terpisah.
- **Output**: `output/benchmark_spark.json`, endpoint `GET /api/benchmark?ulang=3`, dan halaman **Benchmark Spark** di website.

Hasil pengukuran aktual (lokal, 468 baris nasional + 2.964 baris provinsi, 3 run):

| Engine | Median | Rata-rata | Min | Max | Startup |
|---|---:|---:|---:|---:|---:|
| pandas | 0,044 dtk | 0,081 dtk | 0,044 dtk | 0,154 dtk | - |
| PySpark (local[*]) | 5,106 dtk | 10,942 dtk | 4,671 dtk | 23,050 dtk | 9,953 dtk |

Menjalankan benchmark:

```powershell
$env:JAVA_HOME = "C:\Program Files\Eclipse Adoptium\jdk-17.0.21.10002-hotspot"
python backend\benchmark_spark.py
```

Catatan: pada data kecil (ribuan baris) pandas biasanya lebih cepat karena Spark memiliki overhead JVM/session. Spark lebih relevan untuk data besar/terdistribusi.

### 11.5 Cara menjalankan

Jalankan semua perintah di bawah dari dalam folder `PROJEK/` (root repositori).

```powershell
# Latih ulang model + simpan artefak
python backend\train_models.py

# Bangun frontend
cd frontend
npm install
npm run build
cd ..

# Jalankan satu layanan (API + website)
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Buka `http://127.0.0.1:8000` untuk website dan `http://127.0.0.1:8000/docs` untuk dokumentasi API interaktif. Setelah deploy ke Render, gunakan URL produksi dari dashboard Render.
