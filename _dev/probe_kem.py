# -*- coding: utf-8 -*-
"""Probe endpoint Kementan untuk data bulanan provinsi & struktur tabel."""
import requests, os, re

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Referer": "https://11ap.pertanian.go.id/ntp/"}
B = "https://11ap.pertanian.go.id/ntp/"

halaman = ["provgab.php", "provgab_bln.php", "index.php", "prov_subsektor.php",
           "prov_subsektor_bln.php", "caridata.php"]
out = os.path.join("PROJEK", "data", "source")
for p in halaman:
    try:
        r = requests.get(B + p, timeout=40, headers=H)
        print(f"[{r.status_code}] {p} len={len(r.text)}")
        open(os.path.join(out, "kem_" + p.replace("/", "_")), "w", encoding="utf-8").write(r.text)
    except Exception as e:
        print(p, "ERR", e)

print("\n--- cari form & skrip di provgab_bln.php ---")
try:
    t = requests.get(B + "provgab_bln.php", timeout=40, headers=H).text
    for m in re.findall(r'(?:action|src)=["\']([^"\']+\.php[^"\']*)', t):
        print("  ref:", m)
    print("  snippet:")
    for line in t.splitlines():
        if re.search(r"form|action|select|option|carigrafik|\.php|function", line, re.I):
            print("   ", line.strip()[:160])
except Exception as e:
    print("ERR", e)
