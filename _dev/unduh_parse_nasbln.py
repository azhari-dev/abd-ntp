# -*- coding: utf-8 -*-
"""Unduh + parse data nasional bulanan Kementan 2018-2025."""
import os
import re
import requests
import pandas as pd

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest",
     "Referer": "https://11ap.pertanian.go.id/ntp/nasgab_bln.php"}
RAW = os.path.join("PROJEK", "data", "raw")
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def cel(tr):
    tds = re.findall(r"<t[hd][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)
    return [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", " ").strip() for c in tds]


def f(x):
    try:
        return float(x)
    except Exception:
        return None


baris = []
for th in range(2018, 2027):
    url = f"https://11ap.pertanian.go.id/ntp/datanasgabbln.php?tahun={th}&bulan1=1&bulan2=12"
    cache = os.path.join(RAW, f"kem_nasbln_{th}.html")
    r = requests.get(url, timeout=60, headers=H)
    open(cache, "w", encoding="utf-8").write(r.text)
    html = r.text
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I):
        c = cel(tr)
        if len(c) < 14:
            continue
        label = re.sub(r"\s+", " ", c[0]).strip()
        if not re.search(r"Diterima Petani|Dibayar Petani|Nilai Tukar", label, re.I):
            continue
        vals = c[1:14]
        for i, m in enumerate(BULAN):
            baris.append({"tahun": th, "bulan": m, "indikator": label, "nilai": f(vals[i])})
        baris.append({"tahun": th, "bulan": "Rata-rata", "indikator": label, "nilai": f(vals[12])})

df = pd.DataFrame(baris)
df.to_csv(os.path.join("PROJEK", "data", "processed", "ntp_nasional_bulanan.csv"),
          index=False, encoding="utf-8-sig")
print(df.shape)
for ind in df['indikator'].unique():
    sub = df[df['indikator'] == ind]
    print("---", ind, "| contoh nilai 2024:", sub[(sub.tahun == 2024) & (sub.bulan == 'Rata-rata')]['nilai'].values)
print(df[df.bulan == 'Des'].head(12).to_string())
