"""Endpoint metadata dan data tren."""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from .. import state

router = APIRouter(tags=["data"])


@router.get("/meta")
def meta() -> dict:
    """Kumpulan metadata yang dipakai dropdown dan halaman ringkasan."""
    return {
        "provinsi": state.daftar_provinsi(),
        "subsektor": state.METADATA["subsektor"],
        "tahun_min": state.METADATA["tahun_min"],
        "tahun_max": state.METADATA["tahun_max"],
        "sumber": state.METADATA["sumber"],
        "keterangan": state.METADATA["keterangan"],
        "tanggal_terakhir_nasional": state.METADATA["tanggal_terakhir_nasional"],
        "tanggal_terakhir_provinsi": state.METADATA["tanggal_terakhir_provinsi"],
    }


@router.get("/tren")
def tren(
    level: Literal["nasional", "provinsi"] = "nasional",
    provinsi: str | None = Query(default=None),
) -> dict:
    """Deret NTP, IT, IB, dan NTUP sesuai filter level wilayah."""
    if level == "provinsi" and not state.valid_provinsi(provinsi):
        raise HTTPException(status_code=400, detail="Provinsi tidak dikenali")

    df = state.ambil_deret(level, provinsi)
    if df.empty:
        raise HTTPException(status_code=404, detail="Data tidak ditemukan")

    return {
        "level": level,
        "provinsi": provinsi if level == "provinsi" else None,
        "labels": df["tanggal"].dt.strftime("%Y-%m").tolist(),
        "ntp": [state.bersihkan_nilai(x) for x in df["NTP"]],
        "it": [state.bersihkan_nilai(x) for x in df["IT"]],
        "ib": [state.bersihkan_nilai(x) for x in df["IB"]],
        "ntup": [state.bersihkan_nilai(x) for x in df["NTUP"]],
    }
