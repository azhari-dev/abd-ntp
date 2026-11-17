# -*- coding: utf-8 -*-
import json, os
RAW = os.path.join("PROJEK", "data", "raw")
for f in ["bps_inflasi_kelompok.json", "bps_harga_beras_penggilingan.json", "bps_harga_beras_grosir.json"]:
    d = json.load(open(os.path.join(RAW, f), encoding="utf-8"))
    m = d["meta"]
    print("=" * 70)
    print(f)
    print(" var:", m.get("var"))
    print(" subject:", m.get("subject"))
    for k in ["vervar", "turvar", "tahun", "turtahun"]:
        v = m.get(k)
        if isinstance(v, list):
            print(f" {k} ({len(v)}):", json.dumps(v[:8], ensure_ascii=False)[:400])
        else:
            print(f" {k}:", v)
    print(" n datacontent:", len(d.get("datacontent", {})), "| rows:", len(d.get("rows", [])))
    print(" last_update:", m.get("last_update"))
