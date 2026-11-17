# -*- coding: utf-8 -*-
import os, re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8"}
SRC = os.path.join("PROJEK", "data", "source")
t = open(os.path.join(SRC, "bps_ntp_provinsi.html"), encoding="utf-8").read()
chunks = list(dict.fromkeys(re.findall(r'(/_next/static/[^"]+\.js)', t)))
base = "https://www.bps.go.id"
for c in chunks:
    try:
        cj = requests.get(base + c, timeout=40, headers=H).text
    except Exception:
        continue
    if "web-api.bps.go.id" in cj:
        print("CHUNK:", c)
        for m in re.findall(r'.{160}web-api\.bps\.go\.id.{240}', cj):
            print("  ...", m)
        print("  --- url consts ---")
        print("  ", list(dict.fromkeys(re.findall(r'["\'`][/a-zA-Z0-9_.\-]*(?:statistics-table|api|variable|subject|data)[/a-zA-Z0-9_.\-?={}]*["\'`]', cj)))[:40])
