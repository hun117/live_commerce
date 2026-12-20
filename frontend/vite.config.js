import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

export default defineConfig({
  plugins: [vue()],
  server: {
    port: 3000, // 5173 is inside a Windows reserved port range on this PC
    proxy: { '/api': 'http://localhost:8000' },
  },
})
