# -*- coding: utf-8 -*-
"""ETL data NTP dari Basis Data Kementan (11ap.pertanian.go.id).

Menghasilkan CSV di PROJEK/data/processed:
- ntp_prov_bulanan.csv  : provinsi x (tahun,bulan) x IT/IB/NTP/NTUP  (2020-2025)
- ntp_prov_tahunan.csv  : provinsi x tahun x IT/IB/NTP/NTUP          (2018-2025)
"""
import os
import re
import requests
import pandas as pd

H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "X-Requested-With": "XMLHttpRequest",
     "Referer": "https://11ap.pertanian.go.id/ntp/"}
RAW = os.path.join("PROJEK", "data", "raw")
PROC = os.path.join("PROJEK", "data", "processed")
os.makedirs(RAW, exist_ok=True)
os.makedirs(PROC, exist_ok=True)

BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
         "Juli", "Agustus", "September", "Oktober", "November", "Desember"]


def ambil(url, cache):
    path = os.path.join(RAW, cache)
    if os.path.exists(path):
        return open(path, encoding="utf-8", errors="ignore").read()
    r = requests.get(url, timeout=60, headers=H)
    txt = r.text
    open(path, "w", encoding="utf-8").write(txt)
    print(f"  unduh {cache}: {r.status_code} {len(txt)} byte")
    return txt


def sel(tr):
    tds = re.findall(r"<t[hd][^>]*>(.*?)</t[dh]>", tr, flags=re.S | re.I)
    return [re.sub(r"<[^>]+>", "", c).replace("&nbsp;", " ").strip() for c in tds]


def angka(s):
    try:
        return float(s)
    except Exception:
        return None


KEPALA = {"Provinsi", "IT", "IB", "NTP", "NTUP", "Rata-rata", "Tahun", ""}


def parse_bulanan(html, tahun):
    baris = []
    for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html, flags=re.S | re.I):
        cells = sel(tr)
        if len(cells) < 10 or cells[0] in KEPALA:
            continue
        prov = cells[0]
        vals = [angka(x) for x in cells[1:]]
        vals = [None if (v == 0) else v for v in vals]
        for mi in range(13):
            grp = vals[mi * 4: mi * 4 + 4]
            if len(grp) < 4:
                break
            label = "Rata-rata" if mi == 12 else BULAN[mi]
            baris.append({"provinsi": prov, "tahun": tahun, "bulan": label,
                          "IT": grp[0], "IB": grp[1], "NTP": grp[2], "NTUP": grp[3]})
    return baris


print("[1] Data bulanan provinsi 2020-2025")
semua = []
for th in range(2020, 2026):
    html = ambil(f"https://11ap.pertanian.go.id/ntp/dataprovgabbln.php?tahun={th}&bulan1=1&bulan2=12",
                 f"kem_provbln_{th}.html")
    rows = parse_bulanan(html, th)
    print(f"   {th}: {len(rows)} baris")
    semua += rows

dfb = pd.DataFrame(semua)
dfb = dfb[dfb["tahun"].notna()]
dfb.to_csv(os.path.join(PROC, "ntp_prov_bulanan.csv"), index=False, encoding="utf-8-sig")
print("   total:", dfb.shape, "| provinsi:", dfb['provinsi'].nunique(),
      "| bulan unik:", dfb['bulan'].nunique())
print(dfb.head(6).to_string())

print("\n[2] Data tahunan provinsi 2018-2025")
html_t = ambil("https://11ap.pertanian.go.id/ntp/caridata_prov.php?"
               "tahun1=&tahun2=&tahun3=&tahun4=&tahun5=2018&tahun6=2025&dasar=2018",
               "kem_prov_tahunan_2018_2025.html")
tahunan = []
for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", html_t, flags=re.S | re.I):
    cells = sel(tr)
    if len(cells) < 10 or cells[0] in KEPALA:
        continue
    prov = cells[0]
    vals = [angka(x) for x in cells[1:]]
    # Provinsi lama (30 nilai): 2018 & 2019 hanya IT,IB,NTP; 2020-2025 IT,IB,NTP,NTUP.
    # Provinsi baru Papua (32 nilai): 2018-2025 masing-masing IT,IB,NTP,NTUP (0 = belum ada data).
    if len(vals) >= 32:
        layout = [(y, 4) for y in range(2018, 2026)]
    else:
        layout = [(2018, 3), (2019, 3)] + [(y, 4) for y in range(2020, 2026)]
    pos = 0
    for y, n in layout:
        grp = vals[pos:pos + n]
        if len(grp) < n:
            break
        grp = [None if (v == 0) else v for v in grp]
        if n == 3:
            tahunan.append({"provinsi": prov, "tahun": y,
                            "IT": grp[0], "IB": grp[1], "NTP": grp[2], "NTUP": None})
        else:
            tahunan.append({"provinsi": prov, "tahun": y,
                            "IT": grp[0], "IB": grp[1], "NTP": grp[2], "NTUP": grp[3]})
        pos += n

dft = pd.DataFrame(tahunan)
dft.to_csv(os.path.join(PROC, "ntp_prov_tahunan.csv"), index=False, encoding="utf-8-sig")
print("   total:", dft.shape, "| provinsi:", dft['provinsi'].nunique())
print(dft.head(12).to_string())
