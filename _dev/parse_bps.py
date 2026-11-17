# -*- coding: utf-8 -*-
"""Parse JSON BPS (hasil RSC) menjadi CSV panjang."""
import os
import json
import pandas as pd

RAW = os.path.join("PROJEK", "data", "raw")
PROC = os.path.join("PROJEK", "data", "processed")


def ke_df(path):
    d = json.load(open(path, encoding="utf-8"))
    meta = d["meta"]
    dc = d["datacontent"]
    dc = {str(k): v for k, v in (dc.items() if isinstance(dc, dict) else dc)}
    if not meta.get("datacontent"):
        meta["datacontent"] = dc
    # decode
    def inv(key):
        for x in meta.get(key, []) or []:
            pass
    return d


def label(meta, key):
    return {str(x["val"]): (x.get("label") or "").strip() for x in meta.get(key, [])}


def parse(fname):
    d = json.load(open(os.path.join("PROJEK", "data", "raw", fname), encoding="utf-8"))
    meta = d["meta"]
    if not meta.get("datacontent"):
        meta["datacontent"] = d.get("datacontent", {})
    rows = d.get("rows") or []
    if not rows:
        # decode via bps_parse
        import sys
        sys.path.insert(0, os.path.join("PROJEK", "_dev"))
        import bps_parse
        rows = bps_parse.decode_keys(meta)
    lv = {str(x["val"]): x["label"] for x in meta.get("vervar", [])}
    lt = {str(x["val"]): x["label"] for x in meta.get("turvar", [])}
    ly = {str(x["val"]): x["label"] for x in meta.get("tahun", [])}
    lm = {str(x["val"]): x["label"] for x in meta.get("turtahun", [])}
    var = meta.get("var", [{}])[0].get("label")
    data = []
    for r in rows:
        data.append({
            "var": meta.get("var", [{}])[0].get("val"),
            "var_label": var,
            "kode_wilayah": r.get("vervar_code"),
            "wilayah": lv.get(str(r.get("vervar_code")), r.get("vervar_code")),
            "kode_turvar": r.get("turvar"),
            "kategori": lt.get(str(r.get("turvar")), r.get("turvar")),
            "kode_tahun": r.get("tahun"),
            "tahun": ly.get(str(r.get("tahun")), r.get("tahun")),
            "kode_periode": r.get("turtahun"),
            "periode": lm.get(str(r.get("turtahun")), r.get("turtahun")),
            "nilai": r.get("value"),
        })
    return pd.DataFrame(data), meta


if __name__ == "__main__":
    for f in ["bps_ntp_provinsi_2026.json", "bps_inflasi_yoy_38prov.json"]:
        df, meta = parse(f)
        print("=" * 60)
        print(f, df.shape)
        print(" var:", meta.get("var", [{}])[0].get("label"))
        print(" turvar:", [x['label'] for x in meta.get('turvar', [])][:12])
        print(" tahun:", meta.get('tahun'))
        print(df.head(4).to_string())
        nama = f.replace(".json", "") + ".csv"
        df.to_csv(os.path.join("PROJEK", "data", "processed", nama), index=False, encoding="utf-8-sig")
