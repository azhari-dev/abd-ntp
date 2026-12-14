"""Revisi PAPER.docx: sitasi, flowchart, Equation Word (OMML), gambar sistem,
gambar EDA, confusion matrix, dan dokumentasi kode Google Colab.

Skrip ini bekerja pada salinan laporan/PAPER.docx dan menyimpan hasilnya di
tempat yang sama. Semua angka tetap berasal dari metadata model dan data resmi.
"""

from __future__ import annotations

import re
from pathlib import Path
from xml.sax.saxutils import escape

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt

BASE = Path(__file__).resolve().parents[1]
PAPER = BASE / "laporan" / "PAPER.docx"
FIG = BASE / "output" / "paper_figures"
SHOT = BASE / "output" / "screenshots"
# Figur EDA digambar ulang pada lebar kolom (output/paper_figures/eda).
EDA = BASE / "output" / "paper_figures" / "eda"

# Batas ukuran gambar: kolom paper 8,9 cm, area teks 18,4 cm, tinggi area
# teks 23,5 cm. Supaya aman dipakai 8,4 cm x 11 cm.
MAX_LEBAR_CM = 8.4
MAX_TINGGI_CM = 11.0

# Lebar tabel maksimum (kolom = 8,92 cm) dan margin sel.
LEBAR_TABEL_TWIPS = 4877  # 8,6 cm
MARGIN_SEL_TWIPS = 57     # 0,1 cm kiri/kanan

doc = Document(str(PAPER))

M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


# ---------------------------------------------------------------------------
# Utilitas OMML (Equation Word asli)
# ---------------------------------------------------------------------------
def mr(text: str) -> str:
    return f'<m:r><m:t xml:space="preserve">{escape(text)}</m:t></m:r>'


def frac(num: str, den: str) -> str:
    return f'<m:f><m:fPr><m:type m:val="bar"/></m:fPr><m:num>{num}</m:num><m:den>{den}</m:den></m:f>'


def sub(base: str, s: str) -> str:
    return f'<m:sSub><m:e>{base}</m:e><m:sub>{s}</m:sub></m:sSub>'


def sup(base: str, s: str) -> str:
    return f'<m:sSup><m:e>{base}</m:e><m:sup>{s}</m:sup></m:sSup>'


def nary(ch: str, bawah: str, atas: str, isi: str) -> str:
    pr = f'<m:naryPr><m:chr m:val="{ch}"/><m:limLoc m:val="undOvr"/>'
    if not atas:
        pr += '<m:supHide m:val="1"/>'
    pr += "</m:naryPr>"
    return f"<m:nary>{pr}<m:sub>{bawah}</m:sub><m:sup>{atas}</m:sup><m:e>{isi}</m:e></m:nary>"


def rad(isi: str) -> str:
    return f'<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>{isi}</m:e></m:rad>'


def paren(isi: str) -> str:
    return f'<m:d><m:dPr><m:begChr m:val="("/><m:endChr m:val=")"/></m:dPr><m:e>{isi}</m:e></m:d>'


def limlow(base: str, batas: str) -> str:
    return f"<m:limLow><m:e>{base}</m:e><m:lim>{batas}</m:lim></m:limLow>"


def omath_xml(inner: str) -> str:
    return f'<m:oMathPara {nsdecls("m", "w")}><m:oMath>{inner}</m:oMath></m:oMathPara>'


def set_equation(p, inner: str) -> None:
    """Ganti isi paragraf dengan equation Word (OMML)."""
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)
    p._p.append(parse_xml(omath_xml(inner)))
    try:
        p.style = doc.styles["13_Equation"]
    except KeyError:
        pass
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def add_equation_before(anchor, inner: str):
    p = anchor.insert_paragraph_before()
    set_equation(p, inner)
    return p


# ---------------------------------------------------------------------------
# Utilitas paragraf / gambar / hyperlink
# ---------------------------------------------------------------------------
def add_paragraph_before(anchor, text: str, style=None, bold=False, size=None,
                         align=None, space_before=None, space_after=None):
    p = anchor.insert_paragraph_before()
    if style:
        try:
            p.style = doc.styles[style]
        except KeyError:
            p.style = doc.styles["Normal"]
    run = p.add_run(text)
    if bold:
        run.bold = True
    if size:
        run.font.size = Pt(size)
    if align is None:
        # Style Normal pada template ini rata tengah; paragraf body harus
        # justify agar konsisten dengan teks lain. Heading tetap mengikuti
        # style-nya (rata kiri).
        if style in (None, "Normal", "Body Text"):
            align = WD_ALIGN_PARAGRAPH.JUSTIFY
    if align is not None:
        p.alignment = align
    if space_before is not None:
        p.paragraph_format.space_before = Pt(space_before)
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    return p


def add_figure_before(anchor, path: Path, caption: str, width_cm: float = 8.4):
    """Sisipkan gambar agar selalu muat dalam satu kolom dan satu halaman.

    Kolom teks paper selebar 8,9 cm, jadi gambar dibatasi 8,4 cm x 11 cm
    (rasio dipertahankan). Dengan begitu tidak ada gambar yang melewati
    batas kolom, margin, atau tinggi halaman.
    """
    from PIL import Image

    with Image.open(path) as im:
        rasio = im.width / im.height
    lebar = min(width_cm, MAX_LEBAR_CM)
    tinggi = lebar / rasio
    if tinggi > MAX_TINGGI_CM:
        tinggi = MAX_TINGGI_CM
        lebar = tinggi * rasio

    p = anchor.insert_paragraph_before()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.right_indent = Cm(0)
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True  # caption tetap satu halaman dengan gambar
    p.add_run().add_picture(str(path), width=Cm(lebar))
    cap = anchor.insert_paragraph_before()
    try:
        cap.style = doc.styles["16_Figure Caption"]
    except KeyError:
        cap.style = doc.styles["Normal"]
    # Style caption template punya numPr "Fig. N"; matikan agar tidak dobel
    # dengan penomoran "Gambar N." yang ditulis manual.
    p_pr = cap._p.get_or_add_pPr()
    num_pr = OxmlElement("w:numPr")
    ilvl = OxmlElement("w:ilvl")
    ilvl.set(qn("w:val"), "0")
    num_id = OxmlElement("w:numId")
    num_id.set(qn("w:val"), "0")
    num_pr.append(ilvl)
    num_pr.append(num_id)
    p_style = p_pr.find(qn("w:pStyle"))
    posisi = 0 if p_style is None else list(p_pr).index(p_style) + 1
    p_pr.insert(posisi, num_pr)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(1)
    cap.paragraph_format.space_after = Pt(7)
    run = cap.add_run(caption)
    run.font.size = Pt(8)
    return p


