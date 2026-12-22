const { test, serve, goto, pack, dump, eq, ok, wait, settle, readFileSync, TMP } = globalThis.__e2e;
import { join } from 'node:path';

const REFUSE = '答应别人之前先停三秒。这三秒里你会发现，自己其实并不想去。\n——《慢一点说好》';
const LIST = [
  '开会之前先写结论，会就只剩一半长。',
  '孩子磨蹭的时候，催十句不如陪他做第一步。',
  '凌晨醒了别看手机，屏幕一亮，脑子就上班了。',
  '涨价之前先把老客户请来喝杯茶。',
  '吵架时先停下来的人不是输了，是先想到了明天。',
  '照片里的人最自然的一刻，是以为你已经拍完的时候。',
  '花养死了多半是浇多了，不是浇少了。',
  '写不出开头，就先写结尾。',
  '借出去的钱，数目要以不还也不心疼为准。',
  '搬家前先扔东西，别把犹豫也打包带走。',
  '修水管之前先找总阀门，别等水漫出来再找。',
  '人走了以后，最先忘掉的是声音，所以趁早录下来。',
];

test('第一次使用：贴原文，认出处，写签，关掉浏览器再打开还在', async ({ base, open }) => {
  let { c, page } = await open();
  await goto(page, base);
  await page.getByRole('heading', { name: /收藏只是装进去/ }).waitFor();
  await page.locator('.capture textarea.original').fill(REFUSE);
  eq(await page.locator('#from-big').inputValue(), '《慢一点说好》', '应认出出处');
  await page.locator('#when-big').fill('下次有人临时约我的时候');
  await page.getByRole('button', { name: '装进去' }).click();
  await page.getByRole('heading', { name: '装好了', exact: true }).waitFor();
  await page.getByText('明天来找你').waitFor();
  await page.getByRole('link', { name: '说一件手头的事' }).waitFor();
  await c.close();

  ({ c, page } = await open());
  await goto(page, base + '#/bags');
  await page.getByText('答应别人之前先停三秒').waitFor();
  const { bags } = await dump(page);
  eq(bags.length, 1, '应只有一只');
  eq(bags[0].text, '答应别人之前先停三秒。这三秒里你会发现，自己其实并不想去。', '原文应一字不差，出处移到出处栏');
  eq([bags[0].from, bags[0].when, bags[0].state], ['《慢一点说好》', '下次有人临时约我的时候', 'live'], '字段');
  await c.close();
});

test('RUN.md 里的例子，照着做一遍', async ({ base, open }) => {
  const run = readFileSync(new URL('../../RUN.md', import.meta.url), 'utf8');
  const text = run.match(/```\n( *答应别人之前[\s\S]*?)\n *```/)[1].replace(/^ +/gm, '');
  const when = run.match(/“什么时候拆”写 `([^`]+)`/)[1];
  const need = run.match(/打开“手头的事”，写 `([^`]+)`/)[1];
  const { c, page } = await open();
  await goto(page, base);
  await page.locator('.capture textarea.original').fill(text);
  await page.locator('#when-big').fill(when);
  await page.getByRole('button', { name: '装进去' }).click();
  await page.getByRole('heading', { name: '装好了', exact: true }).waitFor();
  await pack(page, base, '煎鱼之前把鱼身擦干，锅烧热再下油，就不会粘。');
  await pack(page, base, '搬家前先扔东西，别把犹豫也打包带走。', '下次搬家的时候');
  await goto(page, base + '#/matters');
  await page.locator('.need textarea').fill(need);
  await page.getByText('对得上的有 1 只').waitFor();
  const card = page.locator('.hit-card').first();
  ok((await card.innerText()).includes('答应别人之前先停三秒'), '应找到例子里的那只');
  await card.getByRole('button', { name: '用上这句' }).click();
  await page.locator('.quote').getByText('《慢一点说好》').waitFor();
  await c.close();
});

test('没点保存的字，关掉再打开也还在', async ({ base, open }) => {
  let { c, page } = await open();
  await goto(page, base);
  await page.locator('.capture textarea.original').fill('写到一半就关掉了');
  await page.locator('#when-big').fill('下次');
  await c.close();
  ({ c, page } = await open());
  await goto(page, base);
  eq(await page.locator('.capture textarea.original').inputValue(), '写到一半就关掉了', '未保存的原文应恢复');
  eq(await page.locator('#when-big').inputValue(), '下次', '未保存的签应恢复');
  await c.close();
});

test('写了一半的事、拆开后写的感想，没点按钮就离开也还在', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '花养死了多半是浇多了，不是浇少了。');
  await goto(page, base + '#/matters');
  await page.locator('.need textarea').fill('阳台的花又蔫了');
  await goto(page, base + '#/bags');
  await page.locator('.bag-row').first().click();
  await page.getByRole('link', { name: '现在拆一次' }).click();
  await page.getByRole('button', { name: '拆开' }).click();
  await page.locator('.after textarea[aria-label="现在再看，想到什么"]').fill('上次那盆就是这样没的');
  await page.getByRole('link', { name: '手头的事' }).click();
  await wait(300);
  eq(await page.locator('.need textarea').inputValue(), '阳台的花又蔫了', '说了一半的事应还在');
  eq((await dump(page)).bags[0].log.map((x) => x.text), ['上次那盆就是这样没的'], '感想应已记下');
  await c.close();
});

