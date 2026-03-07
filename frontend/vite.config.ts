import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  optimizeDeps: {
    include: [
      '@mui/material',
      '@mui/icons-material',
      '@emotion/react',
      '@emotion/styled',
      'react-router-dom',
      '@tanstack/react-query',
    ],
  },
  server: {
    host: '0.0.0.0', // Listen on all network interfaces (required for Docker)
    port: 5173,
    strictPort: true,
    watch: {
      usePolling: true, // Required for file watching in Docker on Windows
    },
  },
});
