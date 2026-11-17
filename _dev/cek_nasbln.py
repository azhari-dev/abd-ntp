# -*- coding: utf-8 -*-
"""Ambil nasional bulanan dengan param bulan1/bulan2."""
import requests
import os

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest",
     "Referer": "https://11ap.pertanian.go.id/ntp/nasgab_bln.php"}
RAW = os.path.join("PROJEK", "data", "raw")
for th in [2018, 2024]:
    for extra in ["&bulan1=1&bulan2=12", "&bulan1=1&bulan2=1"]:
        r = requests.get(f"https://11ap.pertanian.go.id/ntp/datanasgabbln.php?tahun={th}{extra}",
                         timeout=40, headers=H)
        i = r.text.find("1. Indeks Harga Diterima")
        print("==", th, extra, len(r.text), "|", i)
        print(r.text[i:i+400].replace("\n", " ")[:380])
