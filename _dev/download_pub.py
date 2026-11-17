# -*- coding: utf-8 -*-
import os, re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8", "Referer": "https://www.bps.go.id/"}
SRC = os.path.join("PROJEK", "data", "source")
t = open(os.path.join(SRC, "bps_pub_ntp2025.html"), encoding="utf-8").read()
links = list(dict.fromkeys(re.findall(r'https://web-api\.bps\.go\.id/download\.php\?f=[A-Za-z0-9+/=]+', t)))
print("download links:", len(links))
for l in links:
    print("  len(f)=", len(l.split("f=")[1]), "head:", l[:70])

if links:
    r = requests.get(links[0], timeout=120, headers=H, stream=True)
    print("status", r.status_code, "ctype", r.headers.get("Content-Type"), "clen", r.headers.get("Content-Length"))
    out = os.path.join(SRC, "BPS_Statistik_NTP_2025.pdf")
    with open(out, "wb") as f:
        for ch in r.iter_content(65536):
            f.write(ch)
    print("saved", out, os.path.getsize(out), "bytes")
