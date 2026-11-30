import { svelte } from '@sveltejs/vite-plugin-svelte'
import tailwindcss from '@tailwindcss/vite'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [svelte(), tailwindcss()],
  server: {
    // Im Dev-Modus gehen API-Aufrufe an das Flask-Backend (python -m backend.app)
    proxy: {
      '/api': 'http://127.0.0.1:5000',
    },
  },
})
