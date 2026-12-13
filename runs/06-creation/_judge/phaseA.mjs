import { open, shot, outline, store, report, R } from './lib.mjs';
const ids = ['r01', 'r03', 'r04', 'r05', 'r06', 'r08'];
const toast = async page => (await page.evaluate(() => ['#notice', '#toast'].map(s => document.querySelector(s)?.innerText?.trim()).filter(Boolean).join(' | ')));
const dlgOpen = async page => await page.evaluate(() => { const d = document.querySelector('dialog[open]'); return d ? d.innerText.replace(/\s+/g, ' ').slice(0, 260) : null; });
const flows = {
  c62: async (page, t) => { await page.click('button[data-action=capture]'); await page.fill('#body', t); await page.click('dialog[open] button[type=submit]'); },
  c63: async (page, t) => { await page.click('button[data-action=add]'); await page.fill('dialog[open] textarea[name=text]', t); await page.click('dialog[open] button.primary'); },
  f62: async (page, t) => { await page.click('button:has-text("收下新内容")'); await page.fill('dialog[open] textarea[name=text]', t); await page.click('dialog[open] button.primary'); },
  f63: async (page, t) => { await page.fill('#quick', t); await page.click('button[aria-label=保存快速收藏]'); },
};
for (const key of ['c62', 'c63', 'f62', 'f63']) {
  const { ctx, page, log } = await open(key, { fresh: true, profile: 'main' });
  const notes = [];
  for (const id of ids) {
    const t0 = Date.now();
    await flows[key](page, R[id]); await page.waitForTimeout(350);
    notes.push(`${id}: toast="${await toast(page)}" dialog=${JSON.stringify(await dlgOpen(page))}`);
    // close any leftover dialog so the next capture can start
    if (await dlgOpen(page)) { await page.keyboard.press('Escape'); await page.waitForTimeout(200); if (await dlgOpen(page)) { const b = page.locator('dialog[open] button[aria-label=关闭]'); if (await b.count()) await b.first().click(); } }
  }
  report(key + ' capture notes', notes.join('\n'));
  await shot(page, `${key}-03-after-capture`);
  await page.reload(); await page.waitForTimeout(400);
  const s = await store(page);
  const raw = Object.values(s).join('\n');
  const data = JSON.parse(Object.values(s)[0]);
  const texts = []; (function walk(o) { if (Array.isArray(o)) o.forEach(walk); else if (o && typeof o === 'object') { for (const [k, v] of Object.entries(o)) { if (typeof v === 'string' && ['text', 'body', 'original', 'content'].includes(k)) texts.push(v); else walk(v); } } })(data);
  report(key + ' stored exact match', ids.map(id => `${id}:${texts.filter(t => t === R[id]).length}`).join(' ') + ` | total text fields ${texts.length} | top keys ${Object.keys(data).join(',')}`);
  const sample = JSON.stringify(data).slice(0, 0);
  report(key + ' one stored item', JSON.stringify((function find(o) { if (Array.isArray(o)) { for (const x of o) { const r = find(x); if (r) return r; } } else if (o && typeof o === 'object') { if (Object.values(o).includes(R.r08)) return o; for (const v of Object.values(o)) { const r = find(v); if (r) return r; } } return null; })(data)));
  report(key + ' outline after reload', (await outline(page, 40)).join('\n'));
  report(key + ' log', log);
  await ctx.close();
}
