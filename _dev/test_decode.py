# -*- coding: utf-8 -*-
import sys, os, json
sys.path.insert(0, os.path.join("PROJEK", "_dev"))
from bps_parse import get_payload, extract_meta, decode_keys

for name, url in [
    ("beras_penggilingan_500", "https://www.bps.go.id/id/statistics-table/2/NTAwIzI=/rata-rata-harga-beras-bulanan-di-tingkat-penggilingan-menurut-kualitas.html"),
    ("beras_grosir_295", "https://www.bps.go.id/id/statistics-table/2/Mjk1IzI=/rata-rata-harga-beras-di-tingkat-perdagangan-besar--grosir--indonesia.html"),
]:
    r, pl = get_payload(url)
    m = extract_meta(pl)
    rows = decode_keys(m)
    print(name, "| rows:", len(rows))
    for x in rows[:6]:
        print("   ", x)
