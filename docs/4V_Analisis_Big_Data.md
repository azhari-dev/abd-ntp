# Analisis 4V — Nilai Tukar Petani (NTP)

**Mata kuliah:** Analisis Big Data (Semester 7)
**Mahasiswa:** Muhammad Azhari — NIM 230411100098
**Topik:** Nilai Tukar Petani (NTP) Indonesia
**Periode data:** 2018–2026 (bulanan & tahunan), 38 provinsi + nasional

Dokumen ini membuktikan bahwa topik NTP memenuhi **empat karakteristik Big Data (4V)**:
**Volume, Velocity, Variety, Veracity** — disertai bukti angka yang dapat diperiksa ulang.

---

## Ringkasan Nilai

| Dimensi | Penilaian | Ringkasan bukti |
|---|---|---|
| **Volume** | ★★★☆☆ | 12.902 baris pada master long; ± 6.800 baris data bersih lintas tabel |
| **Velocity** | ★★★★☆ | Rilis **bulanan** rutin (provinsi & nasional) |
| **Variety** | ★★★★☆ | 4 dimensi: wilayah, waktu, subsektor, jenis indeks |
| **Veracity** | ★★★★★ | Identitas `It/Ib×100 = NTP` konsisten; sumber survei resmi BPS |

---

## 1. VOLUME

**Definisi:** seberapa besar ukuran data yang harus disimpan dan diproses.

### Bukti

| Dataset | Baris | Dimensi |
|---|---:|---|
| `master_long.csv` (gabungan semua sumber) | **12.902** | sumber, jenis, wilayah, tahun, bulan, indikator, nilai |
| NTP provinsi **bulanan** (Kementan, 2020–2025) | 2.964 | 38 provinsi × 13 periode × 6 tahun |
| NTP provinsi **× subsektor** (BPS, 2026) | 2.736 | 38 provinsi × 8 subsektor × 9 bulan |
| NTP **nasional bulanan** (Kementan, 2018–2026) | 468 | 4 indikator × 13 periode × 9 tahun |
| Inflasi YoY (BPS, 2026) | 351 | 39 entitas × 9 bulan |
| NTP provinsi **tahunan** (Kementan, 2018–2025) | 304 | 38 provinsi × 8 tahun |
| Harga beras (BPS, penggilingan & grosir) | 45 | 3 kualitas × 12 bulan (2023) + 9 bulan (2026) |
| **Total baris data bersih** | **± 6.800** | — |

Setelah dinormalisasi ke format long, total mencapai **12.902 baris** dengan pertumbuhan
kumulatif tetap: setiap bulan baru menambah ± 152 baris (38 provinsi × 4 indikator) untuk
data provinsi, ditambah rilis nasional dan subsektor.

### Interpretasi
Volume NTP berada pada kategori **sedang** — tidak sebesar data e-commerce atau media sosial,
tetapi cukup untuk analisis statistik multivariat, panel, dan time-series. Ukuran ini dapat
diperbesar dengan menggabungkan variabel BPS lain (produksi pangan, inflasi perdesaan historis,
harga eceran), sehingga topik layak untuk projek Big Data skala akademik.

**Bukti visual:** `output/figures/fig10_volume.png`

---

## 2. VELOCITY

**Definisi:** kecepatan data dihasilkan, diperbarui, dan tersedia untuk dianalisis.

### Bukti

- NTP dipublikasikan **setiap bulan** oleh BPS dan Kementan (rilis nasional + 38 provinsi).
- Tabel statistik BPS memuat **time-series bulanan** yang terus ditambah (data 2026 tersedia
  hingga **September 2026**).
- Basis Data Kementan menyediakan agregasi **bulanan** (2020–2026) dan **tahunan** (2018–2025).
- Frekuensi rilis: **12 kali per tahun** untuk level nasional dan provinsi.

### Bukti kuantitatif

| Sumber | Frekuensi | Rentang tersedia |
|---|---|---|
| NTP nasional bulanan (Kementan) | Bulanan | 2018 – 2026 (105 periode) |
| NTP provinsi bulanan (Kementan) | Bulanan | 2020 – 2025 |
| NTP provinsi × subsektor (BPS) | Bulanan | 2026 (Jan–Sep) |
| Inflasi YoY provinsi (BPS) | Bulanan | 2026 (Jan–Sep) |

**Penilaian:** ★★★★☆ — velocity tinggi karena siklus pembaruan bulanan dan tidak bergantung pada
satu kali rilis. Tidak diberi ★★★★★ karena granularitas tidak mencapai harian/jam.

---

## 3. VARIETY

**Definisi:** keragaman jenis, sumber, dimensi, dan format data.

### Bukti — empat dimensi analisis

| Dimensi | Nilai | Jumlah |
|---|---|---|
| **Wilayah** | Provinsi + agregat | 38 provinsi + Indonesia |
| **Waktu** | Bulanan & tahunan | 2018–2026 |
| **Subsektor** | Petani, Tanaman Pangan, Hortikultura, Tanaman Perkebunan, Peternakan, Nelayan, Pembudidayaan Ikan, Nelayan+Pembudidayaan | 8 kategori |
| **Indikator** | IT, IB, NTP, NTUP (+ inflasi, harga beras) | 4 indeks inti |

