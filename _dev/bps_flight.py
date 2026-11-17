# -*- coding: utf-8 -*-
import os, re, json, codecs
SRC = os.path.join("PROJEK", "data", "source")
t = open(os.path.join(SRC, "bps_st_ntp_provinsi.html"), encoding="utf-8").read()

# Rekonstruksi flight payload: kumpulkan semua self.__next_f.push([1,"..."])
chunks = re.findall(r'self\.__next_f\.push\(\[1,\s*"((?:[^"\\]|\\.)*)"\]\)', t, flags=re.S)
print("jumlah chunk flight:", len(chunks))
payload = "".join(chunks)
# unescape
try:
    payload = codecs.decode(payload, "unicode_escape")
except Exception as e:
    print("decode err", e)
print("panjang payload:", len(payload))
with open(os.path.join(SRC, "..", "raw", "_flight_payload.txt"), "w", encoding="utf-8") as f:
    f.write(payload)

# cari blok metadata tabel
i = payload.find('"vervar"')
print("\nposisi vervar:", i)
if i < 0:
    i = payload.find('vervar')
print(payload[max(0, i-2500):i+2500][:5000])
