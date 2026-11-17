# -*- coding: utf-8 -*-
"""Ambil contoh data nasional bulanan & subsektor provinsi bulanan Kementan."""
import requests
import re

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest",
     "Referer": "https://11ap.pertanian.go.id/ntp/"}
B = "https://11ap.pertanian.go.id/ntp/"

uji = [
    ("nasional_bulanan", B + "datanasgabbln.php?tahun=2024"),
    ("nasional_subsektor_bulanan", B + "datanas_subsektor_bln.php?tahun=2024"),
    ("prov_subsektor_bulanan", B + "dataprov_subsektor_bln.php?tahun=2024"),
]
for nama, url in uji:
    try:
        r = requests.get(url, timeout=40, headers=H)
        print("=" * 60)
        print(nama, r.status_code, "len", len(r.text))
        print(r.text[:1800])
    except Exception as e:
        print(nama, "ERR", e)
