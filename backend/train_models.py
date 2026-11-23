"""Latih tiga model machine learning untuk website NTP.

Skrip ini membaca data hasil ETL resmi (BPS/Kementan), membangun feature table,
melatih model clustering, regresi, dan klasifikasi, lalu menyimpan artefak yang
dipakai oleh backend FastAPI. Semua angka berasal dari data resmi; tidak ada
data sintetis.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    recall_score,
    silhouette_score,
)
from sklearn.preprocessing import StandardScaler

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "data" / "processed"
MODELS = BASE / "backend" / "models"
MODELS.mkdir(parents=True, exist_ok=True)

BULAN = {
    "Jan": 1, "Januari": 1,
    "Feb": 2, "Februari": 2,
    "Mar": 3, "Maret": 3,
    "Apr": 4, "April": 4,
    "Mei": 5,
    "Jun": 6, "Juni": 6,
    "Jul": 7, "Juli": 7,
    "Agu": 8, "Agustus": 8,
    "Sep": 9, "September": 9,
    "Okt": 10, "Oktober": 10,
    "Nov": 11, "November": 11,
    "Des": 12, "Desember": 12,
}

INDIKATOR = {
    "1. Indeks Harga Diterima Petani": "IT",
    "2. Indeks Harga Dibayar Petani": "IB",
    "3. Nilai Tukar Petani": "NTP",
    "4. Nilai Tukar Usaha Pertanian": "NTUP",
}

# Nama kanonik mengikuti data Kementan; peta GeoJSON memakai huruf judul.
NAMA_PETA = {
    "DI YOGYAKARTA": "Daerah Istimewa Yogyakarta",
    "KEPULAUAN BANGKA BELITUNG": "Kepulauan Bangka Belitung",
    "KEPULAUAN RIAU": "Kepulauan Riau",
}

INTEGRASI_MAP = {
    "KEP BANGKA BELITUNG": "KEPULAUAN BANGKA BELITUNG",
    "KEP RIAU": "KEPULAUAN RIAU",
}

FITUR_DASAR = [
    "ntp_lag_1", "ntp_lag_2", "ntp_lag_3", "ntp_lag_6", "ntp_lag_12",
    "rolling3", "rolling6", "selisih_1", "selisih_12",
    "bulan_sin", "bulan_cos",
]
FITUR_KONTEKS = ["it_lag_0", "ib_lag_0", "ntup_lag_0"]
WARNA_CLUSTER = ["#f59e0b", "#10b981", "#3b82f6", "#ef4444", "#8b5cf6", "#14b8a6"]


def charto_tanggal(tahun: pd.Series, bulan: pd.Series) -> pd.Series:
    """Ubah kolom tahun + nama bulan menjadi timestamp awal bulan."""
    no = bulan.map(BULAN)
    return pd.to_datetime(
        {"year": tahun.astype(int), "month": no.astype(int), "day": 1}
    )


def muat_data_nasional() -> pd.DataFrame:
    """Pivot data nasional bulanan menjadi satu baris per bulan."""
    df = pd.read_csv(DATA / "ntp_nasional_bulanan.csv")
    df = df[df["bulan"] != "Rata-rata"].copy()
    df["indikator"] = df["indikator"].map(INDIKATOR)
    df = df.dropna(subset=["indikator"])
    df["tanggal"] = charto_tanggal(df["tahun"], df["bulan"])
    wide = df.pivot_table(
        index="tanggal", columns="indikator", values="nilai", aggfunc="last"
    ).sort_index()
    wide = wide.dropna(subset=["NTP"]).reset_index()
    return wide


def muat_data_provinsi() -> pd.DataFrame:
    """Muat data NTP provinsi bulanan Kementan (2020-2025)."""
    df = pd.read_csv(DATA / "ntp_prov_bulanan.csv")
    df = df[df["bulan"] != "Rata-rata"].copy()
    df["tanggal"] = charto_tanggal(df["tahun"], df["bulan"])
    df = df.dropna(subset=["NTP"]).sort_values(["provinsi", "tanggal"])
    return df.reset_index(drop=True)


def tambah_fitur(df: pd.DataFrame) -> pd.DataFrame:
    """Tambah fitur lag, rolling, dan musiman untuk satu deret waktu."""
    out = df.sort_values("tanggal").copy()
    for lag in (1, 2, 3, 6, 12):
        out[f"ntp_lag_{lag}"] = out["NTP"].shift(lag)
    out["rolling3"] = out["NTP"].shift(1).rolling(3, min_periods=3).mean()
    out["rolling6"] = out["NTP"].shift(1).rolling(6, min_periods=6).mean()
    out["selisih_1"] = out["NTP"].diff(1)
    out["selisih_12"] = out["NTP"].diff(12)
    out["bulan_sin"] = np.sin(2 * np.pi * out["tanggal"].dt.month / 12)
    out["bulan_cos"] = np.cos(2 * np.pi * out["tanggal"].dt.month / 12)
    out["it_lag_0"] = out.get("IT", np.nan)
    out["ib_lag_0"] = out.get("IB", np.nan)
    out["ntup_lag_0"] = out.get("NTUP", np.nan)
    return out


def bangun_tabel_fitur(nasional: pd.DataFrame, provinsi: pd.DataFrame):
    """Buat feature table nasional dan provinsi beserta daftar kolom one-hot."""
    nas = tambah_fitur(nasional)
    daftar_prov = sorted(provinsi["provinsi"].unique().tolist())

    potongan = []
    for _, grup in provinsi.groupby("provinsi", sort=False):
        potongan.append(tambah_fitur(grup))
    prov = pd.concat(potongan, ignore_index=True)

    # One-hot provinsi dengan urutan kolom yang stabil.
    kolom_prov = [f"prov_{n}" for n in daftar_prov]
    dummy = pd.get_dummies(prov["provinsi"], prefix="prov").reindex(
        columns=kolom_prov, fill_value=0
    )
    prov = pd.concat([prov.reset_index(drop=True), dummy.astype(int)], axis=1)

    return nas, prov, daftar_prov, kolom_prov


def siap_latih(df: pd.DataFrame, fitur: list[str], dengan_target: bool = True):
    """Buang baris dengan fitur/target kosong, lalu kembalikan X dan y."""
    if dengan_target:
        df = df.copy()
        df["target_nilai"] = df["NTP"].shift(-1)
        df = df.dropna(subset=fitur + ["target_nilai"]).reset_index(drop=True)
        return df[fitur], df["target_nilai"], df
    bersih = df.dropna(subset=fitur).reset_index(drop=True)
    return bersih[fitur], None, bersih


def metrik_regresi(y_true, y_pred, y_base) -> dict:
    err = np.asarray(y_true, dtype=float) - np.asarray(y_pred, dtype=float)
    return {
        "mae": round(float(mean_absolute_error(y_true, y_pred)), 3),
        "rmse": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 3),
        "mape": round(float(np.mean(np.abs(err / np.asarray(y_true, dtype=float))) * 100), 3),
        "baseline_mae": round(float(mean_absolute_error(y_true, y_base)), 3),
        "residual_std": round(float(np.std(err, ddof=1) if len(err) > 1 else 0.0), 3),
    }


def metrik_klasifikasi(y_true, y_pred, baseline: int) -> dict:
    labels = ["Turun", "Naik"]
    cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
    return {
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 3),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 3),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 3),
        "f1": round(float(f1_score(y_true, y_pred, zero_division=0)), 3),
        "baseline_accuracy": round(float(accuracy_score(y_true, [baseline] * len(y_true))), 3),
        "confusion_matrix": cm.tolist(),
        "labels": labels,
    }


def latih_regresi(df: pd.DataFrame, fitur: list[str], ambang_tanggal: pd.Timestamp):
    """Latih model prediksi NTP dengan split waktu (bukan acak)."""
    X, y, lengkap = siap_latih(df, fitur)
    latih = lengkap["tanggal"] < ambang_tanggal
    uji = ~latih
    model = RandomForestRegressor(
        n_estimators=300, min_samples_leaf=2, random_state=42, n_jobs=-1
    )
    model.fit(X[latih], y[latih])
    pred = model.predict(X[uji])

    # Baseline seasonal naive: nilai bulan yang sama tahun lalu.
    indeks = lengkap.index[uji]
    baseline = []
    for idx in indeks:
        if idx - 12 in lengkap.index:
            baseline.append(lengkap.loc[idx - 12, "NTP"])
        else:
            baseline.append(lengkap.loc[idx, "NTP"])
    metrik = metrik_regresi(y[uji], pred, baseline)

    # Setelah dievaluasi, latih ulang pada seluruh data agar model final
    # mengenal periode terbaru sebelum dipakai forecast.
    model.fit(X, y)
    return model, metrik, len(X[latih]), len(X[uji])


def latih_klasifikasi(df: pd.DataFrame, fitur: list[str], ambang_tanggal: pd.Timestamp):
    """Latih model arah Naik/Turun dengan split waktu."""
    X, _, lengkap = siap_latih(df, fitur)
    y = (lengkap["target_nilai"] > lengkap["NTP"]).astype(int)
    latih = lengkap["tanggal"] < ambang_tanggal
    uji = ~latih
    baseline = int(y[latih].value_counts().idxmax())

    model = RandomForestClassifier(
        n_estimators=300,
        min_samples_leaf=3,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X[latih], y[latih])
    pred = model.predict(X[uji])
    metrik = metrik_klasifikasi(y[uji], pred, baseline)

    # Model final dilatih ulang pada seluruh data setelah evaluasi waktu.
    model.fit(X, y)
    penting = sorted(
        [{"fitur": f, "nilai": round(float(v), 4)} for f, v in zip(fitur, model.feature_importances_)],
        key=lambda d: d["nilai"],
        reverse=True,
    )[:10]
    return model, metrik, penting


def latih_clustering(prov: pd.DataFrame, nas: pd.DataFrame, daftar_prov: list[str]):
    """Cluster provinsi berdasarkan profil NTP jangka panjang + data 2026."""
    ringkas = []
    nas_bulanan = nas.set_index("tanggal")["NTP"]

    for nama in daftar_prov:
        g = prov[prov["provinsi"] == nama].sort_values("tanggal")
        if len(g) < 24:
            continue
        x = np.arange(len(g))
        slope = float(np.polyfit(x, g["NTP"].values, 1)[0]) if len(g) > 1 else 0.0
        rata_nas = g["tanggal"].map(nas_bulanan)
        bawah = rata_nas.notna() & (g["NTP"] < rata_nas)
        ringkas.append({
            "provinsi": nama,
            "rata_ntp": float(g["NTP"].mean()),
            "std_ntp": float(g["NTP"].std(ddof=0)),
            "slope": slope,
            "persentase_di_bawah_nasional": float(bawah.mean() * 100),
            "rata_it": float(g["IT"].mean()),
            "rata_ib": float(g["IB"].mean()),
            "rata_ntup": float(g["NTUP"].mean(skipna=True)),
        })

    profil = pd.DataFrame(ringkas)

    # Tambah profil subsektor & inflasi 2026 dari tabel integrasi BPS.
    integrasi = pd.read_csv(DATA / "integrasi_provinsi_2026.csv")
    integrasi = integrasi[integrasi["provinsi"] != "INDONESIA"].copy()
    integrasi["provinsi"] = integrasi["provinsi"].replace(INTEGRASI_MAP)
    integrasi = integrasi.rename(columns={"Inflasi_YoY_pct": "inflasi_2026"})
    subsektor = [c for c in integrasi.columns if c not in ("provinsi", "inflasi_2026")]
    profil = profil.merge(integrasi[["provinsi", "inflasi_2026"] + subsektor], on="provinsi", how="left")

    fitur_cluster = [
        "rata_ntp", "std_ntp", "slope", "persentase_di_bawah_nasional",
        "rata_it", "rata_ib", "rata_ntup", "inflasi_2026",
    ] + subsektor
    profil[fitur_cluster] = profil[fitur_cluster].apply(pd.to_numeric, errors="coerce")
    profil[fitur_cluster] = profil[fitur_cluster].fillna(profil[fitur_cluster].median())

    scaler = StandardScaler()
    X = scaler.fit_transform(profil[fitur_cluster])

    hasil = {}
    for k in (3, 4, 5):
        km = KMeans(n_clusters=k, n_init=20, random_state=42)
        label = km.fit_predict(X)
        hasil[k] = (km, label, silhouette_score(X, label))
    k_terbaik = max(hasil, key=lambda k: hasil[k][2])
    model, label, silhouette = hasil[k_terbaik]
    profil["cluster"] = label

    # Beri nama cluster berdasarkan urutan rata-rata NTP.
    urut = profil.groupby("cluster")["rata_ntp"].mean().sort_values().index.tolist()
    nama_cluster = {
        idx: f"Daya Beli {nama}"
        for idx, nama in zip(urut, ["Rendah", "Menengah", "Tinggi", "Sangat Tinggi"][:k_terbaik])
    }
    if k_terbaik == 3:
        nama_cluster = dict(zip(urut, ["Daya Beli Rendah", "Daya Beli Menengah", "Daya Beli Tinggi"]))

    ringkasan_cluster = []
    peta = []
    for c in sorted(profil["cluster"].unique()):
        anggota = profil[profil["cluster"] == c]
        warna = WARNA_CLUSTER[c % len(WARNA_CLUSTER)]
        ringkasan_cluster.append({
            "cluster": int(c),
            "label": nama_cluster[c],
            "warna": warna,
            "jumlah": int(len(anggota)),
            "rata_ntp": round(float(anggota["rata_ntp"].mean()), 2),
            "rata_std": round(float(anggota["std_ntp"].mean()), 2),
            "provinsi": sorted(anggota["provinsi"].tolist()),
        })

    for _, row in profil.iterrows():
        peta.append({
            "provinsi": row["provinsi"],
            "nama_peta": NAMA_PETA.get(row["provinsi"], row["provinsi"].title()),
            "cluster": int(row["cluster"]),
            "warna": WARNA_CLUSTER[int(row["cluster"]) % len(WARNA_CLUSTER)],
            "rata_ntp": round(float(row["rata_ntp"]), 2),
        })

    return {
        "k": int(k_terbaik),
        "silhouette": round(float(silhouette), 3),
        "fitur": fitur_cluster,
        "clusters": ringkasan_cluster,
        "peta": peta,
    }, model, scaler, profil, fitur_cluster


def simpan_referensi(nasional: pd.DataFrame, provinsi: pd.DataFrame) -> None:
    """Simpan data ringkas yang dipakai endpoint tren & klasifikasi."""
    ref_nas = nasional.copy()
    ref_nas["level"] = "nasional"
    ref_nas["provinsi"] = "INDONESIA"

    ref_prov = provinsi[["provinsi", "tanggal", "NTP", "IT", "IB", "NTUP"]].copy()
    ref_prov["level"] = "provinsi"

    kolom = ["level", "provinsi", "tanggal", "NTP", "IT", "IB", "NTUP"]
    ref = pd.concat([ref_nas[kolom], ref_prov[kolom]], ignore_index=True)
    ref["tanggal"] = pd.to_datetime(ref["tanggal"]).dt.strftime("%Y-%m-%d")
    ref.to_csv(MODELS / "reference_bulanan.csv", index=False)


def main() -> None:
    print("Memuat data resmi...")
    nasional = muat_data_nasional()
    provinsi = muat_data_provinsi()
    nas, prov, daftar_prov, kolom_prov = bangun_tabel_fitur(nasional, provinsi)
    print(f"Data nasional: {len(nas)} bulan | data provinsi: {len(prov)} baris")

    # Fiturnya dibedakan: regresi tidak memakai IT/IB karena forecast recursive.
    fitur_reg_nas = FITUR_DASAR
    fitur_reg_prov = FITUR_DASAR + kolom_prov
    fitur_klas_nas = FITUR_DASAR + FITUR_KONTEKS
    fitur_klas_prov = FITUR_DASAR + FITUR_KONTEKS + kolom_prov

    batas_nas = pd.Timestamp("2025-01-01")
    batas_prov = pd.Timestamp("2025-01-01")

    print("Melatih model prediksi...")
    reg_nas, met_reg_nas, n_latih_nas, n_uji_nas = latih_regresi(nas, fitur_reg_nas, batas_nas)
    reg_prov, met_reg_prov, n_latih_prov, n_uji_prov = latih_regresi(prov, fitur_reg_prov, batas_prov)

    print("Melatih model klasifikasi...")
    klas_nas, met_klas_nas, penting_nas = latih_klasifikasi(nas, fitur_klas_nas, batas_nas)
    klas_prov, met_klas_prov, penting_prov = latih_klasifikasi(prov, fitur_klas_prov, batas_prov)

    print("Melatih clustering...")
    cluster_payload, model_cluster, scaler_cluster, profil, fitur_cluster = latih_clustering(
        prov, nas, daftar_prov
    )

    # Simpan artefak model.
    joblib.dump(reg_nas, MODELS / "rf_regresi_nasional.pkl")
    joblib.dump(reg_prov, MODELS / "rf_regresi_provinsi.pkl")
    joblib.dump(klas_nas, MODELS / "rf_klasifikasi_nasional.pkl")
    joblib.dump(klas_prov, MODELS / "rf_klasifikasi_provinsi.pkl")
    joblib.dump(model_cluster, MODELS / "kmeans.pkl")
    joblib.dump(scaler_cluster, MODELS / "scaler_cluster.pkl")

    integrasi = pd.read_csv(DATA / "integrasi_provinsi_2026.csv")
    subsektor = [
        c.strip() for c in integrasi.columns
        if c not in ("provinsi", "Inflasi_YoY_pct")
    ]

    metadata = {
        "versi": "1.0",
        "sumber": "BPS & Kementerian Pertanian (data resmi, tanpa data sintetis)",
        "provinsi": daftar_prov,
        "subsektor": subsektor,
        "tahun_min": int(min(nasional["tanggal"].dt.year.min(), provinsi["tahun"].min())),
        "tahun_max": int(max(nasional["tanggal"].dt.year.max(), provinsi["tahun"].max())),
        "tanggal_terakhir_nasional": nasional["tanggal"].max().strftime("%Y-%m"),
        "tanggal_terakhir_provinsi": provinsi["tanggal"].max().strftime("%Y-%m"),
        "fitur": {
            "regresi_nasional": fitur_reg_nas,
            "regresi_provinsi": fitur_reg_prov,
            "klasifikasi_nasional": fitur_klas_nas,
            "klasifikasi_provinsi": fitur_klas_prov,
            "cluster": fitur_cluster,
        },
        "metrik": {
            "regresi_nasional": met_reg_nas,
            "regresi_provinsi": met_reg_prov,
            "klasifikasi_nasional": met_klas_nas,
            "klasifikasi_provinsi": met_klas_prov,
        },
        "penting": {
            "nasional": penting_nas,
            "provinsi": penting_prov,
        },
        "jumlah_latih": {
            "regresi_nasional": n_latih_nas,
            "uji_nasional": n_uji_nas,
            "regresi_provinsi": n_latih_prov,
            "uji_provinsi": n_uji_prov,
        },
        "cluster": cluster_payload,
        "keterangan": (
            "Split latih/uji memakai waktu, bukan acak. Baseline regresi adalah "
            "seasonal naive; baseline klasifikasi adalah kelas mayoritas."
        ),
    }
    with open(MODELS / "metadata.json", "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

    profil.to_csv(DATA / "feature_table_ml.csv", index=False)
    simpan_referensi(nasional, provinsi)

    print("Selesai. Artefak tersimpan di:", MODELS)
    print("Ringkasan metrik:")
    print(json.dumps(metadata["metrik"], ensure_ascii=False, indent=2))
    print("Cluster terbaik k =", cluster_payload["k"], "| silhouette =", cluster_payload["silhouette"])


if __name__ == "__main__":
    main()
