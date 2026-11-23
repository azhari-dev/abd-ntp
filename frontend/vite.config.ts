import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Proxy development: semua permintaan /api diteruskan ke backend FastAPI.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
})
