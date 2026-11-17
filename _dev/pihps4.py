# -*- coding: utf-8 -*-
import re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9", "X-Requested-With": "XMLHttpRequest"}

print("=== hargapangan functions.js ===")
for u in ["https://www.bi.go.id/hargapangan/js/functions.js",
          "https://www.bi.go.id/hargapangan/js/plugins.js"]:
    try:
        r = requests.get(u, timeout=30, headers=H)
        print(u, r.status_code, len(r.text))
        eps = re.findall(r'["\']([A-Za-z0-9_]+/[A-Za-z0-9_/]+)["\']', r.text)
        print("   url-ish:", list(dict.fromkeys(eps))[:25])
        for m in re.findall(r'url\s*:\s*["\'][^"\']+["\']', r.text):
            print("   ", m[:120])
    except Exception as e:
        print("ERR", str(e)[:90])

print("\n=== coba endpoint harga pangan BI ===")
for p in ["WebSite/Home/GetCommodityPrice", "WebSite/Home/GetPrice", "WebSite/Home/GetKomoditas",
          "WebSite/GridHarga/GetData", "WebSite/Home/GetReferencesData", "WebSite/Home/GetDataHarga",
          "WebSite/TabelHarga/GetDataCommodity", "WebSite/Home/GetGridHargaData"]:
    try:
        r = requests.get("https://www.bi.go.id/hargapangan/" + p, timeout=25, headers=H)
        print(f"  {p}: {r.status_code} {r.text[:120].strip()}")
    except Exception as e:
        print(f"  {p}: ERR {str(e)[:60]}")

print("\n=== BPS sitemap ===")
for u in ["https://www.bps.go.id/robots.txt", "https://www.bps.go.id/sitemap.xml"]:
    try:
        r = requests.get(u, timeout=25, headers=H)
        print(f"  {u}: {r.status_code} len={len(r.text)}")
        print("   ", r.text[:300].replace("\n", " "))
    except Exception as e:
        print(f"  {u}: ERR {str(e)[:60]}")
