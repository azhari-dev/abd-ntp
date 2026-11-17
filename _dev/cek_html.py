# -*- coding: utf-8 -*-
"""Lihat struktur baris HTML tabel Kementan (case-insensitive)."""
import os, re

SRC = os.path.join("PROJEK", "data", "source")


def tampil(nama, maks=6):
    print("=" * 70)
    print(nama)
    p = os.path.join(SRC, nama)
    html = open(p, encoding="utf-8", errors="ignore").read()
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I)
    print("jumlah <tr>:", len(rows))
    for i, row in enumerate(rows[:maks]):
        cells = re.findall(r"<t[hd][^>]*>(.*?)</t[dh]>", row, flags=re.S | re.I)
        bersih = [re.sub(r"<[^>]+>", " ", c).strip() for c in cells]
        print(f" baris {i}: n={len(bersih)} ->", bersih[:40])


tampil("kementan_provgab_2018_2025.xls", 6)
tampil("kementan_nasgab_2018_2025.xls", 6)
tampil("kementan_nasgab_detail_2018_2025.xls", 6)
