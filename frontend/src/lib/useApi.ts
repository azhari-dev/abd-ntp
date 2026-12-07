import { useEffect, useState } from 'react'
import { pesanError } from './api'

interface Keadaan<T> {
  data: T | null
  loading: boolean
  error: string | null
}

// Pengambil data ringan: mengelola status loading, error, dan muat ulang.
// Parameter `key` mewakili semua input yang mengubah permintaan.
export function useApi<T>(key: string, ambil: () => Promise<T>) {
  const [keadaan, setKeadaan] = useState<Keadaan<T>>({ data: null, loading: true, error: null })
  const [percobaan, setPercobaan] = useState(0)

  useEffect(() => {
    let masihAktif = true
    setKeadaan({ data: null, loading: true, error: null })

    ambil()
      .then((data) => {
        if (masihAktif) setKeadaan({ data, loading: false, error: null })
      })
      .catch((err: unknown) => {
        if (masihAktif) setKeadaan({ data: null, loading: false, error: pesanError(err) })
      })

    return () => {
      masihAktif = false
    }
    // `ambil` sengaja tidak masuk dependency: pembaruan dilakukan lewat `key`.
  }, [key, percobaan]) // eslint-disable-line react-hooks/exhaustive-deps

  return {
    ...keadaan,
    muatUlang: () => setPercobaan((n) => n + 1),
  }
}