def add_hyperlink(paragraph, url: str, text: str):
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "1F4E79")
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    r_pr.append(color)
    r_pr.append(u)
    new_run.append(r_pr)
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def add_source_before(anchor, label: str, url: str, style="Normal"):
    p = anchor.insert_paragraph_before(style=style)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT  # daftar poin rata kiri seperti referensi
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.space_after = Pt(1)
    p.add_run("• " + label + ": ")
    add_hyperlink(p, url, url)
    return p


def add_code_before(anchor, code: str, label: str | None = None):
    if label:
        p = anchor.insert_paragraph_before()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(label)
        r.bold = True
        r.font.size = Pt(9)
    p = anchor.insert_paragraph_before()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT  # kode selalu rata kiri, seperti di Colab
    pf = p.paragraph_format
    pf.left_indent = Cm(0.3)
    pf.right_indent = Cm(0)
    pf.line_spacing = 1.0
    pf.space_before = Pt(2)
    pf.space_after = Pt(5)
    run = p.add_run()
    run.font.name = "Consolas"
    run.font.size = Pt(7.6)
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Consolas")
    lines = code.strip("\n").split("\n")
    for i, line in enumerate(lines):
        if i:
            run.add_break()
        run.add_text(line)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), "F2F2F2")
    p_pr = p._p.get_or_add_pPr()
    p_style = p_pr.find(qn("w:pStyle"))
    posisi = 0 if p_style is None else list(p_pr).index(p_style) + 1
    p_pr.insert(posisi, shd)
    return p


def find_para(prefix: str | None = None, exact: str | None = None):
    for p in doc.paragraphs:
        t = p.text.strip()
        if exact is not None and t == exact:
            return p
        if prefix is not None and t.startswith(prefix):
            return p
    raise LookupError(f"Paragraf tidak ditemukan: exact={exact!r} prefix={prefix!r}")


def clear_paragraph(p):
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)


def replace_paragraph_text(p, text: str):
    clear_paragraph(p)
    p.add_run(text)


def append_citation(p, citation: str):
    t = p.text.rstrip()
    if t.endswith("."):
        t = t[:-1].rstrip() + " " + citation + "."
    else:
        t = t + " " + citation
    replace_paragraph_text(p, t)


# ---------------------------------------------------------------------------
# 1. Judul, penulis, afiliasi, dan typo
# ---------------------------------------------------------------------------
def perbaiki_identitas():
    ps = doc.paragraphs
    ps[0].text = (
        "AGRIVISTA: Integrasi Big Data dan Machine Learning untuk Analisis "
        "Nilai Tukar Petani di Indonesia"
    )
    ps[1].text = (
        "Studi pada Data Resmi BPS dan Kementerian Pertanian Republik Indonesia, 2018-2026"
    )
    ps[3].text = (
        "M. Thoriqul Huda1, Muhammad Azhari2*, Firmansyah Fairuz Shihab3, Fajar Ali Hamzah4"
    )
    ps[4].text = (
        "Program Studi Teknik Informatika, Fakultas Teknik, "
        "Universitas Trunojoyo Madura, Bangkalan, Indonesia1,2,3,4"
    )
    ps[5].text = (
        "Jalan Raya Telang, PO Box 2, Kamal, Bangkalan, Jawa Timur 69162, Indonesia"
    )

    for p in doc.paragraphs:
        if p.text.strip().startswith("* Corresponding author"):
            replace_paragraph_text(
                p, "* Penulis korespondensi: Muhammad Azhari (NIM 230411100098)"
            )
        if p.text.strip().startswith("Identify applicable sponsor"):
            replace_paragraph_text(p, "")

    ganti = {
        "METODOLOGO PENELITIAN": "METODOLOGI PENELITIAN",
        "Rumusan Massalah": "Rumusan Masalah",
        "Intregasi": "Integrasi",
        "AB.pache Spark": "Apache Spark",
        "Sumber  dan Cakupan Data": "Sumber dan Cakupan Data",
    }

    def rapikan(teks: str) -> str:
        # "Random Fores" hanya typo utuh; jangan merusak "Random Forest".
        teks = re.sub(r"Random Fores(?!t)", "Random Forest", teks)
        for a, b in ganti.items():
            teks = teks.replace(a, b)
        return teks

    for p in doc.paragraphs:
        t = rapikan(p.text)
        if t != p.text:
            replace_paragraph_text(p, t)

    for tabel in doc.tables:
        for row in tabel.rows:
            for cell in row.cells:
                t = rapikan(cell.text)
                if t != cell.text:
                    for p in cell.paragraphs:
                        clear_paragraph(p)
                    cell.paragraphs[0].add_run(t)

    # Judul "Tujuan Penelitian" kedua sebenarnya berisi kontribusi.
    sudah = 0
    for p in doc.paragraphs:
        if p.text.strip() == "Tujuan Penelitian":
            sudah += 1
            if sudah == 2:
                replace_paragraph_text(p, "Kontribusi Penelitian")


