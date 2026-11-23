import type { ReactNode } from 'react'
import { angka } from '../lib/format'
import { Icon } from './Icons'

// Kartu dasar yang dipakai semua halaman.
export function Card({
  judul,
  subjudul,
  aksi,
  children,
  className = '',
}: {
  judul?: string
  subjudul?: string
  aksi?: ReactNode
  children: ReactNode
  className?: string
}) {
  return (
    <section className={`rounded-2xl border border-slate-800 bg-slate-900/80 p-5 shadow-card ${className}`}>
      {(judul || aksi) && (
        <header className="mb-4 flex flex-wrap items-start justify-between gap-3">
          <div>
            {judul && <h2 className="text-base font-semibold text-slate-100">{judul}</h2>}
            {subjudul && <p className="mt-1 text-sm text-slate-400">{subjudul}</p>}
          </div>
          {aksi}
        </header>
      )}
      {children}
    </section>
  )
}

export function Spinner({ className = 'h-5 w-5' }: { className?: string }) {
  return <span className={`inline-block animate-spin rounded-full border-2 border-slate-600 border-t-amber-400 ${className}`} />
}

export function LoadingState({ pesan = 'Memuat data dari API…' }: { pesan?: string }) {
  return (
    <div className="flex min-h-48 flex-col items-center justify-center gap-3 text-slate-400">
      <Spinner className="h-7 w-7" />
      <p className="text-sm">{pesan}</p>
    </div>
  )
}

export function ErrorState({ pesan, onMuatUlang }: { pesan: string; onMuatUlang?: () => void }) {
  return (
    <div className="flex min-h-48 flex-col items-center justify-center gap-3 rounded-xl border border-rose-900/50 bg-rose-950/20 p-6 text-center">
      <span className="rounded-full bg-rose-500/15 p-3 text-rose-300">
        <Icon nama="info" className="h-6 w-6" />
      </span>
      <div>
        <p className="font-semibold text-rose-200">Data belum dapat ditampilkan</p>
        <p className="mt-1 max-w-md text-sm text-rose-200/70">{pesan}</p>
      </div>
      {onMuatUlang && (
        <button
          type="button"
          onClick={onMuatUlang}
          className="mt-1 inline-flex items-center gap-2 rounded-lg border border-rose-700/60 bg-rose-900/30 px-3 py-2 text-sm font-medium text-rose-100 transition hover:bg-rose-900/60"
        >
          <Icon nama="muat" className="h-4 w-4" /> Coba lagi
        </button>
      )}
    </div>
  )
}

export function EmptyState({ pesan }: { pesan: string }) {
  return (
    <div className="flex min-h-40 items-center justify-center rounded-xl border border-dashed border-slate-700 p-6 text-center text-sm text-slate-400">
      {pesan}
    </div>
  )
}

// Badge surplus/defisit berdasarkan nilai NTP.
export function BadgeNilai({ nilai }: { nilai: number }) {
  const surplus = nilai >= 100
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ${
        surplus ? 'bg-emerald-500/15 text-emerald-300' : 'bg-rose-500/15 text-rose-300'
      }`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${surplus ? 'bg-emerald-400' : 'bg-rose-400'}`} />
      {surplus ? 'Surplus' : 'Defisit'} · {angka(nilai)}
    </span>
  )
}

export function SegmentedControl<T extends string>({
  nilai,
  opsi,
  onChange,
}: {
  nilai: T
  opsi: { nilai: T; label: string }[]
  onChange: (nilai: T) => void
}) {
  return (
    <div className="inline-flex rounded-xl border border-slate-700 bg-slate-950/60 p-1">
      {opsi.map((item) => (
        <button
          key={item.nilai}
          type="button"
          onClick={() => onChange(item.nilai)}
          className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
            nilai === item.nilai ? 'bg-amber-500 text-slate-950' : 'text-slate-300 hover:bg-slate-800'
          }`}
        >
          {item.label}
        </button>
      ))}
    </div>
  )
}

export function SelectField({
  label,
  nilai,
  opsi,
  onChange,
  placeholder = 'Pilih…',
  helper,
  disabled = false,
}: {
  label: string
  nilai: string
  opsi: string[]
  onChange: (nilai: string) => void
  placeholder?: string
  helper?: string
  disabled?: boolean
}) {
  return (
    <label className="block min-w-52 flex-1">
      <span className="mb-1.5 block text-xs font-semibold uppercase tracking-wide text-slate-400">{label}</span>
      <select
        value={nilai}
        disabled={disabled}
        onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-lg border border-slate-700 bg-slate-950 px-3 py-2.5 text-sm text-slate-100 outline-none transition focus:border-amber-500 disabled:opacity-50"
      >
        <option value="">{placeholder}</option>
        {opsi.map((item) => (
          <option key={item} value={item}>
            {item}
          </option>
        ))}
      </select>
      {helper && <span className="mt-1 block text-xs text-slate-500">{helper}</span>}
    </label>
  )
}

export function StatTile({
  label,
  nilai,
  keterangan,
  aksen = 'amber',
}: {
  label: string
  nilai: string
  keterangan?: string
  aksen?: 'amber' | 'emerald' | 'sky' | 'slate'
}) {
  const warna = {
    amber: 'text-amber-400',
    emerald: 'text-emerald-400',
    sky: 'text-sky-400',
    slate: 'text-slate-100',
  }[aksen]
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950/40 p-4">
      <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">{label}</p>
      <p className={`mt-2 text-2xl font-bold ${warna}`}>{nilai}</p>
      {keterangan && <p className="mt-1 text-xs text-slate-500">{keterangan}</p>}
    </div>
  )
}

// Tooltip khusus grafik recharts.
export function TooltipGrafik({ active, payload, label }: { active?: boolean; payload?: { name?: string; value?: number; color?: string }[]; label?: string }) {
  if (!active || !payload?.length) return null
  return (
    <div className="rounded-lg border border-slate-700 bg-slate-950/95 p-3 text-xs shadow-xl">
      <p className="mb-2 font-semibold text-slate-200">{label}</p>
      <div className="space-y-1">
        {payload.filter((item) => item.value !== undefined && item.value !== null).map((item, i) => (
          <div key={`${item.name ?? 'seri'}-${i}`} className="flex items-center justify-between gap-5">
            <span className="flex items-center gap-1.5 text-slate-400">
              <span className="h-2 w-2 rounded-full" style={{ background: item.color }} />
              {item.name}
            </span>
            <span className="font-semibold text-slate-100">{angka(item.value ?? 0)}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
