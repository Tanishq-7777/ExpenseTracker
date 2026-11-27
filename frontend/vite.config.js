import { fileURLToPath, URL } from "node:url";
import { defineConfig } from "vite";
import { nodePolyfills } from "vite-plugin-node-polyfills";

export default defineConfig({
  plugins: [nodePolyfills()],
  resolve: {
    alias: {
      crypto: fileURLToPath(new URL("./src/shims/crypto.js", import.meta.url)),
    },
  },
  server: {
    port: 5173,
    strictPort: true,
  },
});
