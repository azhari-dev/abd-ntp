"""Bangun ulang PAPER.docx dari template bersih (PAPER_backup.docx).

Alur: salin PAPER_backup.docx menjadi PAPER.docx, jalankan seluruh revisi
(build_paper_revisi), lalu hasilnya siap dikonversi ke PDF dengan
paper_to_pdf.py. Dengan cara ini dokumen selalu reproducible dan tidak
menumpuk gambar/caption saat dijalankan berkali-kali.
"""

from __future__ import annotations

import runpy
import shutil
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
# Template bersih (tanpa gambar/sitasi) yang ikut tersimpan di repositori.
TEMPLATE = BASE / "laporan" / "PAPER_template.docx"
CADANGAN = BASE / "laporan" / "PAPER_backup.docx"
PAPER = BASE / "laporan" / "PAPER.docx"


def main() -> int:
    sumber = TEMPLATE if TEMPLATE.exists() else CADANGAN
    if not sumber.exists():
        print("Template tidak ditemukan:", TEMPLATE)
        return 1
    shutil.copy2(sumber, PAPER)
    print("Template disalin:", sumber.name, "->", PAPER.name)

    sys.path.insert(0, str(BASE / "_dev"))
    runpy.run_path(str(BASE / "_dev" / "build_paper_revisi.py"), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
