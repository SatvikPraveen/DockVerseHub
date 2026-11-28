import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// VITE_* variables are read at build time (docker build --build-arg) and
// inlined into the bundle; they are not read when the container starts.
// By default the app calls /api on its own origin: nginx proxies it in the
// image, and the dev server below proxies it to API_UPSTREAM.
const apiUpstream = process.env.API_UPSTREAM || 'http://localhost:5000';

export default defineConfig({
  plugins: [react()],
  server: {
    host: '0.0.0.0',
    port: 3000,
    proxy: { '/api': apiUpstream },
  },
  preview: {
    host: '0.0.0.0',
    port: 3000,
    proxy: { '/api': apiUpstream },
  },
});
