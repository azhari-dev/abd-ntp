# -*- coding: utf-8 -*-
"""Cek ketersediaan data bulanan provinsi Kementan per tahun."""
import requests

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest",
     "Referer": "https://11ap.pertanian.go.id/ntp/provgab_bln.php"}
B = "https://11ap.pertanian.go.id/ntp/"

for th in range(2016, 2027):
    url = B + f"dataprovgabbln.php?tahun={th}&bulan1=1&bulan2=12"
    try:
        r = requests.get(url, timeout=60, headers=H)
        import re
        m = re.search(r"Tahun <b>?\d+</strong>", r.text)
        why = ""
        m2 = re.search(r"Tahun [^<]*", r.text)
        if m2:
            print(th, r.status_code, "len", len(r.text), "|", m2.group(0).strip()[:70])
        else:
            print(th, r.status_code, "len", len(r.text), "|", r.text[:120].replace("\n", " "))
    except Exception as e:
        print(th, "ERR", e)
