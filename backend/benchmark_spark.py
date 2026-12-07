"""Benchmark apple-to-apple: pandas vs Apache Spark (PySpark).

Perbandingan ini sengaja memakai operasi ETL/agregasi yang sama pada data NTP
yang sudah ada di projek. Tujuannya edukatif: melihat kapan overhead Spark
lebih besar daripada manfaatnya pada data kecil.
"""

from __future__ import annotations

import json
import os
import platform
import statistics
import time
from pathlib import Path
from typing import Any

import pandas as pd

# Lokasi JDK hasil instalasi otomatis (Windows). Dipakai bila JAVA_HOME belum ada.
_JDK_CANDIDATES = [
    Path(r"C:\Program Files\Eclipse Adoptium\jdk-17.0.21.10002-hotspot"),
    Path(r"C:\Program Files\Eclipse Adoptium"),
]


def _siapkan_java() -> str | None:
    """Pastikan JAVA_HOME menunjuk ke JDK yang valid."""
    java_home = os.environ.get("JAVA_HOME")
    if java_home and (Path(java_home) / "bin" / "java.exe").exists():
        return java_home
    for calon in _JDK_CANDIDATES:
        if (calon / "bin" / "java.exe").exists():
            os.environ["JAVA_HOME"] = str(calon)
            os.environ["PATH"] = str(calon / "bin") + os.pathsep + os.environ.get("PATH", "")
            return str(calon)
        if calon.exists():
            for anak in sorted(calon.glob("jdk*"), reverse=True):
                if (anak / "bin" / "java.exe").exists():
                    os.environ["JAVA_HOME"] = str(anak)
                    os.environ["PATH"] = str(anak / "bin") + os.pathsep + os.environ.get("PATH", "")
                    return str(anak)
    return os.environ.get("JAVA_HOME")


