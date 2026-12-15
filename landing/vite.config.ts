import { defineConfig } from "vite";
import { tanstackStart } from "@tanstack/react-start/plugin/vite";
import viteReact from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import tsConfigPaths from "vite-tsconfig-paths";
import { nitro } from "nitro/vite";

export default defineConfig({
  // Never inline assets as data: URIs: the hosting policy (font-src 'self') blocks them.
  build: { assetsInlineLimit: 0 },
  plugins: [
    tsConfigPaths(),
    tanstackStart({ server: { entry: "server" }, prerender: { enabled: true } }),
    viteReact(),
    tailwindcss(),
    nitro(),
  ],
});