# ---------------------------------------------------------------------------
# 2. Sitasi inline
# ---------------------------------------------------------------------------
def tambah_sitasi():
    aturan = [
        ("Salah satu indikator yang digunakan untuk membaca perubahan tersebut", "[1], [2]"),
        ("Data NTP tersedia melalui beberapa publikasi", "[3], [4]"),
        ("Perkembangan teknologi pengolahan data", "[10]"),
        ("NTP merupakan perbandingan antara indeks harga", "[1]"),
        ("Big Data merujuk pada kondisi", "[10]"),
        ("Exploratory Data Analysis (EDA) merupakan proses awal", "[5]"),
        ("K-Means merupakan metode pengelompokan", "[6]"),
        ("Random Forest merupakan metode ensemble", "[8]"),
        ("Mean Absolute Error (MAE) menghitung", "[8]"),
        ("Sumber utama data adalah Badan Pusat Statistik", "[1]-[4]"),
        ("Pengumpulan data dilakukan dari layanan data pemerintah", "[2], [3]"),
        ("Model regresi dievaluasi menggunakan MAE", "[9]"),
    ]
    for prefix, sitasi in aturan:
        try:
            p = find_para(prefix=prefix)
        except LookupError:
            continue
        append_citation(p, sitasi)

    # Perbaiki rujukan nomor persamaan yang sudah tidak relevan.
    for p in doc.paragraphs:
        if p.text.strip().startswith("Pada persamaan (3)"):
            t = p.text.replace("Pada persamaan (3)", "Pada fungsi objektif tersebut")
            replace_paragraph_text(p, t)
            append_citation(p, "[7]")


# ---------------------------------------------------------------------------
# 3. Equation Word
# ---------------------------------------------------------------------------
EQ = {}


def siapkan_equations():
    It = sub(mr("I"), mr("t"))
    Ib = sub(mr("I"), mr("b"))
    Ib_bppbm = sub(mr("I"), mr("b-BPPBM"))

    EQ["ntp"] = mr("NTP = ") + frac(It, Ib) + mr(" × 100")
    EQ["ntup"] = mr("NTUP = ") + frac(It, Ib_bppbm) + mr(" × 100")
    EQ["ib"] = (
        Ib + mr(" = ")
        + sub(mr("w"), mr("KRT")) + sub(mr("I"), mr("b-KRT"))
        + mr(" + ")
        + sub(mr("w"), mr("BPPBM")) + Ib_bppbm
    )

    xi = sub(mr("x"), mr("i"))
    mu = sub(mr("μ"), mr("k"))
    jarak = mr("‖") + xi + mr(" − ") + mu + mr("‖")
    EQ["j"] = (
        mr("J = ")
        + nary("∑", mr("k=1"), mr("K"),
               nary("∑", xi + mr("∈") + sub(mr("C"), mr("k")), "",
                    sup(jarak, mr("2"))))
    )

    yi = sub(mr("y"), mr("i"))
    yhat = sub(mr("ŷ"), mr("i"))
    EQ["mae"] = (
        mr("MAE = ") + frac(mr("1"), mr("n"))
        + nary("∑", mr("i=1"), mr("n"),
               mr("|") + yi + mr(" − ") + yhat + mr("|"))
    )
    EQ["rmse"] = (
        mr("RMSE = ") + rad(
            frac(mr("1"), mr("n"))
            + nary("∑", mr("i=1"), mr("n"),
                   sup(paren(yi + mr(" − ") + yhat), mr("2")))
        )
    )
    EQ["mape"] = (
        mr("MAPE = ") + frac(mr("100%"), mr("n"))
        + nary("∑", mr("i=1"), mr("n"),
               mr("|") + frac(yi + mr(" − ") + yhat, yi) + mr("|"))
    )

    EQ["akurasi"] = mr("Accuracy = ") + frac(mr("TP + TN"), mr("TP + TN + FP + FN"))
    EQ["presisi"] = mr("Precision = ") + frac(mr("TP"), mr("TP + FP"))
    EQ["recall"] = mr("Recall = ") + frac(mr("TP"), mr("TP + FN"))
    EQ["f1"] = mr("F1 = ") + frac(mr("2 × Precision × Recall"), mr("Precision + Recall"))

    EQ["zscore"] = (
        sub(mr("z"), mr("i")) + mr(" = ")
        + frac(sub(mr("x"), mr("i")) + mr(" − μ"), mr("σ"))
    )
    EQ["jarak"] = (
        mr("d(x, μ) = ") + rad(
            nary("∑", mr("j=1"), mr("p"),
                 sup(paren(sub(mr("x"), mr("j")) + mr(" − ") + sub(mr("μ"), mr("j"))), mr("2")))
        )
    )
    a = sub(mr("a"), mr("i"))
    b = sub(mr("b"), mr("i"))
    EQ["silhouette"] = (
        sub(mr("s"), mr("i")) + mr(" = ")
        + frac(b + mr(" − ") + a, mr("max") + paren(a + mr(", ") + b))
    )

    EQ["lag"] = sub(mr("x"), mr("t−k")) + mr(",  k = 1, 2, 3, 6, 12")
    EQ["rolling"] = (
        sub(mr("R"), mr("t,w")) + mr(" = ") + frac(mr("1"), mr("w"))
        + nary("∑", mr("i=0"), mr("w−1"), sub(mr("x"), mr("t−i")))
    )
    EQ["musiman"] = (
        sub(mr("b"), mr("sin")) + mr(" = sin")
        + paren(frac(mr("2π") + sub(mr("m"), mr("t")), mr("12")))
        + mr(",   ")
        + sub(mr("b"), mr("cos")) + mr(" = cos")
        + paren(frac(mr("2π") + sub(mr("m"), mr("t")), mr("12")))
    )

    EQ["bootstrap"] = (
        sub(mr("ŷ"), mr("RF")) + mr(" = ") + frac(mr("1"), mr("B"))
        + nary("∑", mr("b=1"), mr("B"), sub(mr("T"), mr("b")) + paren(mr("x")))
    )
    EQ["voting"] = (
        sub(mr("ŷ"), mr("RF")) + mr(" = ")
        + limlow(mr("arg max"), mr("c"))
        + nary("∑", mr("b=1"), mr("B"),
               mr("I") + paren(sub(mr("T"), mr("b")) + mr("(x) = c")))
    )
    EQ["gini"] = (
        mr("Gini = 1 − ")
        + nary("∑", mr("k=1"), mr("K"), sup(sub(mr("p"), mr("k")), mr("2")))
    )
    EQ["speedup"] = (
        mr("Speedup = ") + frac(sub(mr("t"), mr("pandas")), sub(mr("t"), mr("spark")))
    )


