# -*- coding: utf-8 -*-
import requests, json
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept": "application/json, text/plain, */*", "X-Requested-With": "XMLHttpRequest",
     "Referer": "https://www.bi.go.id/hargapangan/", "Accept-Language": "id-ID,id;q=0.9"}
B = "https://www.bi.go.id/hargapangan/WebSite/"

def g(name, path, method="GET", data=None):
    try:
        r = requests.request(method, B + path, data=data, timeout=35, headers=H)
        print(f"[{r.status_code}] {name}  {path}\n     {r.text[:260].replace(chr(10),' ')}")
    except Exception as e:
        print(f"[ERR] {name}: {str(e)[:110]}")
    print()

g("GridData", "Home/GetGridData")
g("Commodity", "Home/GetCommodity")
g("Province", "Home/GetProvince")
g("City", "Home/GetCity")
g("GetDataCommodity", "TabelHarga/GetDataCommodity")
g("GetProvince2", "TabelHarga/GetProvince")
g("GetKomoditas", "KomoditasHarga/GetCommodity")
g("Index", "Home/GetIndex")
g("Home", "Home/GetData")
g("Ref", "Home/GetReferences")
g("GetHargaGrid", "Home/GetHarga")
