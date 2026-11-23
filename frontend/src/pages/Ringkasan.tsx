import { Link } from 'react-router-dom'
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Icon } from '../components/Icons'
import { BadgeNilai, Card, ErrorState, LoadingState, StatTile, TooltipGrafik } from '../components/ui'
import { useMeta } from '../context/MetaContext'
import { getTren } from '../lib/api'
import { angka, labelBulan } from '../lib/format'
import { useApi } from '../lib/useApi'

const fitur = [
  {
    ke: '/eksplorasi',
    ikon: 'grafik' as const,
    judul: 'Eksplorasi Tren',
    deskripsi: 'Bandingkan NTP, indeks harga diterima, indeks harga dibayar, dan NTUP per provinsi.',
  },
  {
    ke: '/clustering',
    ikon: 'peta' as const,
    judul: 'Clustering Provinsi',
    deskripsi: 'Peta interaktif pengelompokan provinsi berdasarkan pola NTP beserta profil tiap cluster.',
  },
  {
    ke: '/prediksi',
    ikon: 'prediksi' as const,
    judul: 'Prediksi NTP',
    deskripsi: 'Peramalan deret waktu dengan interval kepercayaan dan perbandingan terhadap baseline.',
  },
  {
    ke: '/klasifikasi',
    ikon: 'klasifikasi' as const,
    judul: 'Klasifikasi Arah',
    deskripsi: 'Probabilitas Naik/Turun, confusion matrix, dan kontribusi fitur pada model klasifikasi.',
  },
]

const empatV = [
  {
    huruf: 'V',
    nama: 'Volume',
    warna: 'text-amber-400',
    deskripsi: 'Gabungan puluhan tahun survei harga perdesaan lintas provinsi, bulan, dan komoditas menghasilkan jutaan observasi.',
  },
  {
    huruf: 'V',
    nama: 'Velocity',
    warna: 'text-emerald-400',
    deskripsi: 'Publikasi indeks harga dan NTP diperbarui setiap bulan sehingga perubahan daya beli petani dapat dipantau cepat.',
  },
  {
    huruf: 'V',
    nama: 'Variety',
    warna: 'text-sky-400',
    deskripsi: 'Data mencakup wilayah, waktu, subsektor usaha tani, serta beberapa jenis indeks harga sekaligus.',
  },
  {
    huruf: 'V',
    nama: 'Veracity',
    warna: 'text-violet-400',
    deskripsi: 'Sumber resmi BPS dan Kementerian Pertanian dengan metode survei harga perdesaan yang terdokumentasi.',
  },
]

