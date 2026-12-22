/** 数据与设置：存在哪、怎么备份、怎么清空 */
import { useEffect, useState } from 'preact/hooks';
import { readBackup, toBackup, toMarkdown } from '../core/backup.ts';
import { dayOf, sayAgo } from '../core/day.ts';
import { applyMerge, bags, changeSettings, DEMO, flushMatter, matters, newId, now, settings, today, wipe } from '../state.ts';
import { ask, download, toast } from './bits.tsx';

const stamp = (): string => dayOf(now()).replaceAll('-', '');

const size = (n: number): string => (n < 1024 * 1024 ? `${Math.max(1, Math.round(n / 1024))} KB` : `${(n / 1024 / 1024).toFixed(1)} MB`);

export const bookmarklet = (): string =>
  `javascript:(()=>{const q=new URLSearchParams({text:String(getSelection()).trim(),from:document.title,url:location.href});window.open('${location.origin}${location.pathname}#/add?'+q,'jinnang','width=600,height=760')})()`;

export function DataPage() {
  const [used, setUsed] = useState('');
  const [kept, setKept] = useState<boolean | null>(null);
  useEffect(() => {
    void navigator.storage?.persisted?.().then(setKept);
  }, []);
  useEffect(() => {
    setUsed(size(new Blob([JSON.stringify([bags.value, matters.value])]).size));
  }, [bags.value, matters.value]);
  // 示例是编写的，不导出，免得以后混进你自己的内容里分不出来
  const mine = { bags: bags.value.filter((b) => !b.sample), matters: matters.value.filter((m) => !m.sample) };
  const nothing = !mine.bags.length && !mine.matters.length;

  const save = () => {
    flushMatter();
    download(`锦囊备份-${stamp()}.json`, JSON.stringify(toBackup(bags.value, matters.value, now(), settings.value.daily), null, 1), 'application/json');
    changeSettings({ backedUp: now() });
    toast('备份文件已交给浏览器下载');
  };
  const load = async (input: HTMLInputElement) => {
    const f = input.files?.[0];
    input.value = '';
    if (!f) return;
    try {
      const m = readBackup(await f.text(), bags.value, matters.value, now(), newId);
      if (!m.bags.length && !m.matters.length) {
        toast(m.same ? '备份里的内容这里都有，不用导入' : m.broken ? '这份备份里没有读得出来的内容' : '这份备份是空的');
        return;
      }
      const v = await ask(
        '导入这份备份？',
        <>
          <p>{[m.fresh ? `新加 ${m.fresh} 只锦囊` : '', m.freshMatters ? `新加 ${m.freshMatters} 件手头的事` : '', m.joined ? `${m.joined} 条两边都有，把记录合在一起` : ''].filter(Boolean).join('，') || '有些内容两边不一样'}。</p>
          {m.both + m.bothMatters > 0 && <p>{m.both + m.bothMatters} 条两边写得不一样，两份都会留着。</p>}
          {m.same > 0 && <p>{m.same} 条这里已经有了，不动。</p>}
          {m.broken > 0 && <p>{m.broken} 条读不出来，会跳过。</p>}
          <p>你现在的内容一个字都不会少。</p>
        </>,
        [{ name: '导入', value: 'yes', look: 'main' }],
      );
      if (v === 'yes') toast((await applyMerge(m)) ? `导入好了，现在一共 ${bags.value.length} 只` : '没有写进去，现有内容没变');
    } catch (e) {
      toast(e instanceof Error ? e.message : '读不出这个文件');
    }
  };
  const clear = async () => {
    const v = await ask(
      '清空全部内容？',
      <>
        <p>
          会删掉这个浏览器里的 {bags.value.length} 只锦囊、{matters.value.length} 件手头的事，还有没写完的草稿和设置，不能撤销。
        </p>
        {!nothing && <p>需要的话先导出一份备份。</p>}
      </>,
      [...(nothing ? [] : [{ name: '先导出备份', value: 'save' }]), { name: '全部清空', value: 'yes', look: 'danger' as const }],
    );
    if (v === 'save') save();
    if (v !== 'yes') return;
    await wipe();
    toast('已经清空');
  };
  const last = settings.value.backedUp;
  return (
    <main id="main" tabIndex={-1} class="page narrow data">
      <h1>数据与设置</h1>

      <section>
        <h2>内容放在哪</h2>
        <p>
          {bags.value.length} 只锦囊、{matters.value.length} 件手头的事，约 {used}，全部存在这个浏览器里，没有上传到任何地方。
        </p>
        <p class="note">
          浏览器按地址存东西。请一直用 <code>{location.origin}</code> 打开；换浏览器、换电脑、用无痕窗口或换个端口，看到的会是另一个空的锦囊袋。
          {kept === false && !DEMO && ' 浏览器目前没有承诺长期保留，磁盘很满时有可能清理，建议隔一阵导出一份备份。'}
          {kept && ' 浏览器已经同意长期保留这些内容。'}
        </p>
      </section>

      <section>
        <h2>备份和搬家</h2>
        <p>{last ? `上次导出是${sayAgo(dayOf(last), today.value)}。` : bags.value.length ? '还没有导出过。' : ''}备份文件可以原样导回来，也可以搬到另一台电脑。</p>
        {DEMO && <p class="note">示例不会导出，只导出你自己在这里写的。{nothing && '你还没在示例空间里写过东西。'}</p>}
        <div class="row">
          <button type="button" class="btn main" disabled={nothing} onClick={save}>
            导出备份
          </button>
          <label class="btn file-btn">
            导入备份
            <input type="file" accept=".json,application/json" onChange={(e) => void load(e.currentTarget)} />
          </label>
          <button type="button" class="btn" disabled={nothing} onClick={() => (flushMatter(), download(`锦囊-${stamp()}.md`, toMarkdown(mine.bags, mine.matters, now()), 'text/markdown'))}>
            导出成 Markdown
          </button>
        </div>
        <p class="note">Markdown 是给人读的，离开这个软件也能打开，但不能导回来。</p>
      </section>

      <section>
        <h2>每天最多来几只</h2>
        <div class="seg" role="group" aria-label="每天最多来几只">
          {[1, 3, 5].map((n) => (
            <button type="button" key={n} class={settings.value.daily === n ? 'on' : ''} aria-pressed={settings.value.daily === n} onClick={() => changeSettings({ daily: n })}>
              {n} 只
            </button>
          ))}
        </div>
        <p class="note">隔几天没来也不会积压，回来那天还是这个数。你在签上写了具体日子的，到那天一定会来，不占这个名额。</p>
      </section>

      <section>
        <h2>在别的网页上直接装</h2>
        <p>把下面这个按钮拖到浏览器的书签栏。以后在任何网页上选中一段话，点一下它，就会带着标题和链接装进来。</p>
        <p>
          <a
            class="btn grab"
            href={bookmarklet()}
            onClick={(e) => {
              e.preventDefault();
              toast('要拖到书签栏才有用，不是点它');
            }}
          >
            装进锦囊
          </a>
        </p>
        <p class="note">选中的文字直接从网页传到这个本机页面，不经过任何服务器。</p>
      </section>

      {!DEMO && (
        <section>
          <h2>示例</h2>
          <p>
            <a href="?demo">打开示例空间</a>，看看用了三周是什么样。示例存在另一个地方，不会混进你的内容，看完可以一键清除。
          </p>
        </section>
      )}

      <section class="danger-zone">
        <h2>清空</h2>
        {DEMO ? (
          <p>这里是示例空间。点页面最上面的“清除示例”，示例就整个删掉，你自己的锦囊不受影响。</p>
        ) : (
          <button type="button" class="btn danger" onClick={() => void clear()}>
            清空全部内容
          </button>
        )}
      </section>

      <p class="note foot">
        <a href="./licenses.txt">字体和词表的来源与许可</a>
      </p>
    </main>
  );
}
