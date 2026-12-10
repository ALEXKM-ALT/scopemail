import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig(({ mode }) => ({
  base: mode === 'production' ? '/static/webmail/' : '/',
  plugins: [vue()],
  server: {
    port: 5174,
    proxy: {
      '/webmail/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true
      }
    }
  },
  build: {
    outDir: '../../frontend/static/webmail',
    emptyOutDir: true
  },
  resolve: {
    alias: {
      '@': '/src'
    }
  }
}))
