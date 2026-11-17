# -*- coding: utf-8 -*-
import os, re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8"}
SRC = os.path.join("PROJEK", "data", "source")

def save(name, url):
    r = requests.get(url, timeout=40, headers=H)
    with open(os.path.join(SRC, name), "w", encoding="utf-8") as f:
        f.write(r.text)
    return r

# Kementan page
r = save("kementan_ntp.html", "https://11ap.pertanian.go.id/ntp")
print("kementan len", len(r.text))
blocks = re.findall(r"<script[^>]*>(.*?)</script>", r.text, flags=re.S)
print("inline script blocks:", len(blocks))
for i, b in enumerate(blocks):
    if any(k in b for k in ["Highcharts", "ajax", "url", "sel", "json", "NTP", "data"]):
        print(f"--- block {i} (len {len(b)}): {b[:700]}")
print("\nselect names:", re.findall(r'<select[^>]*name="([^"]*)"[^>]*>', r.text))
print("\noption samples:", re.findall(r'<option[^>]*value="([^"]*)"[^>]*>([^<]{0,40})', r.text)[:30])
print("\nform action:", re.findall(r'<form[^>]*>', r.text))

# BPS page chunks
print("\n=== BPS chunks ===")
t = open(os.path.join(SRC, "bps_ntp_provinsi.html"), encoding="utf-8").read()
chunks = re.findall(r'src="(/_next/static/[^"]+\.js)"', t)
print("next chunks:", len(chunks))
base = "https://www.bps.go.id"
hits = {}
for c in chunks[:40]:
    try:
        cj = requests.get(base + c, timeout=40, headers=H).text
    except Exception as e:
        continue
    for key in ["webapi.bps.go.id", "apiv2", "statistics-table", "model/data", "/api/"]:
        if key in cj:
            hits.setdefault(key, []).append(c)
for k, v in hits.items():
    print(k, "->", len(v), v[:3])