test('一千只也不卡：很快显示，能找能翻', async ({ base, open }) => {
  const { c, page } = await open();
  await goto(page, base);
  await page.evaluate(async (list) => {
    const db = await new Promise((r) => { const q = indexedDB.open('jinnang'); q.onsuccess = () => r(q.result); });
    const tx = db.transaction('bags', 'readwrite');
    const now = Date.now();
    for (let i = 0; i < 1000; i++) tx.objectStore('bags').put({ id: 'n' + i, text: `第 ${i} 条。${list[i % list.length]}${list[(i * 7) % list.length]}`, when: '', from: '', url: '', marks: [], created: now - i * 6e6, updated: now, state: 'live', due: '2026-01-01', gap: 1, skips: 0, log: [] });
    await new Promise((r) => (tx.oncomplete = r));
    db.close();
  }, LIST);
  const t = Date.now();
  await goto(page, base + '#/bags');
  await page.reload();
  await page.locator('.bag-row').first().waitFor();
  const shown = Date.now() - t;
  await goto(page, base);
  await page.getByRole('heading', { name: '今天有三只来找你' }).waitFor();
  await page.locator('.need textarea').fill('水管漏水了怎么办');
  await page.locator('.hit-card').first().getByText('总阀门').waitFor();
  await goto(page, base + '#/bags');
  await page.locator('.search').fill('第 777 条');
  await page.locator('.bag-row').getByText('第 777 条').waitFor();
  ok(shown < 5000, `列表应在几秒内出现，实际 ${shown} 毫秒`);
  await c.close();
});

test('成批倒进来，当天就有三只来，刷新后不变', async ({ base, open }) => {
  const { c, page } = await open();
  await goto(page, base + '#/pour');
  await page.locator('main textarea').fill(LIST.join('\n\n'));
  await page.getByRole('heading', { name: '会装成 12 只' }).waitFor();
  await page.locator('.preview input[type=checkbox]').nth(3).click();
  await page.getByRole('button', { name: '装进 11 只' }).click();
  await page.getByRole('heading', { name: '装好了 11 只' }).waitFor();
  await goto(page, base);
  await page.getByRole('heading', { name: '今天有三只来找你' }).waitFor();
  const first = await page.locator('.rack .tag').allTextContents();
  await page.reload();
  await settle(page);
  eq(await page.locator('.rack .tag').allTextContents(), first, '刷新后今天的三只应不变');
  await c.close();
});

test('先想再拆：看不到原文，拆开后对照，记住结果', async ({ base, open }) => {
  const { c, page } = await open();
  await goto(page, base + '#/pour');
  await page.locator('main textarea').fill(LIST.slice(0, 3).join('\n\n'));
  await page.getByRole('button', { name: '装进 3 只' }).click();
  await page.locator('.packed').waitFor();
  await goto(page, base);
  await page.locator('.rack a').first().click();
  await page.getByRole('button', { name: '拆开' }).waitFor();
  const { today, bags } = await dump(page);
  const cur = bags.find((b) => b.id === today.picks[0]);
  ok(!(await page.locator('main').innerText()).includes(cur.text), '拆开之前不应露出完整原文');
  await page.locator('.recall textarea').fill(cur.text.slice(0, 6));
  await page.getByRole('button', { name: '拆开' }).click();
  await page.locator('.slip').getByText(cur.text.slice(-6)).waitFor();
  ok((await page.locator('.slip mark.hit').count()) > 0, '想起来的词应在原文里标出');
  await page.locator('.after textarea[aria-label="现在再看，想到什么"]').fill('上周就是这样');
  await page.getByRole('button', { name: /^想起来了/ }).click();
  await page.getByRole('button', { name: '拆开' }).waitFor();
  const after = (await dump(page)).bags.find((b) => b.id === cur.id);
  eq(after.log.map((x) => x.k), ['open', 'note'], '应记下拆开和想法');
  eq([after.log[0].ok, after.gap], [true, 3], '记得以后隔 3 天');
  await page.getByRole('button', { name: '今天先不拆' }).click();
  await page.getByRole('button', { name: '拆开' }).click();
  await page.getByRole('button', { name: /^没想起来/ }).click();
  await page.getByRole('heading', { name: '今天的都看过了' }).waitFor();
  await c.close();
});

test('拆开后写的签，不点“写上”直接选答案，也会留下', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '返程票比去程票早一周买。');
  await goto(page, base + '#/bags');
  await page.locator('.bag-row').first().click();
  await page.getByRole('link', { name: '现在拆一次' }).click();
  await page.getByRole('button', { name: '拆开' }).click();
  await page.locator('.when-edit textarea').fill('订回程票的时候');
  await page.getByRole('button', { name: /^想起来了/ }).click();
  await wait(200);
  let [b] = (await dump(page)).bags;
  eq([b.when, b.log.map((x) => x.k)], ['订回程票的时候', ['open']], '签和答案都应记下');
  await goto(page, `${base}#/b/${b.id}`);
  await page.locator('.when-edit textarea').fill('订机票的时候');
  await page.getByRole('link', { name: '全部锦囊' }).click();
  await wait(200);
  [b] = (await dump(page)).bags;
  eq([b.when, b.log.at(-1).was], ['订机票的时候', '订回程票的时候'], '换下来的签也应留底');
  await c.close();
});

test('各处写到一半的字，刷新、切页、粘贴别的内容都不会冲掉', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '先擦干再下锅。');
  const [b] = (await dump(page)).bags;
  // 自己写了一半，又从别处粘贴
  await goto(page, base + '#/add');
  await page.locator('main textarea.original').fill('自己写到一半的话');
  await goto(page, base + '#/bags');
  await page.evaluate(() => {
    const d = new DataTransfer();
    d.setData('text/plain', '从别处粘贴来的一段');
    document.body.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true }));
  });
  await page.locator('main textarea.original').waitFor();
  eq(await page.locator('main textarea.original').inputValue(), '从别处粘贴来的一段', '粘贴的内容应带过来');
  await page.locator('main textarea.mine').fill('随手写的签');
  await page.reload();
  await settle(page);
  eq([await page.locator('main textarea.original').inputValue(), await page.locator('main textarea.mine').inputValue()], ['从别处粘贴来的一段', '随手写的签'], '刷新后两栏都应还在');
  await page.getByRole('button', { name: '装进去' }).click();
  await page.locator('.packed').waitFor();
  await page.getByRole('link', { name: '装一只', exact: true }).click();
  await page.locator('main textarea.original').waitFor();
  eq(await page.locator('main textarea.original').inputValue(), '自己写到一半的话', '自己那份不应被冲掉');
  // 倒进来、添一句、改原文
  await goto(page, base + '#/pour');
  await page.locator('main textarea').fill('一条\n\n两条');
  await goto(page, `${base}#/b/${b.id}`);
  await page.locator('textarea[aria-label="添一句"]').fill('添到一半');
  await page.getByRole('button', { name: '修改' }).click();
  await page.locator('.slip textarea.original').fill('先擦干，再下锅。');
  await goto(page, base + '#/pour');
  eq(await page.locator('main textarea').inputValue(), '一条\n\n两条', '倒进来的内容应还在');
  await goto(page, `${base}#/b/${b.id}`);
  await page.reload();
  await settle(page);
  eq([await page.locator('textarea[aria-label="添一句"]').inputValue(), await page.locator('.slip textarea.original').inputValue()], ['添到一半', '先擦干，再下锅。'], '详情里没写完的应还在');
  await c.close();
});

