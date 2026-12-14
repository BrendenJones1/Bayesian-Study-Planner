import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// public/manifest.json is copied to dist/ as-is. popup.html is the toolbar popup; page.html is the same app in a full tab. The background worker is built to dist/background.js, the name the
// manifest gives; shared code goes to dist/assets/ as ES modules, which the worker loads ("type": "module").
export default defineConfig({
  plugins: [react()],
  build: {
    rollupOptions: {
      input: { popup: "popup.html", page: "page.html", background: "src/background.ts" },
      output: { entryFileNames: (c) => (c.name === "background" ? "background.js" : "assets/[name]-[hash].js") },
    },
  },
});
