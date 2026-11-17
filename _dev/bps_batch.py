# -*- coding: utf-8 -*-
import os, re, json, sys
sys.path.insert(0, os.path.join("PROJEK", "_dev"))
from bps_parse import get_payload, extract_meta, decode_keys

OUT = os.path.join("PROJEK", "data", "raw")
os.makedirs(OUT, exist_ok=True)

TABLES = {
    "bps_ntp_provinsi_2026": "https://www.bps.go.id/id/statistics-table/2/MTc0MSMy/nilai-tukar-petani--september-2026.html",
    "bps_inflasi_yoy_38prov": "https://www.bps.go.id/id/statistics-table/2/MjI2MyMy/inflasi-year-on-year",
    "bps_harga_beras_penggilingan": "https://www.bps.go.id/id/statistics-table/2/NTAwIzI=/rata-rata-harga-beras-bulanan-di-tingkat-penggilingan-menurut-kualitas.html",
    "bps_harga_beras_grosir": "https://www.bps.go.id/id/statistics-table/2/Mjk1IzI=/rata-rata-harga-beras-di-tingkat-perdagangan-besar--grosir--indonesia.html",
    "bps_inflasi_kelompok": "https://www.bps.go.id/id/statistics-table/2/MTg5MCMy/inflasi--2018-100--menurut-kelompok-dan-sub-.html",
}

for name, url in TABLES.items():
    print("=" * 70)
    print(name)
    print(url)
    try:
        r, pl = get_payload(url)
    except Exception as e:
        print("  FETCH ERR", str(e)[:120]); continue
    print("  status", r.status_code, "payload", len(pl))
    meta = extract_meta(pl)
    for k in ["var", "vervar", "turvar", "tahun", "turtahun", "subject", "last_update"]:
        v = meta.get(k)
        if isinstance(v, list):
            print(f"   {k}: {len(v)} {json.dumps(v[:4], ensure_ascii=False)[:220]}")
        else:
            print(f"   {k}: {v}")
    if "datacontent" in meta:
        rows = decode_keys(meta)
        print("   datacontent:", len(meta["datacontent"]), "| decoded rows:", len(rows))
        print("   sample:", rows[:3])
        with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8") as f:
            json.dump({"meta": {k: v for k, v in meta.items() if k != "datacontent"},
                       "datacontent": meta["datacontent"], "rows": rows}, f)
    else:
        # simpan payload utk inspeksi
        with open(os.path.join(OUT, name + "_payload.txt"), "w", encoding="utf-8") as f:
            f.write(pl)
        print("   TIDAK ada datacontent; payload disimpan")
