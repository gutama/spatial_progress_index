import { defineConfig } from "vite";

export default defineConfig({
  build: {
    // maplibre-gl alone is ~1 MB minified; it is split into its own
    // long-cacheable chunk above, so only warn if it grows beyond that.
    chunkSizeWarningLimit: 1100,
    rollupOptions: {
      output: {
        manualChunks: { maplibre: ["maplibre-gl"] },
      },
    },
  },
});
