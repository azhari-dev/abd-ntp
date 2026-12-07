import axios from 'axios'
import type { Benchmark, Clustering, Forecast, Klasifikasi, Meta, Tren } from '../types'

// Instance HTTP terpusat. Semua alamat endpoint relatif terhadap "/api".
export const api = axios.create({
  baseURL: '/api',
  timeout: 20000,
  headers: { Accept: 'application/json' },
})

// Ubah kesalahan axios menjadi pesan yang ramah untuk pengguna.
export function pesanError(err: unknown): string {
  if (axios.isAxiosError(err)) {
    if (!err.response) {
      return 'Backend belum tersedia. Pastikan server API berjalan di http://localhost:8000.'
    }
    const data = err.response.data as { detail?: unknown; message?: string } | undefined
    const detail = typeof data?.detail === 'string' ? data.detail : data?.message
    return detail ? `Permintaan gagal: ${detail}` : `Permintaan gagal (HTTP ${err.response.status}).`
  }
  return 'Terjadi kesalahan yang tidak terduga saat memuat data.'
}

// Ambil metadata (daftar provinsi, subsektor, dan rentang tahun).
export function getMeta(): Promise<Meta> {
  return api.get<Meta>('/meta').then((res) => res.data)
}

// Ambil deret waktu NTP/IT/IB/NTUP.
export function getTren(level: 'nasional' | 'provinsi', provinsi?: string, subsektor?: string): Promise<Tren> {
  const params: Record<string, string> = { level }
  if (level === 'provinsi' && provinsi) params.provinsi = provinsi
  if (subsektor) params.subsektor = subsektor
  return api.get<Tren>('/tren', { params }).then((res) => res.data)
}

// Ambil hasil clustering beserta warna peta.
export function getClusters(): Promise<Clustering> {
  return api.get<Clustering>('/clusters').then((res) => res.data)
}

// Ambil hasil peramalan time series.
export function getForecast(level: 'nasional' | 'provinsi', provinsi: string | undefined, horizon: number): Promise<Forecast> {
  const params: Record<string, string | number> = { level, horizon }
  if (level === 'provinsi' && provinsi) params.provinsi = provinsi
  return api.get<Forecast>('/forecast', { params }).then((res) => res.data)
}

// Klasifikasi arah NTP (Naik/Turun) untuk satu bulan acuan.
export function postClassify(level: 'nasional' | 'provinsi', provinsi: string | undefined, bulan: string): Promise<Klasifikasi> {
  const body: Record<string, string> = { level, bulan }
  if (level === 'provinsi' && provinsi) body.provinsi = provinsi
  return api.post<Klasifikasi>('/classify', body).then((res) => res.data)
}

// GeoJSON dipublic kan oleh Vite, bukan oleh backend.
export function getGeojson(): Promise<unknown> {
  return axios.get<unknown>('/indonesia-38-provinces.geojson', { timeout: 20000 }).then((res) => res.data)
}

export function getBenchmark(ulang = 3): Promise<Benchmark> {
  return api.get<Benchmark>('/benchmark', { params: { ulang }, timeout: 300000 }).then((res) => res.data)
}
