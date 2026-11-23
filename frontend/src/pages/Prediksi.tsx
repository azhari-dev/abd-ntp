import { useEffect, useState } from 'react'
import { Area, CartesianGrid, ComposedChart, Legend, Line, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Card, EmptyState, ErrorState, LoadingState, SegmentedControl, SelectField, StatTile, TooltipGrafik } from '../components/ui'
import { useMeta } from '../context/MetaContext'
import { getForecast } from '../lib/api'
import { angka, labelBulan } from '../lib/format'
import { useApi } from '../lib/useApi'
import type { Forecast } from '../types'

export function Prediksi() {
  const { meta, loading: metaLoading, error: metaError, muatUlang } = useMeta()
  const [level, setLevel] = useState<'nasional' | 'provinsi'>('nasional')
  const [provinsi, setProvinsi] = useState('')
  const [horizon, setHorizon] = useState<number>(6)

  useEffect(() => {
    if (level === 'provinsi' && !provinsi && meta?.provinsi.length) setProvinsi(meta.provinsi[0])
  }, [level, provinsi, meta])

  const kunci = `forecast-${level}-${provinsi}-${horizon}`
  const hasil = useApi<Forecast | null>(kunci, () => {
    if (level === 'provinsi' && !provinsi) return Promise.resolve(null)
    return getForecast(level, level === 'provinsi' ? provinsi : undefined, horizon)
  })

  if (metaLoading) return <LoadingState pesan="Memuat metadata provinsi…" />
  if (metaError || !meta) return <ErrorState pesan={metaError ?? 'Metadata tidak tersedia.'} onMuatUlang={muatUlang} />

  const data = hasil.data
  const sejarah = (data?.history.labels ?? []).map((label, i) => ({
    label: labelBulan(label),
    aktual: data?.history.ntp[i] ?? null,
    prediksi: null as number | null,
    bawah: null as number | null,
    atas: null as number | null,
  }))
  if (sejarah.length) sejarah[sejarah.length - 1].prediksi = sejarah[sejarah.length - 1].aktual

  const ramalan = (data?.labels ?? []).map((label, i) => ({
    label: labelBulan(label),
    aktual: null as number | null,
    prediksi: data?.forecast[i] ?? null,
    bawah: data?.lower[i] ?? null,
    // Area dibuat bertumpuk: lower (transparan) + selisih = batas atas.
    atas: data ? (data.upper[i] ?? 0) - (data.lower[i] ?? 0) : null,
  }))
  const dataGrafik = [...sejarah, ...ramalan]
  const metrik = data?.metrik
  const perbaikan = metrik && metrik.baseline_mae > 0 ? (1 - metrik.mae / metrik.baseline_mae) * 100 : null

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-50">Prediksi NTP</h2>
        <p className="mt-1 text-sm text-slate-400">
          Peramalan deret waktu beserta interval kepercayaan dari <span className="text-amber-300">/api/forecast</span>.
        </p>
      </div>

      <Card judul="Pengaturan peramalan">
        <div className="flex flex-wrap items-end gap-4">
          <label className="block">
            <span className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-400">Level</span>
            <SegmentedControl
              nilai={level}
              onChange={(nilai) => {
                setLevel(nilai)
                setProvinsi('')
              }}
              opsi={[
                { nilai: 'nasional', label: 'Nasional' },
                { nilai: 'provinsi', label: 'Provinsi' },
              ]}
            />
          </label>
          {level === 'provinsi' && (
            <SelectField label="Provinsi" nilai={provinsi} opsi={meta.provinsi} onChange={setProvinsi} placeholder="Pilih provinsi…" />
          )}
          <label className="block">
            <span className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-400">Horizon</span>
            <SegmentedControl
              nilai={String(horizon)}
              onChange={(nilai) => setHorizon(Number(nilai))}
              opsi={[
                { nilai: '3', label: '3 bulan' },
                { nilai: '6', label: '6 bulan' },
                { nilai: '12', label: '12 bulan' },
              ]}
            />
          </label>
        </div>
      </Card>

      {hasil.loading && <LoadingState pesan="Membangun peramalan…" />}
      {hasil.error && <ErrorState pesan={hasil.error} onMuatUlang={hasil.muatUlang} />}
      {!hasil.loading && !hasil.error && !data && <EmptyState pesan="Pilih provinsi terlebih dahulu untuk melihat peramalan." />}

      {data && !hasil.loading && (
        <>
          <Card
            judul={data.level === 'nasional' ? 'Peramalan nasional' : `Peramalan provinsi ${data.provinsi ?? provinsi}`}
            subjudul={`${data.horizon} bulan ke depan · area kuning menunjukkan interval lower–upper`}
          >
            {dataGrafik.length === 0 ? (
              <EmptyState pesan="API tidak mengembalikan data historis maupun peramalan." />
            ) : (
              <div className="h-[400px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <ComposedChart data={dataGrafik} margin={{ top: 10, right: 12, left: -18, bottom: 0 }}>
                    <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="label" tick={{ fill: '#64748b', fontSize: 10 }} tickLine={false} axisLine={false} interval="preserveStartEnd" />
                    <YAxis domain={['dataMin - 3', 'dataMax + 3']} tick={{ fill: '#64748b', fontSize: 10 }} tickLine={false} axisLine={false} />
                    <ReferenceLine y={100} stroke="#475569" strokeDasharray="4 4" label={{ value: '100', fill: '#64748b', fontSize: 10, position: 'insideTopRight' }} />
                    <Tooltip content={<TooltipGrafik />} />
                    <Legend wrapperStyle={{ fontSize: 12, paddingTop: 12 }} />
                    <Area dataKey="bawah" stackId="selang" stroke="none" fill="transparent" name="Batas bawah" isAnimationActive={false} />
                    <Area dataKey="atas" stackId="selang" stroke="none" fill="#f59e0b" fillOpacity={0.16} name="Interval kepercayaan" isAnimationActive={false} />
                    <Line type="monotone" dataKey="aktual" name="Aktual" stroke="#34d399" strokeWidth={2.4} dot={false} connectNulls />
                    <Line type="monotone" dataKey="prediksi" name="Prediksi" stroke="#f59e0b" strokeWidth={2.4} strokeDasharray="6 4" dot={{ r: 3, fill: '#f59e0b' }} connectNulls />
                  </ComposedChart>
                </ResponsiveContainer>
              </div>
            )}
          </Card>

          <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatTile label="MAE" nilai={angka(metrik?.mae)} keterangan={`Baseline ${angka(metrik?.baseline_mae)}`} aksen="amber" />
            <StatTile label="RMSE" nilai={angka(metrik?.rmse)} keterangan="Root mean squared error" aksen="sky" />
            <StatTile label="MAPE" nilai={`${angka(metrik?.mape)}%`} keterangan="Error relatif" aksen="slate" />
            <StatTile
              label="Perbaikan vs baseline"
              nilai={perbaikan === null ? '—' : `${perbaikan >= 0 ? '+' : ''}${angka(perbaikan)}%`}
              keterangan="Berdasarkan MAE"
              aksen={perbaikan !== null && perbaikan >= 0 ? 'emerald' : 'amber'}
            />
          </section>

          <Card judul="Hasil peramalan" subjudul="Nilai prediksi dan batas interval per bulan">
            <div className="overflow-x-auto">
              <table className="w-full min-w-[480px] text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-800 text-xs uppercase tracking-wide text-slate-500">
                    <th className="py-3 pr-4 font-semibold">Bulan</th>
                    <th className="py-3 pr-4 font-semibold">Prediksi</th>
                    <th className="py-3 pr-4 font-semibold">Lower</th>
                    <th className="py-3 font-semibold">Upper</th>
                  </tr>
                </thead>
                <tbody>
                  {data.labels.map((label, i) => (
                    <tr key={label} className="border-b border-slate-800/60 last:border-0 hover:bg-slate-800/30">
                      <td className="py-2.5 pr-4 text-slate-300">{label}</td>
                      <td className="py-2.5 pr-4 font-semibold text-amber-300">{angka(data.forecast[i])}</td>
                      <td className="py-2.5 pr-4 text-slate-400">{angka(data.lower[i])}</td>
                      <td className="py-2.5 text-slate-400">{angka(data.upper[i])}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {data.keterangan && <p className="mt-4 text-xs leading-relaxed text-slate-500">{data.keterangan}</p>}
          </Card>
        </>
      )}
    </div>
  )
}
