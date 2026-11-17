# -*- coding: utf-8 -*-
import os, re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8"}
SRC = os.path.join("PROJEK", "data", "source")

print("=== Kementan: semua script src + cari handler form ===")
t = open(os.path.join(SRC, "kementan_ntp.html"), encoding="utf-8").read()
print("scripts:", re.findall(r'<script[^>]*src="([^"]+)"', t))
print("frmFilter refs:", re.findall(r'.{0,80}frmFilter.{0,120}', t))
print("submit/onchange:", re.findall(r'(onchange="[^"]*"|onsubmit="[^"]*"|submit\(\)|\.php[^"\']*)', t))
print("jenis options:", re.findall(r'<select[^>]*name="jenis".*?</select>', t, flags=re.S))

print("\n=== coba beberapa path JS kementan ===")
for p in ["js/actSearch.js", "./js/actSearch.js", "js/actSearch.JS", "actSearch.js", "ntp/js/actSearch.js"]:
    try:
        rr = requests.get("https://11ap.pertanian.go.id/" + p.lstrip("./"), timeout=20, headers=H)
        print(p, rr.status_code, len(rr.text))
        if rr.status_code == 200 and len(rr.text) > 50:
            with open(os.path.join(SRC, "kementan_" + p.replace("/", "_")), "w", encoding="utf-8") as f:
                f.write(rr.text)
    except Exception as e:
        print(p, "ERR", e)

print("\n=== BPS page chunk: cari endpoint api ===")
base = "https://www.bps.go.id"
chunk = "/_next/static/chunks/app/%5Blang%5D/statistics-table/%5Bsource%5D/%5Bid%5D/%5Btitle%5D/page-62f2ec0385d46c2f.js"
cj = requests.get(base + chunk, timeout=40, headers=H).text
print("chunk len", len(cj))
for pat in [r'https?://[a-zA-Z0-9.\-]+[a-zA-Z0-9/_\-.]*', r'"/[a-zA-Z0-9/_\-]*api[a-zA-Z0-9/_\-.]*"', r'model/data[^"\']{0,80}', r'list/model[^"\']{0,80}', r'api/v\d[^"\']{0,80}']:
    m = re.findall(pat, cj)
    uniq = list(dict.fromkeys(m))
    print(pat, "->", uniq[:8])
