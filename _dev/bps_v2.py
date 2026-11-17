# -*- coding: utf-8 -*-
import os, re, json, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8", "Referer": "https://www.bps.go.id/"}
SRC = os.path.join("PROJEK", "data", "source")

print("=== A. web-api.bps.go.id V2 ===")
for p in ["", "docs", "openapi.json", "swagger.json", "api-docs", "v2", "v2/", "redoc"]:
    try:
        r = requests.get("https://web-api.bps.go.id/" + p, timeout=25, headers=H)
        ct = r.headers.get("Content-Type", "")
        print(f"  /{p:14s} {r.status_code} {ct[:40]:40s} {r.text[:150].replace(chr(10),' ')}")
    except Exception as e:
        print(f"  /{p:14s} ERR {str(e)[:80]}")

print("\n=== B. HTML statis tabel statistik ===")
u = "https://www.bps.go.id/assets/statistics-table/2/MTc0MSMy/ntp--nilai-tukar-petani--menurut-provinsi--2018-100-.html"
r = requests.get(u, timeout=45, headers=H)
print("status", r.status_code, "len", len(r.text))
with open(os.path.join(SRC, "bps_st_ntp_provinsi.html"), "w", encoding="utf-8") as f:
    f.write(r.text)
print("has <table>:", "<table" in r.text, "| count tr:", r.text.count("<tr"), "| sample:", r.text[:600].replace("\n", " "))

print("\n=== C. data.go.id dataset NTP ===")
u2 = "https://data.go.id/dataset/dataset/ntp-nilai-tukar-petani-menurut-provinsi-2018100"
try:
    r2 = requests.get(u2, timeout=45, headers=H)
    print("status", r2.status_code, "len", len(r2.text))
    with open(os.path.join(SRC, "datagoid_ntp.html"), "w", encoding="utf-8") as f:
        f.write(r2.text)
    for pat in [r'href="([^"]+\.(?:csv|xlsx|xls|json)[^"]*)"', r'https?://[^"]*(?:ckan|api|dataset)[^"]*']:
        print("  ", pat, list(dict.fromkeys(re.findall(pat, r2.text)))[:10])
except Exception as e:
    print("ERR", e)