def ganti_equation_lama():
    peta = [
        ("NTP = (It / Ib) × 100", "ntp"),
        ("NTUP = (It / Ib-BPPBM) × 100", "ntup"),
    ]
    for teks, kunci in peta:
        set_equation(find_para(exact=teks), EQ[kunci])
    set_equation(find_para(prefix="J = Σ"), EQ["j"])
    set_equation(find_para(prefix="MAE ="), EQ["mae"])
    set_equation(find_para(prefix="RMSE ="), EQ["rmse"])


def sisip_equation_bab2():
    # 2.1 NTP: komposisi Ib + flowchart
    a = find_para(prefix="Big data dan Karakteristik 4V")
    add_paragraph_before(
        a,
        "Indeks harga yang dibayar petani merupakan agregasi dari komponen konsumsi "
        "rumah tangga dan biaya produksi:",
        style="Body Text", space_before=6,
    )
    add_equation_before(a, EQ["ib"])
    add_figure_before(a, FIG / "fig_ntp_alur.png",
                      "Gambar 1. Alur hubungan indeks harga penyusun NTP dan NTUP", 15.0)

    # 2.2 4V: gambar diletakkan di akhir subbab 4V (sebelum heading EDA).
    a = find_para(exact="Exploratory Data Analysis")
    add_figure_before(a, FIG / "fig_4v.png",
                      "Gambar 2. Kerangka karakteristik 4V pada data NTP")

    # 2.3 EDA: flowchart diletakkan tepat sebelum heading K-Means.
    a = find_para(exact="K-Means Clustering")
    add_figure_before(a, FIG / "fig_eda_alur.png",
                      "Gambar 3. Alur exploratory data analysis", 9.5)

    # 2.4 K-Means: rumus tambahan + flowchart sebelum heading Random Forest.
    a = find_para(exact="Random Forest")
    add_paragraph_before(
        a,
        "Standardisasi fitur, jarak antartitik, dan evaluasi kelompok dihitung "
        "menggunakan persamaan berikut.",
        style="Normal", space_before=6,
    )
    add_equation_before(a, EQ["zscore"])
    add_equation_before(a, EQ["jarak"])
    add_equation_before(a, EQ["silhouette"])
    add_figure_before(a, FIG / "fig_kmeans_alur.png",
                      "Gambar 4. Alur algoritma K-Means")

    # 2.5 Random Forest: agregasi + Gini + flowchart sebelum heading Evaluasi.
    a = find_para(exact="Evaluasi Model")
    add_paragraph_before(
        a,
        "Agregasi keluaran pohon pada regresi dan klasifikasi dituliskan sebagai berikut.",
        style="Normal", space_before=6,
    )
    add_equation_before(a, EQ["bootstrap"])
    add_equation_before(a, EQ["voting"])
    add_equation_before(a, EQ["gini"])
    add_figure_before(a, FIG / "fig_rf_alur.png",
                      "Gambar 5. Alur ensemble Random Forest")

    # 2.6 Evaluasi: MAPE masuk kelompok regresi, metrik lain untuk klasifikasi.
    a = find_para(prefix="Evaluasi perlu dibandingkan dengan baseline sederhana")
    kalimat = add_paragraph_before(
        a,
        "Untuk klasifikasi, metrik dihitung menggunakan persamaan berikut.",
        style="Normal", space_before=6,
    )
    add_equation_before(kalimat, EQ["mape"])
    add_equation_before(a, EQ["akurasi"])
    add_equation_before(a, EQ["presisi"])
    add_equation_before(a, EQ["recall"])
    add_equation_before(a, EQ["f1"])