def _baca_data(base: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    data = base / "data" / "processed"
    nasional = pd.read_csv(data / "ntp_nasional_bulanan.csv")
    prov = pd.read_csv(data / "ntp_prov_bulanan.csv")
    return nasional, prov


INDIKATOR_NTP = {"3. Nilai Tukar Petani", "NTP", "Nilai Tukar Petani"}
BULAN_ID = {
    "Januari": 1, "Februari": 2, "Maret": 3, "April": 4, "Mei": 5, "Juni": 6,
    "Juli": 7, "Agustus": 8, "September": 9, "Oktober": 10, "November": 11, "Desember": 12,
    "January": 1, "February": 2, "March": 3, "May": 5, "June": 6,
    "July": 7, "August": 8, "October": 10, "December": 12,
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "Jun": 6, "Jul": 7,
    "Agu": 8, "Aug": 8, "Sep": 9, "Oct": 10, "Okt": 10, "Nov": 11, "Des": 12,
}


def _kolom_tanggal_pandas(df: pd.DataFrame) -> pd.Series:
    """Bangun kolom tanggal dari kolom tahun + bulan (angka/nama Indonesia)."""
    bulan = df["bulan"]
    if bulan.dtype == object:
        num = bulan.map(BULAN_ID)
        num = pd.to_numeric(num, errors="coerce").fillna(pd.to_numeric(bulan, errors="coerce"))
    else:
        num = pd.to_numeric(bulan, errors="coerce")
    return pd.to_datetime(
        {"year": pd.to_numeric(df["tahun"], errors="coerce"), "month": num, "day": 1},
        errors="coerce",
    )


def _pipeline_pandas(nasional: pd.DataFrame, prov: pd.DataFrame) -> dict[str, Any]:
    """Operasi ETL/agregasi/fitur dengan pandas."""
    n = nasional.copy()
    # Format nasional bersifat long: kolom indikator + nilai.
    if "indikator" in n.columns and "nilai" in n.columns:
        n = n[n["indikator"].isin(INDIKATOR_NTP)].rename(columns={"nilai": "NTP"})
    n["tanggal"] = _kolom_tanggal_pandas(n)
    n = n.dropna(subset=["tanggal", "NTP"]).sort_values("tanggal")
    n["lag_1"] = n["NTP"].shift(1)
    n["rolling_3"] = n["NTP"].rolling(3).mean()
    n["yoy"] = n["NTP"] - n["NTP"].shift(12)
    ringkas_n = n.groupby("tahun", as_index=False).agg(
        ntp_rata=("NTP", "mean"),
        ntp_std=("NTP", "std"),
        n=("NTP", "size"),
    )

    p = prov.copy()
    p["tanggal"] = _kolom_tanggal_pandas(p)
    p = p.dropna(subset=["tanggal", "NTP"])
    ringkas_p = p.groupby(["provinsi", "tahun"], as_index=False).agg(
        ntp_rata=("NTP", "mean"),
        ntp_min=("NTP", "min"),
        ntp_max=("NTP", "max"),
        n=("NTP", "size"),
    )
    gabung = ringkas_p.merge(
        ringkas_n[["tahun", "ntp_rata"]], on="tahun", suffixes=("", "_nasional")
    )
    gabung["di_bawah_nasional"] = gabung["ntp_rata"] < gabung["ntp_rata_nasional"]
    skor = gabung.groupby("provinsi", as_index=False).agg(
        rata=("ntp_rata", "mean"),
        persen_di_bawah=("di_bawah_nasional", "mean"),
        periode=("n", "sum"),
    )
    return {
        "baris_nasional": int(len(n)),
        "baris_provinsi": int(len(p)),
        "grup_provinsi_tahun": int(len(ringkas_p)),
        "provinsi_unik": int(skor["provinsi"].nunique()),
        "contoh_teratas": skor.sort_values("rata", ascending=False)
        .head(3)[["provinsi", "rata"]]
        .round(3)
        .to_dict(orient="records"),
    }


def _kolom_tanggal_spark(df: Any, F: Any) -> Any:
    """Bangun kolom tanggal dari tahun + bulan (angka/nama Indonesia)."""
    mapping = F.create_map(*[F.lit(x) for kv in BULAN_ID.items() for x in kv])
    bulan_str = F.col("bulan").cast("string")
    bulan_num = F.coalesce(mapping[bulan_str], bulan_str.cast("int"))
    return F.to_date(F.concat_ws("-", F.col("tahun").cast("int"), bulan_num, F.lit(1)))


def _pipeline_spark(spark: Any, nasional_path: str, prov_path: str) -> dict[str, Any]:
    """Operasi ETL/agregasi/fitur yang setara dengan PySpark DataFrame."""
    from pyspark.sql import functions as F
    from pyspark.sql.window import Window

    n = spark.read.csv(nasional_path, header=True, inferSchema=True)
    if "indikator" in n.columns and "nilai" in n.columns:
        n = n.filter(F.col("indikator").isin(list(INDIKATOR_NTP))).withColumnRenamed("nilai", "NTP")
    n = n.withColumn("tanggal", _kolom_tanggal_spark(n, F))
    n = n.dropna(subset=["tanggal", "NTP"]).orderBy("tanggal")
    w = Window.orderBy("tanggal")
    n = n.withColumn("lag_1", F.lag("NTP", 1).over(w))
    n = n.withColumn("rolling_3", F.avg("NTP").over(w.rowsBetween(-2, 0)))
    n = n.withColumn("yoy", F.col("NTP") - F.lag("NTP", 12).over(w))
    ringkas_n = n.groupBy("tahun").agg(
        F.avg("NTP").alias("ntp_rata"),
        F.stddev("NTP").alias("ntp_std"),
        F.count("NTP").alias("n"),
    )

    p = spark.read.csv(prov_path, header=True, inferSchema=True)
    p = p.withColumn("tanggal", _kolom_tanggal_spark(p, F))
    p = p.dropna(subset=["tanggal", "NTP"])
    ringkas_p = p.groupBy("provinsi", "tahun").agg(
        F.avg("NTP").alias("ntp_rata"),
        F.min("NTP").alias("ntp_min"),
        F.max("NTP").alias("ntp_max"),
        F.count("NTP").alias("n"),
    )
    gabung = ringkas_p.join(
        ringkas_n.select("tahun", F.col("ntp_rata").alias("ntp_rata_nasional")),
        on="tahun",
        how="inner",
    )
    gabung = gabung.withColumn(
        "di_bawah_nasional", (F.col("ntp_rata") < F.col("ntp_rata_nasional")).cast("int")
    )
    skor = gabung.groupBy("provinsi").agg(
        F.avg("ntp_rata").alias("rata"),
        F.avg("di_bawah_nasional").alias("persen_di_bawah"),
        F.sum("n").alias("periode"),
    )
    contoh = [row.asDict() for row in skor.orderBy(F.desc("rata")).limit(3).collect()]
    for baris in contoh:
        baris["rata"] = round(float(baris["rata"]), 3)
    return {
        "baris_nasional": int(n.count()),
        "baris_provinsi": int(p.count()),
        "grup_provinsi_tahun": int(ringkas_p.count()),
        "provinsi_unik": int(skor.count()),
        "contoh_teratas": contoh,
    }


def _ukur(fn, ulang: int) -> dict[str, Any]:
    durasi: list[float] = []
    hasil: dict[str, Any] = {}
    for _ in range(ulang):
        t0 = time.perf_counter()
        hasil = fn()
        durasi.append(time.perf_counter() - t0)
    return {
        "detik_per_run": [round(d, 6) for d in durasi],
        "rata_rata_detik": round(statistics.mean(durasi), 6),
        "median_detik": round(statistics.median(durasi), 6),
        "min_detik": round(min(durasi), 6),
        "maks_detik": round(max(durasi), 6),
        "hasil": hasil,
    }


def jalankan_benchmark(base: Path, ulang: int = 3) -> dict[str, Any]:
    """Jalankan benchmark pandas vs Spark dan kembalikan ringkasan JSON-able."""
    base = Path(base)
    ulang = max(1, min(int(ulang), 10))
    nasional, prov = _baca_data(base)
    data_dir = base / "data" / "processed"
    nas_path = str(data_dir / "ntp_nasional_bulanan.csv")
    prov_path = str(data_dir / "ntp_prov_bulanan.csv")

    hasil_pandas = _ukur(lambda: _pipeline_pandas(nasional, prov), ulang)

    spark_info: dict[str, Any] = {"tersedia": False}
    hasil_spark: dict[str, Any] | None = None
    java_home = _siapkan_java()
    try:
        from pyspark.sql import SparkSession

        t0 = time.perf_counter()
        spark = (
            SparkSession.builder.master("local[*]")
            .appName("AGRIVISTA-Benchmark")
            .config("spark.ui.showConsoleProgress", "false")
            .config("spark.sql.session.timeZone", "UTC")
            .getOrCreate()
        )
        spark.sparkContext.setLogLevel("ERROR")
        startup = time.perf_counter() - t0
        try:
            hasil_spark = _ukur(lambda: _pipeline_spark(spark, nas_path, prov_path), ulang)
            hasil_spark["startup_session_detik"] = round(startup, 6)
        finally:
            spark.stop()
        spark_info = {"tersedia": True, "versi": spark.version, "java_home": java_home}
    except Exception as e:  # sengaja ditangkap agar API tetap informatif
        spark_info = {
            "tersedia": False,
            "java_home": java_home,
            "error": str(e),
            "catatan": "PySpark/Java belum siap. Pasang JDK 17 dan pyspark, lalu set JAVA_HOME.",
        }

    perbandingan: dict[str, Any] = {}
    if hasil_spark:
        rasio = (
            hasil_spark["median_detik"] / hasil_pandas["median_detik"]
            if hasil_pandas["median_detik"]
            else None
        )
        perbandingan = {
            "pandas_median_detik": hasil_pandas["median_detik"],
            "spark_median_detik": hasil_spark["median_detik"],
            "spark_startup_detik": hasil_spark["startup_session_detik"],
            "rasio_spark_vs_pandas": round(rasio, 4) if rasio else None,
            "pemenang_median": "pandas"
            if hasil_pandas["median_detik"] <= hasil_spark["median_detik"]
            else "spark",
        }

    return {
        "nama": "Benchmark ETL/agregasi NTP: pandas vs Apache Spark",
        "mode": "apple-to-apple (operasi setara pada dataset yang sama)",
        "ulang": ulang,
        "lingkungan": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "mesin": platform.processor() or platform.machine(),
        },
        "dataset": {
            "nasional_csv": "data/processed/ntp_nasional_bulanan.csv",
            "provinsi_csv": "data/processed/ntp_prov_bulanan.csv",
            "baris_nasional": int(len(nasional)),
            "baris_provinsi": int(len(prov)),
        },
        "operasi": [
            "Baca CSV",
            "Parsing tanggal",
            "Filter nilai NTP valid",
            "Agregasi per tahun/provinsi (mean, min, max, std, count)",
            "Join ringkasan provinsi dengan rata-rata nasional",
            "Hitung fitur lag/rolling/yoy (nasional)",
            "Hitung peringkat provinsi",
        ],
        "pandas": hasil_pandas,
        "spark": hasil_spark,
        "spark_info": spark_info,
        "perbandingan": perbandingan,
        "interpretasi": [
            "Pada data kecil (ribuan baris), pandas biasanya lebih cepat karena Spark punya overhead startup session/JVM dan perencanaan query.",
            "Spark menjadi lebih relevan saat data jauh lebih besar (jutaan baris), banyak file/partisi, atau diproses di cluster terdistribusi.",
            "Benchmark ini membandingkan operasi ETL/agregasi yang setara, bukan training model scikit-learn.",
        ],
    }


def simpan_hasil(base: Path, ulang: int = 3) -> Path:
    hasil = jalankan_benchmark(base, ulang=ulang)
    target = Path(base) / "output" / "benchmark_spark.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(hasil, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    path = simpan_hasil(root, ulang=3)
    print(f"Hasil benchmark disimpan: {path}")
