# AGRIVISTA — Agricultural Value Insight & Analytics

**AGRIVISTA** adalah projek mata kuliah **Analisis Big Data (Semester 7)** untuk analisis **Nilai Tukar Petani (NTP) Indonesia**. Repositori ini mencakup pembuktian karakteristik **4V (Volume, Velocity, Variety, Veracity)**, pipeline ETL data resmi BPS/Kementan, analisis eksploratif (EDA), website interaktif, model machine learning, serta benchmark waktu komputasi **pandas vs Apache Spark**.

---

## 👥 Informasi Kelompok

- **Mata Kuliah:** Analisis Big Data
- **Semester:** 7
- **Anggota Kelompok:**
  1. **M. Thoriqul Huda** — NIM: `230411100148`
  2. **Muhammad Azhari** — NIM: `230411100098`
  3. **Firmansyah Fairuz Shihab** — NIM: `230411100012`
  4. **Fajar Ali Hamzah** — NIM: `230411100106`

---

## 📌 1. Latar Belakang & Konsep NTP

**Nilai Tukar Petani (NTP)** merupakan rasio perbandingan antara indeks harga yang diterima petani ($I_t$) dengan indeks harga yang dibayar petani ($I_b$). NTP digunakan secara luas sebagai proksi daya beli dan kesejahteraan relatif petani.

$$
\text{NTP} = \left(\frac{I_t}{I_b}\right) \times 100
$$

$$
\text{NTUP} = \left(\frac{I_t}{I_b\text{-BPPBM}}\right) \times 100
$$

- **$I_t$ (Indeks yang Diterima):** Fluktuasi harga jual komoditas hasil pertanian.
- **$I_b$ (Indeks yang Dibayar):** Biaya konsumsi rumah tangga ($I_b\text{-KRT}$) dan biaya produksi & penambahan barang modal ($I_b\text{-BPPBM}$: bibit, pupuk, pestisida, upah buruh, sewa alat).
- **Tahun Dasar:** $2018 = 100$.

| Nilai NTP            | Interpretasi Ekonomi                                                                     |
| -------------------- | ---------------------------------------------------------------------------------------- |
| $\text{NTP} > 100$ | **Surplus:** Daya beli petani naik melampaui kenaikan biaya kebutuhan/produksi.    |
| $\text{NTP} = 100$ | **Impas:** Kenaikan harga jual sebanding dengan kenaikan biaya.                    |
| $\text{NTP} < 100$ | **Defisit:** Kenaikan biaya hidup/produksi lebih cepat dibanding harga hasil tani. |

---

## 📊 2. Pemenuhan Karakteristik 4V Big Data

| Dimensi            | Bukti Implementasi pada Dataset Projek                                                                                                                                                                                                                                                                         |
| ------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Volume**   | **12.902 baris data** terstruktur pada `master_long.csv` yang mencakup 38 provinsi, level nasional, deret waktu multi-tahun, 8 subsektor, dan indikator silang (inflasi YoY & harga beras).                                                                                                            |
| **Velocity** | Survei Harga Perdesaan BPS & basis data Kementan diperbarui **secara rutin setiap bulan** (frekuensi bulanan 2018–2026), memungkinkan analisis tren musiman (*seasonality*).                                                                                                                          |
| **Variety**  | Keragaman multidimensi: **Spasial** (38 provinsi + nasional), **Temporal** (bulanan & tahunan), **Subsektor** (Tanaman Pangan, Hortikultura, Perkebunan Rakyat, Peternakan, Perikanan Tangkap, Pembudidayaan Ikan), dan **Multivariat** (It, Ib, NTP, NTUP, Inflasi YoY, Harga Beras). |
| **Veracity** | Sumber data resmi dari **BPS** dan **Kementerian Pertanian RI**. Dilakukan audit integritas data: formula $I_t / I_b \times 100 = \text{NTP}$ diuji pada **2.756 titik observasi** dengan selisih rata-rata hanya **0,0039** (toleransi pembulatan resmi).                           |

*Dokumentasi lengkap analisis 4V dapat dibaca di [docs/4V_Analisis_Big_Data.md](docs/4V_Analisis_Big_Data.md).*

---

## 🗂️ 3. Struktur Direktori Repositori