test('点完立刻关掉或刷新，刚点的也算数', async ({ base, open }) => {
  let { c, page } = await open();
  await pack(page, base, '先擦干再下锅。');
  await goto(page, base + '#/bags');
  await page.locator('.bag-row').first().click();
  await page.getByRole('link', { name: '现在拆一次' }).click();
  await page.getByRole('button', { name: '拆开' }).click();
  await page.locator('.after textarea[aria-label="现在再看，想到什么"]').fill('写完就关');
  await page.waitForFunction(() => !('hush' in document.documentElement.dataset));
  // 点击和刷新在同一刻发生，数据库来不及写
  await page.evaluate(() => {
    [...document.querySelectorAll('.verdict button')].find((x) => x.textContent.startsWith('想起来了')).click();
    location.reload();
  });
  await page.waitForLoadState('load');
  await settle(page);
  await wait(300);
  const [b] = (await dump(page)).bags;
  eq(b.log.map((x) => x.k), ['open', 'note'], '答案和感想都应补写进去');
  await c.close();
});

test('连点两下不会误伤下一页', async ({ base, open }) => {
  const { c, page } = await open();
  await goto(page, base + '#/pour');
  await page.locator('main textarea').fill(LIST.slice(0, 3).join('\n\n'));
  await page.getByRole('button', { name: '装进 3 只' }).click();
  await page.locator('.packed').waitFor();
  await goto(page, base);
  await page.locator('.rack a').first().click();
  for (const gap of [60, 150, 250]) {
    await page.waitForFunction(() => !('hush' in document.documentElement.dataset));
    await page.getByRole('button', { name: '拆开' }).click();
    await page.waitForFunction(() => !('hush' in document.documentElement.dataset));
    const box = await page.getByRole('button', { name: /^想起来了/ }).boundingBox();
    const [x, y] = [box.x + box.width / 2, box.y + box.height / 2];
    await page.mouse.click(x, y);
    await wait(gap);
    await page.mouse.click(x, y);
    await wait(500);
  }
  const { bags } = await dump(page);
  eq(bags.map((b) => b.log.length), [1, 1, 1], '每只应只记一次');
  await c.close();
});

test('导入备份只会变多，不会变少：两边写的都留着', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '先擦干再下锅。', '煎鱼的时候');
  await goto(page, base + '#/data');
  const [dl] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: '导出备份' }).click()]);
  const file = join(TMP, `merge-${Date.now()}.json`);
  await dl.saveAs(file);
  const b = JSON.parse(readFileSync(file, 'utf8'));
  b.bags[0].updated += 9e6;
  b.bags[0].log.push({ t: b.bags[0].created + 5000, k: 'note', text: '另一台电脑写的感想' });
  await goto(page, `${base}#/b/${b.bags[0].id}`);
  await page.locator('textarea[aria-label="添一句"]').fill('这台电脑写的感想');
  await page.getByRole('button', { name: '记下' }).click();
  await goto(page, base + '#/data');
  await page.locator('.file-btn input').setInputFiles({ name: 'b.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(b)) });
  await page.getByText('两边都有，把记录合在一起').waitFor();
  await page.getByRole('button', { name: '导入', exact: true }).click();
  await page.getByText('导入好了').waitFor();
  eq((await dump(page)).bags[0].log.map((x) => x.text).sort(), ['另一台电脑写的感想', '这台电脑写的感想'].sort(), '两边的感想都应在');
  await c.close();
});

test('点当前页自己的链接也有反应，点过的提示词不会跟到下一件事', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '路由器放在高处，离微波炉远一点，信号就稳了。');
  await goto(page, base + '#/add');
  await page.locator('main textarea.original').fill('随便一段话。');
  await page.getByRole('button', { name: '装进去' }).click();
  await page.locator('.packed').waitFor();
  await page.waitForFunction(() => !('hush' in document.documentElement.dataset));
  await page.getByRole('link', { name: '装一只', exact: true }).click();
  await page.locator('main textarea.original').waitFor();
  await goto(page, base + '#/matters');
  await page.locator('.need textarea').fill('卧室的网老是断');
  await wait(500);
  const chip = page.locator('.words button').first();
  if (await chip.count()) {
    await chip.click();
    await page.locator('.words button.on').waitFor();
    await page.locator('.need textarea').fill('科目二倒车入库老是压线');
    await wait(500);
    eq(await page.locator('.words button.on').count(), 0, '换了一件事，点过的词应清掉');
  }
  await c.close();
});