def sisip_equation_bab3():
    # Sumber data: tautan asli
    a = find_para(prefix="Pengumpulan data dilakukan dari layanan data pemerintah")
    add_paragraph_before(
        a,
        "Sumber data resmi yang digunakan dalam proyek ini adalah sebagai berikut.",
        style="Body Text", bold=True, space_before=6,
    )
    add_source_before(a, "BPS, Statistik Nilai Tukar Petani 2025 (No. Publikasi 06200.26007)",
                      "https://www.bps.go.id/id/publication/2026/04/24/7577414ca4999b690ff6818d/statistik-nilai-tukar-petani-2025.html")
    add_source_before(a, "BPS, Tabel Statistik Nilai Tukar Petani",
                      "https://www.bps.go.id")
    add_source_before(a, "Kementerian Pertanian, Basis Data Nilai Tukar Petani",
                      "https://11ap.pertanian.go.id/ntp")
    add_source_before(a, "BPS Web API",
                      "https://webapi.bps.go.id")
    add_source_before(a, "Portal Satu Data Indonesia, dataset Nilai Tukar Petani",
                      "https://data.go.id/dataset?q=nilai+tukar+petani")

    # 3.1 arsitektur desain penelitian
    a = find_para(prefix="Sumber dan Cakupan Data")
    add_figure_before(a, FIG / "fig_pipeline_penelitian.png",
                      "Gambar 6. Arsitektur desain dan tahapan penelitian AGRIVISTA")

    # EDA: statistik deskriptif
    a = find_para(prefix="Dokumentasi proyek mencatat beberapa temuan awal")
    add_paragraph_before(
        a,
        "Statistik deskriptif yang digunakan pada tahap EDA dihitung sebagai berikut.",
        style="Normal", space_before=6,
    )
    EQ["mean"] = mr("x̄ = ") + frac(mr("1"), mr("n")) + nary("∑", mr("i=1"), mr("n"), sub(mr("x"), mr("i")))
    EQ["std"] = rad(frac(mr("1"), mr("n")) + nary("∑", mr("i=1"), mr("n"), sup(paren(sub(mr("x"), mr("i")) + mr(" − x̄")), mr("2"))))
    add_equation_before(a, EQ["mean"])
    add_equation_before(a, EQ["std"])

    # Fitur deret waktu
    a = find_para(prefix="Pemodelan K-Means")
    add_paragraph_before(
        a,
        "Fitur historis, rata-rata bergerak, dan representasi musiman dibentuk "
        "menggunakan persamaan berikut.",
        style="Body Text", space_before=6,
    )
    add_equation_before(a, EQ["lag"])
    add_equation_before(a, EQ["rolling"])
    add_equation_before(a, EQ["musiman"])
    add_figure_before(a, FIG / "fig_feature_deret.png",
                      "Gambar 7. Pembentukan fitur deret waktu dari nilai NTP")

    # K-Means metodologi
    a = find_para(prefix="Pemodelan Random Forest Regression")
    add_paragraph_before(
        a,
        "Fitur distandardisasi sebelum clustering, lalu kemiripan kelompok "
        "dievaluasi dengan Silhouette Score.",
        style="Body Text", space_before=6,
    )
    add_equation_before(a, EQ["zscore"])
    add_equation_before(a, EQ["jarak"])
    add_equation_before(a, EQ["silhouette"])

    # RF Regression
    a = find_para(prefix="Pemodelan Random Forest Classification")
    add_paragraph_before(
        a,
        "Prediksi regresi merupakan rata-rata keluaran seluruh pohon:",
        style="Body Text", space_before=6,
    )
    add_equation_before(a, EQ["bootstrap"])

    # RF Classification
    a = find_para(prefix="Evaluasi dan Benchmark")
    add_paragraph_before(
        a,
        "Label arah ditetapkan dari perbandingan target terhadap nilai NTP berjalan, "
        "sedangkan keputusan akhir menggunakan voting dan pemisahan simpul "
        "menggunakan Gini impurity:",
        style="Body Text", space_before=6,
    )
    add_equation_before(a, EQ["voting"])
    add_equation_before(a, EQ["gini"])
    add_figure_before(a, FIG / "fig_ml_pipeline.png",
                      "Gambar 8. Pipeline EDA, pemodelan, dan evaluasi")

    # Benchmark
    a = find_para(prefix="IMPLEMENTASI SISTEM")
    add_paragraph_before(
        a,
        "Perbandingan waktu pemrosesan dinyatakan sebagai rasio berikut.",
        style="Body Text", space_before=6,
    )
    add_equation_before(a, EQ["speedup"])


def sisip_bab4():
    a = find_para(prefix="Modul Analisis Data")
    add_figure_before(a, FIG / "fig_arsitektur.png",
                      "Gambar 9. Arsitektur sistem AGRIVISTA")

    a = find_para(prefix="Modul Clustering")
    add_figure_before(a, SHOT / "01_ringkasan.png",
                      "Gambar 10. Halaman Ringkasan pada antarmuka AGRIVISTA")

    a = find_para(prefix="Modul Prediksi dan Klasifikasi")
    add_figure_before(a, SHOT / "03_clustering.png",
                      "Gambar 11. Halaman Clustering dengan peta kelompok provinsi")

    a = find_para(prefix="Modul Benchmark")
    add_figure_before(a, SHOT / "04_prediksi.png",
                      "Gambar 12. Halaman Prediksi nilai NTP")


def sisip_bab5():
    a = find_para(prefix="Hasil K-Means Clustering")
    add_figure_before(a, EDA / "fig01_tren_nasional.png",
                      "Gambar 13. Tren NTP nasional")
    add_figure_before(a, EDA / "fig02_ntp_antarprovinsi.png",
                      "Gambar 14. Perbandingan NTP antarprovinsi")
    add_figure_before(a, EDA / "fig04_heatmap_prov_bulan_2025.png",
                      "Gambar 15. Heatmap NTP provinsi per bulan tahun 2025")
    add_figure_before(a, EDA / "fig07_subsektor_2026.png",
                      "Gambar 16. NTP menurut subsektor tahun 2026")
    add_figure_before(a, EDA / "fig09_uji_veracity.png",
                      "Gambar 17. Hasil uji veracity terhadap identitas NTP")
    add_figure_before(a, EDA / "fig10_volume.png",
                      "Gambar 18. Volume data pada setiap tabel")

    a = find_para(prefix="Analisis Fitur Penting")
    add_figure_before(a, SHOT / "05_klasifikasi.png",
                      "Gambar 19. Halaman Klasifikasi arah perubahan NTP")
    add_figure_before(a, FIG / "fig_cm_nasional.png",
                      "Gambar 20. Confusion matrix klasifikasi nasional")
    add_figure_before(a, FIG / "fig_cm_provinsi.png",
                      "Gambar 21. Confusion matrix klasifikasi provinsi")


