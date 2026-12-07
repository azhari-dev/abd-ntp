import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Icon } from '../components/Icons'
import { Card, ErrorState, LoadingState, StatTile, TooltipGrafik } from '../components/ui'
import { getBenchmark } from '../lib/api'
import { angka } from '../lib/format'
import type { Benchmark } from '../types'

function fmtDetik(v: number | null | undefined): string {
  if (v === null || v === undefined || Number.isNaN(v)) return '—'
  if (v < 1) return `${angka(v * 1000, 1)} ms`
  return `${angka(v, 3)} dtk`
}

export function Benchmark() {
  const [data, setData] = useState<Benchmark | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [ulang, setUlang] = useState(3)

  async function muat() {
    setLoading(true)
    setError(null)
    try {
      const hasil = await getBenchmark(ulang)
      setData(hasil)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Gagal memuat benchmark.')
    } finally {
      setLoading(false)
    }
  }

  const grafik = data
    ? [
        { nama: 'pandas', waktu: data.pandas.median_detik, label: fmtDetik(data.pandas.median_detik) },
        {
          nama: 'Spark',
          waktu: data.spark?.median_detik ?? 0,
          label: data.spark ? fmtDetik(data.spark.median_detik) : 'Tidak tersedia',
        },
      ]
    : []

  return (
    <div className="space-y-6">
      <section className="rounded-2xl border border-slate-800 bg-slate-900/60 p-6">
        <p className="text-xs font-semibold uppercase tracking-wider text-amber-300">Revisi projek — pendekatan Big Data</p>
        <h2 className="mt-2 text-2xl font-extrabold text-slate-50">Benchmark Waktu Komputasi: pandas vs Apache Spark</h2>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-slate-300">
          Perbandingan ini dibuat <span className="font-semibold text-amber-300">apple-to-apple</span>: operasi ETL/agregasi
          yang sama dijalankan pada dataset NTP yang sama. Tujuannya untuk memahami trade-off Spark (overhead JVM/session)
          pada data kecil versus manfaatnya saat data berukuran besar/terdistribusi.
        </p>
        <div className="mt-4 flex flex-wrap items-center gap-3">
          <label className="text-sm text-slate-300">
            Jumlah ulang
            <select
              value={ulang}
              onChange={(e) => setUlang(Number(e.target.value))}
              className="ml-2 rounded-lg border border-slate-700 bg-slate-950 px-3 py-2 text-sm text-slate-100"
            >
              {[1, 2, 3, 5].map((n) => (
                <option key={n} value={n}>{n}x</option>
              ))}
            </select>
          </label>
          <button
            type="button"
            onClick={muat}
            disabled={loading}
            className="inline-flex items-center gap-2 rounded-xl bg-amber-500 px-4 py-2.5 text-sm font-bold text-slate-950 transition hover:bg-amber-400 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <Icon nama="muat" className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
            {loading ? 'Menjalankan benchmark…' : 'Jalankan benchmark'}
          </button>
          <span className="text-xs text-slate-500">Catatan: Spark butuh waktu startup JVM; proses bisa 10–40 detik.</span>
        </div>
      </section>

      {loading && <LoadingState pesan="Menjalankan pandas dan PySpark pada dataset yang sama…" />}
      {error && <ErrorState pesan={error} onMuatUlang={muat} />}

      {data && !loading && (
        <>
          <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatTile label="Baris data nasional" nilai={String(data.dataset.baris_nasional)} keterangan="ntp_nasional_bulanan.csv" aksen="amber" />
            <StatTile label="Baris data provinsi" nilai={String(data.dataset.baris_provinsi)} keterangan="ntp_prov_bulanan.csv" aksen="emerald" />
            <StatTile label="Median pandas" nilai={fmtDetik(data.pandas.median_detik)} keterangan={`${data.ulang}x pengukuran`} aksen="sky" />
            <StatTile
              label="Median Spark"
              nilai={data.spark ? fmtDetik(data.spark.median_detik) : 'N/A'}
              keterangan={data.spark ? `startup ${fmtDetik(data.spark.startup_session_detik)}` : data.spark_info.error ?? 'Spark tidak tersedia'}
              aksen="slate"
            />
          </section>

          <div className="grid gap-6 lg:grid-cols-2">
            <Card judul="Perbandingan median waktu" subjudul="Lebih kecil berarti lebih cepat (data kecil, local mode)">
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={grafik} margin={{ top: 10, right: 16, left: 0, bottom: 0 }}>
                    <CartesianGrid stroke="#1e293b" strokeDasharray="3 3" vertical={false} />
                    <XAxis dataKey="nama" tick={{ fill: '#94a3b8', fontSize: 12 }} tickLine={false} axisLine={false} />
                    <YAxis tick={{ fill: '#64748b', fontSize: 11 }} tickLine={false} axisLine={false} />
                    <Tooltip content={<TooltipGrafik />} formatter={(v: number) => [fmtDetik(v), 'Median']} />
                    <Bar dataKey="waktu" name="Median waktu" fill="#f59e0b" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              {data.perbandingan.rasio_spark_vs_pandas != null && (
                <p className="mt-3 text-sm text-slate-300">
                  <span className="font-semibold text-amber-300">Rasio:</span> Spark {angka(data.perbandingan.rasio_spark_vs_pandas, 1)}x
                  lebih lambat dari pandas pada ukuran data ini. Pemenang median: <span className="font-semibold">{data.perbandingan.pemenang_median}</span>.
                </p>
              )}
            </Card>

            <Card judul="Detail pengukuran" subjudul="Waktu per run (detik)">
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-slate-800 text-left text-xs uppercase tracking-wide text-slate-500">
                      <th className="py-2 pr-3">Metrik</th>
                      <th className="py-2 pr-3">pandas</th>
                      <th className="py-2">Spark</th>
                    </tr>
                  </thead>
                  <tbody className="text-slate-200">
                    <tr className="border-b border-slate-800/70"><td className="py-2 pr-3 text-slate-400">Median</td><td className="py-2 pr-3">{fmtDetik(data.pandas.median_detik)}</td><td className="py-2">{data.spark ? fmtDetik(data.spark.median_detik) : '—'}</td></tr>
                    <tr className="border-b border-slate-800/70"><td className="py-2 pr-3 text-slate-400">Rata-rata</td><td className="py-2 pr-3">{fmtDetik(data.pandas.rata_rata_detik)}</td><td className="py-2">{data.spark ? fmtDetik(data.spark.rata_rata_detik) : '—'}</td></tr>
                    <tr className="border-b border-slate-800/70"><td className="py-2 pr-3 text-slate-400">Min / Max</td><td className="py-2 pr-3">{fmtDetik(data.pandas.min_detik)} / {fmtDetik(data.pandas.maks_detik)}</td><td className="py-2">{data.spark ? `${fmtDetik(data.spark.min_detik)} / ${fmtDetik(data.spark.maks_detik)}` : '—'}</td></tr>
                    <tr className="border-b border-slate-800/70"><td className="py-2 pr-3 text-slate-400">Startup session</td><td className="py-2 pr-3">—</td><td className="py-2">{data.spark ? fmtDetik(data.spark.startup_session_detik) : '—'}</td></tr>
                    <tr><td className="py-2 pr-3 text-slate-400">Per run</td><td className="py-2 pr-3 text-xs text-slate-400">{data.pandas.detik_per_run.map((d) => fmtDetik(d)).join(', ')}</td><td className="py-2 text-xs text-slate-400">{data.spark ? data.spark.detik_per_run.map((d) => fmtDetik(d)).join(', ') : '—'}</td></tr>
                  </tbody>
                </table>
              </div>
            </Card>
          </div>

          <Card judul="Operasi yang dibandingkan (apple-to-apple)" subjudul="Kedua engine menjalankan langkah yang setara">
            <div className="flex flex-wrap gap-2">
              {data.operasi.map((op) => (
                <span key={op} className="rounded-full border border-slate-700 bg-slate-950/50 px-3 py-1 text-xs text-slate-200">{op}</span>
              ))}
            </div>
            <div className="mt-4 grid gap-3 md:grid-cols-2">
              <div className="rounded-xl border border-slate-800 bg-slate-950/40 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-amber-300">Hasil pandas</p>
                <pre className="mt-2 overflow-x-auto text-xs text-slate-300">{JSON.stringify(data.pandas.hasil, null, 2)}</pre>
              </div>
              <div className="rounded-xl border border-slate-800 bg-slate-950/40 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-sky-300">Hasil Spark</p>
                <pre className="mt-2 overflow-x-auto text-xs text-slate-300">{JSON.stringify(data.spark?.hasil ?? data.spark_info, null, 2)}</pre>
              </div>
            </div>
          </Card>

          <Card judul="Interpretasi" subjudul="Mengapa hasilnya seperti ini?">
            <ul className="space-y-2 text-sm leading-relaxed text-slate-300">
              {data.interpretasi.map((teks) => (
                <li key={teks} className="flex gap-2"><span className="mt-1 h-1.5 w-1.5 shrink-0 rounded-full bg-amber-400" />{teks}</li>
              ))}
            </ul>
            <p className="mt-4 rounded-xl border border-amber-800/40 bg-amber-500/10 p-3 text-xs leading-relaxed text-amber-100">
              Lingkungan: Python {data.lingkungan.python} · {data.lingkungan.platform} · Spark {data.spark_info.versi ?? 'tidak tersedia'}.
              Benchmark ini mengukur ETL/agregasi, bukan pelatihan model scikit-learn.
            </p>
          </Card>
        </>
      )}
    </div>
  )
}
