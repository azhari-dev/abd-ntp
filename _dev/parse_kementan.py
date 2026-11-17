# -*- coding: utf-8 -*-
import os, io, re
import pandas as pd
SRC = os.path.join("PROJEK", "data", "source")

def load_html_table(fn):
    raw = open(os.path.join(SRC, fn), "rb").read()
    # buang notice PHP di awal (sebelum tag <table> atau <br />)
    txt = raw.decode("utf-8", "replace")
    return pd.read_html(io.StringIO(txt))

print("########## provgab ##########")
t = load_html_table("kementan_provgab_2018_2025.xls")[0]
print("shape", t.shape)
print(t.iloc[:, :6].to_string())
print("... kolom unik level0:", list(dict.fromkeys(t.columns.get_level_values(0))))
print("level1 values:", list(t.columns.get_level_values(1))[:12])
print("provinsi:", t.iloc[:, 0].tolist())

print("\n########## nasgab_tahundetail ##########")
t2 = load_html_table("kementan_nasgab_detail_2018_2025.xls")[0]
print("shape", t2.shape)
for r in range(min(3, len(t2))):
    print("row", r, list(t2.iloc[r, :20].values))
