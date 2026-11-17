# -*- coding: utf-8 -*-
"""Ambil data bulanan provinsi dari dataprovgabbln.php."""
import requests, os, re

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest",
     "Referer": "https://11ap.pertanian.go.id/ntp/provgab_bln.php"}
B = "https://11ap.pertanian.go.id/ntp/"

for th in [2024, 2019]:
    url = B + f"dataprovgabbln.php?tahun={th}&bulan1=1&bulan2=12"
    r = requests.get(url, timeout=60, headers=H)
    print("=" * 60)
    print(th, r.status_code, "len", len(r.text), "ct", r.headers.get("Content-Type"))
    print(r.text[:1500])
    open(os.path.join("PROJEK", "data", "source", f"kem_provbln_{th}.html"), "w", encoding="utf-8").write(r.text)
