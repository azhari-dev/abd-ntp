# -*- coding: utf-8 -*-
import requests, json
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept": "application/json, text/html, text/plain, */*", "Accept-Language": "id-ID,id;q=0.9"}

def probe(name, url, method="GET", data=None, headers=None):
    try:
        r = requests.request(method, url, data=data, timeout=35, headers=headers or H)
        ct = r.headers.get("Content-Type", "")
        print(f"[{r.status_code}] {name}\n     {url}\n     ct={ct} len={len(r.content)}")
        print("     body:", r.text[:220].replace("\n", " "))
    except Exception as e:
        print(f"[ERR] {name}: {str(e)[:120]}")
    print()

probe("WB Indonesia CPI inflation", "https://api.worldbank.org/v2/country/IDN/indicator/FP.CPI.TOTL.ZG?format=json&per_page=30")
probe("PIHPS BI grid", "https://www.bi.go.id/hargapangan/WebSite/Home/GetGridData")
probe("PIHPS BI prov", "https://www.bi.go.id/hargapangan/WebSite/TabelHarga/GetProvince")
probe("PI PIHPS", "https://www.bi.go.id/hargapangan/WebSite/TabelHarga/GetData", "POST", {"level": "1", "type": "2", "com": "1"})
probe("BI inflasi", "https://www.bi.go.id/id/statistik/indikator/data-inflasi.aspx")
probe("data.go.id", "https://data.go.id/dataset/dataset")
probe("datahub", "https://data.go.id/api/3/action/package_search?q=nilai")
