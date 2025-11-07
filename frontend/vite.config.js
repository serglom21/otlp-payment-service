import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5000,
    host: true,
    // Proxy API requests to backend services
    proxy: {
      '/api': {
        target: 'http://localhost:5001', // Gateway service
        changeOrigin: true,
      },
    },
  },
})



