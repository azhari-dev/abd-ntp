# -*- coding: utf-8 -*-
import requests
H = {"User-Agent": "Mozilla/5.0", "Referer": "https://11ap.pertanian.go.id/ntp"}
B = "https://11ap.pertanian.go.id/ntp/"
base = "nasgab_excel.php provgab_excel.php nasgab_tahundetail_excel.php provgab_tahundetail_excel.php nasbul_excel.php provbul_excel.php nasgabbulan_excel.php provgabbulan_excel.php nasgab_bulan_excel.php provgab_bulan_excel.php nasbulandetail_excel.php provbulandetail_excel.php nasgabdetail_excel.php provgabdetail_excel.php caridata.php caribulan.php caridata2.php".split()
for c in base:
    try:
        rr = requests.get(B + c + "?dasar=2018&tahun1=2018&tahun2=2025&tahun=2025", timeout=60, headers=H)
        ct = rr.headers.get("Content-Type", "")
        ok = "excel" in ct
        print(f"  {c:34s} {rr.status_code} len={len(rr.content):7d} {'<== EXCEL' if ok else ''}")
    except Exception as e:
        print(f"  {c:34s} ERR {str(e)[:60]}")
