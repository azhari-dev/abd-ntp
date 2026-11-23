import { useEffect, useState } from 'react'
import { CartesianGrid, Legend, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { BadgeNilai, Card, EmptyState, ErrorState, LoadingState, SegmentedControl, SelectField, TooltipGrafik } from '../components/ui'
import { useMeta } from '../context/MetaContext'
import { getTren } from '../lib/api'
import { angka, labelBulan } from '../lib/format'
import { useApi } from '../lib/useApi'
import type { Tren } from '../types'

export function Eksplorasi() {
  const { meta, loading: metaLoading, error: metaError, muatUlang } = useMeta()
  const [level, setLevel] = useState<'nasional' | 'provinsi'>('nasional')
  const [provinsi, setProvinsi] = useState('')
  const [subsektor, setSubsektor] = useState('')

  // Pilih provinsi pertama setelah metadata tersedia agar filter langsung valid.
  useEffect(() => {
    if (level === 'provinsi' && !provinsi && meta?.provinsi.length) {
      setProvinsi(meta.provinsi[0])
    }
  }, [level, provinsi, meta])

  const kunci = `tren-${level}-${provinsi}-${subsektor}`
  const hasil = useApi<Tren | null>(kunci, () => {
    if (level === 'provinsi' && !provinsi) return Promise.resolve(null)
    return getTren(level, level === 'provinsi' ? provinsi : undefined, subsektor || undefined)
  })

  if (metaLoading) return <LoadingState pesan="Memuat daftar provinsi dari /api/meta…" />
  if (metaError || !meta) return <ErrorState pesan={metaError ?? 'Metadata tidak tersedia.'} onMuatUlang={muatUlang} />

  const tren = hasil.data
  const data = (tren?.labels ?? []).map((label, i) => ({
    label: labelBulan(label),
    NTP: tren?.ntp[i] ?? null,
    It: tren?.it[i] ?? null,
    Ib: tren?.ib[i] ?? null,
    NTUP: tren?.ntup[i] ?? null,
  }))
  const terakhir = tren && tren.ntp.length ? tren.ntp[tren.ntp.length - 1] : null
  const tabel = data.slice(-12).reverse()

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-50">Eksplorasi Tren NTP</h2>
        <p className="mt-1 text-sm text-slate-400">
          Deret waktu indikator harga dari <span className="text-amber-300">/api/tren</span>. Pilih level dan wilayah untuk membandingkan dinamika daya beli petani.
        </p>
      </div>

      <Card judul="Filter data">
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
          <SelectField
            label="Subsektor (opsional)"
            nilai={subsektor}
            opsi={meta.subsektor}
            onChange={setSubsektor}
            placeholder="Semua subsektor"
            helper="Diteruskan ke API bila endpoint mendukungnya."
          />
        </div>
      </Card>

      {hasil.loading && <LoadingState pesan="Memuat deret waktu…" />}
      {hasil.error && <ErrorState pesan={hasil.error} onMuatUlang={hasil.muatUlang} />}
      {!hasil.loading && !hasil.error && !tren && <EmptyState pesan="Pilih provinsi terlebih dahulu untuk menampilkan data." />}

      {tren && !hasil.loading && (
        <>
          <Card
            judul={level === 'nasional' ? 'Tren nasional' : `Tren provinsi ${tren.provinsi ?? provinsi}`}
            subjudul={`${tren.labels.length} periode tersedia · kisaran ${meta.tahun_min}–${meta.tahun_max}`}
            aksi={terakhir !== null ? <BadgeNilai nilai={terakhir} /> : undefined}
          >
            {data.length === 0 ? (
              <EmptyState pesan="API mengembalikan deret waktu kosong." />
            ) : (
              <div className="h-[360px] w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={data} margin={{ top: 10, right: 12, left: -18, bottom: 0 }}>
                    <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="label" tick={{ fill: '#64748b', fontSize: 10 }} tickLine={false} axisLine={false} interval="preserveStartEnd" />
                    <YAxis domain={['dataMin - 3', 'dataMax + 3']} tick={{ fill: '#64748b', fontSize: 10 }} tickLine={false} axisLine={false} />
                    <ReferenceLine y={100} stroke="#64748b" strokeDasharray="4 4" label={{ value: '100', fill: '#64748b', fontSize: 10, position: 'insideTopRight' }} />
                    <Tooltip content={<TooltipGrafik />} />
                    <Legend wrapperStyle={{ fontSize: 12, paddingTop: 12 }} />
                    <Line type="monotone" name="NTP" dataKey="NTP" stroke="#f59e0b" strokeWidth={2.5} dot={false} activeDot={{ r: 5 }} connectNulls />
                    <Line type="monotone" name="It" dataKey="It" stroke="#34d399" strokeWidth={1.8} dot={false} connectNulls />
                    <Line type="monotone" name="Ib" dataKey="Ib" stroke="#fb7185" strokeWidth={1.8} dot={false} connectNulls />
                    <Line type="monotone" name="NTUP" dataKey="NTUP" stroke="#38bdf8" strokeWidth={1.8} dot={false} strokeDasharray="5 3" connectNulls />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            )}
          </Card>

          <Card judul="12 bulan terakhir" subjudul="Nilai indeks langsung dari respons API">
            <div className="overflow-x-auto">
              <table className="w-full min-w-[560px] text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-800 text-xs uppercase tracking-wide text-slate-500">
                    <th className="py-3 pr-4 font-semibold">Bulan</th>
                    <th className="py-3 pr-4 font-semibold">NTP</th>
                    <th className="py-3 pr-4 font-semibold">It</th>
                    <th className="py-3 pr-4 font-semibold">Ib</th>
                    <th className="py-3 font-semibold">NTUP</th>
                  </tr>
                </thead>
                <tbody>
                  {tabel.map((baris, i) => (
                    <tr key={`${baris.label}-${i}`} className="border-b border-slate-800/60 last:border-0 hover:bg-slate-800/30">
                      <td className="py-2.5 pr-4 text-slate-300">{baris.label}</td>
                      <td className="py-2.5 pr-4 font-semibold text-amber-300">{angka(baris.NTP)}</td>
                      <td className="py-2.5 pr-4 text-slate-300">{angka(baris.It)}</td>
                      <td className="py-2.5 pr-4 text-slate-300">{angka(baris.Ib)}</td>
                      <td className="py-2.5 text-slate-300">{angka(baris.NTUP)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
    </div>
  )
}
