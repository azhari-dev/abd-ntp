# -*- coding: utf-8 -*-
"""Cari posisi 2 kolom hilang pada tabel provinsi Kementan agar IT/IB*100 == NTP."""
import os, re

SRC = os.path.join("PROJEK", "data", "source")
html = open(os.path.join(SRC, "kementan_provgab_2018_2025.xls"), encoding="utf-8", errors="ignore").read()
trs = re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I)
baris = []
for tr in trs:
    tds = re.findall(r"<t[hd][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)
    vals = [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", " ").strip() for c in tds]
    baris.append(vals)

data = [b for b in baris if len(b) >= 27 and b[0] not in ("Provinsi", "IT")]
print("jumlah baris data:", len(data), "| contoh:", data[0][0], data[-1][0])

# Untuk baris dengan 30 nilai (31 sel) -> 32 kolom; coba sisipkan 2 None di posisi p
for row in data[:3] + data[-3:]:
    vals = row[1:]
    n = len(vals)
    terbaik = None
    for p in range(n + 1):
        cols = vals[:p] + [None, None] + vals[p:]
        # split 8 grup x4
        cocok = 0
        total = 0
        for g in range(8):
            grp = cols[g * 4:g * 4 + 4]
            if len(grp) < 4:
                continue
            it, ib, ntp = grp[0], grp[1], grp[2]
            try:
                total += 1
                if abs(float(it) / float(ib) * 100 - float(ntp)) < 0.6:
                    cocok += 1
            except Exception:
                pass
        if terbaik is None or cocok > terbaik[1]:
            terbaik = (p, cocok, total)
    print(f"{row[0]:22s} n={n} posisi-insert terbaik p={terbaik[0]} cocok={terbaik[1]}/{terbaik[2]}")
