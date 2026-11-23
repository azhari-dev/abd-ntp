"""Endpoint prediksi NTP dengan model regresi recursive."""

from __future__ import annotations

from typing import Literal

import pandas as pd
from fastapi import APIRouter, HTTPException, Query

from .. import state

router = APIRouter(prefix="/forecast", tags=["prediksi"])


@router.get("")
def forecast(
    level: Literal["nasional", "provinsi"] = "nasional",
    provinsi: str | None = Query(default=None),
    horizon: int = Query(default=6, ge=1, le=12),
) -> dict:
    """Prediksi beberapa bulan ke depan berdasarkan deret historis."""
    if level == "provinsi" and not state.valid_provinsi(provinsi):
        raise HTTPException(status_code=400, detail="Provinsi tidak dikenali")

    df = state.ambil_deret(level, provinsi).dropna(subset=["NTP"])
    if len(df) < 13:
        raise HTTPException(status_code=422, detail="Data historis kurang dari 13 bulan")

    kunci = "regresi_nasional" if level == "nasional" else "regresi_provinsi"
    model = state.MODELS_MAP[kunci]
    fitur = state.METADATA["fitur"][kunci]
    metrik = state.METADATA["metrik"][kunci]
    residual = float(metrik["residual_std"])

    nilai = df["NTP"].astype(float).tolist()
    tanggal = df["tanggal"].iloc[-1]
    prediksi: list[float] = []
    bawah: list[float] = []
    atas: list[float] = []
    label: list[str] = []

    for _ in range(horizon):
        tanggal = tanggal + pd.offsets.MonthBegin(1)
        baris = state.baris_forecast(
            nilai, tanggal, provinsi if level == "provinsi" else None
        )
        X = pd.DataFrame([baris])[fitur]
        yhat = float(model.predict(X)[0])

        prediksi.append(round(yhat, 2))
        bawah.append(round(yhat - 1.96 * residual, 2))
        atas.append(round(yhat + 1.96 * residual, 2))
        label.append(tanggal.strftime("%Y-%m"))
        nilai.append(yhat)

    histori = df.tail(36)
    if metrik["mae"] < metrik["baseline_mae"]:
        keterangan = (
            "Model Random Forest mengungguli baseline seasonal naive pada uji waktu. "
            "Rentang prediksi menggunakan 1,96 × residual standar."
        )
    else:
        keterangan = (
            "Model belum mengungguli baseline seasonal naive pada periode uji. "
            "Prediksi tetap ditampilkan sebagai perbandingan, bukan rekomendasi."
        )

    return {
        "level": level,
        "provinsi": provinsi if level == "provinsi" else None,
        "horizon": horizon,
        "labels": label,
        "history": {
            "labels": histori["tanggal"].dt.strftime("%Y-%m").tolist(),
            "ntp": [round(float(x), 2) for x in histori["NTP"]],
        },
        "forecast": prediksi,
        "lower": bawah,
        "upper": atas,
        "metrik": metrik,
        "keterangan": keterangan,
    }
