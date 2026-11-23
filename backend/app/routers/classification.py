"""Endpoint klasifikasi arah NTP (Naik / Turun)."""

from __future__ import annotations

from datetime import datetime

import pandas as pd
from fastapi import APIRouter, HTTPException

from .. import state
from ..schemas import KlasifikasiRequest

router = APIRouter(prefix="/classify", tags=["klasifikasi"])


@router.post("")
def classify(request: KlasifikasiRequest) -> dict:
    """Prediksi apakah NTP bulan berikutnya naik atau turun."""
    level = request.level
    provinsi = request.provinsi
    if level == "provinsi" and not state.valid_provinsi(provinsi):
        raise HTTPException(status_code=400, detail="Provinsi tidak dikenali")

    df = state.ambil_deret(level, provinsi).dropna(subset=["NTP"])
    if df.empty:
        raise HTTPException(status_code=404, detail="Data tidak ditemukan")

    if request.bulan:
        try:
            tanggal_acuan = pd.to_datetime(f"{request.bulan}-01")
        except (ValueError, TypeError):
            raise HTTPException(status_code=400, detail="Format bulan harus YYYY-MM")
        df = df[df["tanggal"] <= tanggal_acuan]
        if df.empty:
            raise HTTPException(status_code=404, detail="Bulan acuan tidak tersedia")
    else:
        tanggal_acuan = df["tanggal"].iloc[-1]

    fitur_df = state.tambah_fitur(df)
    baris = fitur_df.iloc[-1].copy()

    if level == "provinsi":
        for k in state.kolom_provinsi():
            baris[k] = 0
        baris[f"prov_{provinsi}"] = 1

    kunci = "klasifikasi_nasional" if level == "nasional" else "klasifikasi_provinsi"
    model = state.MODELS_MAP[kunci]
    fitur = state.METADATA["fitur"][kunci]
    metrik = state.METADATA["metrik"][kunci]

    if baris[fitur].isna().any():
        raise HTTPException(status_code=422, detail="Fitur belum lengkap pada bulan acuan ini")

    X = pd.DataFrame([baris])[fitur]
    probabilitas_model = model.predict_proba(X)[0]
    kelas = list(model.classes_)
    prob_turun = float(probabilitas_model[kelas.index(0)])
    prob_naik = float(probabilitas_model[kelas.index(1)])
    label = "Naik" if prob_naik >= prob_turun else "Turun"

    if metrik["accuracy"] <= metrik["baseline_accuracy"]:
        keterangan = (
            "Pada uji waktu, model belum mengungguli baseline kelas mayoritas. "
            "Probabilitas di bawah hanya indikator, bukan rekomendasi keputusan."
        )
    else:
        keterangan = (
            "Model mengungguli baseline kelas mayoritas pada uji waktu. "
            "Probabilitas tetap perlu dibaca bersama dinamika harga pertanian."
        )

    return {
        "level": level,
        "provinsi": provinsi if level == "provinsi" else None,
        "bulan": tanggal_acuan.strftime("%Y-%m"),
        "label": label,
        "probabilitas": {"Naik": round(prob_naik, 3), "Turun": round(prob_turun, 3)},
        "metrik": metrik,
        "confusion_matrix": metrik["confusion_matrix"],
        "feature_importance": state.METADATA["penting"]["nasional" if level == "nasional" else "provinsi"],
        "keterangan": keterangan,
    }
