import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

const DJANGO_TARGET = "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: {
      "/api": { target: DJANGO_TARGET, changeOrigin: true },
      "/academics": { target: DJANGO_TARGET, changeOrigin: true },
      "/attendance": { target: DJANGO_TARGET, changeOrigin: true },
      "/results": { target: DJANGO_TARGET, changeOrigin: true },
      "/portal": { target: DJANGO_TARGET, changeOrigin: true },
      "/library": { target: DJANGO_TARGET, changeOrigin: true },
    },
  },
});
