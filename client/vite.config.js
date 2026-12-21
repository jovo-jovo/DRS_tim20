import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // Engine (CORS) dozvoljava samo http://localhost:5173, vidi CLIENT_URL u .env.
    // strictPort: ako je port zauzet, Vite javlja grešku umesto da pređe na 5174.
    port: 5173,
    strictPort: true,
  },
})
