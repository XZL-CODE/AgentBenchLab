/**
 * 端到端测试：用真实的 Chromium 操作构建好的页面。
 * 用法： npm run build && node test/e2e/run.mjs [名称过滤]
 * 需要 playwright（本项目不强制安装）：npm i -D playwright && npx playwright install chromium
 */
import { spawn, execSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = fileURLToPath(new URL('../..', import.meta.url));
const TMP = join(ROOT, '.scratch/e2e');
mkdirSync(TMP, { recursive: true });
const require = createRequire(import.meta.url);
let pw;
try {
  pw = require('playwright');
} catch {
  pw = require(join(execSync('npm root -g').toString().trim(), 'playwright'));
}
const { chromium } = pw;

const wait = (ms) => new Promise((r) => setTimeout(r, ms));
export const eq = (a, b, what) => {
  if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(`${what}\n      应为 ${JSON.stringify(b)}\n      实际 ${JSON.stringify(a)}`);
};
export const ok = (v, what) => {
  if (!v) throw new Error(what);
};

export function serve(port) {
  const p = spawn(process.execPath, ['serve.mjs'], { cwd: ROOT, env: { ...process.env, PORT: String(port) }, stdio: ['ignore', 'pipe', 'pipe'] });
  process.once('exit', () => p.kill());
  let log = '';
  p.stdout.on('data', (d) => (log += d));
  p.stderr.on('data', (d) => (log += d));
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('服务器没有启动：' + log)), 6000);
    const look = setInterval(() => {
      if (!log.includes('锦囊已经打开')) return;
      clearTimeout(t);
      clearInterval(look);
      resolve({ stop: () => new Promise((r) => (p.once('exit', r), p.kill())), base: `http://localhost:${port}/` });
    }, 40);
  });
}

/** 每个测试拿到一个全新的浏览器资料目录，互不影响 */
export async function fresh(options = {}) {
  const dir = mkdtempSync(join(TMP, 'p-'));
  const problems = [];
  const outside = [];
  const open = async (extra = {}) => {
    const c = await chromium.launchPersistentContext(dir, { viewport: { width: 1280, height: 860 }, locale: 'zh-CN', timezoneId: 'Asia/Shanghai', acceptDownloads: true, ...options, ...extra });
    c.setDefaultTimeout(6000);
    c.on('page', (p) => {
      p.on('pageerror', (e) => problems.push('页面报错：' + e.message));
      p.on('console', (m) => m.type() === 'error' && problems.push('控制台：' + m.text()));
    });
    c.on('request', (r) => {
      const u = new URL(r.url());
      if (!['localhost'].includes(u.hostname) && !['data:', 'blob:', 'about:', 'chrome-extension:'].includes(u.protocol)) outside.push(r.url());
    });
    const page = await c.newPage();
    return { c, page };
  };
  return { open, problems, outside, dir, done: () => {
    try {
      rmSync(dir, { recursive: true, force: true, maxRetries: 8, retryDelay: 60 });
    } catch {
      /* 浏览器还没完全退出时可能删不掉，留给下次清理 */
    }
  } };
}

export const settle = async (page) => {
  await page.waitForFunction(() => !document.querySelector('main.loading') && !!document.querySelector('main'));
  await wait(60);
};

export async function goto(page, url) {
  await page.goto(url);
  await settle(page);
}

/** 装一只 */
export async function pack(page, base, text, when = '') {
  await goto(page, base + '#/add');
  const box = page.locator('main textarea.original');
  await box.fill(text);
  if (when) await page.locator('main textarea.mine').fill(when);
  await page.getByRole('button', { name: /^装进/ }).click();
  await page.locator('.packed').waitFor();
  await page.getByRole('button', { name: /再装一只|接着装/ }).click();
}

/** 直接读数据库里的内容，不通过界面 */
export const dump = (page, name = 'jinnang') =>
  page.evaluate(
    (n) =>
      new Promise((resolve, reject) => {
        const r = indexedDB.open(n);
        r.onerror = () => reject(r.error);
        r.onsuccess = () => {
          const db = r.result;
          if (!db.objectStoreNames.contains('bags')) return db.close(), resolve({ bags: [], matters: [], today: null });
          const tx = db.transaction(['bags', 'matters', 'meta']);
          const a = tx.objectStore('bags').getAll();
          const b = tx.objectStore('matters').getAll();
          const c = tx.objectStore('meta').get('today');
          tx.oncomplete = () => (db.close(), resolve({ bags: a.result, matters: b.result, today: c.result ?? null }));
        };
      }),
    name,
  );

export const tests = [];
export const test = (name, fn) => tests.push({ name, fn });
export { wait, readFileSync, TMP };

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  // 用例文件从同一个模块实例里登记
  globalThis.__e2e = { test, fresh, serve, goto, pack, dump, eq, ok, wait, settle, readFileSync, TMP };
  await import('./cases.mjs');
  const only = process.argv[2];
  const list = tests.filter((t) => !only || t.name.includes(only));
  const srv = await serve(6181);
  let next = 0;
  let bad = 0;
  const began = Date.now();
  await Promise.all(
    Array.from({ length: 4 }, async () => {
      while (next < list.length) {
        const t = list[next++];
        const env = await fresh(t.options);
        const s = Date.now();
        const opened = [];
        const { open } = env;
        env.open = async (x) => {
          const r = await open(x);
          opened.push(r.c);
          return r;
        };
        try {
          await t.fn({ base: srv.base, ...env });
          eq(env.problems, [], '页面有报错');
          eq(env.outside, [], '出现了发往外部的请求');
          console.log(`  通过  ${t.name}（${((Date.now() - s) / 1000).toFixed(1)} 秒）`);
        } catch (e) {
          bad++;
          console.log(`  失败  ${t.name}\n      ${e.message.split('\n').slice(0, 9).join('\n      ')}`);
        } finally {
          await Promise.all(opened.map((c) => c.close().catch(() => {})));
          env.done();
        }
      }
    }),
  );
  await srv.stop();
  console.log(`\n${list.length - bad} 通过，${bad} 失败，用时 ${((Date.now() - began) / 1000).toFixed(1)} 秒`);
  process.exit(bad ? 1 : 0);
}
