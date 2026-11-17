# -*- coding: utf-8 -*-
import re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9"}

print("=== PIHPS BI ===")
try:
    r = requests.get("https://www.bi.go.id/hargapangan/", timeout=35, headers=H)
    print("index", r.status_code, len(r.text))
    js = re.findall(r'<script[^>]+src="([^"]+\.js[^"]*)"', r.text)
    print("scripts:", js)
    for src in js:
        u = src if src.startswith("http") else "https://www.bi.go.id/hargapangan/" + src.lstrip("/")
        try:
            rr = requests.get(u, timeout=30, headers=H)
            eps = list(dict.fromkeys(re.findall(r'[A-Za-z]+/[A-Za-z]+/[A-Za-z0-9_]+|WebSite/[A-Za-z/]+', r.text)))
            print("   ", u[:90], r.status_code if False else rr.status_code, "|", eps[:15])
        except Exception as e:
            print("   JS ERR", str(e)[:70])
except Exception as e:
    print("ERR", e)

print("\n=== panelharga ===")
for u in ["https://panelharga.badanpangan.go.id/",
          "https://panelharga.badanpangan.go.id/api/1.0/get/komoditas",
          "https://api-panelharga.badanpangan.go.id/"]:
    try:
        r = requests.get(u, timeout=25, headers=H)
        print(f"  {u} -> {r.status_code} len={len(r.content)} | {r.text[:120].strip()[:120]}")
    except Exception as e:
        print(f"  {u} ERR {str(e)[:70]}")
