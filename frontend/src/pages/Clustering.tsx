import { useEffect, useMemo, useRef, useState } from 'react'
import L from 'leaflet'
import { GeoJSON as GeoJSONLayer, MapContainer, TileLayer } from 'react-leaflet'
import { Card, EmptyState, ErrorState, LoadingState, StatTile } from '../components/ui'
import { getClusters, getGeojson } from '../lib/api'
import { angka, kunciProvinsi } from '../lib/format'
import { useApi } from '../lib/useApi'
import type { Clustering, PetaCluster, PropsProvinsi } from '../types'

export function Clustering() {
  const hasil = useApi<Clustering>('clusters', getClusters)
  const hasilGeo = useApi<unknown>('geojson-provinsi', getGeojson)
  const [terpilih, setTerpilih] = useState('')
  const layerPeta = useRef<L.GeoJSON | null>(null)
  // Simpan kunci provinsi per layer karena tipe L.Path tidak mengekspos `feature`.
  const kunciLayer = useRef(new Map<L.Layer, string>())

  const clusters = hasil.data
  const peta = useMemo(() => {
    const petaCluster = new Map<string, PetaCluster>()
    for (const item of clusters?.peta ?? []) {
      petaCluster.set(kunciProvinsi(item.nama_peta), item)
    }
    return petaCluster
  }, [clusters])

  const gaya = (feature?: GeoJSON.Feature): L.PathOptions => {
    const props = feature?.properties as PropsProvinsi | null
    const item = props?.PROVINSI ? peta.get(kunciProvinsi(props.PROVINSI)) : undefined
    return {
      color: '#020617',
      weight: 0.8,
      fillColor: item?.warna ?? '#334155',
      fillOpacity: item ? 0.75 : 0.2,
    }
  }

  // Sorot provinsi yang dipilih, baik dari klik peta maupun klik baris tabel.
  useEffect(() => {
    const layer = layerPeta.current
    if (!layer) return
    layer.eachLayer((anak) => {
      if (!(anak instanceof L.Path)) return
      const nama = kunciLayer.current.get(anak) ?? ''
      const item = peta.get(nama)
      const aktif = !!terpilih && nama === terpilih
      anak.setStyle({
        weight: aktif ? 3 : 0.8,
        color: aktif ? '#fbbf24' : '#020617',
        fillOpacity: aktif ? 1 : item ? 0.75 : 0.2,
      })
      if (aktif) anak.bringToFront()
    })
  }, [terpilih, peta, clusters])

  const padaTiapFitur = (feature: GeoJSON.Feature | undefined, layer: L.Layer) => {
    const props = feature?.properties as PropsProvinsi | null
    const kunci = props?.PROVINSI ? kunciProvinsi(props.PROVINSI) : ''
    kunciLayer.current.set(layer, kunci)
    const item = peta.get(kunci)

    // Tooltip dibuat dari DOM agar nama provinsi tidak disuntik sebagai HTML.
    const kotak = document.createElement('div')
    kotak.className = 'p-1 text-xs'
    const judul = document.createElement('div')
    judul.className = 'font-bold text-slate-100'
    judul.textContent = item?.provinsi ?? props?.PROVINSI ?? 'Provinsi'
    const detail = document.createElement('div')
    detail.className = 'mt-0.5 text-slate-400'
    detail.textContent = item ? `Cluster ${item.cluster} · rata-rata NTP ${angka(item.rata_ntp)}` : 'Tidak ada data cluster'
    kotak.append(judul, detail)
    layer.bindTooltip(kotak, { sticky: true, direction: 'top' })

    layer.on('click', () => {
      if (kunci) setTerpilih(kunci)
    })
  }

  if (hasil.loading || hasilGeo.loading) return <LoadingState pesan="Memuat hasil clustering dan peta provinsi…" />
  if (hasil.error) return <ErrorState pesan={hasil.error} onMuatUlang={hasil.muatUlang} />
  if (hasilGeo.error) return <ErrorState pesan={hasilGeo.error} onMuatUlang={hasilGeo.muatUlang} />
  if (!clusters) return <EmptyState pesan="Data clustering belum tersedia." />

  const anggota = [...(clusters.peta ?? [])].sort((a, b) => a.cluster - b.cluster || a.provinsi.localeCompare(b.provinsi))
  const dipilih = anggota.find((item) => kunciProvinsi(item.provinsi) === terpilih)

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-50">Clustering Provinsi</h2>
        <p className="mt-1 text-sm text-slate-400">
          Pengelompokan provinsi berdasarkan pola NTP dari <span className="text-amber-300">/api/clusters</span>. Klik provinsi pada peta atau tabel untuk menyorotnya.
        </p>
      </div>

      <section className="grid gap-4 sm:grid-cols-3">
        <StatTile label="Jumlah cluster" nilai={String(clusters.k)} keterangan="Hasil optimasi model" aksen="amber" />
        <StatTile label="Silhouette score" nilai={angka(clusters.silhouette, 3)} keterangan="KUALITAS PEMISAHAN CLUSTER" aksen="emerald" />
        <StatTile label="Provinsi terpetakan" nilai={String(anggota.length)} keterangan="Dari total data peta API" aksen="sky" />
      </section>

      <div className="grid gap-6 xl:grid-cols-3">
        <Card judul="Peta sebaran cluster" subjudul="Warna mengikuti label cluster dari API" className="xl:col-span-2">
          {!hasilGeo.data ? (
            <EmptyState pesan="File GeoJSON provinsi tidak dapat dimuat." />
          ) : (
            <div className="relative h-[440px] overflow-hidden rounded-xl border border-slate-800">
              <MapContainer center={[-2.5, 118]} zoom={5} minZoom={4} scrollWheelZoom={false} className="h-full w-full">
                <TileLayer
                  attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                  url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />
                <GeoJSONLayer
                  ref={layerPeta}
                  data={hasilGeo.data as GeoJSON.GeoJsonObject}
                  style={gaya}
                  onEachFeature={padaTiapFitur}
                />
              </MapContainer>
              <div className="pointer-events-none absolute bottom-4 left-4 z-[1000] max-w-[55%] rounded-xl border border-slate-700 bg-slate-950/90 p-3 backdrop-blur">
                <p className="mb-2 text-[10px] font-bold uppercase tracking-widest text-slate-500">Legenda cluster</p>
                <div className="grid gap-1.5 sm:grid-cols-2">
                  {(clusters.clusters ?? []).map((cluster) => (
                    <div key={cluster.cluster} className="flex items-center gap-2 text-xs text-slate-300">
                      <span className="h-3 w-3 shrink-0 rounded" style={{ background: cluster.warna }} />
                      <span className="truncate">{cluster.label}</span>
                    </div>
                  ))}
                </div>
              </div>
              {dipilih && (
                <div className="absolute right-4 top-4 z-[1000] rounded-xl border border-amber-500/40 bg-slate-950/90 px-4 py-3 text-xs backdrop-blur">
                  <p className="font-bold text-amber-300">{dipilih.provinsi}</p>
                  <p className="mt-1 text-slate-400">
                    Cluster {dipilih.cluster} · NTP rata-rata {angka(dipilih.rata_ntp)}
                  </p>
                  <button type="button" onClick={() => setTerpilih('')} className="mt-2 text-slate-500 underline hover:text-slate-300">
                    Hapus sorotan
                  </button>
                </div>
              )}
            </div>
          )}
        </Card>

        <Card judul="Profil cluster" subjudul="Ringkasan tiap kelompok">
          <div className="space-y-3">
            {(clusters.clusters ?? []).map((cluster) => (
              <div key={cluster.cluster} className="rounded-xl border border-slate-800 bg-slate-950/40 p-4">
                <div className="flex items-start gap-3">
                  <span className="mt-1 h-3.5 w-3.5 shrink-0 rounded" style={{ background: cluster.warna }} />
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between gap-2">
                      <p className="font-semibold text-slate-100">{cluster.label}</p>
                      <span className="rounded-full bg-slate-800 px-2 py-0.5 text-xs text-slate-300">{cluster.jumlah} provinsi</span>
                    </div>
                    <p className="mt-1 text-xs text-slate-400">Rata-rata NTP: {angka(cluster.rata_ntp)}</p>
                    <p className="mt-2 text-xs leading-relaxed text-slate-500">{cluster.provinsi.join(', ') || '—'}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
          <p className="mt-4 text-xs text-slate-500">Fitur: {clusters.fitur.join(', ') || '—'}</p>
        </Card>
      </div>

      <Card judul="Anggota cluster" subjudul="Klik baris untuk menyorot provinsi di peta">
        {anggota.length === 0 ? (
          <EmptyState pesan="API tidak mengembalikan anggota cluster." />
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[560px] text-left text-sm">
              <thead>
                <tr className="border-b border-slate-800 text-xs uppercase tracking-wide text-slate-500">
                  <th className="py-3 pr-4 font-semibold">Provinsi</th>
                  <th className="py-3 pr-4 font-semibold">Cluster</th>
                  <th className="py-3 font-semibold">Rata-rata NTP</th>
                </tr>
              </thead>
              <tbody>
                {anggota.map((item) => {
                  const aktif = kunciProvinsi(item.provinsi) === terpilih
                  return (
                    <tr
                      key={item.provinsi}
                      onClick={() => setTerpilih(aktif ? '' : kunciProvinsi(item.provinsi))}
                      className={`cursor-pointer border-b border-slate-800/60 transition last:border-0 ${
                        aktif ? 'bg-amber-500/15 text-amber-100' : 'hover:bg-slate-800/40'
                      }`}
                    >
                      <td className="py-2.5 pr-4">
                        <span className="flex items-center gap-2">
                          <span className="h-2.5 w-2.5 rounded-sm" style={{ background: item.warna }} />
                          {item.provinsi}
                        </span>
                      </td>
                      <td className="py-2.5 pr-4 text-slate-400">{item.cluster}</td>
                      <td className="py-2.5 font-semibold text-slate-200">{angka(item.rata_ntp)}</td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  )
}