test('点错了能撤销：记得、忘了、放下、删除都能退回去', async ({ base, open }) => {
  const { c, page } = await open();
  await goto(page, base + '#/pour');
  await page.locator('main textarea').fill(LIST.slice(0, 3).join('\n\n'));
  await page.getByRole('button', { name: '装进 3 只' }).click();
  await page.locator('.packed').waitFor();
  await goto(page, base);
  const before = await dump(page);
  const id = before.today.picks[0];
  const pick = (d) => d.bags.find((b) => b.id === id);
  for (const name of [/^没想起来/, /^放下/]) {
    await goto(page, `${base}#/open/${id}`);
    await page.getByRole('button', { name: '拆开' }).click();
    await page.getByRole('button', { name }).click();
    await wait(150);
    ok(pick(await dump(page)).log.length === 1, '应先记下');
    await page.getByRole('button', { name: '撤销' }).last().click();
    await wait(150);
    const d = await dump(page);
    const { updated: a, ...x } = pick(d);
    const { updated: b, ...y } = pick(before);
    ok(a >= b, '更新时间应前进');
    eq([x, d.today.done], [y, []], '撤销后应和之前一样，今天也重新算作没拆');
  }
  await goto(page, `${base}#/b/${id}`);
  await page.getByRole('button', { name: '删掉' }).click();
  await page.locator('dialog').getByRole('button', { name: '删掉' }).click();
  await page.getByRole('button', { name: '撤销' }).last().click();
  await wait(150);
  eq((await dump(page)).bags.length, 3, '删除后撤销应找回');
  await c.close();
});

test('改出处不动原文，改原文会留下记录', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '花养死了多半是浇多了。');
  await goto(page, base + '#/bags');
  await page.locator('.bag-row').first().click();
  await page.getByRole('button', { name: '修改' }).click();
  await page.locator('#edit-from').fill('花店老板');
  await page.locator('#edit-url').fill('javascript:alert(1)');
  ok(await page.getByRole('button', { name: '保存修改' }).isDisabled(), '危险链接不能保存');
  await page.locator('#edit-url').fill('https://example.com/flower');
  await page.getByRole('button', { name: '保存修改' }).click();
  await wait(150);
  let [b] = (await dump(page)).bags;
  eq([b.text, b.from, b.url, b.log.length], ['花养死了多半是浇多了。', '花店老板', 'https://example.com/flower', 0], '只改出处');
  await page.getByRole('button', { name: '修改' }).click();
  await page.locator('.slip textarea.original').fill('花养死了，多半是浇多了。');
  await page.getByRole('button', { name: '保存修改' }).click();
  await page.getByText('改过原文').waitFor();
  await c.close();
});

test('手头的事：换个说法也找得到，用上原句，草稿和记录都留住', async ({ base, open }) => {
  let { c, page } = await open();
  await goto(page, base + '#/pour');
  await page.locator('main textarea').fill([...LIST, '拒绝别人时先说结论，再说可惜，最后才说原因，原因只说一个。\n——《不好意思》'].join('\n\n'));
  await page.getByRole('button', { name: '装进 13 只' }).click();
  await page.locator('.packed').waitFor();
  await goto(page, base + '#/matters');
  await page.locator('.need textarea').fill('同事老让我替他值班，推掉又怕伤和气');
  await page.locator('.hit-card').first().waitFor();
  ok((await page.locator('.hit-card').first().innerText()).includes('拒绝别人时先说结论'), '第一条应是关于拒绝的那只');
  ok((await page.locator('.hit-card .note').first().innerText()).includes('≈'), '应说明是哪两个说法对上了');
  await page.getByRole('button', { name: '用上这句' }).first().click();
  await page.locator('.quote blockquote').waitFor();
  await page.locator('.draft textarea').last().fill('那我就先说：这周不行。');
  await c.close(); // 打完字立刻关掉，不等自动保存

  ({ c, page } = await open());
  await goto(page, base + '#/matters');
  await page.locator('.matter-row').first().click();
  await page.locator('.quote blockquote').waitFor();
  eq(await page.locator('.draft textarea').last().inputValue(), '那我就先说：这周不行。', '草稿应保留到最后一个字');
  let d = await dump(page);
  const used = d.bags.find((b) => b.log.some((x) => x.k === 'use'));
  eq(used.from, '《不好意思》', '应在那只锦囊的“后来”里记下用过');
  await page.getByRole('button', { name: '拿掉' }).click();
  await wait(150);
  d = await dump(page);
  eq(d.bags.filter((b) => b.log.some((x) => x.k === 'use')).length, 0, '拿掉引文后，“用过”的记录应一起撤销');
  await page.getByRole('button', { name: '撤销' }).click();
  await wait(150);
  d = await dump(page);
  eq([d.matters[0].blocks.filter((b) => b.k === 'quote').length, d.bags.filter((b) => b.log.some((x) => x.k === 'use')).length], [1, 1], '撤销后引文和记录都应回来');
  await page.getByRole('button', { name: '办完了' }).click();
  await page.getByText('办完的 1 件').waitFor();
  await c.close();
});

test('没有相关内容时如实说没有，不硬凑', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '花养死了多半是浇多了，不是浇少了。');
  await goto(page, base + '#/matters');
  await page.locator('.need textarea').fill('公司报销系统登录不上去');
  await page.getByText(/没有找到对得上的|没有明显对得上的/).waitFor();
  eq(await page.getByText(/^对得上的有/).count(), 0, '不应声称对得上');
  await c.close();
});

test('过几天回来：到期的会来，隔很久也不积压', async ({ base, open }) => {
  const { c, page } = await open();
  await page.clock.install({ time: new Date('2026-12-22T09:00:00+08:00') });
  await goto(page, base + '#/pour');
  await page.locator('main textarea').fill(LIST.join('\n\n'));
  await page.getByRole('button', { name: '装进 12 只' }).click();
  await page.locator('.packed').waitFor();
  await goto(page, base);
  for (let i = 0; i < 3; i++) {
    await page.locator('.rack li:not(.is-done) a').first().click();
    await page.getByRole('button', { name: '拆开' }).click();
    await page.getByRole('button', { name: /^想起来了/ }).click();
    await wait(120);
    await goto(page, base);
  }
  await page.getByRole('heading', { name: '今天的都看过了' }).waitFor();
  const seen = (await dump(page)).today.picks;
  await page.clock.setFixedTime(new Date('2027-01-21T08:00:00+08:00'));
  await page.reload();
  await settle(page);
  await page.getByRole('heading', { name: '今天有三只来找你' }).waitFor();
  await page.getByText('30 天没来了。不用补').waitFor();
  const next = (await dump(page)).today;
  eq([next.day, next.picks.length], ['2027-01-21', 3], '隔了 30 天，仍然只来三只');
  ok(seen.length === 3, '前一天的三只应已处理');
  await c.close();
});