```text
.
├── .gitignore                      # Konfigurasi file yang diabaikan Git
├── README.md                       # Dokumentasi utama repositori
├── requirements.txt                # Dependensi Python yang dibutuhkan
│
├── data/
│   ├── source/                     # File mentah referensi resmi (PDF publikasi BPS)
│   ├── raw/                        # Hasil unduh mentah terprogram (JSON/HTML)
│   ├── processed/                  # Master dataset hasil ETL (master_long.csv, dll.)
│   └── exports/                    # Hasil ekspor Excel (XLSX, ZIP)
│
├── backend/
│   ├── app/                        # FastAPI: routers, skema, state
│   ├── models/                     # model .pkl + metadata.json + data referensi
│   └── train_models.py             # pipeline latih K-Means + Random Forest
│
├── frontend/
│   ├── src/                        # React + TypeScript + Tailwind + Recharts + Leaflet
│   └── dist/                       # hasil build (disajikan FastAPI)
│
├── notebooks/
│   ├── EDA_NTP.ipynb               # Jupyter Notebook utama analisis eksploratif data
│   └── ML_NTP.ipynb                # notebook reproduksi pelatihan model
│
├── output/
│   └── figures/                    # 10 figur grafik visualisasi hasil analisis (PNG)
│
├── presentasi/
│   ├── 230411100098_Muhammad Azhari_NTP.pptx   # Slide presentasi (PowerPoint)
│   ├── 230411100098_Muhammad Azhari_NTP.pdf    # Versi dokumen PDF slide presentasi
│   ├── 230411100098_Muhammad Azhari_Ringkasan_NTP.pdf # Dokumen ringkasan eksekutif
│   └── _preview/                         # Preview gambar per slide
│
├── docs/
│   ├── README_NTP.md               # Catatan teknis & kamus data detail
│   └── 4V_Analisis_Big_Data.md     # Pembahasan komprehensif 4V Big Data
│
└── _dev/                           # Skrip pipeline internal (ETL, scraping, parser)
```

---

## ⚙️ 4. Panduan Menjalankan Projek (Setup Lokal)

Bagi anggota kelompok yang ingin menjalankan kode di komputer lokal, ikuti langkah berikut:

### 1. Clone Repositori

```bash
git clone https://github.com/USERNAME/analisis-big-data-ntp.git
cd analisis-big-data-ntp
```

### 2. Buat dan Aktifkan Virtual Environment

- **Windows (PowerShell):**
  ```powershell
  python -m venv .venv
  .venv\Scripts\Activate.ps1
  ```
- **macOS / Linux:**
  ```bash
  python3 -m venv .venv
  source .venv/bin/activate
  ```

### 3. Install Dependensi

```bash
pip install -r requirements.txt
```

### 4. Menjalankan Notebook Analisis (EDA)

```bash
jupyter notebook notebooks/EDA_NTP.ipynb
```

---

## 📈 5. Temuan Utama Analisis (Key Insights)

1. **Tren Kesejahteraan Menanjak:** Secara nasional, rata-rata NTP antarprovinsi mengalami peningkatan dari **≈99 pada 2018** menjadi **≈124 pada 2025**, menunjukkan perbaikan daya beli relatif petani secara agregat.
2. **Kesenjangan / Disparitas Wilayah Tinggi:** Terdapat rentang kesenjangan hingga **≈105 poin** pada tahun 2025. Wilayah sentra perkebunan sawit/karet (seperti Riau, Jambi, Bengkulu) mencatat NTP tertinggi (>180–200), sementara kawasan timur (Maluku, Papua) berada di rentang bawah.
3. **Ketimpangan Antar-Subsektor:** Subsektor **Tanaman Perkebunan Rakyat (TPR)** menjadi pendorong utama surplus (NTP ≈142), sementara subsektor **Pembudidayaan Ikan** dan **Tanaman Pangan** relatif rentan dengan margin surplus yang jauh lebih tipis (NTP ≈102–108).
4. **Pola Musiman (*Seasonality*):** Terjadi tekanan musiman pada indeks harga yang diterima ($I_t$) saat masa panen raya berlangsung (Maret–Mei), yang kemudian kembali naik pada akhir tahun seiring meningkatnya permintaan konsumsi.

---