export function Ringkasan() {
  const { meta, loading, error, muatUlang } = useMeta()
  const hasilTren = useApi('tren-nasional-ringkasan', () => getTren('nasional'))

  if (loading) return <LoadingState pesan="Memuat metadata dari /api/meta…" />
  if (error || !meta) return <ErrorState pesan={error ?? 'Metadata tidak tersedia.'} onMuatUlang={muatUlang} />

  const tren = hasilTren.data
  const terakhir = tren && tren.ntp.length ? tren.ntp[tren.ntp.length - 1] : null
  const sebelumnya = tren && tren.ntp.length > 1 ? tren.ntp[tren.ntp.length - 2] : null
  const delta = terakhir !== null && sebelumnya !== null ? terakhir - sebelumnya : null
  const labelTerakhir = tren?.labels[tren.labels.length - 1] ?? '—'
  const rata12 = tren && tren.ntp.length
    ? tren.ntp.slice(-12).reduce((a, b) => a + b, 0) / Math.min(12, tren.ntp.length)
    : null
  const dataMini = (tren?.labels ?? []).slice(-24).map((label, i, arr) => {
    const indeks = (tren?.labels.length ?? 0) - arr.length + i
    return { label: labelBulan(label), ntp: tren?.ntp[indeks] ?? null }
  })

  return (
    <div className="space-y-6">
      <section className="relative overflow-hidden rounded-2xl border border-slate-800 bg-gradient-to-br from-slate-900 via-slate-900 to-amber-950/30 p-6 md:p-8">
        <div className="absolute -right-16 -top-20 h-64 w-64 rounded-full bg-amber-500/10 blur-3xl" />
        <div className="relative">
          <p className="mb-3 inline-flex rounded-full border border-amber-500/30 bg-amber-500/10 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-amber-300">
            Analisis Big Data · {meta.sumber}
          </p>
          <h2 className="max-w-3xl text-3xl font-extrabold leading-tight text-slate-50 md:text-4xl">
            Memahami daya beli petani lewat{' '}
            <span className="text-amber-400">Nilai Tukar Petani</span>
          </h2>
          <p className="mt-3 max-w-3xl text-sm leading-relaxed text-slate-300 md:text-base">
            NTP membandingkan indeks harga yang diterima petani dengan indeks harga yang dibayar petani.
            Aplikasi ini menyajikan eksplorasi data, pengelompokan wilayah, peramalan, dan klasifikasi arah
            menggunakan data resmi yang tersedia melalui API.
          </p>
          <div className="mt-5 flex flex-wrap gap-3">
            <Link
              to="/eksplorasi"
              className="inline-flex items-center gap-2 rounded-xl bg-amber-500 px-4 py-2.5 text-sm font-bold text-slate-950 transition hover:bg-amber-400"
            >
              Mulai eksplorasi <Icon nama="panah" className="h-4 w-4" />
            </Link>
            <Link
              to="/clustering"
              className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-900/60 px-4 py-2.5 text-sm font-semibold text-slate-200 transition hover:border-amber-500/50 hover:text-amber-300"
            >
              Lihat peta clustering
            </Link>
          </div>
        </div>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatTile label="Provinsi" nilai={String(meta.provinsi.length)} keterangan="Cakupan wilayah survei" aksen="amber" />
        <StatTile label="Subsektor" nilai={String(meta.subsektor.length)} keterangan="Daftar dari /api/meta" aksen="emerald" />
        <StatTile label="Rentang tahun" nilai={`${meta.tahun_min}–${meta.tahun_max}`} keterangan="Periode data tersedia" aksen="sky" />
        <StatTile label="Sumber" nilai={meta.sumber} keterangan="Data resmi terverifikasi" aksen="slate" />
      </section>

      <Card
        judul="Kondisi terkini (nasional)"
        subjudul="Seluruh angka di bawah berasal dari endpoint /api/tren"
        aksi={terakhir !== null ? <BadgeNilai nilai={terakhir} /> : undefined}
      >
        {hasilTren.loading && <LoadingState pesan="Memuat tren nasional…" />}
        {hasilTren.error && <ErrorState pesan={hasilTren.error} onMuatUlang={hasilTren.muatUlang} />}
        {hasilTren.data && !hasilTren.loading && (
          <div className="grid gap-6 lg:grid-cols-3">
            <div className="space-y-3">
              <StatTile label={`NTP ${labelTerakhir}`} nilai={angka(terakhir)} keterangan="Indeks terakhir yang tersedia" />
              <StatTile
                label="Perubahan bulanan"
                nilai={delta === null ? '—' : `${delta >= 0 ? '+' : ''}${angka(delta)}`}
                keterangan="Dibanding bulan sebelumnya"
                aksen={delta !== null && delta >= 0 ? 'emerald' : 'amber'}
              />
              <StatTile label="Rata-rata 12 bulan" nilai={angka(rata12)} keterangan="Rata-rata bergerak terakhir" aksen="sky" />
            </div>
            <div className="h-60 lg:col-span-2">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={dataMini} margin={{ top: 8, right: 8, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="gradRingkasan" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#f59e0b" stopOpacity={0.45} />
                      <stop offset="100%" stopColor="#f59e0b" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="label" tick={{ fill: '#64748b', fontSize: 10 }} tickLine={false} axisLine={false} interval="preserveStartEnd" />
                  <YAxis domain={['dataMin - 2', 'dataMax + 2']} tick={{ fill: '#64748b', fontSize: 10 }} tickLine={false} axisLine={false} />
                  <Tooltip content={<TooltipGrafik />} />
                  <Area type="monotone" name="NTP" dataKey="ntp" stroke="#f59e0b" strokeWidth={2} fill="url(#gradRingkasan)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
            <p className="rounded-xl border border-slate-800 bg-slate-950/40 p-4 text-sm leading-relaxed text-slate-300 lg:col-span-3">
              <span className="font-semibold text-amber-300">Insight singkat: </span>
              {delta === null
                ? 'Belum cukup data untuk menghitung perubahan bulanan.'
                : delta >= 0
                  ? `NTP nasional naik ${angka(Math.abs(delta))} poin pada ${labelTerakhir} ke ${angka(terakhir)} dan berada di wilayah surplus.`
                  : `NTP nasional turun ${angka(Math.abs(delta))} poin pada ${labelTerakhir} ke ${angka(terakhir)}.`}
            </p>
          </div>
        )}
      </Card>

      <section>
        <h3 className="mb-3 text-lg font-bold text-slate-100">Karakteristik 4V</h3>
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {empatV.map((item) => (
            <div key={item.nama} className="rounded-2xl border border-slate-800 bg-slate-900/80 p-5">
              <div className="flex items-center gap-3">
                <span className={`grid h-9 w-9 place-items-center rounded-lg bg-slate-950 text-lg font-black ${item.warna}`}>{item.huruf}</span>
                <h4 className="font-semibold text-slate-100">{item.nama}</h4>
              </div>
              <p className="mt-3 text-sm leading-relaxed text-slate-400">{item.deskripsi}</p>
            </div>
          ))}
        </div>
      </section>

      <section>
        <h3 className="mb-3 text-lg font-bold text-slate-100">Modul analitik</h3>
        <div className="grid gap-4 md:grid-cols-2">
          {fitur.map((item) => (
            <Link
              key={item.ke}
              to={item.ke}
              className="group flex items-start gap-4 rounded-2xl border border-slate-800 bg-slate-900/80 p-5 transition hover:border-amber-500/40 hover:bg-slate-900"
            >
              <span className="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-amber-500/10 text-amber-400 transition group-hover:bg-amber-500 group-hover:text-slate-950">
                <Icon nama={item.ikon} />
              </span>
              <div className="min-w-0 flex-1">
                <p className="font-semibold text-slate-100">{item.judul}</p>
                <p className="mt-1 text-sm leading-relaxed text-slate-400">{item.deskripsi}</p>
              </div>
              <Icon nama="panah" className="mt-2 h-4 w-4 shrink-0 text-slate-600 transition group-hover:text-amber-400" />
            </Link>
          ))}
        </div>
      </section>

      <p className="pb-2 text-center text-xs text-slate-600">
        Metadata: {meta.keterangan || 'Tidak ada keterangan tambahan dari API.'}
      </p>
    </div>
  )
}
