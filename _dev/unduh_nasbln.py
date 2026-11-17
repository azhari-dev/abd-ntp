# -*- coding: utf-8 -*-
"""Unduh data nasional bulanan Kementan 2018-2025 & cek ketersediaan."""
import requests
import os

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest",
     "Referer": "https://11ap.pertanian.go.id/ntp/nasgab_bln.php"}
B = "https://11ap.pertanian.go.id/ntp/"
RAW = os.path.join("PROJEK", "data", "raw")

for th in range(2018, 2027):
    try:
        r = requests.get(B + f"datanasgabbln.php?tahun={th}", timeout=40, headers=H)
        head = r.text[:300].replace("\n", " ")
        ada = "Jan" in r.text
        print(th, r.status_code, len(r.text), "| ada tabel:", ada)
        open(os.path.join(RAW, f"kem_nasbln_{th}.html"), "w", encoding="utf-8").write(r.text)
    except Exception as e:
        print(th, "ERR", e)
