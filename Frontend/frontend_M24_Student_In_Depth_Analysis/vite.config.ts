import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

/**
 * M24 — Student In-Depth Analysis, on its reserved port 5224 (PORTS.txt).
 *
 * Platform_Shell mounts the same `src/routes.tsx` (`m24Routes`, at /reports), so what you fix here is what
 * students get. Standalone, it talks to the M24 API on 8124.
 */
const API_TARGET = process.env.VITE_API_BASE ?? "http://127.0.0.1:8124";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  optimizeDeps: { exclude: ["@ai/core"] },
  server: {
    port: 5224,
    strictPort: true,
    proxy: {
      "/v1": { target: API_TARGET, changeOrigin: true },
      "/health": { target: API_TARGET, changeOrigin: true },
    },
  },
  preview: { port: 5224, strictPort: true },
});
