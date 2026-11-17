# -*- coding: utf-8 -*-
"""Ambil tabel tahunan provinsi (caridata_prov.php) dan cek jumlah kolom."""
import requests, os, re

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest",
     "Referer": "https://11ap.pertanian.go.id/ntp/provgab.php"}
B = "https://11ap.pertanian.go.id/ntp/"
SRC = os.path.join("PROJEK", "data", "source")

url = (B + "caridata_prov.php?tahun1=&tahun2=&tahun3=&tahun4="
       "&tahun5=2018&tahun6=2025&dasar=2018")
r = requests.get(url, timeout=60, headers=H)
print("status", r.status_code, "len", len(r.text))
open(os.path.join(SRC, "kem_caridata_prov_2018_2025.html"), "w", encoding="utf-8").write(r.text)

trs = re.findall(r"<tr[^>]*>(.*?)</tr>", r.text, flags=re.S | re.I)
print("jumlah <tr>:", len(trs))
from collections import Counter
for i, tr in enumerate(trs[:5]):
    tds = re.findall(r"<t[hd][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)
    vals = [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", " ").strip() for c in tds]
    print(f" baris {i}: n={len(vals)} ->", vals[:34])
print("sebaran n:", Counter(len(re.findall(r"<t[hd][^>]*>", tr, flags=re.I)) for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", requests.get(
    "https://11ap.pertanian.go.id/ntp/caridata_prov.php?tahun1=&tahun2=&tahun3=&tahun4=&tahun5=2018&tahun6=2025&dasar=2018",
    timeout=60, headers=H).text, flags=re.S | re.I)))