# ---------------------------------------------------------------------------
# 4. Dokumentasi Google Colab
# ---------------------------------------------------------------------------
def sisip_colab():
    a = find_para(prefix="Pembahasan Keterpaduan Sistem")
    add_paragraph_before(a, "Reproduksi dan Dokumentasi Kode di Google Colab",
                         style="Heading 2", bold=True, space_before=12)
    add_paragraph_before(
        a,
        "Seluruh tahapan analisis dapat direproduksi di Google Colab. Notebook yang "
        "tersedia di repositori proyek adalah EDA_NTP.ipynb untuk eksplorasi data, "
        "ML_NTP.ipynb untuk clustering dan pemodelan Random Forest, serta "
        "Benchmark_Spark.ipynb untuk perbandingan pandas dan Apache Spark. Data hasil "
        "ETL dan artefak model disimpan di dalam repositori agar hasil dapat dihitung "
        "ulang. Langkah penggunaan adalah sebagai berikut: (1) buka Google Colab dan "
        "pilih menu GitHub atau unggah notebook; (2) clone repositori proyek; "
        "(3) pasang dependensi; (4) jalankan sel secara berurutan; dan (5) ekspor "
        "gambar serta metrik yang dihasilkan.",
        style="Normal", space_before=4,
    )
    add_figure_before(a, FIG / "fig_colab_alur.png",
                      "Gambar 22. Alur reproduksi kode di Google Colab")

    add_code_before(
        a,
        """# 1. Persiapan lingkungan di Google Colab
!git clone https://github.com/azhari-dev/abd-ntp.git
%cd abd-ntp/PROJEK
!pip install -q pandas numpy scikit-learn matplotlib joblib
!pip install -q pyspark    # hanya untuk notebook Benchmark_Spark""",
        label="Kode 1. Persiapan lingkungan",
    )

    add_code_before(
        a,
        """# 2. Memuat dan menyeragamkan data nasional bulanan
import pandas as pd, numpy as np

BULAN = {"Jan":1,"Feb":2,"Mar":3,"Apr":4,"Mei":5,"Jun":6,
         "Jul":7,"Agu":8,"Sep":9,"Okt":10,"Nov":11,"Des":12}
INDIKATOR = {"1. Indeks Harga Diterima Petani":"IT",
             "2. Indeks Harga Dibayar Petani":"IB",
             "3. Nilai Tukar Petani":"NTP",
             "4. Nilai Tukar Usaha Pertanian":"NTUP"}

df = pd.read_csv("data/processed/ntp_nasional_bulanan.csv")
df = df[df["bulan"] != "Rata-rata"].copy()
df["indikator"] = df["indikator"].map(INDIKATOR)
df = df.dropna(subset=["indikator"])
df["tanggal"] = pd.to_datetime(dict(year=df["tahun"],
    month=df["bulan"].map(BULAN), day=1))
wide = df.pivot_table(index="tanggal", columns="indikator",
                      values="nilai", aggfunc="last").sort_index()
wide = wide.dropna(subset=["NTP"]).reset_index()""",
        label="Kode 2. Memuat dan menyeragamkan data",
    )

    add_code_before(
        a,
        """# 3. Rekayasa fitur dan Random Forest Regression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

def tambah_fitur(d):
    d = d.sort_values("tanggal").copy()
    for lag in (1, 2, 3, 6, 12):
        d[f"ntp_lag_{lag}"] = d["NTP"].shift(lag)
    d["rolling3"] = d["NTP"].shift(1).rolling(3, min_periods=3).mean()
    d["rolling6"] = d["NTP"].shift(1).rolling(6, min_periods=6).mean()
    d["selisih_1"] = d["NTP"].diff(1)
    d["selisih_12"] = d["NTP"].diff(12)
    d["bulan_sin"] = np.sin(2*np.pi*d["tanggal"].dt.month/12)
    d["bulan_cos"] = np.cos(2*np.pi*d["tanggal"].dt.month/12)
    d["it_lag_0"], d["ib_lag_0"] = d["IT"], d["IB"]
    d["ntup_lag_0"] = d["NTUP"]
    return d

FITUR = ["ntp_lag_1","ntp_lag_2","ntp_lag_3","ntp_lag_6","ntp_lag_12",
         "rolling3","rolling6","selisih_1","selisih_12","bulan_sin","bulan_cos"]
nas = tambah_fitur(wide)
nas["target"] = nas["NTP"].shift(-1)
nas = nas.dropna(subset=FITUR + ["target"]).reset_index(drop=True)
latih = nas["tanggal"] < pd.Timestamp("2025-01-01")

model = RandomForestRegressor(n_estimators=300, min_samples_leaf=2,
                              random_state=42, n_jobs=-1)
model.fit(nas.loc[latih, FITUR], nas.loc[latih, "target"])
pred = model.predict(nas.loc[~latih, FITUR])
print("MAE", round(mean_absolute_error(nas.loc[~latih, "target"], pred), 3))
print("RMSE", round(mean_squared_error(nas.loc[~latih, "target"], pred) ** 0.5, 3))""",
        label="Kode 3. Fitur dan Random Forest Regression",
    )

    add_code_before(
        a,
        """# 4. Klasifikasi arah Naik/Turun dan confusion matrix
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay
import matplotlib.pyplot as plt

FITUR_KLAS = FITUR + ["it_lag_0", "ib_lag_0", "ntup_lag_0"]
label = (nas["target"] > nas["NTP"]).astype(int)
klf = RandomForestClassifier(n_estimators=300, min_samples_leaf=3,
        class_weight="balanced_subsample", random_state=42, n_jobs=-1)
klf.fit(nas.loc[latih, FITUR_KLAS], label[latih])
pred = klf.predict(nas.loc[~latih, FITUR_KLAS])

cm = confusion_matrix(label[~latih], pred)
ConfusionMatrixDisplay(cm, display_labels=["Turun", "Naik"]).plot(cmap="Blues")
plt.title("Confusion Matrix Klasifikasi Nasional")
plt.savefig("confusion_matrix.png", dpi=150, bbox_inches="tight")""",
        label="Kode 4. Klasifikasi arah dan confusion matrix",
    )

    add_code_before(
        a,
        """# 5. Benchmark pandas vs Apache Spark (opsional)
import time
from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[*]").appName("BenchmarkNTP").getOrCreate()
t0 = time.perf_counter()
sdf = spark.read.csv("data/processed/ntp_prov_bulanan.csv", header=True, inferSchema=True)
hasil_spark = (sdf.groupBy("provinsi").agg({"NTP": "avg"}).collect())
print("Spark:", round(time.perf_counter() - t0, 3), "detik | baris:", len(hasil_spark))
spark.stop()

t0 = time.perf_counter()
pdf = pd.read_csv("data/processed/ntp_prov_bulanan.csv")
hasil_pandas = pdf.groupby("provinsi")["NTP"].mean()
print("pandas:", round(time.perf_counter() - t0, 3), "detik | baris:", len(hasil_pandas))""",
        label="Kode 5. Benchmark pandas dan Apache Spark",
    )

    add_paragraph_before(
        a,
        "Kode di atas mengikuti logika backend/train_models.py dan benchmark_spark.py. "
        "Nilai metrik yang dilaporkan pada artikel berasal dari metadata.json hasil "
        "pelatihan penuh. Perbedaan kecil dapat muncul apabila versi pustaka atau "
        "lingkungan eksekusi berbeda.",
        style="Normal", space_before=6,
    )


