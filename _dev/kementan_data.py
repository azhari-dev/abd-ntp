# -*- coding: utf-8 -*-
import requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest", "Referer": "https://11ap.pertanian.go.id/ntp"}
B = "https://11ap.pertanian.go.id/ntp/"
for params in [{}, {"tahun": "2025"}, {"jenis": "bulan", "tahun": "2025"}, {"prov": "11"},
               {"tahun": "2025", "prov": "11"}, {"kode": "11"}, {"wilayah": "11"}]:
    try:
        r = requests.post(B + "caridata.php", data=params, timeout=30, headers=H)
        print("POST", params, "->", r.status_code, "len", len(r.text), "|", r.text[:260].replace("\n", " "))
    except Exception as e:
        print("POST", params, "ERR", e)
