import path from 'node:path'

import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: { '@': path.resolve(import.meta.dirname, './src') },
  },
  server: {
    // Solo accesible desde este PC, igual que el backend.
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    // En Docker sobre Windows, la carpeta montada no avisa de los cambios: hay que revisarla.
    watch: process.env.WATCH_POLLING === 'true' ? { usePolling: true, interval: 300 } : undefined,
  },
})
