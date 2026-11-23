import { useEffect, useState } from 'react'
import { Card, EmptyState, ErrorState, LoadingState, SegmentedControl, SelectField, StatTile } from '../components/ui'
import { useMeta } from '../context/MetaContext'
import { getTren, postClassify } from '../lib/api'
import { angka, persen } from '../lib/format'
import { useApi } from '../lib/useApi'
import type { Klasifikasi, Tren } from '../types'

export function Klasifikasi() {
  const { meta, loading: metaLoading, error: metaError, muatUlang } = useMeta()
  const [level, setLevel] = useState<'nasional' | 'provinsi'>('nasional')
  const [provinsi, setProvinsi] = useState('')
  const [bulan, setBulan] = useState('')

  useEffect(() => {
    if (level === 'provinsi' && !provinsi && meta?.provinsi.length) setProvinsi(meta.provinsi[0])
  }, [level, provinsi, meta])

  // Daftar bulan acuan diambil dari endpoint tren, bukan ditulis manual.
  const hasilTren = useApi<Tren | null>(`tren-klasifikasi-${level}-${provinsi}`, () => {
    if (level === 'provinsi' && !provinsi) return Promise.resolve(null)
    return getTren(level, level === 'provinsi' ? provinsi : undefined)
  })

  useEffect(() => {
    const labels = hasilTren.data?.labels ?? []
    if (!labels.length) return
    if (!bulan || !labels.includes(bulan)) setBulan(labels[labels.length - 1])
  }, [hasilTren.data, bulan])

  const kunci = `klasifikasi-${level}-${provinsi}-${bulan}`
  const hasil = useApi<Klasifikasi | null>(kunci, () => {
    if (!bulan) return Promise.resolve(null)
    return postClassify(level, level === 'provinsi' ? provinsi : undefined, bulan)
  })

  if (metaLoading) return <LoadingState pesan="Memuat metadata provinsi…" />
  if (metaError || !meta) return <ErrorState pesan={metaError ?? 'Metadata tidak tersedia.'} onMuatUlang={muatUlang} />

  const data = hasil.data
  const entriProb = Object.entries(data?.probabilitas ?? {}).sort((a, b) => b[1] - a[1])
  const penting = data?.feature_importance ?? []
  const nilaiMaks = Math.max(1e-9, ...penting.map((item) => Math.abs(item.nilai)))
  const matrix = data?.confusion_matrix ?? []
  const labelBaris = ['Aktual Turun', 'Aktual Naik']
  const labelKolom = ['Prediksi Turun', 'Prediksi Naik']

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-50">Klasifikasi Arah NTP</h2>
        <p className="mt-1 text-sm text-slate-400">
          Model klasifikasi arah pergerakan NTP dari <span className="text-amber-300">/api/classify</span>, lengkap dengan probabilitas dan evaluasi model.
        </p>
      </div>

      <Card judul="Pengaturan klasifikasi">
        <div className="flex flex-wrap items-end gap-4">
          <label className="block">
            <span className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-400">Level</span>
            <SegmentedControl
              nilai={level}
              onChange={(nilai) => {
                setLevel(nilai)
                setProvinsi('')
                setBulan('')
              }}
              opsi={[
                { nilai: 'nasional', label: 'Nasional' },
                { nilai: 'provinsi', label: 'Provinsi' },
              ]}
            />
          </label>
          {level === 'provinsi' && (
            <SelectField
              label="Provinsi"
              nilai={provinsi}
              opsi={meta.provinsi}
              onChange={(nilai) => {
                setProvinsi(nilai)
                setBulan('')
              }}
              placeholder="Pilih provinsi…"
            />
          )}
          <SelectField label="Bulan acuan" nilai={bulan} opsi={hasilTren.data?.labels ?? []} onChange={setBulan} placeholder="Memuat bulan…" />
        </div>
        {hasilTren.error && <p className="mt-3 text-sm text-rose-300">{hasilTren.error}</p>}
      </Card>

      {hasilTren.loading && <LoadingState pesan="Memuat daftar bulan dari /api/tren…" />}
      {hasil.loading && <LoadingState pesan="Menjalankan klasifikasi…" />}
      {hasil.error && <ErrorState pesan={hasil.error} onMuatUlang={hasil.muatUlang} />}
      {!hasil.loading && !hasil.error && !data && (
        <EmptyState pesan="Pilih bulan acuan terlebih dahulu untuk menjalankan klasifikasi." />
      )}

      {data && !hasil.loading && (
        <>
          <section className="grid gap-4 lg:grid-cols-3">
            <Card judul="Hasil prediksi" subjudul={`${data.level === 'nasional' ? 'Nasional' : data.provinsi ?? provinsi} · ${data.bulan}`}>
              <p className="text-sm text-slate-400">Arah pergerakan NTP</p>
              <p
                className={`mt-2 text-4xl font-extrabold ${
                  data.label.toLowerCase().includes('naik') ? 'text-emerald-400' : 'text-rose-400'
                }`}
              >
                {data.label}
              </p>
              <div className="mt-5 space-y-3">
                {entriProb.map(([kelas, nilai]) => (
                  <div key={kelas}>
                    <div className="mb-1 flex justify-between text-xs">
                      <span className="text-slate-300">{kelas}</span>
                      <span className="font-semibold text-slate-100">{persen(nilai, 1)}</span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                      <div
                        className={`h-full rounded-full ${kelas.toLowerCase().includes('naik') ? 'bg-emerald-400' : 'bg-rose-400'}`}
                        style={{ width: `${Math.min(100, Math.max(0, nilai * 100))}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </Card>

            <Card judul="Evaluasi model" subjudul="Dibanding baseline pada data uji" className="lg:col-span-2">
              <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
                <StatTile label="Accuracy" nilai={persen(data.metrik.accuracy, 1)} keterangan={`Baseline ${persen(data.metrik.baseline_accuracy, 1)}`} aksen="amber" />
                <StatTile label="Precision" nilai={persen(data.metrik.precision, 1)} aksen="sky" />
                <StatTile label="Recall" nilai={persen(data.metrik.recall, 1)} aksen="emerald" />
                <StatTile label="F1-score" nilai={persen(data.metrik.f1, 1)} aksen="slate" />
                <StatTile
                  label="Selisih akurasi"
                  nilai={`${(data.metrik.accuracy - data.metrik.baseline_accuracy) * 100 >= 0 ? '+' : ''}${angka((data.metrik.accuracy - data.metrik.baseline_accuracy) * 100, 1)} pp`}
                  keterangan="Terhadap baseline"
                  aksen={data.metrik.accuracy >= data.metrik.baseline_accuracy ? 'emerald' : 'amber'}
                />
              </div>
            </Card>
          </section>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card judul="Confusion matrix" subjudul="Baris = aktual, kolom = prediksi">
              {matrix.length === 0 ? (
                <EmptyState pesan="Confusion matrix tidak tersedia dari API." />
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full min-w-[320px] border-separate border-spacing-1 text-center text-sm">
                    <thead>
                      <tr>
                        <th className="p-2" />
                        {matrix[0].map((_, i) => (
                          <th key={i} className="p-2 text-xs font-semibold text-slate-400">
                            {labelKolom[i] ?? `Prediksi ${i}`}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {matrix.map((baris, i) => (
                        <tr key={i}>
                          <th className="p-2 text-left text-xs font-semibold text-slate-400">{labelBaris[i] ?? `Aktual ${i}`}</th>
                          {baris.map((nilai, j) => (
                            <td
                              key={j}
                              className={`rounded-lg p-4 text-lg font-bold ${
                                i === j ? 'bg-emerald-500/15 text-emerald-300' : 'bg-rose-500/10 text-rose-300'
                              }`}
                            >
                              {nilai}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </Card>

            <Card judul="Feature importance" subjudul="Kontribusi fitur terhadap keputusan model">
              {penting.length === 0 ? (
                <EmptyState pesan="API tidak mengembalikan feature importance." />
              ) : (
                <div className="space-y-3">
                  {penting.map((item) => (
                    <div key={item.fitur}>
                      <div className="mb-1 flex justify-between text-xs">
                        <span className="font-medium text-slate-300">{item.fitur}</span>
                        <span className="text-slate-400">{angka(item.nilai, 3)}</span>
                      </div>
                      <div className="h-2 overflow-hidden rounded-full bg-slate-800">
                        <div
                          className="h-full rounded-full bg-gradient-to-r from-amber-500 to-orange-400"
                          style={{ width: `${(Math.abs(item.nilai) / nilaiMaks) * 100}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          </div>

          {data.keterangan && (
            <p className="rounded-xl border border-slate-800 bg-slate-900/60 p-4 text-sm leading-relaxed text-slate-400">
              {data.keterangan}
            </p>
          )}
        </>
      )}
    </div>
  )
}
