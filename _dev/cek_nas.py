# -*- coding: utf-8 -*-
"""Lihat struktur nasgab_detail & nasgab (Kementan)."""
import os, re

SRC = os.path.join("PROJEK", "data", "source")


def cel(tr):
    tds = re.findall(r"<t[hd][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)
    return [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", " ").strip() for c in tds]


for nama in ["kementan_nasgab_2018_2025.xls", "kementan_nasgab_detail_2018_2025.xls"]:
    print("=" * 70)
    print(nama)
    html = open(os.path.join(SRC, nama), encoding="utf-8", errors="ignore").read()
    trs = re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I)
    print("jumlah tr:", len(trs))
    for i, tr in enumerate(trs):
        c = cel(tr)
        print(f"  baris {i}: n={len(c)} ->", c[:20])