# ---------------------------------------------------------------------------
# 5. Referensi
# ---------------------------------------------------------------------------
def perbaiki_referensi():
    ref = {
        "[1]": (
            "[1] Badan Pusat Statistik, Statistik Nilai Tukar Petani 2025, No. Publikasi "
            "06200.26007, Jakarta: BPS, 2026. [Daring]. Tersedia: "
            "https://www.bps.go.id/id/publication/2026/04/24/7577414ca4999b690ff6818d/statistik-nilai-tukar-petani-2025.html",
            "https://www.bps.go.id/id/publication/2026/04/24/7577414ca4999b690ff6818d/statistik-nilai-tukar-petani-2025.html",
        ),
        "[2]": (
            "[2] Kementerian Pertanian Republik Indonesia, Basis Data Nilai Tukar Petani. "
            "[Daring]. Tersedia: https://11ap.pertanian.go.id/ntp",
            "https://11ap.pertanian.go.id/ntp",
        ),
        "[3]": (
            "[3] Badan Pusat Statistik, Tabel Statistik Nilai Tukar Petani dan Indikator "
            "Terkait. [Daring]. Tersedia: https://www.bps.go.id",
            "https://www.bps.go.id",
        ),
        "[4]": (
            "[4] Badan Pusat Statistik, Publikasi Inflasi Perdesaan dan Statistik Harga "
            "Beras, Jakarta: BPS, 2026.",
            None,
        ),
        "[5]": (
            "[5] J. W. Tukey, Exploratory Data Analysis. Reading, MA: Addison-Wesley, 1977.",
            None,
        ),
        "[6]": (
            "[6] J. MacQueen, “Some methods for classification and analysis of multivariate "
            "observations,” in Proc. 5th Berkeley Symp. on Mathematical Statistics and "
            "Probability, vol. 1, 1967, pp. 281–297.",
            None,
        ),
        "[7]": (
            "[7] P. J. Rousseeuw, “Silhouettes: A graphical aid to the interpretation and "
            "validation of cluster analysis,” Journal of Computational and Applied "
            "Mathematics, vol. 20, pp. 53–65, 1987.",
            None,
        ),
        "[8]": (
            "[8] L. Breiman, “Random forests,” Machine Learning, vol. 45, pp. 5–32, 2001.",
            None,
        ),
        "[9]": (
            "[9] Apache Software Foundation, “Apache Spark: Unified analytics engine for "
            "large-scale data processing.” [Daring]. Tersedia: https://spark.apache.org/",
            "https://spark.apache.org/",
        ),
        "[10]": (
            "[10] AGRIVISTA Project Team, “AGRIVISTA: Agricultural Value Insight & "
            "Analytics,” dokumentasi repositori proyek, README.md, "
            "docs/4V_Analisis_Big_Data.md, dan backend/models/metadata.json, 2026. "
            "Tersedia: https://github.com/azhari-dev/abd-ntp",
            "https://github.com/azhari-dev/abd-ntp",
        ),
    }
    for nomor, (teks, url) in ref.items():
        try:
            p = find_para(prefix=nomor + " ")
        except LookupError:
            continue
        clear_paragraph(p)
        if url:
            base = teks.split(url)[0]
            p.add_run(base)
            add_hyperlink(p, url, url)
            if teks.endswith(".") and not base.rstrip().endswith("."):
                p.add_run(".")
        else:
            p.add_run(teks)

    # Hapus sisa karakter "s" di akhir daftar referensi.
    for p in list(doc.paragraphs):
        if p.text.strip() == "s":
            p._p.getparent().remove(p._p)

    # Tambahkan referensi [9] dan [10] yang belum ada pada naskah awal.
    teks_semua = [p.text.strip() for p in doc.paragraphs]
    for nomor in ("[9]", "[10]"):
        if any(t.startswith(nomor + " ") for t in teks_semua):
            continue
        teks, url = ref[nomor]
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT  # samakan dengan referensi [1]-[8]
        base = teks.split(url)[0]
        p.add_run(base)
        if url:
            add_hyperlink(p, url, url)


# ---------------------------------------------------------------------------
# 6. Caption tabel
# ---------------------------------------------------------------------------
def tambah_caption_tabel():
    judul_tabel = [
        "Tahapan penelitian AGRIVISTA",
        "Sumber dan cakupan data",
        "Hasil pemeriksaan kualitas data NTP",
        "Analisis karakteristik 4V",
        "Fitur yang digunakan dalam pemodelan",
        "Komponen teknologi AGRIVISTA",
        "Karakteristik kelompok hasil K-Means",
        "Metrik evaluasi Random Forest Regression",
        "Metrik evaluasi Random Forest Classification",
        "Kepentingan fitur model nasional",
        "Kepentingan fitur model provinsi",
        "Hasil benchmark pandas dan Apache Spark",
    ]
    for i, tabel in enumerate(doc.tables):
        if i >= len(judul_tabel):
            break
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.left_indent = Cm(0)
        cap.paragraph_format.right_indent = Cm(0)
        cap.paragraph_format.space_before = Pt(7)
        cap.paragraph_format.space_after = Pt(2)
        cap.paragraph_format.keep_with_next = True  # caption menempel ke tabel
        run = cap.add_run(f"Tabel {i + 1}. {judul_tabel[i]}")
        run.bold = True
        run.font.size = Pt(8)
        tabel._tbl.addprevious(cap._p)