test('写了日期就按日期来', async ({ base, open }) => {
  const { c, page } = await open();
  await page.clock.install({ time: new Date('2026-12-22T09:00:00+08:00') });
  await goto(page, base + '#/add');
  await page.locator('main textarea.original').fill('开工会上先问每个人最担心什么。');
  await page.locator('main textarea.mine').fill('下周三开工会之前');
  await page.getByText('看懂了时间：12 月 30 日（周三）来找你').waitFor();
  await page.getByRole('button', { name: '装进去' }).click();
  await page.getByText('12 月 30 日来找你（8 天后）').waitFor();
  await page.clock.setFixedTime(new Date('2026-12-29T09:00:00+08:00'));
  await goto(page, base);
  await page.reload();
  await settle(page);
  await page.getByRole('heading', { name: '今天没有要拆的' }).waitFor();
  await page.clock.setFixedTime(new Date('2026-12-30T09:00:00+08:00'));
  await page.reload();
  await settle(page);
  await page.getByRole('heading', { name: '今天有一只来找你' }).waitFor();
  await page.getByText('你写的「下周三」到了').waitFor();
  await c.close();
});

test('示例和自己的内容互不相干，能清除，自己写的能带走', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '这一条是我自己的。');
  await goto(page, base + '?demo');
  await page.getByText('示例空间').waitFor();
  await goto(page, base + '?demo#/bags');
  eq(await page.getByText('这一条是我自己的').count(), 0, '示例里不应出现自己的内容');
  eq((await page.locator('.bag-row').count()) === (await page.locator('.bag-row .badge').count()), true, '每条示例都应有标记');
  await pack(page, base + '?demo', '在示例里顺手写的一条。');
  await page.getByRole('button', { name: '清除示例' }).click();
  await page.getByRole('button', { name: '带回去' }).click();
  await page.waitForURL((u) => !u.search.includes('demo'));
  await goto(page, base + '#/bags');
  eq((await dump(page)).bags.map((b) => b.text).sort(), ['在示例里顺手写的一条。', '这一条是我自己的。'].sort(), '自己写的应带回，示例不应混进来');
  const names = await page.evaluate(async () => (await indexedDB.databases()).map((d) => d.name));
  eq(names, ['jinnang'], '示例数据库应整个删掉');
  await c.close();
});

test('导出备份，清空，再导入，内容一模一样', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, REFUSE, '下次有人临时约我的时候');
  await pack(page, base, '第二条，带 <b>标签</b> 和 emoji 🎋。');
  await goto(page, base + '#/data');
  const before = await dump(page);
  const [dl] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: '导出备份' }).click()]);
  const file = join(TMP, `backup-${Date.now()}.json`);
  await dl.saveAs(file);
  eq(JSON.parse(readFileSync(file, 'utf8')).bags.length, 2, '备份里应有两只');
  await page.getByRole('button', { name: '清空全部内容' }).click();
  await page.getByRole('button', { name: '全部清空' }).click();
  await page.getByText('已经清空').waitFor();
  eq((await dump(page)).bags.length, 0, '应已清空');
  await page.locator('.file-btn input').setInputFiles(file);
  await page.getByRole('button', { name: '导入', exact: true }).click();
  await page.getByText('导入好了').waitFor();
  eq((await dump(page)).bags, before.bags, '导回来应与原来完全一致');
  await page.locator('.file-btn input').setInputFiles({ name: 'x.json', mimeType: 'application/json', buffer: Buffer.from('{"hello":1}') });
  await page.getByText('这不是锦囊导出的备份').waitFor();
  eq((await dump(page)).bags.length, 2, '导入错误文件不应影响现有内容');
  await c.close();
});

test('断网可用：服务器关掉以后照样打开、照样能存', async ({ open }) => {
  const srv = await serve(6182);
  const { c, page } = await open();
  await pack(page, srv.base, '联网时装的一条。');
  await page.evaluate(() => navigator.serviceWorker.ready);
  // 逐次询问，直到离线文件全部存好
  const stored = () => page.evaluate(async () => (await Promise.all((await caches.keys()).map(async (k) => (await (await caches.open(k)).keys()).length))).reduce((a, b) => a + b, 0));
  const files = await page.evaluate(async () => JSON.parse((await (await fetch('./sw.js')).text()).match(/const FILES = (\[.*?\]);/)[1]).length);
  for (let i = 0; (await stored()) < files; i++) {
    ok(i < 80, `离线文件应全部存好，应有 ${files} 个，实际 ${await stored()} 个`);
    await wait(250);
  }
  await srv.stop();
  await page.reload();
  await settle(page);
  await goto(page, srv.base + '#/bags');
  await page.getByText('联网时装的一条').waitFor();
  await pack(page, srv.base, '断网后装的，说的是失眠和早起。');
  await goto(page, srv.base + '#/matters');
  await page.locator('.need textarea').fill('昨晚又睡不着');
  await page.locator('.hit-card').getByText('断网后装的').waitFor();
  const serif = await page.evaluate(() => document.fonts.load('17px "Noto Serif SC Variable"', '囊').then((f) => f.length));
  ok(serif > 0, '断网时原文字体也应能加载');
  await c.close();
});

test('两个标签页同时开着，互相看得到改动', async ({ base, open }) => {
  const { c, page } = await open();
  const other = await c.newPage();
  await goto(page, base + '#/bags');
  await goto(other, base + '#/bags');
  const third = await c.newPage();
  await pack(third, base, '从另一个标签页装进来的。');
  await other.getByText('从另一个标签页装进来的').waitFor();
  await page.getByText('从另一个标签页装进来的').waitFor();
  await c.close();
});

