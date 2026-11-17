# -*- coding: utf-8 -*-
import os, re, json, sys, requests
sys.path.insert(0, os.path.join("PROJEK", "_dev"))
from bps_parse import get_payload, extract_meta, H

print("=== uji var 1741 dengan parameter tahun lain ===")
for url in [
    "https://www.bps.go.id/id/statistics-table/2/MTc0MSMy/nilai-tukar-petani--september-2026.html",
    "https://www.bps.go.id/id/statistics-table/2/MTc0MSMy/nilai-tukar-petani--september-2026.html?tahun=125",
    "https://www.bps.go.id/id/statistics-table/2/MTc0MSMy/nilai-tukar-petani--september-2026.html?th=125",
]:
    try:
        r, pl = get_payload(url)
        m = extract_meta(pl)
        print(" ", url.split("?")[-1], "| 200?", r.status_code, "| tahun:", m.get("tahun"), "| rows:", len(m.get("datacontent", {})))
    except Exception as e:
        print("  ERR", str(e)[:90])

print("\n=== inspeksi datacontent var 500 (harga beras penggilingan) ===")
for url in [
    "https://www.bps.go.id/id/statistics-table/2/NTAwIzI=/rata-rata-harga-beras-bulanan-di-tingkat-penggilingan-menurut-kualitas.html",
    "https://www.bps.go.id/id/statistics-table/2/Mjk1IzI=/rata-rata-harga-beras-di-tingkat-perdagangan-besar--grosir--indonesia.html",
]:
    r, pl = get_payload(url)
    m = extract_meta_with = extract_meta(pl)
    dc = m.get("datacontent", {})
    print("keys:", list(dc.items())[:8])
    print("  vervar:", m.get("vervar"), "tahun:", m.get("tahun"), "turtahun n:", len(m.get("turtahun", [])))
