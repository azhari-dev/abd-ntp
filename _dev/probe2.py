# -*- coding: utf-8 -*-
"""Ambil & simpan HTML mentah + telusuri endpoint."""
import os
import re
import requests

H = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "id-ID,id;q=0.9,en;q=0.8",
    "Referer": "https://www.bps.go.id/",
}

OUT = os.path.join("PROJEK", "data", "source")
os.makedirs(OUT, exist_ok=True)

# 1) Kementan actSearch.js -> cari endpoint ajax
print("=== actSearch.js ===")
js = requests.get("https://11ap.pertanian.go.id/js/actSearch.js", timeout=30, headers=H)
print("status", js.status_code, "len", len(js.text))
with open(os.path.join(OUT, "kementan_actSearch.js"), "w", encoding="utf-8") as f:
    f.write(js.text)
for pat in [r'url\s*:\s*["\'][^"\']+["\']', r'\.(?:get|post|ajax)\([^)]{0,200}', r'["\'][^"\']*\.php["\']', r'["\'][^"\']*search[^"\']*["\']']:
    found = re.findall(pat, js.text, flags=re.I)
    if found:
        print(f"  [{pat}]")
        for x in dict.fromkeys(found):
            print("     ", x[:180])

# 2) Simpan halaman tabel BPS
print("\n=== BPS table pages ===")
pages = {
    "bps_ntp_provinsi.html": "https://www.bps.go.id/id/statistics-table/2/NTYrIzI=/nilai-tukar-petani-menurut-provinsi.html",
    "bps_subject_517.html": "https://www.bps.go.id/id/statistics-table?subject=517",
}
for name, url in pages.items():
    r = requests.get(url, timeout=40, headers=H)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(r.text)
    print(name, r.status_code, len(r.text))
    t = r.text
    print("   var ids:", re.findall(r'var(?:Id|]\s*[:=]\s*)\s*["\']?(\d{3,6})', t)[:10])
    print("   model/data:", re.findall(r'model/data[^"\']{0,120}', t)[:5])
    print("   table class:", re.findall(r'<table[^>]*>', t)[:3])
    print("   xlsx/csv links:", re.findall(r'href="[^"]+\.(?:xls|xlsx|csv)[^"]*"', t)[:5])
    print("   .table-data/div ids:", re.findall(r'id="([^"]+)"', t)[:20])
