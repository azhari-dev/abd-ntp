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
