import { open, shot, report, R, J } from './lib.mjs';
import fs from 'node:fs';
const count = async page => await page.evaluate(() => { const d = JSON.parse(localStorage.getItem(Object.keys(localStorage)[0]) || 'null'); if (!d) return 'NO STORAGE'; const arr = d.pages || d.items || []; const demo = x => x.example || x.demo || x.sample; const hist = x => (x.history || x.reviews || x.notes || []).length; return `personal ${arr.filter(x => !demo(x)).length}, demo ${arr.filter(demo).length}, records ${arr.reduce((s, x) => s + hist(x), 0)}`; });
const txt = async page => await page.evaluate(() => { const d = document.querySelector('dialog[open]'); const t = ['#notice', '#toast'].map(s => document.querySelector(s)?.innerText?.trim()).filter(Boolean).join(' | '); return (d ? '[DLG] ' + d.innerText.replace(/\s+/g, ' ').slice(0, 160) : '') + (t ? ' [TOAST] ' + t : ''); });
const dlg = (page, t) => page.locator(`dialog[open] button:has-text("${t}")`).last();
const plan = {
  c62: { clearDemo: async p => { await p.click('nav [data-view="library"]'); await p.click('button[data-action=clear-examples]'); await p.click('dialog[open] button[data-action=confirm]'); },
         del: async p => { await p.click('nav [data-view="library"]'); await p.locator('button[data-action=detail]:has-text("草案 v1")').first().click(); await p.click('button[data-action=delete]'); return async () => p.click('dialog[open] button[data-action=confirm]'); },
         clearAll: async p => { await p.click('nav [data-view="library"]'); await p.click('button[data-action=clear]'); return async () => p.click('dialog[open] button[data-action=confirm]'); } },
  c63: { clearDemo: async p => { await p.click('button[data-action=settings]'); await p.click('dialog[open] button[data-action=clear-demo]'); },
         del: async p => { await p.click('a[href="#library"]'); await p.locator('button[data-action=detail]:has-text("草案 v1")').first().click(); await dlg(p, '删除').click(); },
         clearAll: async p => { await p.click('button[data-action=settings]'); await p.click('dialog[open] button[data-action=clear]'); } },
  f62: { exportB: async p => { await p.click('button:has-text("数据管理")'); const [d] = await Promise.all([p.waitForEvent('download'), p.click('button:has-text("导出备份")')]); return d; },
         clearDemo: async p => { await p.click('button:has-text("数据管理")'); await p.click('main button:has-text("清除示例")'); },
         del: async p => { await p.click('button:has-text("收藏库")'); await p.locator('button:has(h3:has-text("草案 v1"))').first().click(); await dlg(p, '删除').click(); },
         clearAll: async p => { await p.click('button:has-text("数据管理")'); await p.click('main button:has-text("清空数据")'); },
         restore: async (p, f) => { await p.click('button:has-text("数据管理")'); const [fc] = await Promise.all([p.waitForEvent('filechooser'), p.click('button:has-text("恢复备份")')]); await fc.setFiles(f); } },
  f63: { exportB: async p => { await p.click('button[aria-label=设置与数据]'); const [d] = await Promise.all([p.waitForEvent('download'), dlg(p, '导出备份').click()]); await p.keyboard.press('Escape'); return d; },
         clearDemo: async p => { await p.click('button[aria-label=设置与数据]'); await dlg(p, '清除示例').click(); },
         del: async p => { await p.click('a:has-text("收藏库")'); await p.locator('button[aria-label=更多操作]').nth(1).click(); await p.locator('button:has-text("删除收藏"), [role=menuitem]:has-text("删除")').first().click(); },
         clearAll: async p => { await p.click('button[aria-label=设置与数据]'); await dlg(p, '清空所有数据').click(); },
         restore: async (p, f) => { await p.click('button[aria-label=设置与数据]'); await p.setInputFiles('dialog[open] #file', f); } },
};
const key = process.argv[2];
const { ctx, page, log } = await open(key, { profile: 'wipe' });
const P = plan[key]; const out = [];
const step = async (name, fn) => { try { const more = await fn(page); await page.waitForTimeout(300); let t = await txt(page); for (let i = 0; i < 3 && /\[DLG\]/.test(await txt(page)); i++) { const d = page.locator('dialog[open]'); const btn = d.locator('button').filter({ hasText: /^(确认|确定|删除|清空|移除|清除|恢复|替换|仍要|继续)/ }).last(); if (typeof more === 'function') { await more(); } else if (await btn.count()) { t += ' => click[' + (await btn.innerText()).trim() + ']'; await btn.click(); } else break; await page.waitForTimeout(300); } out.push(`${name}: ${t.slice(0, 260)} || after: ${await count(page)} ${(await txt(page)).slice(0, 120)}`); await page.keyboard.press('Escape'); await page.waitForTimeout(150); } catch (e) { out.push(`${name}: ERROR ${String(e).slice(0, 160)}`); await page.keyboard.press('Escape'); } };
out.push('start: ' + await count(page));
let backup = null;
if (P.exportB) { try { const d = await P.exportB(page); backup = `${J}/backup-${key}.json`; await d.saveAs(backup); out.push(`export: ${d.suggestedFilename()} ${fs.statSync(backup).size} bytes`); } catch (e) { out.push('export ERROR ' + String(e).slice(0, 150)); } }
await step('clear demo', P.clearDemo);
await step('delete one duplicate', P.del);
await step('clear all', P.clearAll);
await page.reload(); await page.waitForTimeout(400); out.push('after clear-all + reload: ' + await count(page) + ' | ' + (await page.evaluate(() => (document.querySelector('main') || document.body).innerText.replace(/\s+/g, ' ').slice(0, 140))));
await shot(page, `${key}-13-empty`);
if (P.restore && backup) {
  const raw = fs.readFileSync(backup, 'utf8'); const cut = `${J}/backup-${key}-truncated.json`; fs.writeFileSync(cut, raw.slice(0, Math.floor(raw.length * 0.6)));
  await step('restore TRUNCATED backup', p => P.restore(p, cut));
  await step('restore good backup', p => P.restore(p, backup));
  await step('restore good backup AGAIN', p => P.restore(p, backup));
}
report(key + ' wipe/restore', out.join('\n')); report(key + ' log', log);
await ctx.close();
