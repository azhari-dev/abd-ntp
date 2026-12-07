import { useEffect, useState, type ReactNode } from 'react'
import { NavLink, useLocation } from 'react-router-dom'
import { useMeta } from '../context/MetaContext'
import { Icon } from './Icons'

const navigasi = [
  { ke: '/', label: 'Ringkasan', ikon: 'beranda' as const },
  { ke: '/eksplorasi', label: 'Eksplorasi Tren', ikon: 'grafik' as const },
  { ke: '/clustering', label: 'Clustering', ikon: 'peta' as const },
  { ke: '/prediksi', label: 'Prediksi', ikon: 'prediksi' as const },
  { ke: '/klasifikasi', label: 'Klasifikasi', ikon: 'klasifikasi' as const },
  { ke: '/benchmark', label: 'Benchmark Spark', ikon: 'info' as const },
]

function DaftarNavigasi({ padaKlik }: { padaKlik?: () => void }) {
  return (
    <nav className="space-y-1">
      {navigasi.map((item) => (
        <NavLink
          key={item.ke}
          to={item.ke}
          end={item.ke === '/'}
          onClick={padaKlik}
          className={({ isActive }) =>
            `flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition ${
              isActive
                ? 'bg-amber-500/15 text-amber-300 ring-1 ring-inset ring-amber-500/25'
                : 'text-slate-400 hover:bg-slate-800/70 hover:text-slate-100'
            }`
          }
        >
          <Icon nama={item.ikon} className="h-5 w-5 shrink-0" />
          {item.label}
        </NavLink>
      ))}
    </nav>
  )
}

function Sidebar({ padaKlik }: { padaKlik?: () => void }) {
  const { meta } = useMeta()
  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-3 px-2 pb-6">
        <span className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-amber-400 to-orange-600 text-lg font-black text-slate-950">
          A
        </span>
        <div>
          <p className="text-sm font-bold leading-tight text-slate-50">AGRIVISTA</p>
          <p className="text-[11px] text-slate-500">Agricultural Value Insight & Analytics</p>
        </div>
      </div>

      <p className="mb-2 px-3 text-[10px] font-bold uppercase tracking-widest text-slate-600">Menu</p>
      <DaftarNavigasi padaKlik={padaKlik} />

      <div className="mt-auto rounded-xl border border-slate-800 bg-slate-950/50 p-3">
        <p className="text-[10px] font-bold uppercase tracking-widest text-slate-600">Sumber data</p>
        <p className="mt-1.5 text-sm font-semibold text-slate-300">{meta?.sumber ?? 'Memuat…'}</p>
        <p className="mt-1 text-xs leading-relaxed text-slate-500">
          {meta ? `${meta.tahun_min}–${meta.tahun_max} · ${meta.provinsi.length} provinsi` : 'Menunggu /api/meta'}
        </p>
      </div>
    </div>
  )
}

export function Layout({ children }: { children: ReactNode }) {
  const [drawer, setDrawer] = useState(false)
  const lokasi = useLocation()
  const { meta } = useMeta()

  useEffect(() => {
    setDrawer(false)
  }, [lokasi.pathname])

  const judul = navigasi.find((item) => item.ke === lokasi.pathname)?.label ?? 'AGRIVISTA'

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      {/* Sidebar permanen untuk layar besar */}
      <aside className="fixed inset-y-0 left-0 z-30 hidden w-64 border-r border-slate-800 bg-slate-900/70 px-4 py-6 backdrop-blur lg:block">
        <Sidebar />
      </aside>

      {/* Drawer mobile */}
      {drawer && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <button
            type="button"
            aria-label="Tutup menu"
            className="absolute inset-0 bg-slate-950/80"
            onClick={() => setDrawer(false)}
          />
          <aside className="absolute inset-y-0 left-0 w-72 border-r border-slate-800 bg-slate-900 px-4 py-6">
            <button
              type="button"
              onClick={() => setDrawer(false)}
              className="absolute right-4 top-5 rounded-lg p-2 text-slate-400 hover:bg-slate-800 hover:text-slate-100"
              aria-label="Tutup menu"
            >
              <Icon nama="tutup" />
            </button>
            <Sidebar padaKlik={() => setDrawer(false)} />
          </aside>
        </div>
      )}

      <div className="lg:pl-64">
        <header className="sticky top-0 z-20 flex items-center gap-3 border-b border-slate-800 bg-slate-950/85 px-4 py-3 backdrop-blur md:px-8">
          <button
            type="button"
            onClick={() => setDrawer(true)}
            className="rounded-lg p-2 text-slate-300 hover:bg-slate-800 lg:hidden"
            aria-label="Buka menu"
          >
            <Icon nama="menu" />
          </button>
          <div className="min-w-0">
            <h1 className="truncate text-sm font-semibold text-slate-200 md:text-base">{judul}</h1>
            <p className="hidden text-xs text-slate-500 sm:block">AGRIVISTA — Agricultural Value Insight & Analytics</p>
          </div>
          <span className="ml-auto hidden rounded-full border border-emerald-800/60 bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-300 sm:inline-flex">
            {meta?.sumber ?? 'BPS/Kementan'}
          </span>
        </header>

        <main className="mx-auto w-full max-w-7xl px-4 py-6 md:px-8 md:py-8">{children}</main>
      </div>
    </div>
  )
}
