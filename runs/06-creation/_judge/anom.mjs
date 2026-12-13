import { open, shot, report } from './lib.mjs';
const toast = async page => (await page.evaluate(() => ['#notice', '#toast'].map(s => document.querySelector(s)?.innerText?.trim()).filter(Boolean).join(' | ')));
const dlg = async page => await page.evaluate(() => { const d = [...document.querySelectorAll('dialog[open]')].pop(); return d ? d.innerText.replace(/\s+/g, ' ').slice(0, 140) : null; });
const n = async page => await page.evaluate(() => { try { const d = JSON.parse(localStorage.getItem(Object.keys(localStorage)[0]) || 'null'); return d ? (d.pages || d.items || []).length : 'NO STORAGE'; } catch (e) { return 'UNPARSEABLE: ' + localStorage.getItem(Object.keys(localStorage)[0]).slice(0, 30); } });
const flows = {
  c62: async (p, t) => { await p.click('button[data-action=capture]'); await p.fill('#body', t); await p.click('dialog[open] button[type=submit]'); },
  c63: async (p, t) => { await p.click('button[data-action=add]'); await p.fill('dialog[open] textarea[name=text]', t); await p.click('dialog[open] button.primary'); },
  f62: async (p, t) => { await p.click('button:has-text("收下新内容")'); await p.fill('dialog[open] textarea[name=text]', t); await p.click('dialog[open] button.primary'); },
  f63: async (p, t) => { await p.click('button:has-text("新建收藏")'); await p.fill('dialog[open] textarea[name=text]', t); await p.click('dialog[open] button[type=submit]'); },
};
const libs = { c62: 'nav [data-view="library"]', c63: 'a[href="#library"]', f62: 'button:has-text("收藏库")', f63: 'a:has-text("收藏库")' };
const key = process.argv[2]; const out = [];
const { ctx, page, log } = await open(key, { fresh: true, profile: 'anom' });
const close = async () => { for (let i = 0; i < 3 && await dlg(page); i++) { await page.keyboard.press('Escape'); await page.waitForTimeout(150); } };
const base = await n(page);
// 1 whitespace only
await flows[key](page, '   \n  '); await page.waitForTimeout(300); out.push(`1 whitespace-only: items ${base} -> ${await n(page)}; dialog still open=${!!(await dlg(page))}; toast="${await toast(page)}"`); await close();
// 2 injection
const inj = '<img src=x onerror="window.__xss=1"> <b>粗体</b> <script>window.__xss=2</script> &amp; 正文';
await flows[key](page, inj); await page.waitForTimeout(300); await close(); await page.click(libs[key]); await page.waitForTimeout(300);
out.push(`2 injection: xss flag=${await page.evaluate(() => window.__xss ?? null)}; literal text visible=${await page.evaluate(() => document.body.innerText.includes('<img src=x onerror'))}; injected <img>/<b> elements=${await page.evaluate(() => document.querySelectorAll('img[src="x"], main b').length)}`);
// 3 long text
const long = ('这是一段用来测试长文本的句子，包含标点和数字 12345。'.repeat(1200)).slice(0, 30000);
const t0 = Date.now(); await flows[key](page, long); await page.waitForTimeout(400); await close();
out.push(`3 long 30k chars: saved in ${Date.now() - t0}ms; items=${await n(page)}; stored exact=${await page.evaluate(l => localStorage.getItem(Object.keys(localStorage)[0]).includes(l.slice(0, 2000)) && JSON.parse(localStorage.getItem(Object.keys(localStorage)[0])) && true, long)}; toast="${await toast(page)}"`);
await page.goto(page.url().split('#')[0]); await page.waitForTimeout(400); await shot(page, `${key}-14-longtext-home`);
out.push(`  page overflowX=${await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)}`);
// 5 quota failure
await page.evaluate(() => { const o = Storage.prototype.setItem; window.__restore = () => { Storage.prototype.setItem = o; }; Storage.prototype.setItem = function () { throw new DOMException('quota', 'QuotaExceededError'); }; });
const before = await n(page);
try { await flows[key](page, '写入失败时这段文字不能丢。'); } catch (e) { out.push('  flow error ' + String(e).slice(0, 80)); }
await page.waitForTimeout(400);
out.push(`5 storage write fails: toast="${await toast(page)}"; dialog open=${JSON.stringify(await dlg(page))}; input still holds text=${await page.evaluate(() => [...document.querySelectorAll('textarea')].some(t => t.value.includes('写入失败时')))}; UI lists item=${await page.evaluate(() => (document.querySelector('main') || document.body).innerText.includes('写入失败时'))}`);
await page.evaluate(() => window.__restore()); await close();
// 4 corrupted storage
const k = await page.evaluate(() => Object.keys(localStorage)[0]);
await page.evaluate(k => localStorage.setItem(k, '{"version":1,"items":[{"id":"x","text":"半截'), k);
await page.reload(); await page.waitForTimeout(500);
out.push(`4 corrupted JSON then reload: storage now=${await n(page)}; screen="${await page.evaluate(() => document.body.innerText.replace(/\s+/g, ' ').slice(0, 150))}"`);
await shot(page, `${key}-15-corrupt`);
report(key + ' anomalies', out.join('\n')); report(key + ' log', log);
await ctx.close();