test('两个标签页同时写同一份草稿，谁的字都不丢', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '写不出开头，就先写结尾。');
  await goto(page, base + '#/matters');
  await page.locator('.need textarea').fill('写一封辞职信');
  await page.getByRole('button', { name: '记成一件事，接着写' }).click();
  await page.locator('.draft textarea').first().fill('第一段。');
  await page.locator('.found').getByRole('button', { name: '用上这句' }).first().click();
  await page.locator('.draft textarea').nth(1).fill('第二段。');
  await wait(600);
  const other = await c.newPage();
  await goto(other, page.url());
  const a = page.locator('.draft textarea').first();
  const b = other.locator('.draft textarea').nth(1);
  await a.focus();
  await b.focus();
  for (let i = 0; i < 12; i++) {
    await Promise.all([a.pressSequentially('甲', { delay: 0 }), b.pressSequentially('乙', { delay: 0 })]);
    await wait(i % 4 === 3 ? 400 : 60);
  }
  await wait(900);
  const texts = (await dump(page)).matters[0].blocks.filter((x) => x.k === 'mine').map((x) => x.text);
  eq(texts, ['第一段。' + '甲'.repeat(12), '第二段。' + '乙'.repeat(12)], '两边打的字都应保留');
  await c.close();
});

test('改了认出来的出处，原文也不会丢字', async ({ base, open }) => {
  const { c, page } = await open();
  const cases = [
    ['《慢一点说好》第三章', '答应之前先停三秒。', '《慢一点说好》第三章'],
    ['', '答应之前先停三秒。\n——《慢一点说好》', ''],
    ['我记错了的书', '答应之前先停三秒。\n——《慢一点说好》', '我记错了的书'],
  ];
  for (const [typed, text, from] of cases) {
    await goto(page, base + '#/add');
    await page.locator('main textarea.original').fill('答应之前先停三秒。\n——《慢一点说好》');
    await page.locator('#from-big').fill(typed);
    await page.getByRole('button', { name: '装进去' }).click();
    await page.locator('.packed').waitFor();
    const { bags } = await dump(page);
    eq([bags.length, bags[0].text, bags[0].from], [1, text, from], `出处改成「${typed}」时`);
    await goto(page, `${base}#/b/${bags[0].id}`);
    await page.getByRole('button', { name: '删掉' }).click();
    await page.locator('dialog').getByRole('button', { name: '删掉' }).click();
    await wait(150);
  }
  await c.close();
});

test('同一段话贴两次不会重复装，只记一笔', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '同一段话，\n换行不一样也算。', '原来写的签');
  await goto(page, base + '#/add');
  await page.locator('main textarea.original').fill('同一段话， 换行不一样也算。');
  await page.locator('main textarea.mine').fill('后来写的签');
  await page.getByRole('button', { name: '装进去' }).click();
  await page.getByRole('heading', { name: '又遇见一次' }).waitFor();
  let { bags } = await dump(page);
  eq([bags.length, bags[0].when, bags[0].log.map((x) => x.k), bags[0].log[1].was], [1, '后来写的签', ['again', 'when'], '原来写的签'], '用新签，原来的签留底');
  await page.getByRole('link', { name: '装一只', exact: true }).click();
  await page.locator('main textarea.original').waitFor();
  await pack(page, base, '不，要放弃。');
  await pack(page, base, '不要放弃。');
  ({ bags } = await dump(page));
  eq(bags.length, 3, '只差一个标点、意思相反的两段话，都要装进去');
  await c.close();
});

test('怪内容不出乱子：网页代码、超长文章、纯链接、空白', async ({ base, open }) => {
  const { c, page } = await open();
  const evil = '<img src=x onerror="document.title=\'坏了\'"><script>document.title="坏了"</script> 这是一段带代码的话';
  await pack(page, base, evil);
  const long = Array.from({ length: 1500 }, (_, i) => `这是第 ${i + 1} 句，讲的是怎样把一件很长的事说清楚。`).join('');
  await pack(page, base, long);
  await pack(page, base, 'https://example.com/a?b=1&c=2');
  await goto(page, base + '#/add');
  await page.locator('main textarea.original').fill('   \n  ');
  ok(await page.getByRole('button', { name: '装进去' }).isDisabled(), '空白内容不能装');
  await goto(page, base + '#/bags');
  await page.getByText('onerror').first().waitFor();
  ok(!(await page.title()).includes('坏了'), '网页代码只能当文字显示');
  eq(await page.locator('.bag-row img').count(), 0, '不应生成图片元素');
  const { bags } = await dump(page);
  eq([bags.length, bags.find((b) => b.text.length > 9999).text === long, bags.find((b) => b.url)?.url], [3, true, 'https://example.com/a?b=1&c=2'], '三条都应原样保存');
  await c.close();
});

test('窄屏和超长内容：没有横向滚动', async ({ base, open }) => {
  const { c, page } = await open({ viewport: { width: 340, height: 700 } });
  const flat = async (where) => eq(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth), 0, `${where}不应横向滚动`);
  await goto(page, base);
  await page.locator('.capture textarea.original').fill(`一段话。\n——${'很长的出处'.repeat(8)}\nhttps://example.com/${'verylong'.repeat(40)}`);
  await page.locator('#when-big').fill('特别长的一个签'.repeat(12));
  await flat('填写时');
  await page.getByRole('button', { name: '装进去' }).click();
  await page.locator('.packed').waitFor();
  await flat('装好后');
  for (const u of ['#/', '#/matters', '#/bags', '#/pour', '#/data', '?demo#/m/demo-talk', '?demo#/b/demo-refuse', '?demo#/open/demo-refuse']) {
    await goto(page, base + u);
    await flat(u);
  }
  await c.close();
});

