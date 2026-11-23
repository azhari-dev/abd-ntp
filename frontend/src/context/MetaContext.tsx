import { createContext, useContext, type ReactNode } from 'react'
import { getMeta } from '../lib/api'
import { useApi } from '../lib/useApi'
import type { Meta } from '../types'

interface NilaiMeta {
  meta: Meta | null
  loading: boolean
  error: string | null
  muatUlang: () => void
}

const MetaContext = createContext<NilaiMeta | null>(null)

// Satu permintaan /meta dibagikan ke seluruh halaman.
export function MetaProvider({ children }: { children: ReactNode }) {
  const hasil = useApi<Meta>('meta', getMeta)
  return (
    <MetaContext.Provider
      value={{ meta: hasil.data, loading: hasil.loading, error: hasil.error, muatUlang: hasil.muatUlang }}
    >
      {children}
    </MetaContext.Provider>
  )
}

export function useMeta(): NilaiMeta {
  const nilai = useContext(MetaContext)
  if (!nilai) throw new Error('useMeta harus dipakai di dalam MetaProvider')
  return nilai
}
