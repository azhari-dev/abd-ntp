// Definisi tipe data sesuai kontrak API backend.

export interface Meta {
  provinsi: string[]
  subsektor: string[]
  tahun_min: number
  tahun_max: number
  sumber: string
  keterangan: string
}

export interface Tren {
  level: 'nasional' | 'provinsi'
  provinsi: string | null
  labels: string[]
  ntp: number[]
  it: number[]
  ib: number[]
  ntup: number[]
}

export interface ClusterInfo {
  cluster: number
  label: string
  warna: string
  jumlah: number
  rata_ntp: number
  provinsi: string[]
}

export interface PetaCluster {
  provinsi: string
  nama_peta: string
  cluster: number
  warna: string
  rata_ntp: number
}

export interface Clustering {
  k: number
  silhouette: number
  fitur: string[]
  clusters: ClusterInfo[]
  peta: PetaCluster[]
}

export interface Forecast {
  level: 'nasional' | 'provinsi'
  provinsi: string | null
  horizon: number
  labels: string[]
  history: { labels: string[]; ntp: number[] }
  forecast: number[]
  lower: number[]
  upper: number[]
  metrik: {
    mae: number
    rmse: number
    mape: number
    baseline_mae: number
  }
  keterangan: string
}

export interface Klasifikasi {
  level: 'nasional' | 'provinsi'
  provinsi: string | null
  bulan: string
  label: string
  probabilitas: Record<string, number>
  metrik: {
    accuracy: number
    precision: number
    recall: number
    f1: number
    baseline_accuracy: number
  }
  confusion_matrix: number[][]
  feature_importance: { fitur: string; nilai: number }[]
  keterangan: string
}

export interface BenchmarkHasil {
  detik_per_run: number[]
  rata_rata_detik: number
  median_detik: number
  min_detik: number
  maks_detik: number
  startup_session_detik?: number
  hasil: Record<string, unknown>
}

export interface Benchmark {
  nama: string
  mode: string
  ulang: number
  lingkungan: { python: string; platform: string; mesin: string }
  dataset: { nasional_csv: string; provinsi_csv: string; baris_nasional: number; baris_provinsi: number }
  operasi: string[]
  pandas: BenchmarkHasil
  spark: BenchmarkHasil | null
  spark_info: { tersedia: boolean; versi?: string; java_home?: string | null; error?: string; catatan?: string }
  perbandingan: {
    pandas_median_detik?: number
    spark_median_detik?: number
    spark_startup_detik?: number
    rasio_spark_vs_pandas?: number | null
    pemenang_median?: string
  }
  interpretasi: string[]
}

// Properti GeoJSON provinsi hasil salinan dari aset dashboard lama.
export interface PropsProvinsi {
  id?: string | number
  KODE_PROV?: string | number
  PROVINSI?: string
}

export interface FiturProvinsi {
  type: 'Feature'
  properties: PropsProvinsi | null
  geometry: unknown
}