### Keragaman sumber

| Sumber | Jenis data | Format asal |
|---|---|---|
| Kementan (11ap.pertanian.go.id) | NTP provinsi & nasional | HTML (AJAX) |
| BPS — Tabel Statistik | NTP subsektor, inflasi, harga beras | JSON (payload RSC) |
| BPS — Publikasi | Metodologi & angka pembanding | PDF |

### Keragaman jenis nilai
- **Indeks** (It, Ib, NTP, NTUP, dasar 2018 = 100)
- **Persentase** (inflasi YoY)
- **Rupiah** (harga beras penggilingan & grosir)

### Keragaman format (pipeline)
- **Wide** (per wilayah/tahun) dan **long** (siap analisis) — lihat `data/processed/`.

**Penilaian:** ★★★★☆ — variety kuat pada dimensi & sumber, tanpa data gambar/teks tak
terstruktur (data bertipe tabular time-series panel).

---

## 4. VERACITY

**Definisi:** tingkat kepercayaan, akurasi, dan konsistensi data.

### Bukti 1 — Uji identitas NTP

Karena `NTP = (It / Ib) × 100`, nilai hitung harus sama dengan kolom NTP pada data resmi.

| Ukuran | Hasil |
|---|---:|
| Observasi diuji (provinsi × bulan, 2020–2025) | **2.756** |
| Selisih rata-rata \|(It/Ib×100) − NTP\| | **0,0039** |
| Selisih maksimum | **0,014** |
| Baris dengan selisih > 0,05 (tahunan) | **0** |

Selisih yang sangat kecil (pembulatan desimal) membuktikan angka **konsisten secara internal**.

**Bukti visual:** `output/figures/fig09_uji_veracity.png`

### Bukti 2 — Sumber resmi & metodologi

- Data berasal dari **BPS** dan **Kementerian Pertanian** — lembaga resmi.
- Dihasilkan melalui **Survei Harga Perdesaan** yang dilakukan rutin dengan metodologi baku
  (tersedia di publikasi *Statistik Nilai Tukar Petani 2025*, No. 06200.26007).
- Setiap nilai disertai metadata (var, turvar, vervar, tahun, periode).

### Bukti 3 — Konsistensi antar-tabel

- NTP tahunan Kementan **sama** dengan rata-rata NTP bulanan pada tahun yang sama
  (contoh: Bengkulu 2025 tahunan 202.74 vs rata-rata bulanan 202.70; Aceh 123.47 vs 123.46).
- Nilai 0 pada provinsi baru (Papua Selatan, Papua Tengah, Papua Pegunungan, Papua Barat Daya)
  dikenali sebagai **belum ada data**, bukan nol sebenarnya, lalu diperlakukan sebagai *missing*
  agar tidak merusak statistik.

### Bukti 4 — Penanganan data terprogram

- Data diambil dengan `requests` + parsing, **bukan** mengetik ulang manual → menghindari human
  error.
- Nilai tidak valid (mis. indeks = 0) difilter sebelum analisis.

**Penilaian:** ★★★★★ — veracity paling kuat di antara keempat V.

---

## 5. Uji Integrasi (kaitan dengan 4V)

Selain 4V, dibuktikan bahwa data **dapat diintegrasikan** lintas sumber melalui **kunci
provinsi + waktu**.

| Kunci join | Keterangan |
|---|---|
| `provinsi` | Nama dinormalisasi (`PROV`/`KEPULAUAN` → `KEP`, tanpa titik) |
| `tahun` + `bulan` | Dimensi waktu bulanan |

### Hasil join (artefak)

| Berkas | Hasil | Catatan |
|---|---|---|
| `integrasi_provinsi_2026.csv` | 39 baris × 10 kolom | NTP petani + 8 subsektor + inflasi YoY; **100% entitas cocok** (38 provinsi + Indonesia) |
| `integrasi_nasional_bulanan.csv` | 105 baris × 8 kolom | It/Ib/NTP/NTUP nasional + harga beras (2023 & 2026) |

Korelasi NTP vs inflasi YoY 2026 = **≈ −0,11** (lemah) — menunjukkan inflasi saja tidak cukup
menjelaskan NTP, sehingga diperlukan variabel lain.

**Bukti visual:** `output/figures/fig08_scatter_ntp_inflasi_2026.png`

---

## 6. Kesimpulan

| Karakteristik | Terpenuhi? | Kekuatan |
|---|---|---|
| Volume | ✅ | Cukup (± 12.900 baris master) & dapat diperluas |
| Velocity | ✅ | Rilis bulanan rutin |
| Variety | ✅ | 4 dimensi + 3 jenis sumber + 3 tipe nilai |
| Veracity | ✅ | Konsisten (selisih < 0,02), sumber resmi |
| Integrasi | ✅ | Join provinsi + waktu berhasil 100% |

**Topik NTP layak dijadikan projek Analisis Big Data** dan siap dilanjutkan ke tahap pemodelan
(clustering provinsi, peramalan time-series) serta dashboard interaktif.
