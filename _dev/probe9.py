# -*- coding: utf-8 -*-
import os, re, requests, html
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8", "Referer": "https://www.bps.go.id/"}
SRC = os.path.join("PROJEK", "data", "source")

t = open(os.path.join(SRC, "bps_subject_517.html"), encoding="utf-8").read()
print("=== link tabel di subject 517 ===")
links = list(dict.fromkeys(re.findall(r'href="(/id/statistics-table/[^"]+)"', t)))
for l in links[:60]:
    print("  ", html.unescape(l))
print("total", len(links))

# Cari judul tabel di payload RSC
titles = re.findall(r'"title":"([^"]{5,120})"', t)
print("\n=== judul (RSC) ===")
for x in list(dict.fromkeys(titles))[:40]:
    print("  ", x)

# konteks kata 'Nilai'
print("\n=== konteks 'Nilai' ===")
for m in list(re.finditer(r'Nilai', t))[:6]:
    print("---", t[max(0, m.start()-200):m.start()+260])
