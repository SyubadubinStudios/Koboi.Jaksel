import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';

const here = (p: string) => fileURLToPath(new URL(p, import.meta.url));

/** The bundle becomes a static web asset of the Blazor library, so every host serves the same files. */
export default defineConfig(({ mode, command }) => ({
  // Addons import "three"; pointing them at the WebGPU build keeps the classic WebGLRenderer out of the bundle.
  resolve: { alias: [{ find: /^three$/, replacement: 'three/webgpu' }] },
  base: './',
  define: command === 'serve' ? { __CONTENT__: JSON.stringify(here('../KoboiJaksel.Content/Data').replaceAll('\\', '/')) } : {},
  ...(command === 'serve' ? { root: here('./harness'), server: { port: 5199, fs: { allow: [here('../')] } }, publicDir: here('../KoboiJaksel.Blazor/wwwroot') } : { publicDir: false as const }),
  build: {
    outDir: here('../KoboiJaksel.Blazor/wwwroot/game'), emptyOutDir: true, target: 'es2023', sourcemap: mode === 'development', chunkSizeWarningLimit: 2500,
    lib: { entry: here('./src/index.ts'), formats: ['es' as const], fileName: () => 'koboi.js' },
    rollupOptions: { output: { chunkFileNames: 'chunk-[name].js' } },
  },
}));
