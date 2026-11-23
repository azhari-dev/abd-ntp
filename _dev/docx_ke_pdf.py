"""Konversi DOCX laporan menjadi PDF memakai ReportLab.

Dipakai karena konversi Word COM macet di lingkungan ini. Isi dokumen dibaca
langsung dari DOCX agar teks, tabel, dan screenshot tetap satu sumber.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.table import Table as DocxTable
from docx.text.paragraph import Paragraph as DocxParagraph
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE = Path(__file__).resolve().parents[1]
DOCX = BASE / "docs" / "230411100098_Muhammad Azhari_NTP_UAS.docx"
PDF = BASE / "presentasi" / "SUBMIT" / "230411100098_Muhammad Azhari_NTP_UAS.pdf"

pdfmetrics.registerFont(TTFont("Arial", r"C:\Windows\Fonts\arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", r"C:\Windows\Fonts\arialbd.ttf"))

GAYA = {
    "Normal": ParagraphStyle("Normal", fontName="Arial", fontSize=10, leading=14, spaceAfter=6),
    "List Bullet": ParagraphStyle("Bullet", fontName="Arial", fontSize=10, leading=14, leftIndent=14, spaceAfter=4),
    "Heading 1": ParagraphStyle("H1", fontName="Arial-Bold", fontSize=14, leading=18, spaceBefore=12, spaceAfter=8, textColor=colors.HexColor("#0f172a")),
    "Heading 2": ParagraphStyle("H2", fontName="Arial-Bold", fontSize=12, leading=16, spaceBefore=10, spaceAfter=6, textColor=colors.HexColor("#0f172a")),
    "Judul": ParagraphStyle("Judul", fontName="Arial-Bold", fontSize=20, leading=26, alignment=TA_CENTER, spaceAfter=18, textColor=colors.HexColor("#0f172a")),
    "SubJudul": ParagraphStyle("SubJudul", fontName="Arial-Bold", fontSize=13, leading=18, alignment=TA_CENTER, spaceAfter=14, textColor=colors.HexColor("#b45309")),
    "Keterangan": ParagraphStyle("Keterangan", fontName="Arial", fontSize=9, leading=13, alignment=TA_CENTER, textColor=colors.HexColor("#475569"), spaceAfter=8),
    "Tabel": ParagraphStyle("Tabel", fontName="Arial", fontSize=8, leading=10),
    "TabelHeader": ParagraphStyle("TabelHeader", fontName="Arial-Bold", fontSize=8, leading=10, textColor=colors.white),
}


def gaya_untuk(par: DocxParagraph):
    nama = par.style.name if par.style else "Normal"
    teks = par.text.strip()
    if teks == "LAPORAN AKHIR UAS":
        return GAYA["SubJudul"]
    if teks.startswith("Analisis Nilai Tukar Petani"):
        return GAYA["Judul"]
    if teks.startswith("Gambar "):
        return GAYA["Keterangan"]
    if nama in GAYA:
        return GAYA[nama]
    return GAYA["Normal"]


def teks_paragraf(par: DocxParagraph) -> str:
    teks = par.text.strip()
    if par.style and par.style.name == "List Bullet" and teks and not teks.startswith("•"):
        teks = "• " + teks
    return teks.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def gambar_dari_paragraf(par: DocxParagraph, doc: Document):
    """Ambil blob gambar pertama dari dalam paragraf."""
    blip = par._p.find(".//" + qn("a:blip"))
    if blip is None:
        return None
    rid = blip.get(qn("r:embed"))
    if not rid:
        return None
    return doc.part.related_parts[rid].blob


def ada_page_break(par: DocxParagraph) -> bool:
    for br in par._p.findall(".//" + qn("w:br")):
        if br.get(qn("w:type")) == "page":
            return True
    return False


def tabel_flowable(t: DocxTable):
    data = []
    for i, baris in enumerate(t.rows):
        gaya_sel = GAYA["TabelHeader"] if i == 0 else GAYA["Tabel"]
        data.append([Paragraph(sel.text.strip().replace("&", "&amp;"), gaya_sel) for sel in baris.cells])
    jumlah = len(t.columns)
    lebar = 16.5 * cm / jumlah
    tabel = Table(data, colWidths=[lebar] * jumlah, repeatRows=1, hAlign="CENTER")
    tabel.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#94a3b8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
    ]))
    return tabel


def konversi(
    docx_path: Path,
    pdf_path: Path,
    judul: str = "Laporan Akhir UAS NTP",
    penulis: str = "Muhammad Azhari - 230411100098",
) -> None:
    doc = Document(docx_path)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    cerita = []

    for anak in doc.element.body.iterchildren():
        if anak.tag == qn("w:p"):
            par = DocxParagraph(anak, doc)
            if ada_page_break(par):
                cerita.append(PageBreak())
                continue
            blob = gambar_dari_paragraf(par, doc)
            if blob:
                pembaca = ImageReader(BytesIO(blob))
                lebar, tinggi = pembaca.getSize()
                maks_lebar, maks_tinggi = 16.0 * cm, 15.5 * cm
                skala = min(maks_lebar / lebar, maks_tinggi / tinggi)
                cerita.append(
                    Image(BytesIO(blob), width=lebar * skala, height=tinggi * skala)
                )
                continue
            teks = teks_paragraf(par)
            if teks:
                cerita.append(Paragraph(teks, gaya_untuk(par)))
        elif anak.tag == qn("w:tbl"):
            cerita.append(tabel_flowable(DocxTable(anak, doc)))
            cerita.append(Spacer(1, 6))

    kerangka = SimpleDocTemplate(
        str(pdf_path), pagesize=A4,
        leftMargin=2.2 * cm, rightMargin=2.2 * cm,
        topMargin=2.0 * cm, bottomMargin=2.0 * cm,
        title=judul, author=penulis,
    )
    kerangka.build(cerita)
    print("PDF tersimpan:", pdf_path)


def main() -> None:
    konversi(DOCX, PDF)


if __name__ == "__main__":
    main()
