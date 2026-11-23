import type { ReactNode } from 'react'

type NamaIcon = 'beranda' | 'grafik' | 'peta' | 'prediksi' | 'klasifikasi' | 'menu' | 'tutup' | 'muat' | 'panah' | 'info'

const jalur: Record<NamaIcon, ReactNode> = {
  beranda: <><path d="M3 10.5 12 3l9 7.5" /><path d="M5.5 9.5V21h13V9.5" /><path d="M9.5 21v-6h5v6" /></>,
  grafik: <><path d="M3 3v18h18" /><path d="m6 15 4-5 3 3 5-7" /><path d="M17 6h3v3" /></>,
  peta: <><path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3z" /><path d="M9 3v15M15 6v15" /></>,
  prediksi: <><path d="M3 17 9 11l4 4 8-9" /><path d="M15 6h6v6" /><path d="M3 21h18" /></>,
  klasifikasi: <><circle cx="6" cy="7" r="2.5" /><circle cx="18" cy="17" r="2.5" /><path d="M8.5 7H15a3 3 0 0 1 3 3v4.5" /><path d="M6 9.5V17h9.5" /></>,
  menu: <><path d="M4 7h16M4 12h16M4 17h16" /></>,
  tutup: <><path d="M6 6l12 12M18 6 6 18" /></>,
  muat: <><path d="M20 12a8 8 0 1 1-2.3-5.6" /><path d="M20 4v5h-5" /></>,
  panah: <><path d="M5 12h14M13 6l6 6-6 6" /></>,
  info: <><circle cx="12" cy="12" r="9" /><path d="M12 11v5M12 8h.01" /></>,
}

export function Icon({ nama, className = 'h-5 w-5' }: { nama: NamaIcon; className?: string }) {
  return (
    <svg
      className={className}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth={1.8}
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {jalur[nama]}
    </svg>
  )
}
