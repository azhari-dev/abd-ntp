# -*- coding: utf-8 -*-
"""Rakit dokumen ringkasan projek NTP (DOCX) lalu konversi ke PDF via Word COM.

Output:
- PROJEK/presentasi/230411100098_Muhammad Azhari_Ringkasan_NTP.docx
- PROJEK/presentasi/230411100098_Muhammad Azhari_Ringkasan_NTP.pdf
"""
import os
import glob

from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTDIR = os.path.join("PROJEK", "presentasi")
DOCX = os.path.join(OUTDIR, "230411100098_Muhammad Azhari_Ringkasan_NTP.docx")
PDF = os.path.join(OUTDIR, "230411100098_Muhammad Azhari_Ringkasan_NTP.pdf")
FIG = os.path.join("PROJEK", "output", "figures")

NAVY = RGBColor(0x0E, 0x2A, 0x47)
BLUE = RGBColor(0x1B, 0x6C, 0xA8)
TEAL = RGBColor(0x11, 0x8A, 0x7C)
GREY = RGBColor(0x55, 0x5F, 0x6A)

doc = Document()

# ---------------------------------------------------------------- dasar halaman
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.2)
sec.left_margin = Cm(2.4)
sec.right_margin = Cm(2.4)

st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(11)
st.paragraph_format.space_after = Pt(6)
st.paragraph_format.line_spacing = 1.15


def _set_font(run, size=None, bold=None, color=None, italic=None):
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color
    run.font.name = "Calibri"


