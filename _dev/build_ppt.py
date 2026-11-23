# -*- coding: utf-8 -*-
"""Rakit deck presentasi UTS: PROJEK/presentasi/230411100098_Muhammad Azhari_NTP.pptx"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from PIL import Image

OUT = os.path.join("PROJEK", "presentasi", "230411100098_Muhammad Azhari_NTP.pptx")
FIG = os.path.join("PROJEK", "output", "figures")
os.makedirs(os.path.join("PROJEK", "presentasi"), exist_ok=True)

NAVY = RGBColor(0x0E, 0x2A, 0x47)
NAVY2 = RGBColor(0x16, 0x38, 0x5C)
BLUE = RGBColor(0x1B, 0x6C, 0xA8)
TEAL = RGBColor(0x11, 0x8A, 0x7C)
GREEN = RGBColor(0x27, 0xAE, 0x60)
RED = RGBColor(0xC0, 0x39, 0x2B)
PURPLE = RGBColor(0x8E, 0x44, 0xAD)
GREY = RGBColor(0x5D, 0x6B, 0x79)
SOFT = RGBColor(0x33, 0x3D, 0x47)
LINE = RGBColor(0xD5, 0xDF, 0xE8)
BG = RGBColor(0xEE, 0xF4, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CYAN = RGBColor(0x7F, 0xD1, 0xF0)
PALE = RGBColor(0xC9, 0xD8, 0xE4)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def rect(s, l, t, w, h, fill, line=None, shape=None):
    from pptx.enum.shapes import MSO_SHAPE
    sh = s.shapes.add_shape(shape or MSO_SHAPE.RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(0.75)
    sh.shadow.inherit = False
    return sh


def txt(s, teks, l, t, w, h, size=14, bold=False, color=NAVY,
        align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spasi=1.0, italic=False):
    tb = s.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.03)
    tf.margin_top = tf.margin_bottom = Inches(0.01)
    for i, b in enumerate(teks.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spasi
        r = p.add_run()
        r.text = b
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.italic = italic
        r.font.color.rgb = color
        r.font.name = "Calibri"
    return tb


def bullets(s, items, l, t, w, h, size=14, spasi=1.05):
    tb = s.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, teks in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = spasi
        p.space_after = Pt(7)
        r0 = p.add_run(); r0.text = "\u25aa  "
        r0.font.size = Pt(size); r0.font.bold = True; r0.font.color.rgb = TEAL
        r1 = p.add_run(); r1.text = teks
        r1.font.size = Pt(size - 0.5); r1.font.color.rgb = SOFT
    return tb


def judul_bar(s, judul, sub=None):
    rect(s, -0.05, 0, 13.45, 0.95, NAVY)
    rect(s, 0.55, 0.95, 1.5, 0.06, TEAL)
    txt(s, judul, 0.5, 0.10, 12.4, 0.62, size=23, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    if sub:
        txt(s, sub, 0.55, 1.02, 12.3, 0.4, size=12, color=GREY, italic=True)


def nomor(s, i):
    txt(s, str(i), 12.35, 7.06, 0.7, 0.32, size=10, color=GREY, align=PP_ALIGN.RIGHT)
    txt(s, "Analisis Big Data  |  NTP \u2014 Muhammad Azhari (230411100098)", 0.5, 7.06, 8.0, 0.35,
        size=9, color=RGBColor(0x9A, 0xA5, 0xB1))


def gambar(s, nama, l, t, w, h):
    path = os.path.join(FIG, nama)
    iw, ih = Image.open(path).size
    rasio = iw / ih
    ww, hh = w, w / rasio
    if hh > h:
        h, w = h, h * rasio
        ww, hh = w, h
    s.shapes.add_picture(path, Inches(l + (w - ww) / 2), Inches(t + (h - hh) / 2),
                         Inches(ww), Inches(hh))


def baru(judul=None, sub=None, i=None):
    s = prs.slides.add_slide(BLANK)
    if judul:
        judul_bar(s, judul, sub)
    if i:
        txt(s, str(i), 12.55, 7.03, 0.6, 0.35, size=10, color=GREY, align=PP_ALIGN.RIGHT)
        txt(s, "Analisis Big Data  |  NTP \u2014 Muhammad Azhari (230411100098)", 0.55, 7.03, 8.0, 0.35,
            size=9, color=RGBColor(0x9A, 0xA5, 0xB1))
    return s


def note(s, teks):
    s.notes_slide.notes_text_frame.text = teks


def slide_gambar(judul, sub, fig, poin, i, rasio_kiri=7.5):
    s = baru(judul, sub, i)
    gambar(s, fig, 0.35, 1.35, rasio_kiri, 5.5)
    kotak = 13.0 - (0.35 + rasio_kiri) - 0.35
    l = 0.35 + rasio_kiri
    txt(s, "TEMUAN KUNCI", l, 1.45, kotak, 0.35, size=11, bold=True, color=TEAL)
    bullets(s, poin, l, 1.9, kotak, 4.6, size=12.5, spasi=1.08)
    return s


# ================================================================= 1. COVER
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, 13.333, 7.5, NAVY)
rect(s, 0, 3.02, 13.333, 0.05, TEAL)
txt(s, "PRESENTASI UTS  \u2022  ANALISIS BIG DATA", 0.9, 0.7, 11.5, 0.4, size=14, bold=True, color=CYAN)
txt(s, "Nilai Tukar Petani (NTP) Indonesia", 0.9, 1.25, 11.5, 0.9, size=38, bold=True, color=WHITE)
txt(s, "Analisis 4V dan Eksplorasi Data 2018\u20132026", 0.9, 2.15, 11.5, 0.6, size=20,
    color=RGBColor(0xA8, 0xD8, 0xEE))
txt(s, "Menyingkap kesejahteraan petani melalui data resmi BPS & Kementerian Pertanian",
    0.9, 3.28, 11.5, 0.5, size=15, color=PALE, italic=True)
for i, (k, v) in enumerate([("Topik", "Nilai Tukar Petani"),
                            ("Jenis data", "Tabular \u00b7 Time-series"),
                            ("Cakupan", "38 provinsi \u00b7 2018\u20132026"),
                            ("Sumber", "BPS & Kementan")]):
    l = 0.9 + i * 2.95
    rect(s, l, 4.2, 2.7, 1.2, NAVY2)
    txt(s, k.upper(), l + 0.18, 4.35, 2.4, 0.3, size=10, bold=True, color=CYAN)
    txt(s, v, l + 0.18, 4.65, 2.4, 0.6, size=13, bold=True, color=WHITE)
txt(s, "Disusun oleh:  Muhammad Azhari  \u2014  NIM 230411100098", 0.9, 6.05, 8.0, 0.4, size=16,
    bold=True, color=WHITE)
txt(s, "Mata Kuliah Analisis Big Data \u00b7 Semester 7", 0.9, 6.55, 8.0, 0.4, size=12, color=RGBColor(0xB9, 0xC9, 0xD6))
note(s, "Perkenalkan topik NTP dan alasan memilihnya: indikator resmi kesejahteraan petani, data tersedia dan dapat diintegrasikan.")

# ================================================================= 2. AGENDA
s = baru("Agenda Presentasi", "Alur penyajian 10 bagian utama", 2)
for i, a in enumerate(["Latar belakang \u2014 visi & misi", "Tujuan & pertanyaan analisis",
                       "Sumber data resmi", "Jenis & karakteristik data", "Volume dan dimensi data",
                       "Rencana integrasi dataset", "Validasi topik dengan kerangka 4V",
                       "EDA visual (8 panel analisis)", "Uji veracity data",
                       "Insight, kesimpulan & rencana lanjutan"]):
    kol, baris = i // 5, i % 5
    l = 0.7 + kol * 6.3
    t = 1.5 + baris * 1.02
    rect(s, l, t, 5.95, 0.82, BG)
    rect(s, l, t, 0.09, 0.82, TEAL)
    txt(s, f"{i+1:02d}", l + 0.22, 1.62, 0.75, 0.55, size=17, bold=True, color=TEAL)
    txt(s, a, l + 1.0, 1.55, 4.8, 0.65, size=14, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
note(s, "Alur: konteks -> data -> integrasi -> validasi 4V -> EDA -> kesimpulan.")

# ================================================================= 2b. VISI MISI
s = baru("Latar Belakang: Visi & Misi", "Mengapa topik ini dipilih?", 3)
txt(s, "KONTEKS MASALAH", 0.65, 1.5, 5.6, 0.35, size=11, bold=True, color=TEAL)
txt(s, "Petani adalah tulang punggung pangan Indonesia, tetapi kesejahteraannya sulit diukur "
       "dengan angka sederhana. Harga yang diterima dan harga yang harus dibayar petani bergerak "
       "tidak seimbang. NTP hadir sebagai indikator resmi daya beli petani.",
    0.65, 1.88, 5.75, 1.5, size=12.5, color=SOFT, spasi=1.15)
txt(s, "VISI", 0.65, 3.45, 5.6, 0.35, size=11, bold=True, color=TEAL)
txt(s, "Menjadikan data NTP sebagai dasar pengambilan keputusan yang transparan "
       "untuk meningkatkan kesejahteraan petani Indonesia.",
    0.65, 3.8, 5.7, 1.0, size=12.5, color=SOFT, spasi=1.15)
txt(s, "MISI", 0.65, 4.95, 5.6, 0.35, size=11, bold=True, color=TEAL)
bullets(s, ["Mengolah data NTP provinsi & subsektor dari sumber resmi.",
            "Menyajikan analisis 4V dan visualisasi yang mudah dipahami.",
            "Mengidentifikasi daerah & subsektor yang perlu perhatian."],
        0.65, 5.3, 5.75, 1.6, size=12)
rect(s, 6.85, 1.5, 5.9, 5.35, NAVY)
txt(s, "NTP = (It / Ib) \u00d7 100", 7.2, 1.8, 5.2, 0.6, size=22, bold=True, color=WHITE)
txt(s, "It   = indeks harga diterima petani\nIb   = indeks harga dibayar petani\n"
       "NTUP = (It / Ib-BPPBM) \u00d7 100", 7.2, 2.5, 5.3, 1.1, size=13, color=PALE, spasi=1.3)
for i, (n, art, warna) in enumerate([("NTP > 100", "Surplus \u2014 daya beli naik", GREEN),
                                     ("NTP = 100", "Impas", RGBColor(0xF1, 0xC4, 0x0F)),
                                     ("NTP < 100", "Defisit \u2014 daya beli turun", RED)]):
    t = 3.95 + i * 0.82
    rect(s, 7.2, t, 5.1, 0.68, NAVY2)
    rect(s, 7.2, t, 0.09, 0.68, warna)
    txt(s, n, 7.45, t, 2.0, 0.68, size=14, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, art, 9.4, t, 2.8, 0.68, size=12, color=PALE, anchor=MSO_ANCHOR.MIDDLE)
note(s, "Jelaskan rumus NTP/ NTUP dan ambang 100. Visi berorientasi kesejahteraan petani.")

# ================================================================= 3. TUJUAN
s = baru("Tujuan & Pertanyaan Analisis", i=4)
txt(s, "TUJUAN", 0.65, 1.45, 5.8, 0.35, size=13, bold=True, color=TEAL)
for i, t in enumerate([
        "Membuktikan dataset NTP memenuhi kriteria 4V (Volume, Velocity, Variety, Veracity).",
        "Membangun pipeline data dari sumber resmi menjadi dataset siap analisis.",
        "Menguji bahwa data NTP dapat diintegrasikan dengan data BPS lain.",
        "Menghasilkan insight visual tentang tren, disparitas, dan pola musiman NTP."]):
    y = 1.9 + i * 0.82
    rect(s, 0.65, y, 5.8, 0.7, BG)
    txt(s, str(i + 1), 0.8, y, 0.55, 0.7, size=17, bold=True, color=TEAL, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, t, 1.45, y, 4.85, 0.7, size=12.5, color=SOFT, anchor=MSO_ANCHOR.MIDDLE, spasi=1.02)
txt(s, "PERTANYAAN ANALISIS", 6.85, 1.45, 5.9, 0.35, size=13, bold=True, color=RED)
q = ["Seberapa tinggi dan bagaimana tren NTP nasional 2018\u20132025?",
     "Seberapa lebar disparitas NTP antarprovinsi?",
     "Apakah ada pola musiman NTP antar bulan?",
     "Subsektor apa yang paling surplus dan paling tertekan?",
     "Bagaimana hubungan NTP dengan inflasi perdesaan?"]
for i, t in enumerate(q):
    y = 1.9 + i * 0.82
    rect(s, 6.85, y, 5.9, 0.7, RGBColor(0xFD, 0xF2, 0xF0))
    txt(s, "?", 7.0, y, 0.5, 0.7, size=18, bold=True, color=RED, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, t, 7.55, y, 5.05, 0.7, size=12.5, color=SOFT, anchor=MSO_ANCHOR.MIDDLE, spasi=1.02)
note(s, "Empat tujuan dan lima pertanyaan analisis yang akan dijawab pada bagian EDA.")

# ================================================================= 4. SUMBER
s = baru("Sumber Data Resmi", "Diverifikasi aktif \u00b7 tanpa data sintetis", 5)
for i, (judul, url, isi) in enumerate([
        ("Basis Data NTP \u2014 Kementerian Pertanian", "11ap.pertanian.go.id/ntp",
         "NTP provinsi bulanan (2020\u20132025),\ntahunan (2018\u20132025), nasional\nbulanan (2018\u20132025)."),
        ("Tabel Statistik \u2014 BPS", "bps.go.id/id/statistics-table",
         "NTP provinsi \u00d7 subsektor (2026),\ninflasi YoY 38 provinsi (2026),\nharga beras (2023 & 2026)."),
        ("Publikasi Resmi \u2014 BPS", "Statistik Nilai Tukar Petani 2025",
         "No. publikasi 06200.26007,\nISSN 1829-8834 \u2014 metodologi dan\nangka pembanding.")]):
    l = 0.55 + i * 4.2
    rect(s, l, 1.5, 3.98, 4.35, WHITE, line=LINE)
    rect(s, l, 1.5, 3.98, 0.14, TEAL)
    txt(s, judul, l + 0.28, 1.82, 3.45, 0.95, size=15, bold=True, color=NAVY, spasi=1.05)
    txt(s, url, l + 0.28, 2.82, 3.45, 0.45, size=11, bold=True, color=BLUE)
    txt(s, isi, l + 0.28, 3.45, 3.45, 1.4, size=12, color=SOFT, spasi=1.25)
    rect(s, l + 0.28, 5.0, 3.42, 0.02, LINE)
    txt(s, "Status: berhasil diunduh \u2713", l + 0.28, 5.15, 3.45, 0.4, size=11, bold=True, color=GREEN)
rect(s, 0.55, 6.1, 12.2, 0.75, NAVY)
txt(s, "Pengambilan data dilakukan terprogram (Python requests & parsing payload), "
       "bukan mengetik ulang \u2014 menjamin integritas angka.", 0.9, 6.1, 11.6, 0.75,
    size=12.5, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
note(s, "BPS Web API butuh API key, sehingga digunakan parsing payload halaman statistik.")

# ================================================================= 5. JENIS DATA
s = baru("Jenis & Karakteristik Data", "Klasifikasi data dalam kerangka Big Data", 6)
for i, (j, isi, warna) in enumerate([
        ("TABULAR", "Data terstruktur berbentuk tabel\n(baris \u00d7 kolom), siap diolah\ndengan pandas atau SQL.", BLUE),
        ("TIME-SERIES", "Deret waktu bulanan (2018\u20132026)\ndan tahunan \u2014 mendukung\nanalisis tren & musiman.", TEAL),
        ("DATA PANEL", "Gabungan lintas-wilayah (38\nprovinsi) \u00d7 waktu \u2014\ndisebut data panel.", PURPLE),
        ("NUMERIK", "Fokus pada angka indeks &\npersentase; tanpa citra atau\nteks tak terstruktur.", RED)]):
    l = 0.55 + i * 3.15
    rect(s, l, 1.5, 2.95, 3.15, RGBColor(0xFA, 0xFC, 0xFE), line=LINE)
    rect(s, l, 1.5, 2.95, 0.6, warna)
    txt(s, j, l + 0.2, 1.5, 2.55, 0.6, size=13, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, isi, l + 0.22, 2.3, 2.55, 2.2, size=12, color=SOFT, spasi=1.25)
txt(s, "Skema data", 0.55, 4.9, 5.0, 0.4, size=14, bold=True, color=NAVY)
txt(s, "Entitas (provinsi)   \u00d7   Waktu (tahun, bulan)   \u00d7   Indikator (It, Ib, NTP, NTUP)   \u00d7   Subsektor",
    0.55, 5.28, 12.2, 0.5, size=12.5, color=SOFT)
rect(s, 0.55, 5.9, 12.2, 0.9, BG)
txt(s, "Implikasi: struktur ini memenuhi Variety (wilayah, waktu, subsektor, jenis indeks) "
       "sehingga kaya untuk analisis multidimensi.", 0.9, 5.9, 11.6, 0.9, size=12.5,
    color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
note(s, "Data bertipe tabular time-series panel. Tidak ada data citra, sehingga output visual berupa grafik.")

# ================================================================= 6. VOLUME
s = baru("Volume & Dimensi Data", "Bukti kuantitatif skala dataset", 7)
gambar(s, "fig10_volume.png", 0.35, 1.4, 7.4, 5.4)
rect(s, 8.0, 1.45, 4.75, 5.35, RGBColor(0xFA, 0xFC, 0xFE), line=LINE)
txt(s, "RINGKASAN VOLUME", 8.25, 1.63, 4.3, 0.35, size=11, bold=True, color=TEAL)
for i, (label, nilai) in enumerate([
        ("NTP provinsi bulanan", "2.964 baris"),
        ("NTP provinsi tahunan", "304 baris"),
        ("NTP nasional bulanan", "416 baris"),
        ("NTP prov \u00d7 subsektor (BPS)", "2.736 baris"),
        ("Inflasi YoY provinsi", "351 baris"),
        ("Harga beras (BPS)", "45 baris"),
        ("Master long (gabungan)", "12.996 baris")]):
    y = 2.05 + i * 0.6
    txt(s, label, 8.25, y, 2.8, 0.5, size=12, color=SOFT, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, nilai, 10.9, y, 1.7, 0.5, size=12.5, bold=True, color=BLUE,
        align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
    rect(s, 8.25, y + 0.53, 4.25, 0.012, RGBColor(0xE4, 0xEA, 0xF0))
rect(s, 8.25, 6.0, 4.25, 0.65, TEAL)
txt(s, "38 provinsi \u00b7 2018\u20132026 \u00b7 6 subsektor", 8.4, 6.0, 3.95, 0.65,
    size=12.5, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
note(s, "Volume > 16.000 baris publikasi + master 13 ribu baris. Cakupan luas secara wilayah, waktu, subsektor.")

# ================================================================= 7. INTEGRASI
s = baru("Rencana Integrasi Dataset", "Memastikan data dapat digabungkan (join) antar sumber", 8)
txt(s, "KUNCI INTEGRASI (JOIN KEY)", 0.65, 1.45, 6.0, 0.35, size=12, bold=True, color=TEAL)
for i, (k, v) in enumerate([("Provinsi", "nama & kode wilayah (normalisasi)"),
                            ("Waktu", "tahun + bulan (bulanan)"),
                            ("Indikator", "IT \u00b7 IB \u00b7 NTP \u00b7 NTUP"),
                            ("Subsektor", "6 kategori BPS")]):
    y = 1.9 + i * 0.72
    rect(s, 0.65, y, 5.8, 0.62, BG)
    txt(s, k, 0.85, y, 1.9, 0.62, size=13, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, v, 2.8, y, 3.5, 0.62, size=12, color=SOFT, anchor=MSO_ANCHOR.MIDDLE)
txt(s, "CONTOH HASIL MERGE (2026)", 6.85, 1.45, 5.9, 0.35, size=12, bold=True, color=TEAL)
rows = [("Provinsi", "NTP", "Inflasi YoY"),
        ("Papua Pegunungan", "\u2014", "\u2014"),
        ("Bali", "107,7", "2,9"),
        ("Jawa Barat", "105,8", "2,1")]
tbl = s.shapes.add_table(len(rows), 3, Inches(6.85), Inches(1.9), Inches(5.9), Inches(2.2)).table
lebar = [2.6, 1.6, 1.7]
for j, w in enumerate(lebar):
    tbl.columns[j].width = Inches(w)
for i, baris in enumerate(rows):
    for j, val in enumerate(baris):
        sel = tbl.cell(i, j)
        sel.text = val
        sel.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = sel.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if j else PP_ALIGN.LEFT
        p.runs[0].font.size = Pt(11.5)
        p.runs[0].font.bold = (i == 0)
        p.runs[0].font.color.rgb = WHITE if i == 0 else SOFT
        sel.fill.solid()
        sel.fill.fore_color.rgb = NAVY if i == 0 else (WHITE if i % 2 else BG)
rect(s, 6.85, 4.35, 5.9, 2.45, RGBColor(0xFA, 0xFC, 0xFE), line=LINE)
txt(s, "Mengapa integrasi berhasil?", 7.1, 4.5, 5.4, 0.35, size=12, bold=True, color=NAVY)
bullets(s, ["Nama provinsi disamakan lewat normalisasi teks.",
            "Semua sumber menyediakan dimensi waktu bulanan.",
            "NTP nasional \u00d7 inflasi \u00d7 harga beras dapat dibandingkan per periode.",
            "Hasil join 2026: 38 provinsi + Indonesia cocok penuh (100%)."],
        7.1, 4.88, 5.5, 1.8, size=11.5, spasi=1.0)
note(s, "Integrasi dibuktikan dengan join nyata: provinsi + bulan. Contoh tabel bersifat ilustratif pada nilai rata-rata 2026.")

# ================================================================= 8. 4V
s = baru("Validasi Topik dengan Kerangka 4V", "Bukti angka, bukan klaim", 9)
data4v = [
    ("VOLUME", "≈11.000 nilai", "2.736 sel waktu (provinsi \u00d7 bulan) \u00d7 4 indikator "
     "\u2248 11.000 nilai, ditambah 2.736 baris NTP provinsi \u00d7 subsektor (BPS).", BLUE, "\u2605\u2605\u2605\u2606\u2606"),
    ("VELOCITY", "Rilis bulanan", "BPS & Kementan menerbitkan NTP setiap bulan; "
     "tersedia juga agregasi tahunan.", TEAL, "\u2605\u2605\u2605\u2605\u2606"),
    ("VARIETY", "4 dimensi", "Wilayah (38 provinsi), waktu (bulan/tahun), subsektor (6), "
     "jenis indeks (IT, IB, NTP, NTUP).", PURPLE, "\u2605\u2605\u2605\u2605\u2606"),
    ("VERACITY", "Teruji", "NTP = (It/Ib)\u00d7100 konsisten, selisih rata-rata 0,004; "
     "sumber survei resmi BPS.", GREEN, "\u2605\u2605\u2605\u2605\u2605"),
]
for i, (k, badge, isi, warna, bintang) in enumerate(data4v):
    l = 0.55 + i * 3.15
    rect(s, l, 1.5, 2.95, 4.9, WHITE, line=LINE)
    rect(s, l, 1.5, 2.95, 0.75, warna)
    txt(s, k, l + 0.2, 1.5, 2.55, 0.5, size=14, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, data4v[i][4], l + 0.2, 2.1, 2.55, 0.3, size=11, color=RGBColor(0xF1, 0xC4, 0x0F))
    txt(s, "Bukti:", l + 0.2, 2.5, 2.55, 0.3, size=10.5, bold=True, color=GREY)
    txt(s, data4v[i][2], l + 0.2, 2.8, 2.55, 1.7, size=11.5, color=SOFT, spasi=1.2)
    rect(s, l + 0.2, 4.65, 2.55, 0.6, BG)
    txt(s, data4v[i][1], l + 0.2, 4.65, 2.55, 0.6, size=13, bold=True, color=NAVY,
        align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
txt(s, "Kesimpulan: keempat karakteristik 4V terpenuhi dengan bukti terukur.", 0.55, 6.45, 12.2, 0.5,
    size=13, bold=True, color=GREEN, align=PP_ALIGN.CENTER)
note(s, "Volume sedang, velocity tinggi, variety tinggi, veracity sangat kuat karena sumber resmi & konsisten.")

# ================================================================= EDA slides
slide_gambar("EDA 1 \u2014 Tren NTP Nasional", "Pertanyaan: bagaimana arah kesejahteraan petani 2018\u20132025?",
             "fig01_tren_nasional.png",
             ["NTP nasional selalu berada di atas 100 \u2014 kondisi surplus.",
              "Sempat turun pada 2019\u20132020 (imbas pandemi), lalu naik konsisten.",
              "Puncak pada akhir periode 2025 mencapai \u2248 125.",
              "Kenaikan didorong naiknya It (harga diterima) yang lebih cepat "
              "daripada Ib (harga dibayar)."], 10)
note(s, "NTP > 100 konsisten; tren membaik pascar-2021.")

slide_gambar("EDA: Disparitas Antarprovinsi", "Satu garis = satu provinsi (2018\u20132025)",
             "fig02_ntp_antarprovinsi.png",
             ["Rata-rata NTP antarprovinsi naik dari \u224899 (2018) ke \u2248124 (2025).",
              "Jarak antargaris melebar pada tahun-tahun terakhir \u2014 disparitas meningkat.",
              "Beberapa provinsi tetap di bawah 100 (defisit daya beli).",
              "4 provinsi Papua baru (2024\u20132025) menambah cakupan wilayah."],
             11, rasio_kiri=7.6)

slide_gambar("EDA: Titik Ekstrem 2025", "10 NTP tertinggi vs 10 terendah",
             "fig03_top_bottom_2025.png",
             ["Rentang NTP 2025 sangat lebar: \u224898 (terendah) hingga \u2248203 (tertinggi) \u2248 105 poin.",
              "NTP tertinggi di sentra perkebunan (Bengkulu, Riau, Jambi) berkat lonjakan harga komoditas.",
              "NTP terendah di wilayah Indonesia timur (Maluku, Papua) \u2014 daya beli tertinggal.",
              "Hanya 3 provinsi dengan NTP < 100 pada 2025."],
             12, rasio_kiri=8.0)

slide_gambar("EDA: Pola Musiman NTP", "Heatmap provinsi \u00d7 bulan, 2025",
             "fig04_heatmap_prov_bulan_2025.png",
             ["Tampak pola berulang antar bulan \u2014 indikasi musiman.",
              "Bulan panen raya (Maret\u2013Mei) cenderung menekan harga petani.",
              "Bulan akhir tahun (Okt\u2013Des) cenderung lebih tinggi.",
              "Warna merah = NTP rendah, hijau = NTP tinggi."],
             13, rasio_kiri=5.6)

slide_gambar("EDA: Sebaran antar Tahun", "Boxplot distribusi NTP 38 provinsi",
             "fig05_boxplot_tahunan.png",
             ["Median NTP naik konsisten tiap tahun.",
              "Sebaran (kotak) melebar \u2014 jurang antardaerah tumbuh.",
              "Tidak ada outlier ekstrem pada 2018, mulai muncul sejak 2021.",
              "Menegaskan temuan disparitas pada panel sebelumnya."],
             14, rasio_kiri=7.6)

slide_gambar("EDA: Struktur Harga (It vs Ib)", "Rata-rata nasional, 2018\u20132025",
             "fig06_it_vs_ib.png",
             ["It (diterima) tumbuh lebih cepat daripada Ib (dibayar).",
              "It naik dari \u2248107 (2020) ke \u2248153 (2025); Ib dari \u2248106 ke \u2248124.",
              "Selisih yang melebar inilah yang mendorong NTP >>> 100.",
              "Lonjakan mencolok pada 2022\u20132024 berkorelasi dengan naiknya harga pangan."],
             15, rasio_kiri=7.6)

slide_gambar("EDA: Perbandingan Subsektor", "Rata-rata NTP subsektor (BPS, 2026)",
             "fig07_subsektor_2026.png",
             ["Perkebunan rakyat tertinggi (\u2248142) \u2014 diuntungkan harga komoditas dunia.",
              "Hortikultura (\u2248125) di atas rata-rata; tanaman pangan \u2248106, peternakan \u2248104.",
              "Pembudidayaan ikan (\u2248102) paling tertekan.",
              "Selisih antarsubsektor \u224840 poin \u2014 kebijakan perlu spesifik, bukan seragam."],
             16, rasio_kiri=7.6)

slide_gambar("EDA: NTP vs Inflasi", "Bukti integrasi dua dataset, per provinsi (2026)",
             "fig08_scatter_ntp_inflasi_2026.png",
             ["Sebaran menunjukkan pola antar provinsi (rata-rata 2026).",
              "Korelasi NTP vs inflasi lemah (r \u2248 \u22120,11) \u2014 inflasi saja tak menjelaskan NTP.",
              "Provinsi bertanda adalah yang paling menonjol (NTP atau inflasi ekstrem).",
              "Bukti integrasi: join provinsi mempertemukan NTP (BPS) & inflasi (BPS)."],
             17, rasio_kiri=7.0)

# ================================================================= 9. VERACITY
s = baru("Uji Veracity Data", "Menguji konsistensi internal NTP = (It / Ib) \u00d7 100", 18)
gambar(s, "fig09_uji_veracity.png", 0.4, 1.4, 7.4, 5.4)
kotak = [("2.756", "observasi diuji\n(provinsi \u00d7 bulan)"),
         ("0,0039", "selisih rata-rata\nhampir nol"),
         ("0,014", "selisih maksimum\n(< 0,02 poin)")]
for i, (a, b) in enumerate(kotak):
    y = 1.9 + i * 1.35
    rect(s, 8.05, y, 4.7, 1.15, BG)
    rect(s, 8.05, y, 0.1, 1.15, GREEN)
    txt(s, a, 8.3, y, 2.1, 1.15, size=22, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, b, 10.3, y, 2.3, 1.15, size=11.5, color=SOFT, anchor=MSO_ANCHOR.MIDDLE, spasi=1.05)
rect(s, 8.05, 5.95, 4.7, 0.85, NAVY)
txt(s, "Kesimpulan: data konsisten & dapat dipercaya (Veracity \u2605\u2605\u2605\u2605\u2605)",
    8.25, 5.95, 4.3, 0.85, size=12, bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE, spasi=1.05)
note(s, "Uji identitas NTP membuktikan angka saling konsisten \u2014 tidak ada inkonsistensi data.")

# ================================================================= 10. INSIGHT
s = baru("Insight & Kesimpulan", i=19)
insight = [
    ("Daya beli petani membaik", "Rata-rata NTP antarprovinsi naik dari \u224899 (2018) ke \u2248124 (2025)."),
    ("Disparitas mengkhawatirkan", "Selisih NTP antarprovinsi 2025 \u2248105 poin (98\u2013203) dan cenderung melebar."),
    ("Ada pola musiman", "NTP tertekan pada musim panen dan cenderung naik di akhir tahun."),
    ("Subsektor tidak seragam", "Perkebunan (\u2248142) vs pembudidayaan ikan (\u2248102) berselisih \u224840 poin."),
]
for i, (j, isi) in enumerate(insight):
    y = 1.5 + i * 0.95
    rect(s, 0.55, y, 7.6, 0.82, RGBColor(0xFA, 0xFC, 0xFE), line=LINE)
    rect(s, 0.55, y, 0.1, 0.82, TEAL)
    txt(s, "INSIGHT " + str(i + 1), 0.8, y, 7.2, 0.3, size=10, bold=True, color=TEAL)
    txt(s, j + " \u2014 " + isi, 0.8, y + 0.3, 7.2, 0.5, size=12, color=SOFT, spasi=1.0)
rect(s, 8.35, 1.5, 4.4, 4.4, NAVY)
txt(s, "KESIMPULAN", 8.6, 1.7, 3.9, 0.35, size=12, bold=True, color=CYAN)
bullets(s, ["Dataset NTP memenuhi seluruh 4V.", "Data terintegrasi lewat kunci provinsi + waktu.",
            "EDA membuka insight sosio-ekonomi yang nyata.",
            "Layak dilanjutkan sebagai projek akhir."],
        8.6, 2.15, 3.9, 3.4, size=12)
txt(s, "NTP bukan sekadar angka \u2014 ia adalah cermin kesejahteraan petani Indonesia.",
    0.55, 6.15, 12.2, 0.6, size=15, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
note(s, "Rangkum empat insight utama dan tegaskan tema: NTP = cermin kesejahteraan petani.")

# ================================================================= 11. LANJUTAN
s = baru("Rencana Lanjutan & Referensi", i=20)
txt(s, "RENCANA LANJUTAN", 0.65, 1.45, 6.0, 0.35, size=13, bold=True, color=TEAL)
for i, t in enumerate([
        "Menambah variabel: produksi pangan, harga beras eceran, dan inflasi perdesaan historis.",
        "Analisis lanjutan: clustering provinsi dan peramalan NTP (time-series).",
        "Menyusun dashboard interaktif (Streamlit/Tableau) untuk eksplorasi mandiri.",
        "Merapikan laporan akhir dalam format .docx sesuai template 230411100098_<TOPIK>."]):
    y = 1.9 + i * 0.8
    rect(s, 0.65, y, 6.0, 0.68, BG)
    txt(s, str(i + 1), 0.82, y, 0.5, 0.68, size=15, bold=True, color=TEAL, anchor=MSO_ANCHOR.MIDDLE)
    txt(s, t, 1.4, y, 5.1, 0.68, size=11.5, color=SOFT, anchor=MSO_ANCHOR.MIDDLE, spasi=1.02)
txt(s, "SUMBER / REFERENSI", 6.95, 1.45, 5.8, 0.35, size=13, bold=True, color=TEAL)
for i, t in enumerate([
        "Badan Pusat Statistik \u2014 bps.go.id\n(tabel statistik & publikasi NTP 2025)",
        "Kementerian Pertanian \u2014 11ap.pertanian.go.id/ntp\n(basis data NTP)",
        "Metodologi: Survei Harga Perdesaan, tahun dasar 2018 = 100"]):
    y = 1.9 + i * 1.05
    rect(s, 6.95, y, 5.85, 0.9, RGBColor(0xFA, 0xFC, 0xFE), line=LINE)
    txt(s, t, 7.15, y, 5.5, 0.9, size=11.5, color=SOFT, anchor=MSO_ANCHOR.MIDDLE, spasi=1.15)
rect(s, 0.65, 5.3, 12.15, 1.35, NAVY)
txt(s, "Terima kasih", 0.9, 5.45, 11.6, 0.5, size=22, bold=True, color=WHITE)
txt(s, "Muhammad Azhari \u2014 NIM 230411100098  |  Analisis Big Data  |  Topik: Nilai Tukar Petani (NTP)",
    0.9, 6.0, 11.6, 0.45, size=13, color=PALE)
note(s, "Tutup dengan rencana lanjutan dan ucapan terima kasih.")

prs.save(OUT)
print("PPT tersimpan:", OUT, "\u2014", len(prs.slides.slides if hasattr(prs.slides, 'slides') else prs.slides._sldIdLst), "slide,",
      os.path.getsize(OUT), "byte")
