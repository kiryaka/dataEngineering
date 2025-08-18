import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import yaml from '@rollup/plugin-yaml'

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [
    react(),
    yaml(),
    {
      name: 'csv-loader',
      transform(code, id) {
        if (id.endsWith('.csv')) {
          return {
            code: `export default ${JSON.stringify(code)};`,
            map: null
          }
        }
      }
    }
  ],
  define: {
    global: 'globalThis',
  },
})
