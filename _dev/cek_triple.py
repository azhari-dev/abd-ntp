# -*- coding: utf-8 -*-
"""Cari posisi triple IT,IB,NTP yang konsisten pada tabel provinsi."""
import os, re

SRC = os.path.join("PROJEK", "data", "source")
html = open(os.path.join(SRC, "kementan_provgab_2018_2025.xls"), encoding="utf-8", errors="ignore").read()
trs = re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I)
baris = []
for tr in trs:
    tds = re.findall(r"<t[hd][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)
    vals = [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", " ").strip() for c in tds]
    baris.append(vals)

data = [b for b in baris if len(b) > 5 and b[0] not in ("Provinsi", "IT")]
for row in data[:2]:
    vals = [float(x) for x in row[1:]]
    print("PROV:", row[0])
    for i in range(0, len(vals) - 2):
        it, ib, ntp = vals[i], vals[i + 1], vals[i + 2]
        if abs(it / ib * 100 - ntp) < 0.6:
            print(f"   cocok: i={i} IT={it} IB={ib} NTP={ntp}")
    print("   nilai:", vals)
