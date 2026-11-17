# -*- coding: utf-8 -*-
import os, re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest", "Referer": "https://11ap.pertanian.go.id/ntp"}
B = "https://11ap.pertanian.go.id/ntp/"
SRC = os.path.join("PROJEK", "data", "source")

# 1) cari semua referensi *_excel.php di halaman utama & caridata
for name, url in [("ntp_page", "https://11ap.pertanian.go.id/ntp")]:
    t = requests.get(url, timeout=30, headers=H).text
    print("=== refs di", name, "===")
    print(list(dict.fromkeys(re.findall(r'[A-Za-z0-9_]+_excel\.php[^"\'\s<]*', t))))
    print("link tags:", re.findall(r'href="([^"]*excel[^"]*)"', t, flags=re.I))

r = requests.get(B + "caridata.php", timeout=30, headers=H)
print("\n=== caridata.php full ===")
print(r.text)

# 2) coba beberapa nama endpoint excel yang mungkin (provinsi)
cands = ["nasgab_excel.php", "provgab_excel.php", "prov_excel.php", "nas_excel.php",
         "propinsi_excel.php", "kab_excel.php", "nasbul_excel.php", "bul_excel.php"]
print("\n=== cek endpoint ===")
for c in cands:
    try:
        rr = requests.get(B + c + "?dasar=2018&tahun1=2018&tahun2=2025", timeout=45, headers=H)
        ct = rr.headers.get("Content-Type", "")
        print(f"  {c}: {rr.status_code} ctype={ct} len={len(rr.content)}")
    except Exception as e:
        print(f"  {c}: ERR {e}")
