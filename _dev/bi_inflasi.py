# -*- coding: utf-8 -*-
import re, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept-Language": "id-ID,id;q=0.9"}
r = requests.get("https://www.bi.go.id/id/statistik/indikator/data-inflasi.aspx", timeout=40, headers=H)
t = r.text
print("len", len(t), "status", r.status_code)
print("table tags:", t.count("<table"), "| <tr:", t.count("<tr"), "| grid:", t.count("dxDataGrid"), "| inflasi:", t.lower().count("inflasi"))
# cari angka persen
vals = re.findall(r'>\s*([0-9]{1,2}[.,][0-9]{2})\s*%?\s*<', t)
print("sample numeric cells:", vals[:25], "total", len(vals))
# cari script data
for kw in ["var data", "inflasi", "month", "date", "grid"]:
    idx = [m.start() for m in re.finditer(kw, t, flags=re.I)][:2]
    for i in idx:
        print(f"  ..{kw}..:", t[max(0,i-80):i+120].replace("\n"," ")[:220])
