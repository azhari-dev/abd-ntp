# -*- coding: utf-8 -*-
"""Parser generik halaman Tabel Statistik/indikator BPS (data ada di payload RSC)."""
import os, re, json, codecs, requests

H = {"User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
     "Accept-Language": "id-ID,id;q=0.9,en;q=0.8", "Referer": "https://www.bps.go.id/"}
SRC = os.path.join("PROJEK", "data", "source")


def get_payload(url):
    r = requests.get(url, timeout=60, headers=H)
    chunks = re.findall(r'self\.__next_f\.push\(\[1,\s*"((?:[^"\\]|\\.)*)"\]\)', r.text, flags=re.S)
    payload = "".join(chunks)
    payload = codecs.decode(payload, "unicode_escape")
    return r, payload


def extract_meta(payload):
    meta = {}
    for key in ["var", "turvar", "vervar", "tahun", "turtahun", "subject", "labelvervar"]:
        m = re.search(r'"%s":(\[.*?\]|"[^"]*")' % key, payload)
        if not m:
            continue
        raw = m.group(1)
        try:
            meta[key] = json.loads(raw)
        except Exception:
            meta[key] = raw
    m = re.search(r'"datacontent":(\{.*?\})', payload)
    if m:
        try:
            meta["datacontent"] = json.loads(m.group(1))
        except Exception:
            # fallback: parse pairs
            dc = {}
            for k, v in re.findall(r'"(\d+)":([0-9.]+)', m.group(1)):
                dc[k] = float(v)
            meta["datacontent"] = dc
    m = re.search(r'"last_update":"([^"]*)"', payload)
    if m:
        meta["last_update"] = m.group(1)
    return meta


def decode_keys(meta):
    """Urai kunci datacontent. Format: {vervar}{var}{turvar}{th}{turtahun}."""
    dc = meta.get("datacontent", {})
    vervar = [str(x["val"]) for x in meta.get("vervar", [])]
    var = str(meta.get("var", [{}])[0].get("val", ""))
    turvar = [str(x["val"]) for x in meta.get("turvar", [])]
    tahun = [str(x["val"]) for x in meta.get("tahun", [])]
    turtahun = [str(x["val"]) for x in meta.get("turtahun", [])]
    var_set = {var}
    rows = []
    for k, v in dc.items():
        s = str(k)
        found = None
        for vv in vervar:
            if not s.startswith(vv):
                continue
            r1 = s[len(vv):]
            if not r1.startswith(var):
                continue
            r2 = r1[len(var):]
            for t in turvar:
                if not r2.startswith(t):
                    continue
                r3 = r2[len(t):]
                for th in tahun:
                    if not r3.startswith(th):
                        continue
                    r4 = r3[len(th):]
                    if r4 in turtahun:
                        found = (vv, t, th, r4)
                        break
                if found:
                    break
            if found:
                break
        if not found:
            continue
        vv, t, th, tt = found
        rows.append({"vervar_code": vv, "var": var, "turvar": t,
                     "tahun": th, "turtahun": tt, "value": v})
    return rows


if __name__ == "__main__":
    tests = ["https://www.bps.go.id/id/statistics-table/2/MTc0MSMy/x.html"]
    url = "https://www.bps.go.id/id/statistics-table/2/MTc0MSMy/nilai-tukar-petani--september-2026.html"
    r, pl = get_payload(url)
    print("status", r.status_code, "payload len", len(pl))
    meta = extract_meta(pl)
    print("keys:", {k: (len(v) if hasattr(v, '__len__') else v) for k, v in meta.items()})
    print("var:", meta.get("var"))
    print("tahun:", meta.get("tahun"))
    rows = decode_keys(meta)
    print("rows:", len(rows))
    print(rows[:8])
