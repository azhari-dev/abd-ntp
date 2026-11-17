# -*- coding: utf-8 -*-
import os, re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8"}
SRC = os.path.join("PROJEK", "data", "source")

print("=== searchengine: konteks filter 'Tabel' ===")
r = requests.get("https://searchengine.web.bps.go.id/?q=nilai+tukar+petani", timeout=45, headers=H)
t = r.text
with open(os.path.join(SRC, "bps_searchengine.html"), "w", encoding="utf-8") as f:
    f.write(t)
print("len", len(t), "kode 200?", r.status_code)
for kw in ["statistics-table", "content=", "Tabel", "tab-", "\\?q=", "type="]:
    print(f"  {kw!r}: {t.count(kw)}")
for m in list(re.finditer(r'href="([^"]*content[^"]*)"', t))[:15]:
    print("   link:", m.group(1))
for m in list(re.finditer(r'(content|type)=([a-z-]+)', t))[:20]:
    print("   param:", m.group(0))

print("\n=== link hasil (href) yang mengandung statistics-table/publication dll ===")
links = re.findall(r'href="(https?://[^"]+)"', t)
for l in list(dict.fromkeys(links))[:40]:
    print("   ", l[:130])
