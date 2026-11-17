# -*- coding: utf-8 -*-
import os, re, codecs, requests
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0", "Accept-Language": "id-ID,id;q=0.9", "Referer": "https://www.bps.go.id/"}
SRC = os.path.join("PROJEK", "data", "source")

def flight(html):
    chunks = re.findall(r'self\.__next_f\.push\(\[1,\s*"((?:[^"\\]|\\.)*)"\]\)', html, flags=re.S)
    p = "".join(chunks)
    try:
        p = codecs.decode(p, "unicode_escape")
    except Exception:
        pass
    return p

# payload dari tabel 1741
t = open(os.path.join(SRC, "bps_st_ntp_provinsi.html"), encoding="utf-8").read()
pl = open(os.path.join(SRC, "..", "raw", "_flight_payload.txt"), encoding="utf-8").read()
print("=== URL di payload tabel 1741 ===")
urls = list(dict.fromkeys(re.findall(r'https?://[^\s"\\<>]{6,120}', pl)))
for u in urls[:30]:
    print("  ", u)
print("\n=== variabel penting di payload ===")
for kw in ["last_update", "source", "note", "def", "subject", "\"var\"", "tahun", "table", "related"]:
    i = pl.find(kw)
    print(f"  {kw!r}: pos {i}")

print("\n=== subject listing 536 (Harga-Harga) ===")
H2 = dict(H); H2["Referer"] = "https://www.bps.go.id/id/statistics-table"
r = requests.get("https://www.bps.go.id/id/statistics-table?subject=536", timeout=45, headers=H2)
print("status", r.status_code, "len", len(r.text))
with open(os.path.join(SRC, "bps_list_subject536.html"), "w", encoding="utf-8") as f:
    f.write(r.text)
pl2 = r.text
for kw in ["MTc0MSMy", "1741", "MTc0", "vervar", "datacontent", "statistics-table", "values"]:
    print(f"  {kw!r}: {pl2.count(kw)}")
# rekonstruksi payload listing
val = "".join(re.findall(r'self\.__next_f\.push\(\[1,\s*"((?:[^"\\]|\\.)*)"\]\)', r.text, flags=re.S))
val2 = val.encode().decode("unicode_escape", errors="ignore")
ids = list(dict.fromkeys(re.findall(r'/[a-z0-9-]*statistics-table[^"\s\\)]{0,120}', val2)))
print("link statistics-table di payload listing:", ids[:30])
