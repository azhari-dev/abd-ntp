"""Muat metadata, data referensi, dan model saat aplikasi pertama kali dijalankan."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

BASE = Path(__file__).resolve().parents[2]
MODELS = BASE / "backend" / "models"

with open(MODELS / "metadata.json", encoding="utf-8") as f:
    METADATA = json.load(f)

REFERENCE = pd.read_csv(MODELS / "reference_bulanan.csv")
REFERENCE["tanggal"] = pd.to_datetime(REFERENCE["tanggal"])
REFERENCE = REFERENCE.sort_values(["level", "provinsi", "tanggal"]).reset_index(drop=True)

MODELS_MAP = {
    "regresi_nasional": joblib.load(MODELS / "rf_regresi_nasional.pkl"),
    "regresi_provinsi": joblib.load(MODELS / "rf_regresi_provinsi.pkl"),
    "klasifikasi_nasional": joblib.load(MODELS / "rf_klasifikasi_nasional.pkl"),
    "klasifikasi_provinsi": joblib.load(MODELS / "rf_klasifikasi_provinsi.pkl"),
}

BULAN_SIN_COS = lambda tanggal: {
    "bulan_sin": float(np.sin(2 * np.pi * tanggal.month / 12)),
    "bulan_cos": float(np.cos(2 * np.pi * tanggal.month / 12)),
}


def daftar_provinsi() -> list[str]:
    return METADATA["provinsi"]


def valid_provinsi(nama: str | None) -> bool:
    return nama in daftar_provinsi() if nama else False


def ambil_deret(level: str, provinsi: str | None = None) -> pd.DataFrame:
    """Ambil deret bulanan nasional atau salah satu provinsi."""
    if level == "nasional":
        return REFERENCE[REFERENCE["level"] == "nasional"].copy()
    return REFERENCE[
        (REFERENCE["level"] == "provinsi") & (REFERENCE["provinsi"] == provinsi)
    ].copy()


def bersihkan_nilai(x):
    """Ubah NaN menjadi None agar JSON valid."""
    if isinstance(x, (float, np.floating)) and np.isnan(x):
        return None
    return x.item() if isinstance(x, np.generic) else x


def tambah_fitur(df: pd.DataFrame) -> pd.DataFrame:
    """Fitur lag/rolling/musiman yang identik dengan saat pelatihan."""
    out = df.sort_values("tanggal").copy()
    for lag in (1, 2, 3, 6, 12):
        out[f"ntp_lag_{lag}"] = out["NTP"].shift(lag)
    out["rolling3"] = out["NTP"].shift(1).rolling(3, min_periods=3).mean()
    out["rolling6"] = out["NTP"].shift(1).rolling(6, min_periods=6).mean()
    out["selisih_1"] = out["NTP"].diff(1)
    out["selisih_12"] = out["NTP"].diff(12)
    bulan = out["tanggal"].dt.month
    out["bulan_sin"] = np.sin(2 * np.pi * bulan / 12)
    out["bulan_cos"] = np.cos(2 * np.pi * bulan / 12)
    out["it_lag_0"] = out["IT"]
    out["ib_lag_0"] = out["IB"]
    out["ntup_lag_0"] = out["NTUP"]
    return out


def kolom_provinsi() -> list[str]:
    return [
        k for k in METADATA["fitur"]["regresi_provinsi"] if k.startswith("prov_")
    ]


def baris_forecast(
    nilai: list[float], tanggal: pd.Timestamp, provinsi: str | None
) -> dict:
    """Bangun satu baris fitur untuk langkah forecast recursive."""
    s = pd.Series(nilai, dtype=float)
    baris = {
        "ntp_lag_1": s.iloc[-1],
        "ntp_lag_2": s.iloc[-2],
        "ntp_lag_3": s.iloc[-3],
        "ntp_lag_6": s.iloc[-6],
        "ntp_lag_12": s.iloc[-13],
        "rolling3": s.iloc[-4:-1].mean(),
        "rolling6": s.iloc[-7:-1].mean(),
        "selisih_1": s.iloc[-1] - s.iloc[-2],
        "selisih_12": s.iloc[-1] - s.iloc[-13],
    }
    baris.update(BULAN_SIN_COS(tanggal))
    if provinsi:
        for k in kolom_provinsi():
            baris[k] = 0
        baris[f"prov_{provinsi}"] = 1
    return baris