def H(teks, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(teks)
    if level == 1:
        _set_font(r, 15, True, NAVY)
        pPr = p._p.get_or_add_pPr()
        bdr = OxmlElement("w:pBdr")
        bottom = OxmlElement("w:bottom")
        bottom.set(qn("w:val"), "single")
        bottom.set(qn("w:sz"), "6")
        bottom.set(qn("w:space"), "2")
        bottom.set(qn("w:color"), "118A7C")
        bdr.append(bottom)
        pPr.append(bdr)
    elif level == 2:
        _set_font(r, 12.5, True, BLUE)
    else:
        _set_font(r, 11.5, True, TEAL)
    return p


def P(teks, size=11, color=None, align=None, italic=False, bold=False, after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    if align:
        p.alignment = align
    r = p.add_run(teks)
    _set_font(r, size, bold, color, italic)
    return p


def BUL(items, size=11):
    for it in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(it)
        _set_font(r, size)


def shaded(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:fill"), hexcolor)
    tcPr.append(sh)


def tabel(header, rows, widths=None, font=10):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for j, h in enumerate(header):
        c = t.rows[0].cells[j]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        _set_font(r, font, True, RGBColor(0xFF, 0xFF, 0xFF))
        c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        shaded(c, "0E2A47")
    for i, row in enumerate(rows):
        cells = t.add_row().cells
        for j, v in enumerate(row):
            cells[j].text = ""
            r = cells[j].paragraphs[0].add_run(str(v))
            _set_font(r, font, False)
            if i % 2 == 1:
                shaded(cells[j], "EEF4FA")
    if widths:
        for j, w in enumerate(widths):
            for row in t.rows:
                row.cells[j].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def gambar(nama, caption, width_cm=14.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(os.path.join(FIG, nama), width=Cm(width_cm))
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_after = Pt(10)
    r = cp.add_run(caption)
    _set_font(r, 9, italic=True, color=GREY)


def footer_teks(teks):
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(teks)
    _set_font(r, 8, color=GREY)


footer_teks("Ringkasan Projek — Nilai Tukar Petani (NTP)  |  Muhammad Azhari (230411100098)")

# ================================================================ COVER
for _ in range(3):
    doc.add_paragraph()
P("RINGKASAN PROJEK", 13, TEAL, WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=2)
P("Analisis Nilai Tukar Petani (NTP) Indonesia", 24, NAVY, WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=2)
P("Analisis 4V dan Eksplorasi Data 2018\u20132026", 14, BLUE, WD_ALIGN_PARAGRAPH.CENTER, after=14)
P("Menyingkap kesejahteraan petani melalui data resmi BPS & Kementerian Pertanian",
  11, GREY, WD_ALIGN_PARAGRAPH.CENTER, italic=True, after=18)
P("Disusun oleh:", 11, GREY, WD_ALIGN_PARAGRAPH.CENTER, after=2)
P("Muhammad Azhari \u2014 NIM 230411100098", 15, NAVY, WD_ALIGN_PARAGRAPH.CENTER, bold=True, after=2)
P("Mata Kuliah Analisis Big Data \u00b7 Semester 7", 11, GREY, WD_ALIGN_PARAGRAPH.CENTER, after=2)
P("12 Oktober 2026", 11, GREY, WD_ALIGN_PARAGRAPH.CENTER, after=0)
doc.add_page_break()

# ================================================================ 1. RINGKASAN
H("1. Ringkasan Eksekutif")
P("Projek ini menganalisis Nilai Tukar Petani (NTP) Indonesia sebagai indikator kesejahteraan "
  "petani. NTP membandingkan harga yang diterima petani (It) dengan harga yang dibayar petani (Ib), "
  "dengan rumus NTP = (It / Ib) \u00d7 100 dan tahun dasar 2018 = 100. Nilai NTP > 100 berarti surplus "
  "(daya beli naik), sedangkan NTP < 100 berarti defisit.")
P("Data dikumpulkan dari sumber resmi (BPS dan Kementerian Pertanian) melalui pengambilan terprogram, "
  "diolah menjadi dataset master berformat long dan wide, diuji konsistensinya, dibuktikan dapat "
  "diintegrasikan lintas sumber, lalu dieksplorasi melalui 10 figur visual. Hasilnya disajikan dalam "
  "bentuk presentasi dan dokumen ringkasan ini.")
tabel(["Aspek", "Hasil"],
      [["Topik", "Nilai Tukar Petani (NTP) \u2014 indikator kesejahteraan petani"],
       ["Jenis data", "Tabular \u00b7 time-series \u00b7 data panel"],
       ["Cakupan", "38 provinsi + nasional \u00b7 2018\u20132026"],
       ["Sumber", "BPS & Kementerian Pertanian (resmi)"],
       ["Volume", "12.902 baris master long; \u00b1 6.800 baris data bersih"],
       ["Integrasi", "39 entitas cocok penuh (38 provinsi + Indonesia)"],
       ["Veracity", "Selisih rata-rata It/Ib\u00d7100 vs NTP = 0,0039"],
       ["Kesimpulan", "Keempat karakteristik 4V terpenuhi"]],
      widths=[4.2, 11.8])

# ================================================================ 2. LATAR BELAKANG & TUJUAN
H("2. Latar Belakang & Tujuan")
P("Petani adalah tulang punggung pangan Indonesia, tetapi kesejahteraannya sulit diukur dengan "
  "angka sederhana. Harga yang diterima dan harga yang harus dibayar petani bergerak tidak seimbang, "
  "sehingga diperlukan indikator resmi: NTP. NTP dihitung dari Survei Harga Perdesaan yang dilakukan "
  "setiap bulan pada 38 provinsi.")
H("Visi", 3)
P("Menjadikan data NTP sebagai dasar pengambilan keputusan yang transparan untuk meningkatkan "
  "kesejahteraan petani Indonesia.")
H("Misi", 3)
BUL(["Mengolah data NTP provinsi dan subsektor dari sumber resmi.",
     "Menyajikan analisis 4V dan visualisasi yang mudah dipahami.",
     "Mengidentifikasi daerah dan subsektor yang perlu perhatian."])
H("Tujuan", 3)
BUL(["Membuktikan dataset NTP memenuhi kriteria 4V (Volume, Velocity, Variety, Veracity).",
     "Membangun pipeline data dari sumber resmi menjadi dataset siap analisis.",
     "Menguji bahwa data NTP dapat diintegrasikan dengan data BPS lain.",
     "Menghasilkan insight visual tentang tren, disparitas, dan pola musiman NTP."])

# ================================================================ 2. SUMBER DATA
H("3. Sumber & Jenis Data")
tabel(["Sumber", "URL", "Data"],
      [["Basis Data NTP \u2014 Kementan", "11ap.pertanian.go.id/ntp",
        "NTP provinsi bulanan (2020\u20132025), tahunan (2018\u20132025), nasional bulanan (2018\u20132026)"],
       ["Tabel Statistik \u2014 BPS", "bps.go.id/id/statistics-table",
        "NTP provinsi \u00d7 subsektor 2026, inflasi YoY 38 provinsi 2026, harga beras"],
       ["Publikasi \u2014 BPS", "Statistik Nilai Tukar Petani 2025",
        "No. 06200.26007, ISSN 1829-8834 \u2014 metodologi & angka pembanding"]],
      widths=[4.6, 4.6, 7.0], font=9)
P("Seluruh angka diambil dengan teknik scraping/requests terprogram \u2014 tidak ada data sintetis "
  "atau pengetikan ulang manual. BPS Web API memerlukan API key, sehingga data BPS diambil dengan "
  "mem-parsing payload RSC (datacontent) pada halaman Tabel Statistik.", 10, GREY, italic=True)
H("Jenis & Karakteristik Data", 3)
BUL(["Tabular \u2014 data terstruktur berbentuk baris \u00d7 kolom, siap diolah dengan pandas.",
     "Time-series \u2014 deret waktu bulanan (2018\u20132026) dan tahunan.",
     "Data panel \u2014 gabungan lintas wilayah (38 provinsi) \u00d7 waktu.",
     "Numerik \u2014 indeks, persentase, dan rupiah (tanpa citra/teks tak terstruktur)."])
P("Skema data:  Entitas (provinsi)  \u00d7  Waktu (tahun, bulan)  \u00d7  Indikator (It, Ib, NTP, NTUP)  "
  "\u00d7  Subsektor.")

# ================================================================ 4. VOLUME
H("4. Volume & Dimensi Data")
tabel(["Dataset", "Baris", "Dimensi"],
      [["Master long (gabungan)", "12.902", "sumber, jenis, wilayah, tahun, bulan, indikator, nilai"],
       ["NTP provinsi bulanan (Kementan)", "2.964", "38 provinsi \u00d7 13 periode \u00d7 2020\u20132025"],
       ["NTP provinsi \u00d7 subsektor (BPS)", "2.736", "38 provinsi \u00d7 8 subsektor \u00d7 9 bulan"],
       ["NTP nasional bulanan (Kementan)", "468", "4 indikator \u00d7 13 periode \u00d7 9 tahun"],
       ["Inflasi YoY provinsi (BPS)", "351", "39 entitas \u00d7 9 bulan"],
       ["NTP provinsi tahunan (Kementan)", "304", "38 provinsi \u00d7 8 tahun"],
       ["Harga beras (BPS)", "45", "penggilingan 2023 + grosir 2026"]],
      widths=[7.2, 2.2, 6.6], font=9.5)
gambar("fig10_volume.png", "Gambar 1. Volume data (jumlah baris) per dataset.", 14.5)

# ================================================================ 5. INTEGRASI
H("5. Integrasi Data Lintas Sumber")
P("Data dari Kementan dan BPS digabungkan menggunakan kunci join provinsi + waktu (tahun dan bulan). "
  "Nama provinsi dinormalisasi (mis. prefiks PROV dan singkatan KEPULAUAN) agar cocok antarsumber.")
tabel(["Kunci join", "Keterangan"],
      [["provinsi", "Nama dinormalisasi (\u201cPROV\u201d/\u201cKEPULAUAN\u201d \u2192 \u201cKEP\u201d, tanpa titik)"],
       ["tahun + bulan", "Dimensi waktu bulanan"]],
      widths=[3.6, 12.4])
tabel(["Berkas hasil join", "Hasil", "Catatan"],
      [["integrasi_provinsi_2026.csv", "39 baris \u00d7 10 kolom",
        "NTP petani + 8 subsektor + inflasi YoY; 100% entitas cocok"],
       ["integrasi_nasional_bulanan.csv", "105 baris \u00d7 8 kolom",
        "It/Ib/NTP/NTUP nasional + harga beras (2023 & 2026)"]],
      widths=[5.4, 3.0, 7.6], font=9.5)
gambar("fig08_scatter_ntp_inflasi_2026.png",
       "Gambar 2. Sebaran NTP vs inflasi YoY per provinsi (rata-rata 2026), bukti integrasi dua dataset.",
       13.5)

# ================================================================ 6. 4V
H("6. Validasi Topik dengan Kerangka 4V")
tabel(["Dimensi", "Penilaian", "Bukti"],
      [["Volume", "\u2605\u2605\u2605\u2606\u2606",
        "12.902 baris master; 2.736 sel waktu \u00d7 4 indikator \u2248 11.000 nilai"],
       ["Velocity", "\u2605\u2605\u2605\u2605\u2606", "Rilis bulanan rutin (12\u00d7/tahun) untuk nasional & provinsi"],
       ["Variety", "\u2605\u2605\u2605\u2605\u2606",
        "4 dimensi: wilayah (38), waktu, subsektor (8), indikator (IT, IB, NTP, NTUP)"],
       ["Veracity", "\u2605\u2605\u2605\u2605\u2605",
        "NTP = (It/Ib)\u00d7100 konsisten, selisih rata-rata 0,0039; sumber survei resmi BPS"]],
      widths=[2.4, 2.6, 11.0], font=9.5)

# ================================================================ 6. EDA
H("7. Temuan Utama Eksplorasi Data (EDA)")
H("7.1 Tren NTP Nasional", 2)
P("NTP nasional selalu berada di atas 100 (surplus). Sempat turun pada 2019\u20132020, lalu naik "
  "konsisten hingga mencapai \u2248 125 pada akhir 2025.")
gambar("fig01_tren_nasional.png", "Gambar 3. NTP nasional bulanan 2018\u20132025 (2018 = 100).", 14.5)

H("7.2 Disparitas Antarprovinsi", 2)
P("Rata-rata NTP antarprovinsi naik dari \u2248 99 (2018) ke \u2248 124 (2025). Namun jarak antardaerah "
  "melebar: rentang NTP 2025 mencapai \u2248 105 poin (terendah \u2248 98 Maluku, tertinggi \u2248 203 "
  "Bengkulu). Provinsi NTP tinggi umumnya sentra perkebunan (Bengkulu, Riau, Jambi).")
gambar("fig03_top_bottom_2025.png", "Gambar 4. Sepuluh NTP tertinggi vs terendah (2025).", 15.0)

H("7.3 Pola Musiman", 2)
P("Heatmap provinsi \u00d7 bulan memperlihatkan pola berulang: NTP cenderung tertekan pada musim panen "
  "(Maret\u2013Mei) dan naik pada akhir tahun.")
gambar("fig04_heatmap_prov_bulan_2025.png", "Gambar 5. Heatmap NTP provinsi \u00d7 bulan (2025).", 11.5)

H("7.4 Struktur Harga: It vs Ib", 2)
P("Indeks harga diterima (It) tumbuh lebih cepat daripada indeks harga dibayar (Ib). Selisih yang "
  "melebar inilah yang mendorong NTP di atas 100.")
gambar("fig06_it_vs_ib.png", "Gambar 6. It vs Ib nasional 2018\u20132025.", 14.5)

H("7.5 Perbandingan Subsektor", 2)
P("Subsektor perkebunan rakyat tertinggi (\u2248 142), diikuti hortikultura (\u2248 125). Sebaliknya "
  "pembudidayaan ikan terendah (\u2248 102). Selisih antarsubsektor mencapai \u2248 40 poin, sehingga "
  "kebijakan perlu spesifik per subsektor.")
gambar("fig07_subsektor_2026.png", "Gambar 7. Rata-rata NTP menurut subsektor (BPS, Jan\u2013Sep 2026).", 14.5)

H("7.6 Hubungan NTP dengan Inflasi", 2)
P("Scatter NTP vs inflasi YoY 2026 (Gambar 2) menunjukkan korelasi lemah (r \u2248 \u22120,11). Artinya "
  "inflasi saja tidak cukup menjelaskan NTP, sehingga diperlukan variabel lain. Secara teknis, join "
  "provinsi mempertemukan kedua dataset \u2014 bukti integrasi berhasil.")

# ================================================================ 8. VERACITY
H("8. Uji Veracity Data")
P("Karena NTP = (It / Ib) \u00d7 100, nilai hitung harus sama dengan kolom NTP pada data resmi. "
  "Pengujian pada 38 provinsi \u00d7 bulan (2020\u20132025) memberi hasil berikut.")
tabel(["Ukuran", "Hasil"],
      [["Observasi diuji", "2.756"],
       ["Selisih rata-rata |(It/Ib\u00d7100) \u2212 NTP|", "0,0039"],
       ["Selisih maksimum", "0,014"],
       ["Baris dengan selisih > 0,05 (data tahunan)", "0"]],
      widths=[9.0, 4.0], font=10)
P("Selisih yang sangat kecil (hanya pembulatan desimal) membuktikan angka konsisten secara internal "
  "dan dapat dipercaya. Sebagai tambahan, NTP tahunan Kementan sama dengan rata-rata NTP bulanan pada "
  "tahun yang sama (contoh: Aceh 2025 = 123,47 tahunan vs 123,46 rata-rata bulanan).")
gambar("fig09_uji_veracity.png", "Gambar 8. Distribusi selisih |(It/Ib\u00d7100) \u2212 NTP|.", 14.5)

# ================================================================ 9. KESIMPULAN
H("9. Kesimpulan & Rencana Lanjutan")
H("Kesimpulan", 3)
BUL(["Dataset NTP memenuhi seluruh karakteristik 4V, dengan Veracity paling kuat.",
     "Data dapat diintegrasikan lintas sumber melalui kunci provinsi + waktu (join berhasil 100%).",
     "Daya beli petani membaik (NTP rata-rata \u2248 99 \u2192 \u2248 124), tetapi disparitas antarprovinsi "
     "melebar (\u2248 105 poin pada 2025).",
     "Terdapat pola musiman dan perbedaan nyata antarsubsektor.",
     "Topik ini layak dilanjutkan sebagai projek akhir Analisis Big Data."])
H("Rencana Lanjutan", 3)
BUL(["Menambah variabel: produksi pangan, harga beras eceran, inflasi perdesaan historis.",
     "Analisis lanjutan: clustering provinsi dan peramalan NTP (time-series).",
     "Menyusun dashboard interaktif (Streamlit/Tableau).",
     "Menyusun laporan akhir format .docx sesuai template 230411100098_<TOPIK>."])

# ================================================================ 9. REFERENSI
H("10. Referensi")
BUL(["Badan Pusat Statistik. Statistik Nilai Tukar Petani 2025 (No. 06200.26007). Jakarta: BPS.",
     "BPS. Tabel Statistik NTP & Inflasi. https://www.bps.go.id/id/statistics-table",
     "Kementerian Pertanian. Basis Data Nilai Tukar Petani. https://11ap.pertanian.go.id/ntp"], 10)

os.makedirs(OUTDIR, exist_ok=True)
doc.save(DOCX)
print("DOCX tersimpan:", DOCX, os.path.getsize(DOCX), "byte")

# ---------------------------------------------------------------- DOCX -> PDF
# Konversi memakai ReportLab karena Word COM sering macet di lingkungan ini.
from pathlib import Path
from docx_ke_pdf import konversi

konversi(Path(DOCX), Path(PDF), "Ringkasan Projek NTP", "Muhammad Azhari - 230411100098")
print("PDF tersimpan:", PDF, os.path.getsize(PDF), "byte")
