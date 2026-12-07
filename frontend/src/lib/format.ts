// Format angka satu desimal untuk tampilan metrik dan indeks.
export function angka(nilai: number | null | undefined, desimal = 2): string {
  if (nilai === null || nilai === undefined || !Number.isFinite(nilai)) return '—'
  return nilai.toLocaleString('id-ID', {
    minimumFractionDigits: desimal,
    maximumFractionDigits: desimal,
  })
}

// Ubah persentase desimal (0,68) menjadi teks "68%".
export function persen(nilai: number | null | undefined, desimal = 0): string {
  if (nilai === null || nilai === undefined || !Number.isFinite(nilai)) return '—'
  return `${angka(nilai * 100, desimal)}%`
}

// Label "2026-09" menjadi "Sep 2026".
export function labelBulan(label: string): string {
  const [tahun, bulan] = label.split('-')
  const nama = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
  const indeks = Number(bulan) - 1
  return indeks >= 0 && indeks < 12 ? `${nama[indeks]} ${tahun}` : label
}

// Normalisasi nama provinsi untuk pencocokan dengan GeoJSON.
export function kunciProvinsi(nama: string): string {
  return nama
    .toLowerCase()
    .trim()
    .replace(/^provinsi\s+/, '')
    .replace(/\./g, '')
    .replace(/\s+/g, ' ')
}
