"""Validasi tata letak PAPER.pdf: pastikan tidak ada objek keluar kolom/halaman.

Aturan (hasil pengukuran template):
- halaman 612 x 792 pt (Letter), margin kiri/kanan 1,58 cm = 44,8 pt,
  margin bawah 2,54 cm = 72 pt, margin atas 1,91 cm = 54 pt;
- kolom teks 8,92 cm = 252,9 pt, celah antarkolom 18 pt;
- gambar maksimum 8,4 cm lebar (238 pt) dan 11 cm tinggi (312 pt).

Skrip mengembalikan kode keluar 1 bila ada pelanggaran agar masalah tata
letak tidak lolos tanpa disadari.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pymupdf

BASE = Path(__file__).resolve().parents[1]
PDF = BASE / "laporan" / "PAPER.pdf"

KIRI = 41.0            # 1,58 cm; toleransi garis template (±3 pt)
KANAN = 570.5          # 612 - 44,8 + 2 pt (garis kolom template)
ATAS = 50.0            # 1,91 cm (header berjalan di y < 50)
BAWAH = 721.0          # 792 - 72 + 1 pt; footer di y > 740 tidak dihitung
LEBAR_GAMBAR_MAKS = 240.0   # 8,4 cm + toleransi
TINGGI_GAMBAR_MAKS = 315.0  # 11 cm + toleransi

KATA_UJI = ["Integrasi", "perbandingan", "Kementerian", "preprocessing",
            "Precision", "kepentingan", "interpretasi"]

# Catatan kaki template (letaknya di bawah margin badan teks).
CATATAN_KAKI = ("korespondensi", "naskah diterima", "direvisi", "disetujui")

# Judul bagian yang memang rata tengah pada template.
JUDUL_TENGAH = {"DEKLARASI", "REFERENSI", "ABSTRAK", "ABSTRACT", "KATA PENGANTAR"}


def cek_perataan_docx(masalah: list[str]) -> None:
    """Pastikan paragraf body tidak rata tengah (style Normal template = center)."""
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH as W

    docx_path = BASE / "laporan" / "PAPER.docx"
    if not docx_path.exists():
        masalah.append(f"DOCX belum ada: {docx_path}")
        return

    dok = Document(docx_path)
    for i, p in enumerate(dok.paragraphs):
        teks = p.text.strip()
        if not teks or p.style.name not in ("Normal", "Body Text"):
            continue
        if p.alignment == W.CENTER:
            if teks.startswith(("Tabel ", "Gambar ")) or teks in JUDUL_TENGAH:
                continue  # caption & judul bagian: konvensi jurnal
            masalah.append(f"DOCX par.{i}: paragraf body rata tengah -> {teks[:60]!r}")
        if re.match(r"Kode \d+\.", teks) and p.alignment != W.LEFT:
            masalah.append(f"DOCX par.{i}: label kode tidak rata kiri -> {teks[:60]!r}")

    # Blok kode (font Consolas) wajib rata kiri.
    for i, p in enumerate(dok.paragraphs):
        if not p.text.strip():
            continue
        konsol = any(r.font.name == "Consolas" for r in p.runs)
        if konsol and p.alignment != W.LEFT:
            masalah.append(f"DOCX par.{i}: blok kode tidak rata kiri -> {p.text[:50]!r}")


def cek_rentang(nama: str, hal: int, rect, cek_bawah: bool = True) -> list[str]:
    pesan = []
    if rect.x0 < KIRI:
        pesan.append(f"{nama} hal.{hal}: tepi kiri {rect.x0:.1f} < {KIRI}")
    if rect.x1 > KANAN:
        pesan.append(f"{nama} hal.{hal}: tepi kanan {rect.x1:.1f} > {KANAN}")
    if rect.y0 < ATAS:
        pesan.append(f"{nama} hal.{hal}: tepi atas {rect.y0:.1f} < {ATAS}")
    if cek_bawah and rect.y1 > BAWAH:
        pesan.append(f"{nama} hal.{hal}: tepi bawah {rect.y1:.1f} > {BAWAH}")
    return pesan


def main() -> int:
    if not PDF.exists():
        print("PDF belum ada:", PDF)
        return 1

    dok = pymupdf.open(PDF)
    masalah: list[str] = []
    jumlah_gambar = 0
    kanan_maks = 0.0
    bawah_maks = 0.0

    for no, hal in enumerate(dok, start=1):
        for info in hal.get_image_info():
            jumlah_gambar += 1
            rect = pymupdf.Rect(info["bbox"])
            kanan_maks = max(kanan_maks, rect.x1)
            bawah_maks = max(bawah_maks, rect.y1)
            masalah += cek_rentang("gambar", no, rect)
            if rect.width > LEBAR_GAMBAR_MAKS:
                masalah.append(f"gambar hal.{no}: lebar {rect.width:.1f} pt > {LEBAR_GAMBAR_MAKS}")
            if rect.height > TINGGI_GAMBAR_MAKS:
                masalah.append(f"gambar hal.{no}: tinggi {rect.height:.1f} pt > {TINGGI_GAMBAR_MAKS}")

        for blok in hal.get_text("dict")["blocks"]:
            if blok.get("type") != 0:
                continue
            rect = pymupdf.Rect(blok["bbox"])
            if rect.y1 <= ATAS or rect.y0 >= 740:  # header/footer berjalan
                continue
            isi = "".join(
                span.get("text", "") for garis in blok.get("lines", []) for span in garis.get("spans", [])
            ).strip()
            if not isi:  # paragraf kosong di akhir kolom tidak mengganggu
                continue
            if rect.y0 > 700 and any(k in isi.lower() for k in CATATAN_KAKI):
                continue  # catatan kaki template di bawah badan teks
            kanan_maks = max(kanan_maks, rect.x1)
            bawah_maks = max(bawah_maks, rect.y1)
            masalah += cek_rentang("teks", no, rect)

        for gambar_vektor in hal.get_drawings():
            rect = gambar_vektor["rect"]
            if rect.y1 <= ATAS or rect.y0 >= 740:  # garis header/footer
                continue
            kanan_maks = max(kanan_maks, rect.x1)
            # Garis horizontal (pemisah catatan kaki) hanya diuji mendatar.
            cek_bawah = rect.height >= 1.5
            if cek_bawah:
                bawah_maks = max(bawah_maks, rect.y1)
            masalah += cek_rentang("tabel/garis", no, rect, cek_bawah=cek_bawah)

    teks = "\n".join(hal.get_text() for hal in dok)
    token = [t.strip(".,;:()[]") for t in re.split(r"\s+", teks)]
    terpotong = []
    for kata in KATA_UJI:
        if kata in teks:
            continue
        rendah = kata.lower()
        for i, tok in enumerate(token[:-1]):
            t0 = tok.lower()
            if len(t0) >= 4 and rendah.startswith(t0) and token[i + 1].lower().startswith(rendah[len(t0):len(t0) + 3]):
                terpotong.append(kata)
                break

    cek_perataan_docx(masalah)
    print(f"halaman          : {dok.page_count}")
    print(f"jumlah gambar    : {jumlah_gambar}")
    print(f"tepi kanan maks  : {kanan_maks:.1f} pt (batas {KANAN})")
    print(f"tepi bawah maks  : {bawah_maks:.1f} pt (batas {BAWAH})")
    if terpotong:
        print("kata terpotong   :", ", ".join(terpotong))
        masalah += [f"kata terpotong: {k}" for k in terpotong]

    if masalah:
        print("\nMASALAH TATA LETAK:")
        for m in masalah[:40]:
            print(" -", m)
        if len(masalah) > 40:
            print(f" ... dan {len(masalah) - 40} masalah lain")
        return 1

    print("\nSemua objek berada di dalam kolom dan area teks. OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
