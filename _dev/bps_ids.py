# -*- coding: utf-8 -*-
import os, re, json, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8", "Referer": "https://www.bps.go.id/"}
SRC = os.path.join("PROJEK", "data", "source")

def get(u):
    return requests.get(u, timeout=45, headers=H)

print("=== statistics-table listing ===")
r = get("https://www.bps.go.id/id/statistics-table")
t = r.text
with open(os.path.join(SRC, "bps_st_listing.html"), "w", encoding="utf-8") as f:
    f.write(t)
print("len", len(t))
# cari subjek
subs = re.findall(r'\\"subject\\":\{[^}]{0,200}', t)
print("subjects(raw):", subs[:5])
for pat in [r'\\"id\\":\\"(\d+)\\"[^}]{0,120}?\\"title\\":\\"([^\\"]{3,80})\\"',
            r'"subject"\s*:\s*\{[^}]*\}',
            r'subject[=\\":\s]{1,4}(\d+)']:
    m = re.findall(pat, t)
    print(pat, "->", m[:12])

print("\n=== searchengine statistics-table (raw grep) ===")
r2 = get("https://searchengine.web.bps.go.id/search?q=nilai+tukar+petani&content=statistics-table")
t2 = r2.text
with open(os.path.join(SRC, "bps_search_st.html"), "w", encoding="utf-8") as f:
    f.write(t2)
print("len", len(t2), "count statistics-table:", t2.count("statistics-table"))
for m in list(re.finditer(r'statistics-table', t2))[:6]:
    print("  ...", t2[max(0, m.start()-200):m.start()+120])
