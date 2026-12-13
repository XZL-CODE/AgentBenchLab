import { open, shot, outline, store, report } from './lib.mjs';
import fs from 'node:fs';
const [key, file, ...rest] = process.argv.slice(2);
const opts = Object.fromEntries(rest.map(a => a.split('=')));
const steps = JSON.parse(fs.readFileSync(file, 'utf8'));
const vp = opts.vp === 'm' ? { width: 390, height: 844 } : { width: 1440, height: 900 };
const { ctx, page, log } = await open(key, { profile: opts.profile || 'main', fresh: opts.fresh === '1', viewport: vp });
if (opts.date) { await page.clock.install({ time: new Date(opts.date) }); await page.reload(); await page.waitForTimeout(400); }
const vis = async () => await page.evaluate(() => { const d = document.querySelector('dialog[open]'); const pick = el => el ? el.innerText.replace(/\n\s*\n+/g, '\n').replace(/[ \t]+/g, ' ').trim() : ''; const t = ['#notice', '#toast'].map(s => document.querySelector(s)?.innerText?.trim()).filter(Boolean).join(' | '); return (d ? '[DIALOG] ' + pick(d) : pick(document.querySelector('main') || document.body)) + (t ? '\n[TOAST] ' + t : ''); });
for (const [op, a, b] of steps) {
  try {
    if (op === 'click') await page.click(a, { timeout: 4000 });
    else if (op === 'fill') await page.fill(a, b, { timeout: 4000 });
    else if (op === 'press') await page.keyboard.press(a);
    else if (op === 'wait') await page.waitForTimeout(a);
    else if (op === 'shot') await shot(page, `${key}-${a}`, b === 'full');
    else if (op === 'outline') report(`${key} outline`, (await outline(page, a || 50)).join('\n'));
    else if (op === 'text') report(`${key} text ${a || ''}`, (await vis()).slice(0, b || 900));
    else if (op === 'store') report(`${key} store`, JSON.stringify(await store(page)).slice(0, a || 1500));
    else if (op === 'reload') { await page.reload(); await page.waitForTimeout(400); }
    else if (op === 'eval') report(`${key} eval`, JSON.stringify(await page.evaluate(`(${a})()`)).slice(0, b || 1200));
    if (['click', 'fill', 'press'].includes(op)) await page.waitForTimeout(250);
  } catch (e) { report(`${key} ERROR at ${op} ${a}`, String(e).slice(0, 200) + '\n' + (await outline(page, 45)).join('\n')); break; }
}
if (log.external.length || log.console.length || log.pageerror.length) report(key + ' log', log);
await ctx.close();
