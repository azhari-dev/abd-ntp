# -*- coding: utf-8 -*-
import re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8"}

print("=== PIHPS halaman utama ===")
try:
    r = requests.get("https://www.bi.go.id/hargapangan/", timeout=40, headers=H)
    print("status", r.status_code, "len", len(r.text))
    js = re.findall(r'src="([^"]+\.js[^"]*)"', r.text)
    print("scripts:", js[:20])
    hrefs = re.findall(r'href="([^"]+)"', r.text)
    print("sample href:", [x for x in links] if False else [])
    # cari bundle
    for s in js[:5]:
        u = s if s.startswith("http") else "https://www.bi.go.id" + ("" if s.startswith("/") else "/hargapangan/") + s
        try:
            rr = requests.get(u, timeout=40, headers=H)
            eps = list(dict.fromkeys(re.findall(r'(?:WebSite|api)/[A-Za-z0-9/_\-.]+', r.content.decode("utf-8", "ignore"))))
            print(f"  JS {u[:80]} -> {r.status_code} | endpoints: {eps[:20]}")
        except Exception as e:
            print("  JS ERR", str(e)[:80])

print("\n=== panelharga.badanpangan.go.id ===")
for u in ["https://panelharga.badanpangan.go.id/",
          "https://panelharga.badanpangan.go.id/api/1.0/get/komoditas",
          "https://panelharga.badanpangan.go.id/api/1.0/get/provinsi"]:
    try:
        r = requests.get(u, timeout=30, headers=H)
        print(f"  {u} -> {r.status_code} len={len(r.content)} | {r.text[:150].replace(chr(10),' ')}")
    except Exception as e:
        print(f"  {u} ERR {str(e)[:80]}")
