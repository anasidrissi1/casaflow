import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Le front appelle /api/... ; Vite redirige vers le backend FastAPI (pas de souci de CORS).
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
})
