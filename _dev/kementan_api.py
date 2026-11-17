# -*- coding: utf-8 -*-
import os, json, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest", "Referer": "https://11ap.pertanian.go.id/ntp"}
B = "https://11ap.pertanian.go.id/ntp/"

print("=== carigrafik.php jenis=bulan tahun=2025 ===")
for data in [{"jenis": "bulan", "tahun": "2025"},
             {"jenis": "tahun", "dasar": "2018", "awal": "2018", "akhir": "2025"}]:
    try:
        r = requests.post(B + "carigrafik.php", data=data, timeout=40, headers=H)
        print("POST", data, "->", r.status_code, "len", len(r.text))
        try:
            j = r.json()
            print("   keys:", list(j.keys()))
            for k, v in j.items():
                s = str(v)
                print(f"     {k}: {s[:120]}")
        except Exception as e:
            print("   (bukan json)", r.text[:200])
    except Exception as e:
        print("ERR", e)

print("\n=== caritahun.php?dasar=2018 ===")
try:
    r = requests.get(B + "caritahun.php?dasar=2018", timeout=30, headers=H)
    print(r.status_code, r.text[:300])
except Exception as e:
    print("ERR", e)

print("\n=== cek beberapa nama file lain ===")
for p in ["caripeta.php", "provinsi.php", "dataprov.php", "caridata.php", "index.php", "ntp_provinsi.php"]:
    try:
        rr = requests.get(B + p, timeout=20, headers=H)
        print(f"  {p}: {rr.status_code} len {len(rr.text)}")
    except Exception as e:
        print(f"  {p}: ERR {e}")