## 🤝 6. Panduan Kolaborasi Git untuk Anggota Tim

Agar pengerjaan tugas bersama tidak menimbulkan *merge conflict*:

1. **Tarik perubahan terbaru sebelum mulai bekerja:**
   ```bash
   git checkout main
   git pull origin main
   ```
2. **Buat branch baru untuk tugas/fitur Anda:**
   ```bash
   git checkout -b feature/nama-fitur
   # contoh: git checkout -b feature/model-clustering
   ```
3. **Commit perubahan secara berkala:**
   ```bash
   git add .
   git commit -m "feat: menambahkan visualisasi korelasi inflasi dan ntp"
   git push origin feature/nama-fitur
   ```
4. **Buka Pull Request (PR):**
   Buka PR di halaman GitHub repositori untuk direview dan digabungkan (*merge*) ke branch `main`.
5. **Catatan File Notebook (`.ipynb`):**
   Disarankan membuat notebook terpisah jika mengerjakan modul baru, atau jalankan **"Clear All Outputs"** sebelum commit jika mengedit notebook bersama untuk meminimalkan conflict JSON.

---

## 📚 7. Referensi Sumber Data

- **Badan Pusat Statistik (BPS):**
  - *Statistik Nilai Tukar Petani 2025* (No. Publikasi: `06200.26007`, ISSN: `1829-8834`)
  - Tabel Statistik Bulanan NTP & Inflasi: [https://www.bps.go.id](https://www.bps.go.id)
- **Kementerian Pertanian Republik Indonesia:**
  - Basis Data Nilai Tukar Petani: [https://11ap.pertanian.go.id/ntp](https://11ap.pertanian.go.id/ntp)

---

## 🤖 8. Website & Machine Learning (tahap UAS)

Selain EDA dan presentasi UTS, AGRIVISTA memiliki website modern dengan tiga fitur machine learning dan satu halaman benchmark komputasi:

| Fitur                 | Model                    | Ringkasan                                                                                                                           |
| --------------------- | ------------------------ | ----------------------------------------------------------------------------------------------------------------------------------- |
| **Clustering**  | K-Means                  | 38 provinsi dikelompokkan berdasarkan profil NTP 2020–2025 + profil subsektor & inflasi 2026; ditampilkan sebagai peta interaktif. |
| **Prediksi**    | Random Forest Regressor  | Forecast NTP nasional (2018–2026) dan provinsi (2020–2025) untuk 3/6/12 bulan ke depan, dengan metrik MAE/RMSE/MAPE vs baseline.  |
| **Klasifikasi** | Random Forest Classifier | Probabilitas arah NTP bulan berikutnya (`Naik`/`Turun`) + confusion matrix + feature importance.                                |
| **Benchmark Spark**   | pandas vs PySpark        | Perbandingan waktu komputasi apple-to-apple (ETL/agregasi) pada dataset NTP yang sama.                                              |

Hasil aktual (lokal, 3 run, 468+2.964 baris): pandas median **0,044 dtk** vs Spark median **5,106 dtk** (startup Spark 9,953 dtk). Pandas lebih cepat pada data kecil; Spark relevan untuk data jauh lebih besar/terdistribusi. Detail: output/benchmark_spark.json.

### Arsitektur

```text
React (Vite + TS + Tailwind)  →  FastAPI  →  model joblib + CSV resmi
        frontend/dist/        ←  satu layanan  ←  backend/models/
        /api/benchmark        →  benchmark pandas vs PySpark (ETL/agregasi)
```

### Menjalankan website

Jalankan semua perintah di bawah dari dalam folder `PROJEK/` (root repositori).

```powershell
# 1. Latih ulang model (opsional jika artefak sudah ada)
python backend\train_models.py

# 2. Bangun frontend
cd frontend
npm install
npm run build
cd ..

# 3. Jalankan API + website sekaligus
python -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

Buka `http://127.0.0.1:8000` untuk website AGRIVISTA dan `http://127.0.0.1:8000/docs` untuk dokumentasi API interaktif.

Untuk benchmark Spark:

```powershell
# butuh Java/JDK 17+ dan pyspark (lihat requirements.txt)
$env:JAVA_HOME = "C:\Program Files\Eclipse Adoptium\jdk-17.0.21.10002-hotspot"
python backend\benchmark_spark.py
```

Hasil benchmark disimpan ke `output/benchmark_spark.json` dan juga bisa dijalankan dari halaman **Benchmark Spark** di website (`/api/benchmark`).

Setelah aplikasi di-deploy ke Render memakai `render.yaml`, ganti alamat `http://127.0.0.1:8000` di atas dengan URL produksi yang tercantum di dashboard Render.

> Catatan jujur: model klasifikasi arah Naik/Turun belum konsisten mengalahkan baseline kelas
> mayoritas. Metrik tetap ditampilkan apa adanya di website dan laporan. Detail metode, metrik,
> dan keterbatasan ada di [docs/README_NTP.md](docs/README_NTP.md) bagian 11.

---

## 📋 9. Ringkasan Review: Model, Data, dan Tujuan Website

Bagian ini merangkum jawaban atas pertanyaan review: model apa yang dipakai, berapa datanya,
berapa dataset yang terlibat dan bagaimana hubungannya, serta untuk apa website dibuat.

### 9.1 Model yang dipakai

| Fitur | Model | Target | Fitur utama |
|---|---|---|---|
| **Clustering** | **K-Means**, k = 4 (silhouette `0,214`) | Profil 38 provinsi | `rata_ntp`, `std_ntp`, `slope`, `persentase_di_bawah_nasional`, `rata_it`, `rata_ib`, `rata_ntup`, `inflasi_2026`, dan 8 kategori subsektor |
| **Prediksi** | **Random Forest Regressor** — nasional & provinsi | NTP bulan berikutnya | `ntp_lag_1/2/3/6/12`, `rolling3`, `rolling6`, `selisih_1`, `selisih_12`, `bulan_sin`, `bulan_cos`; + 38 one-hot provinsi untuk model provinsi |
| **Klasifikasi** | **Random Forest Classifier** — nasional & provinsi | Arah `Naik` / `Turun` | Fitur prediksi + `it_lag_0`, `ib_lag_0`, `ntup_lag_0`; + 38 one-hot provinsi untuk model provinsi |

- Forecast memakai strategi **recursive one-step** untuk horizon 3/6/12 bulan, dengan interval
  `1,96 × residual_std`.
- Kedua model regresi dan klasifikasi dievaluasi dengan **split berbasis waktu**, lalu dilatih
  ulang pada seluruh data sebelum dipakai API.
- Baseline: **seasonal naive** untuk regresi dan **kelas mayoritas** untuk klasifikasi.

| Model | Metrik utama | Baseline | Status |
|---|---|---|---|
| Regresi nasional | MAE `3,233` · RMSE `4,088` · MAPE `2,549%` | MAE `4,107` | ✅ Lebih baik |
| Regresi provinsi | MAE `4,232` · RMSE `10,559` · MAPE `3,552%` | MAE `8,431` | ✅ Lebih baik |
| Klasifikasi nasional | Accuracy `0,55` · Precision `0,600` · Recall `0,750` · F1 `0,667` | `0,600` | ⚠️ Belum lebih baik |
| Klasifikasi provinsi | Accuracy `0,49` · Precision `0,483` · Recall `0,836` · F1 `0,612` | `0,481` | ⚠️ Tipis di atas baseline |
| Clustering | k = `4` · Silhouette `0,214` | — | ✅ 38 provinsi terpetakan |

### 9.2 Jumlah data

| Bentuk data | Jumlah | Keterangan |
|---|---|---|
| `master_long.csv` | **12.902 baris** | 38 wilayah × 4 indikator (`It`, `Ib`, `NTP`, `NTUP`), 2018–2025 |
| `reference_bulanan.csv` | **2.649 baris** | 2.544 provinsi + 105 nasional; dipakai endpoint `/api/tren`, `/api/forecast`, `/api/classify` |
| `feature_table_ml.csv` | **38 baris × 18 kolom** | Ringkasan profil provinsi untuk K-Means |
| Latih/uji regresi nasional | **72 + 20** | Split waktu |
| Latih/uji regresi provinsi | **1.632 + 455** | Split waktu (sama untuk klasifikasi) |

### 9.3 Dataset dan kunci penghubung

Sumber resmi yang dipakai ada **6 grup dataset** (7 file turunan, karena harga beras dibedakan
grosir dan penggilingan):

| Sumber | File | Baris |
|---|---|---|
| Kementan | `ntp_nasional_bulanan.csv` | 468 (bersih jadi 105 bulan) |
| Kementan | `ntp_prov_bulanan.csv` | 2.964 |
| Kementan | `ntp_prov_tahunan.csv` | 304 |
| BPS | `bps_ntp_provinsi_2026.csv` | 2.736 |
| BPS | `bps_inflasi_yoy_38prov.csv` | 351 |
| BPS | `bps_harga_beras_grosir.csv` + `bps_harga_beras_penggilingan.csv` | 9 + 36 |

Kunci yang menghubungkan dataset:

| Hasil integrasi | Kunci join | Kolom yang digabung |
|---|---|---|
| `integrasi_nasional_bulanan.csv` (105 × 8) | `tahun` + `bulan_no` | `It`, `Ib`, `NTP`, `NTUP` + harga beras grosir & penggilingan |
| `integrasi_provinsi_2026.csv` (39 × 10) | `provinsi` | NTP + 8 subsektor + `Inflasi_YoY_pct` |
| `feature_table_ml.csv` (38 × 18) | `provinsi` | Ringkasan NTP/It/Ib/NTUP, slope, volatilitas, inflasi, 8 subsektor |

Untuk peta Leaflet, nama provinsi Kementan dipetakan ke nama GeoJSON, misalnya
`DI YOGYAKARTA` → `Daerah Istimewa Yogyakarta`,
`KEPULAUAN BANGKA BELITUNG` → `Kepulauan Bangka Belitung`, dan
`KEPULAUAN RIAU` → `Kepulauan Riau`.

### 9.4 Tujuan website

Website ini adalah **deliverable UAS** yang melanjutkan hasil UTS (EDA + presentasi) menjadi
aplikasi interaktif. Nilai tujuannya:

1. **Membuktikan karakteristik 4V** secara langsung: Volume (12.902 baris), Velocity (rilis
   bulanan), Variety (provinsi, subsektor, indikator, inflasi, harga beras), Veracity (BPS &
   Kementan).
2. **Membuka eksplorasi data** — tren `NTP/It/Ib/NTUP` nasional dan per provinsi tanpa perlu
   mengunduh dan mengolah tabel BPS manual.
3. **Memetakan disparitas** — 38 provinsi dikelompokkan K-Means dan ditampilkan pada peta
   interaktif berwarna.
4. **Mencoba prediksi dan klasifikasi** dengan metrik transparan, termasuk keterbatasan model.
5. **Memudahkan demo dan deploy** — React + FastAPI dalam satu layanan, bukan Streamlit.

> Website ini **bukan alat rekomendasi resmi**. Klasifikasi arah belum konsisten mengalahkan
> baseline, jadi hasilnya dibaca sebagai indikator, bukan keputusan. Angka `NTP > 100` adalah
> interpretasi daya beli, bukan target aplikasi.

### 9.5 Nilai Tujuan & Capaian

| Aspek | Target | Capaian | Status |
|---|---|---|---|
| Cakupan wilayah & waktu | 38 provinsi + nasional, 2018–2026 | 38 provinsi + nasional, 2018–2026 | ✅ |
| Volume data | ≥ 10.000 baris | 12.902 baris | ✅ |
| Clustering | Silhouette > 0,2 | 0,214 | ✅ |
| Prediksi | MAE lebih kecil dari baseline | Nasional 3,233 < 4,107; provinsi 4,232 < 8,431 | ✅ |
| Klasifikasi | Akurasi > baseline | Nasional 0,55 < 0,60; provinsi 0,49 > 0,481 | ⚠️ Sebagian |
| Antarmuka | 5 halaman + peta interaktif | 5 halaman + Leaflet 38 provinsi | ✅ |
| API | Seluruh endpoint HTTP 200 | `/health`, `/api/meta`, `/api/tren`, `/api/clusters`, `/api/forecast`, `/api/classify` | ✅ |

Ringkasan jujurnya: **clustering dan prediksi mencapai targetnya, klasifikasi masih perlu
perbaikan lebih lanjut**. Itu sengaja dicantumkan sebagai temuan, bukan disembunyikan.
