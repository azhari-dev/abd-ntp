import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { MetaProvider } from './context/MetaContext'
import { Benchmark } from './pages/Benchmark'
import { Clustering } from './pages/Clustering'
import { Eksplorasi } from './pages/Eksplorasi'
import { Klasifikasi } from './pages/Klasifikasi'
import { Prediksi } from './pages/Prediksi'
import { Ringkasan } from './pages/Ringkasan'

export default function App() {
  return (
    <BrowserRouter>
      <MetaProvider>
        <Layout>
          <Routes>
            <Route path="/" element={<Ringkasan />} />
            <Route path="/eksplorasi" element={<Eksplorasi />} />
            <Route path="/clustering" element={<Clustering />} />
            <Route path="/prediksi" element={<Prediksi />} />
            <Route path="/klasifikasi" element={<Klasifikasi />} />
            <Route path="/benchmark" element={<Benchmark />} />
            <Route path="*" element={<Ringkasan />} />
          </Routes>
        </Layout>
      </MetaProvider>
    </BrowserRouter>
  )
}
