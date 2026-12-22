/// <reference types="vitest/config" />
import { createHash } from 'node:crypto';
import { readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join, relative } from 'node:path';
import { defineConfig, type Plugin } from 'vite';

/**
 * 端口固定，而且被占用时直接报错，不自动换。
 * 浏览器按"地址 + 端口"区分数据，换了端口就等于换了一个空的锦囊袋。
 */
const PORT = Number(process.env.PORT) || 6174;

/** 构建完成后列出全部文件，生成离线缓存脚本 */
function offline(): Plugin {
  let out = 'dist';
  return {
    name: 'jinnang-offline',
    apply: 'build',
    configResolved: (c) => void (out = join(c.root, c.build.outDir)),
    closeBundle() {
      const files: string[] = [];
      const walk = (dir: string) => {
        for (const f of readdirSync(dir).sort()) {
          const p = join(dir, f);
          if (statSync(p).isDirectory()) walk(p);
          else if (f !== 'sw.js') files.push(p);
        }
      };
      walk(out);
      const hash = createHash('sha256');
      for (const f of files) hash.update(relative(out, f)).update(readFileSync(f));
      const list = files.map((f) => './' + relative(out, f).replaceAll('\\', '/'));
      const body = readFileSync(join(import.meta.dirname, 'tools/sw.template.js'), 'utf8')
        .replace('__VERSION__', hash.digest('hex').slice(0, 12))
        .replace('__FILES__', JSON.stringify(list));
      writeFileSync(join(out, 'sw.js'), body);
    },
  };
}

export default defineConfig({
  base: './',
  server: { host: 'localhost', port: PORT, strictPort: true },
  preview: { host: 'localhost', port: PORT, strictPort: true },
  build: { target: 'es2022', assetsInlineLimit: 0, chunkSizeWarningLimit: 800 },
  plugins: [offline()],
  test: { include: ['test/unit/**/*.test.ts'] },
});
