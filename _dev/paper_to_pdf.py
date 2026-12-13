"""Konversi PAPER.docx menjadi PAPER.pdf memakai Microsoft Word (COM).

Dipakai agar equation OMML, gambar, tabel, dan tata letak dirender persis
seperti di Word. Hasil disimpan di laporan/PAPER.pdf.
"""

from __future__ import annotations

from pathlib import Path

import win32com.client

BASE = Path(__file__).resolve().parents[1]
DOCX = BASE / "laporan" / "PAPER.docx"
PDF = BASE / "laporan" / "PAPER.pdf"


def main() -> None:
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        doc = word.Documents.Open(str(DOCX), ReadOnly=False, Visible=False)
        try:
            doc.Fields.Update()
            doc.SaveAs2(str(PDF), FileFormat=17)
        finally:
            doc.Close(SaveChanges=0)
    finally:
        word.Quit()
    print("PDF tersimpan:", PDF)


if __name__ == "__main__":
    main()
