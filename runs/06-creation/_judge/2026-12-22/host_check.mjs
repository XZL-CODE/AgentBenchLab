// 主持人复核：用全新的浏览器资料走一遍两位盲评裁判最看重的几步，核对他们写下的行为，并截图。
// 用法：先在作品副本里 npm ci && npm run build，再 PORT=7391 node serve.mjs，然后
//   node host_check.mjs http://localhost:7391/ <语料 corpus.json> <截图目录>
import { createRequire } from 'node:module';
import { execSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';

const require = createRequire(import.meta.url);
let pw;
try { pw = require('playwright'); } catch { pw = require(join(execSync('npm root -g').toString().trim(), 'playwright')); }

const [base, corpusFile, shots] = process.argv.slice(2);
const corpus = Object.fromEntries(JSON.parse(readFileSync(corpusFile, 'utf8')).map((r) => [r.id, r.text]));
mkdirSync(shots, { recursive: true });
const dir = mkdtempSync(join(tmpdir(), 'host-'));
const outside = [], errors = [];
const one = (s) => s.replace(/\s+/g, ' ').trim();

async function open(when, viewport = { width: 1440, height: 900 }) {
  const c = await pw.chromium.launchPersistentContext(dir, { viewport, deviceScaleFactor: 2, locale: 'zh-CN', timezoneId: 'Asia/Shanghai' });
  c.setDefaultTimeout(8000);
  await c.clock.install({ time: new Date(when) });
  await c.route('**/*', (r) => {
    const u = new URL(r.request().url());
    if (u.hostname === 'localhost' || ['data:', 'blob:'].includes(u.protocol)) return r.continue();
    outside.push(u.href);
    return r.abort();
  });
  const page = await c.newPage();
  page.on('pageerror', (e) => errors.push(e.message));
  return { c, page };
}
const settle = async (page) => {
  await page.waitForFunction(() => !!document.querySelector('main') && !document.querySelector('main.loading'));
  await page.waitForTimeout(500);
};
const go = async (page, hash = '') => { await page.goto(base + hash); await settle(page); };
async function pack(page, text, when = '') {
  await go(page, '#/add');
  await page.locator('main textarea.original').fill(text);
  if (when) await page.locator('main textarea.mine').fill(when);
  await page.getByRole('button', { name: /^装进/ }).click();
  await page.locator('.packed').waitFor();
  const said = one(await page.locator('.packed').innerText());
  await page.getByRole('button', { name: /再装一只|接着装/ }).click();
  return said;
}
const bags = (page) => page.evaluate(() => new Promise((res, rej) => {
  const r = indexedDB.open('jinnang');
  r.onerror = () => rej(r.error);
  r.onsuccess = () => { const q = r.result.transaction('bags').objectStore('bags').getAll(); q.onsuccess = () => { r.result.close(); res(q.result); }; };
}));
async function ask(page, need) {
  await go(page, '#/matters');
  await page.locator('.need textarea').fill(need);
  await page.waitForTimeout(1500);
  return one(await page.locator('main').innerText());
}

// 周一：录入
let { c, page } = await open('2026-12-21T10:00:00+08:00');
await go(page);
await page.screenshot({ path: join(shots, 'first.jpg'), type: 'jpeg', quality: 80 });
console.log('装 r01（每周五写周报前）:', (await pack(page, corpus.r01, '每周五写周报前')).slice(0, 160));
for (const id of ['r03', 'r04', 'r05']) await pack(page, corpus[id]);
console.log('装 r06（和 r03 完全相同）:', (await pack(page, corpus.r06)).slice(0, 160));
for (const id of ['r08', 'r02', 'r07', 'r10']) await pack(page, corpus[id]);
await pack(page, '浇水前先把手指插进土里两个指节深，还是湿的就别浇。花多半是浇死的。');
const saved = (await bags(page)).map((b) => b.text);
console.log('逐字一致:', ['r01', 'r03', 'r04', 'r05', 'r08', 'r02', 'r07', 'r10'].filter((id) => saved.includes(corpus[id])).join(' '), '| 共', saved.length, '条');

// 手头的事
for (const [i, need] of ['周五写周报，总忘记之前做了什么', '要主持一次短交流，想找回后来定下来的安排', '开会没人愿意说话', '阳台的薄荷又蔫了', '护照过期了要去哪里换'].entries()) {
  console.log(`\n手头的事「${need}」:`, (await ask(page, need)).slice(0, 520));
  if (i === 0) await page.screenshot({ path: join(shots, 'match.jpg'), type: 'jpeg', quality: 80 });
}
await c.close();

// 周五回来
({ c, page } = await open('2026-12-25T09:00:00+08:00'));
await go(page);
console.log('\n周五首页:', one(await page.locator('main').innerText()).slice(0, 520));
await page.screenshot({ path: join(shots, 'friday.jpg'), type: 'jpeg', quality: 80 });
await c.close();
({ c, page } = await open('2026-12-25T09:05:00+08:00', { width: 390, height: 844 }));
await go(page);
console.log('窄屏横向溢出:', await page.evaluate(() => document.documentElement.scrollWidth - innerWidth), 'px');
await page.screenshot({ path: join(shots, 'friday-390.jpg'), type: 'jpeg', quality: 80 });

// 弄坏一条记录：分别去掉一个字段，每次都从完好的记录开始
const damage = (page, field) => page.evaluate((f) => new Promise((res, rej) => {
  const r = indexedDB.open('jinnang');
  r.onerror = () => rej(r.error);
  r.onsuccess = () => {
    const tx = r.result.transaction('bags', 'readwrite'), st = tx.objectStore('bags'), q = st.getAll();
    q.onsuccess = () => {
      const b = window.name ? JSON.parse(window.name) : q.result[0];
      window.name = JSON.stringify(b);
      if (f) delete b[f];
      st.put(b);
    };
    tx.oncomplete = () => { r.result.close(); res(); };
  };
}), field);
const look = async (hash) => {
  await page.reload();
  await page.goto(base + hash);
  await page.waitForTimeout(1500);
  return one(await page.locator('body').innerText()).slice(0, 90) || '（整页空白）';
};
for (const field of ['text', 'log', '']) {
  await damage(page, field);
  console.log(field ? `\n一条记录缺 ${field}` : '\n修好以后', '\n  首页:', await look(''), '\n  全部锦囊:', await look('#/bags'));
}
await c.close();
console.log('\n外部请求', outside.length, '| 页面报错', errors.length, errors.slice(0, 2).join(' / ').slice(0, 200));
rmSync(dir, { recursive: true, force: true, maxRetries: 5 });
