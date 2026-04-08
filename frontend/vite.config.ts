// =============================================================================
// Vite Configuration
// =============================================================================
// Vite is the build tool and dev server for the frontend. It's extremely fast
// because it serves files using native ES modules (no bundling in dev mode).
//
// Plugins:
//   - react()       — Enables JSX/TSX and React Fast Refresh (hot reload
//                      that preserves component state)
//   - tailwindcss() — Processes Tailwind CSS utility classes. In v4, Tailwind
//                      runs as a Vite plugin instead of a PostCSS plugin.
// =============================================================================

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
});
