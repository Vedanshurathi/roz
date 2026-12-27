import { defineConfig } from 'vite';
import { fileURLToPath } from 'node:url';
export default defineConfig({ base: './', build: { target: 'esnext', chunkSizeWarningLimit: 2000, assetsInlineLimit: 0 },
  resolve: { alias: { postprocessing: fileURLToPath(new URL('./src/pp-stub.js', import.meta.url)) } } });
