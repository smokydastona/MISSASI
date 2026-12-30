import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  base: "/MISSASI/",
  plugins: [react()],
  build: { sourcemap: true, manifest: true },
});
