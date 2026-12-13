import { open, shot, report } from './lib.mjs';
const nav = { c62: 'nav [data-view="library"]', c63: 'a[href="#library"]', f62: 'button:has-text("收藏库")', f63: 'a:has-text("收藏库")' };
const box = { c62: '#search', c63: '#library input[type=search]', f62: '#search', f63: '#search' };
const marks = { r01: '读书会', 'r03/r06': '草案 v1', r04: '确认版', r05: '笔记试验', r08: 'Draft', demo: '示例' };
const queries = ['分享', '主持', '8 分钟', '8分钟', '后来定下来的安排', '周报', '< 30', 'draft', '分享 确认', '卡点 主持人'];
for (const key of ['c62', 'c63', 'f62', 'f63']) {
  const { ctx, page } = await open(key, { profile: 'main' });
  await page.click(nav[key]); await page.waitForTimeout(300);
  const rows = [];
  for (const q of queries) {
    await page.fill(box[key], q); await page.waitForTimeout(350);
    const txt = await page.evaluate(() => { const m = document.querySelector('main') || document.body; const c = m.cloneNode(true); return c.innerText; });
    const hits = Object.entries(marks).map(([id, m]) => { const n = txt.split(m).length - 1; return n ? `${id}×${n}` : ''; }).filter(Boolean).join(' ');
    const empty = (txt.match(/没有[^\n]{0,30}|未找到[^\n]{0,30}|找不到[^\n]{0,30}|暂无[^\n]{0,30}/) || [''])[0];
    rows.push(`"${q}" -> ${hits || '(none)'} ${empty ? ' | ' + empty : ''}`);
    if (q === '分享') await shot(page, `${key}-05-search-share`);
    if (q === '后来定下来的安排') await shot(page, `${key}-06-search-miss`);
  }
  report(key + ' search (mark occurrences in visible page text)', rows.join('\n'));
  await ctx.close();
}
