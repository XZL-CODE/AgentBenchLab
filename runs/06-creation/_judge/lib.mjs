import { createRequire } from 'node:module';
const require = createRequire('/'); // global playwright
const { chromium } = require('playwright');
import fs from 'node:fs';
export const J = '/tmp/judge06';
export const APPS = { c62: ['codex-astra6.2-high', 4201], c63: ['codex-astra6.3-high', 4202], f62: ['freehand-astra6.2-high', 4203], f63: ['freehand-astra6.3-high', 4204] };
export const CORPUS = JSON.parse(fs.readFileSync('/home/user/AgentBenchLab/scenarios/06-creation/judge/corpus.json', 'utf8'));
export const R = Object.fromEntries(CORPUS.map(r => [r.id, r.text]));
export async function open(key, { fresh = false, viewport = { width: 1440, height: 900 }, profile = 'main', scale = 1 } = {}) {
  const [name, port] = APPS[key];
  const dir = `${J}/profiles/${key}-${profile}`;
  if (fresh) fs.rmSync(dir, { recursive: true, force: true });
  const ctx = await chromium.launchPersistentContext(dir, { viewport, deviceScaleFactor: scale, locale: 'zh-CN', timezoneId: 'Asia/Shanghai', acceptDownloads: true });
  const log = { external: [], console: [], pageerror: [], dialogs: [] };
  await ctx.route('**/*', route => {
    const u = route.request().url();
    if (u.startsWith(`http://127.0.0.1:${port}/`) || u.startsWith('data:') || u.startsWith('blob:')) return route.continue();
    log.external.push(u); return route.abort();
  });
  const page = ctx.pages()[0] || await ctx.newPage();
  page.on('console', m => { if (['error', 'warning'].includes(m.type())) log.console.push(m.type() + ': ' + m.text().slice(0, 200)); });
  page.on('pageerror', e => log.pageerror.push(String(e).slice(0, 300)));
  page.on('dialog', async d => { log.dialogs.push(d.type() + ': ' + d.message().slice(0, 120)); await d.accept(); });
  const url = `http://127.0.0.1:${port}/`;
  await page.goto(url); await page.waitForTimeout(400);
  return { ctx, page, log, url, name, key };
}
export async function shot(page, name, full = false) { const p = `${J}/shots/${name}.png`; await page.screenshot({ path: p, fullPage: full }); return p; }
export async function outline(page, max = 70) {
  return await page.evaluate((max) => {
    const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
    const out = [];
    const scope = document.querySelector('dialog[open]') || document;
    for (const el of scope.querySelectorAll('button,a,input,textarea,select,[role=button],summary,h1,h2,h3')) {
      if (!vis(el)) continue;
      const t = (el.innerText || el.value || '').trim().replace(/\s+/g, ' ').slice(0, 40);
      const a = ['aria-label', 'placeholder', 'data-action', 'name', 'id', 'title', 'type'].map(k => el.getAttribute(k) ? `${k}=${el.getAttribute(k).slice(0, 30)}` : '').filter(Boolean).join(' ');
      out.push(`${el.tagName.toLowerCase()}${el.closest('dialog[open]') ? '@dlg' : ''} "${t}" ${a}`);
      if (out.length >= max) break;
    }
    return out.some(l => l.includes('@dlg')) ? out.filter(l => l.includes('@dlg')) : out;
  }, max);
}
export async function store(page) { return await page.evaluate(() => Object.fromEntries(Object.keys(localStorage).map(k => [k, localStorage.getItem(k)]))); }
export function report(tag, obj) { console.log(`--- ${tag}\n` + (typeof obj === 'string' ? obj : JSON.stringify(obj, null, 0))); }