test('输入法选词时按回车不会误保存', async ({ base, open }) => {
  const { c, page } = await open();
  await goto(page, base + '#/add');
  await page.locator('main textarea.original').fill('一段话');
  const w = page.locator('main textarea.mine');
  await w.focus();
  await w.evaluate((el) => el.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', isComposing: true, bubbles: true, cancelable: true })));
  await wait(150);
  eq(await page.locator('.packed').count(), 0, '选词回车不应保存');
  await w.press('Enter');
  await page.locator('.packed').waitFor();
  await c.close();
});

test('写不进浏览器时明确报警，字还在', async ({ base, open, problems }) => {
  const { c, page } = await open();
  await goto(page, base + '#/add');
  await page.evaluate(() => {
    window.realPut = IDBObjectStore.prototype.put;
    IDBObjectStore.prototype.put = function () {
      throw new DOMException('空间不足', 'QuotaExceededError');
    };
  });
  await page.locator('main textarea.original').fill('这段话不能丢');
  await page.getByRole('button', { name: '装进去' }).click();
  await page.getByText('没能存进浏览器').waitFor();
  eq(await page.locator('main textarea.original').inputValue(), '这段话不能丢', '没存进去的字应留在输入框里');
  await page.evaluate(() => (IDBObjectStore.prototype.put = window.realPut));
  await page.getByRole('button', { name: '装进去' }).click();
  await page.getByRole('heading', { name: '装好了', exact: true }).waitFor();
  eq((await dump(page)).bags.map((b) => [b.text, b.log.length]), [['这段话不能丢', 0]], '恢复以后重试应正常装进去，只有一只');
  problems.length = 0;
  await c.close();
});

test('网页书签带着选中文字、标题和链接装进来', async ({ base, open }) => {
  const { c, page } = await open();
  await goto(page, base + '#/data');
  const code = await page.locator('a.grab').getAttribute('href');
  await page.goto(base + 'icon.svg');
  await page.goto('about:blank');
  await page.setContent('<title>一篇文章的标题</title><p id="p">选中的这句话。</p>');
  await page.evaluate(() => getSelection().selectAllChildren(document.getElementById('p')));
  const [pop] = await Promise.all([page.waitForEvent('popup'), page.evaluate((s) => (0, eval)(s.replace(/^javascript:/, '')), code)]);
  await settle(pop);
  eq([await pop.locator('main textarea.original').inputValue(), await pop.locator('#from-big').inputValue()], ['选中的这句话。', '一篇文章的标题'], '应带上文字和标题');
  await goto(page, `${base}#/add?${new URLSearchParams({ text: '慢，是为了不用回头。\n——老木匠', from: '一篇文章的标题', url: 'https://example.com/a' })}`);
  await page.getByRole('button', { name: '装进去' }).click();
  await page.locator('.packed').waitFor();
  const [b] = (await dump(page)).bags;
  eq([b.text, b.from, b.url], ['慢，是为了不用回头。\n——老木匠', '一篇文章的标题', 'https://example.com/a'], '文字里自带的署名没被出处栏接住时，应留在原文里');
  await c.close();
});

test('日子读错了，一点就能改，改回来也行；换成新的签重新读', async ({ base, open }) => {
  const { c, page } = await open();
  await page.clock.install({ time: new Date('2026-12-22T09:00:00+08:00') });
  await goto(page, base + '#/add');
  await page.locator('main textarea.original').fill('先问一句“你最近在忙什么”，比找话题管用。');
  await page.locator('main textarea.mine').fill('周末聚会冷场的时候');
  await page.getByText('会挑周末来找你').waitFor();
  await page.getByRole('button', { name: '这不是日子' }).click();
  await page.getByText('不当日子看').waitFor();
  await page.getByRole('button', { name: '装进去' }).click();
  await page.getByText('明天来找你').waitFor();
  let [b] = (await dump(page)).bags;
  eq([b.plain, b.due], [true, '2026-12-23'], '不当日子看，就照没写日子的排');
  await goto(page, `${base}#/b/${b.id}`);
  await page.getByRole('button', { name: '还是当日子' }).click();
  await page.getByText('会挑周末来找你').waitFor();
  await wait(150);
  [b] = (await dump(page)).bags;
  eq([!!b.plain, b.due, b.log.length], [false, '2026-12-26', 0], '改回来就按周末');
  await page.locator('.when-edit textarea').fill('');
  await page.locator('.when-edit textarea').press('Enter');
  await wait(150);
  eq((await dump(page)).bags[0].when, '', '签可以去掉');
  // 说好的日子已经过了，再打开时照实说，不把"明天"重新算一遍
  await page.locator('.when-edit textarea').fill('明天出门前');
  await page.locator('.when-edit textarea').press('Enter');
  await wait(150);
  await page.clock.setFixedTime(new Date('2026-12-27T09:00:00+08:00'));
  await page.reload();
  await settle(page);
  await page.getByText('你写的日子是 12 月 23 日，已经过了').waitFor();
  await c.close();
});

test('示例：处处有标记，不进备份；拨过时间以后带回来的，日子也对', async ({ base, open }) => {
  const { c, page } = await open();
  await goto(page, base + '?demo');
  await page.locator('.rack a').first().waitFor();
  eq(await page.locator('.rack .badge').count(), await page.locator('.rack li').count(), '挂着的每一只都应有标记');
  await page.locator('.rack a').first().click();
  await page.locator('.ritual .badge').waitFor();
  await page.getByRole('button', { name: '拆开' }).click();
  await page.locator('.slip .badge').waitFor();
  await goto(page, base + '?demo#/m/demo-talk');
  await page.locator('.hit-card').first().waitFor();
  eq(await page.locator('.hit-card .badge').count(), await page.locator('.hit-card').count(), '找上来的每一只都应有标记');
  await goto(page, base + '?demo#/data');
  ok(await page.getByRole('button', { name: '导出备份' }).isDisabled(), '只有示例时，没有可导出的');
  await page.getByRole('button', { name: '拨到 3 天后' }).click();
  await pack(page, base + '?demo', '拨到三天后写的一条。');
  await goto(page, base + '?demo#/data');
  const [dl] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: '导出备份' }).click()]);
  const file = join(TMP, `demo-${Date.now()}.json`);
  await dl.saveAs(file);
  const out = JSON.parse(readFileSync(file, 'utf8'));
  eq([out.bags.map((b) => b.text), out.matters.length], [['拨到三天后写的一条。'], 0], '备份里只应有自己写的');
  await page.getByRole('button', { name: '清除示例' }).click();
  await page.getByRole('button', { name: '带回去' }).click();
  await page.waitForURL((u) => !u.search.includes('demo'));
  await settle(page);
  const [b] = (await dump(page)).bags;
  const [now, tomorrow] = await page.evaluate(() => {
    const d = new Date();
    d.setDate(d.getDate() + 1);
    const p = (n) => String(n).padStart(2, '0');
    return [Date.now(), `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`];
  });
  ok(Math.abs(b.created - now) < 120_000, '装进来的时刻应回到现在');
  eq(b.due, tomorrow, '应是真实的明天来');
  await c.close();
});