# ---------------------------------------------------------------------------
# 7. Tata letak tabel
# ---------------------------------------------------------------------------
def _lebar_teks_cm(teks: str, pt: float = 8.0) -> float:
    """Perkiraan lebar teks (cm) memakai metrik font Arial."""
    try:
        from PIL import ImageFont

        if getattr(_lebar_teks_cm, "_font", None) is None:
            _lebar_teks_cm._font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 80)
        return _lebar_teks_cm._font.getlength(teks) * pt / 80 / 72 * 2.54
    except Exception:
        return len(teks) * pt * 0.5 / 72 * 2.54


def _set_tbl_pr(tbl, tag: str) -> OxmlElement:
    pr = tbl.tblPr
    el = pr.find(qn(tag))
    if el is None:
        el = OxmlElement(tag)
        pr.append(el)
    return el


_POLA_ANGKA = re.compile(
    r"^[\s<>≤≥±~\-–—]*[\d.,]+"
    r"(\s*(%|dtk|detik|cm|mm|pt|KB|MB|GB|TB|baris|provinsi))?$",
    re.I,
)


def _sel_numerik(teks: str) -> bool:
    """True bila isi sel hanya angka/nilai (termasuk satuan), bukan teks."""
    t = teks.strip()
    if not t:
        return True
    return bool(_POLA_ANGKA.match(t)) or t in {"–", "-", "—"}


def rapikan_tabel():
    """Paksa semua tabel muat dalam satu kolom (8,6 cm) tanpa kata terpotong.

    Lebar kolom dihitung dari kata terpanjang pada kolom tersebut, lalu sisa
    ruang dibagikan proporsional terhadap lebar awal. Layout dibuat fixed agar
    Word tidak melebarkan tabel melewati kolom.
    """
    from docx.shared import Twips

    total_cm = 8.6
    for tabel in doc.tables:
        tbl = tabel._tbl
        tabel.autofit = False
        grid = tbl.find(qn("w:tblGrid"))
        cols = grid.findall(qn("w:gridCol"))
        n = len(cols)
        if n == 0:
            continue

        # Lebar minimum setiap kolom = kata terpanjang + margin sel.
        lebar_awal = [max(int(c.get(qn("w:w")) or 0), 1) for c in cols]
        minimum = [0.0] * n
        for j, kol in enumerate(tabel.columns):
            for cell in kol.cells:
                for kata in cell.text.split():
                    minimum[j] = max(minimum[j], _lebar_teks_cm(kata))
            minimum[j] = minimum[j] + 0.3  # margin sel + ruang aman

        jumlah_min = sum(minimum)
        if jumlah_min >= total_cm:
            bobot = [m / jumlah_min for m in minimum]
        else:
            sisa = total_cm - jumlah_min
            jumlah_awal = sum(lebar_awal)
            bobot = [m / total_cm + sisa * (lw / jumlah_awal) / total_cm
                     for m, lw in zip(minimum, lebar_awal)]

        twips = [int(round(b * total_cm * 567)) for b in bobot]
        twips[-1] += LEBAR_TABEL_TWIPS - sum(twips)

        for col, w in zip(cols, twips):
            col.set(qn("w:w"), str(w))
        for baris in tabel.rows:
            for cell, w in zip(baris.cells, twips):
                cell.width = Twips(w)

        # tblW tetap + layout fixed
        tbl_w = _set_tbl_pr(tbl, "w:tblW")
        tbl_w.set(qn("w:w"), str(LEBAR_TABEL_TWIPS))
        tbl_w.set(qn("w:type"), "dxa")
        layout = _set_tbl_pr(tbl, "w:tblLayout")
        layout.set(qn("w:type"), "fixed")

        # Margin sel rapat
        cell_mar = _set_tbl_pr(tbl, "w:tblCellMar")
        for tag, nilai in (("top", 20), ("left", MARGIN_SEL_TWIPS),
                           ("bottom", 20), ("right", MARGIN_SEL_TWIPS)):
            el = cell_mar.find(qn(f"w:{tag}"))
            if el is None:
                el = OxmlElement(f"w:{tag}")
                cell_mar.append(el)
            el.set(qn("w:w"), str(nilai))
            el.set(qn("w:type"), "dxa")

        # Font 8 pt, spasi rapat, baris tidak dipaksa tinggi tetap
        for i_baris, baris in enumerate(tabel.rows):
            tr_pr = baris._tr.find(qn("w:trPr"))
            if tr_pr is None:
                tr_pr = OxmlElement("w:trPr")
                baris._tr.insert(0, tr_pr)
            if tr_pr.find(qn("w:cantSplit")) is None:
                tr_pr.append(OxmlElement("w:cantSplit"))  # baris tidak terbelah halaman
            for tinggi in tr_pr.findall(qn("w:trHeight")):
                tinggi.set(qn("w:hRule"), "atLeast")
            for cell in baris.cells:
                # Header dan sel angka rata tengah; sel teks rata kiri agar
                # mudah dibaca dan konsisten dengan paragraf body.
                teks = cell.text.strip()
                rata = (WD_ALIGN_PARAGRAPH.CENTER
                        if i_baris == 0 or _sel_numerik(teks)
                        else WD_ALIGN_PARAGRAPH.LEFT)
                for p in cell.paragraphs:
                    p.alignment = rata
                    p.paragraph_format.space_before = Pt(0)
                    p.paragraph_format.space_after = Pt(0)
                    for run in p.runs:
                        run.font.size = Pt(8)


# ---------------------------------------------------------------------------
# 8. main
# ---------------------------------------------------------------------------
def main():
    siapkan_equations()
    perbaiki_identitas()
    tambah_sitasi()
    ganti_equation_lama()
    sisip_equation_bab2()
    sisip_equation_bab3()
    sisip_bab4()
    sisip_bab5()
    sisip_colab()
    perbaiki_referensi()
    tambah_caption_tabel()
    rapikan_tabel()
    doc.save(str(PAPER))
    print("PAPER.docx berhasil diperbarui:", PAPER)


if __name__ == "__main__":
    main()