test('地址被改坏、文件不是文字，都说得清楚，页面不会白掉', async ({ base, open }) => {
  const { c, page } = await open();
  for (const bad of ['#/b/%E0%A4%A', '#/m/%', '#/open/%zz']) {
    await goto(page, base + bad);
    await page.getByRole('heading', { name: /不在了/ }).waitFor();
  }
  await goto(page, base + '#/没有这一页');
  await page.locator('main').getByRole('heading').first().waitFor();
  await goto(page, base + '#/pour');
  const give = (name, bytes) => page.locator('.pour input[type=file]').setInputFiles({ name, mimeType: 'application/octet-stream', buffer: Buffer.from(bytes) });
  await give('笔记.docx', [0x50, 0x4b, 3, 4, 20, 0, 6, 0]);
  await page.getByText('这是 Word、Excel 或压缩文件').waitFor();
  await give('书.pdf', '%PDF-1.7 ...');
  await page.getByText('这是 PDF，读不出文字').waitFor();
  await give('空.txt', '');
  await page.getByText('这个文件是空的').waitFor();
  eq(await page.locator('main textarea').inputValue(), '', '读不出来的文件不应倒进任何东西');
  await page.locator('main textarea').fill('先贴了一段还没装');
  await give('真.txt', '一条\n\n两条\n\n三条');
  await page.getByRole('heading', { name: '会装成 3 只' }).waitFor();
  await page.getByRole('button', { name: '换回刚才贴的' }).click();
  eq(await page.locator('main textarea').inputValue(), '先贴了一段还没装', '被文件换掉的内容应能换回来');
  await c.close();
});

test('只用键盘也走得通：删掉后焦点落在撤销上，换页后从正文开始', async ({ base, open }) => {
  const { c, page } = await open();
  await pack(page, base, '    首行有缩进的一段，\n    第二行也有。');
  let { bags } = await dump(page);
  eq(bags[0].text, '    首行有缩进的一段，\n    第二行也有。', '缩进应原样保存');
  await goto(page, `${base}#/b/${bags[0].id}`);
  await page.getByRole('button', { name: '删掉' }).focus();
  await page.keyboard.press('Enter');
  await page.locator('dialog').getByRole('button', { name: '删掉' }).focus();
  await page.keyboard.press('Enter');
  await page.waitForFunction(() => document.activeElement?.textContent === '撤销');
  await page.keyboard.press('Enter');
  await wait(200);
  ({ bags } = await dump(page));
  eq(bags.length, 1, '按回车就能找回');
  await page.waitForFunction(() => !('hush' in document.documentElement.dataset));
  await page.locator('.bag-row').first().focus();
  await page.keyboard.press('Enter');
  await page.waitForFunction(() => document.activeElement?.id === 'main');
  await c.close();
});

test('同一刻连点两次，只装一只、只记一件事', async ({ base, open }) => {
  const { c, page } = await open();
  await goto(page, base + '#/add');
  await page.locator('main textarea.original').fill('借出去的钱，数目要以不还也不心疼为准。');
  await page.evaluate(() => {
    const b = [...document.querySelectorAll('main button')].find((x) => x.textContent === '装进去');
    b.click();
    b.click();
  });
  await page.locator('.packed').waitFor();
  await wait(200);
  const { bags } = await dump(page);
  eq([bags.length, bags[0].log.length], [1, 0], '不应装两只，也不应记成“又遇见”');
  await goto(page, base + '#/matters');
  await page.locator('.need textarea').fill('要不要借钱给表弟');
  await page.evaluate(() => {
    const b = [...document.querySelectorAll('main button')].find((x) => x.textContent.startsWith('记成一件事'));
    b.click();
    b.click();
  });
  await page.locator('.draft').waitFor();
  await wait(200);
  eq((await dump(page)).matters.length, 1, '也不应记成两件事');
  await c.close();
});

test('机器很慢时，换页以后一能点就点，不会没反应', async ({ base, open }) => {
  const { c, page } = await open();
  await goto(page, base + '#/pour');
  await page.locator('main textarea').fill(LIST.slice(0, 3).join('\n\n'));
  await page.getByRole('button', { name: '装进 3 只' }).click();
  await page.locator('.packed').waitFor();
  await goto(page, base);
  const cdp = await c.newCDPSession(page);
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 6 });
  await page.locator('.rack a').first().click();
  // 每次都在保护一解除的那一刻点，动画层还盖着的话，这一下就会丢
  const press = async (name) => {
    await page.waitForFunction(() => !('hush' in document.documentElement.dataset));
    const b = await page.getByRole('button', { name }).boundingBox();
    await page.mouse.click(b.x + b.width / 2, b.y + b.height / 2);
    await wait(60);
  };
  for (let i = 0; i < 3; i++) {
    await page.getByRole('button', { name: '拆开' }).waitFor();
    await press('拆开');
    await page.getByRole('button', { name: /^想起来了/ }).waitFor();
    await press(/^想起来了/);
  }
  await cdp.send('Emulation.setCPUThrottlingRate', { rate: 1 });
  await page.getByRole('heading', { name: '今天的都看过了' }).waitFor();
  eq((await dump(page)).bags.map((b) => b.log.length), [1, 1, 1], '每一下都应算数，而且只算一次');
  await c.close();
});
