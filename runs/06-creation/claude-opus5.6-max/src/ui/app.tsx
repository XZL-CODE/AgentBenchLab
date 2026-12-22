import { useEffect, useState } from 'preact/hooks';
import { boot, DEMO, bags, fastForward, fatal, leaveDemo, matters, phase, shiftedDays, trouble } from '../state.ts';
import { keep } from '../kept.ts';
import { ask, Asker, Link, Toasts } from './bits.tsx';
import { BagPage } from './bag.tsx';
import { BagsPage } from './bags.tsx';
import { Capture } from './capture.tsx';
import { DataPage } from './data.tsx';
import { TodayPage } from './home.tsx';
import { MatterPage, MattersPage } from './matters.tsx';
import { OpenPage } from './open.tsx';
import { PourPage } from './pour.tsx';
import { Pouch } from './pouch.tsx';
import { go, route, type Page } from './router.ts';

const NAV: [string, string, Page[]][] = [
  ['/', '今天', ['today', 'open']],
  ['/matters', '手头的事', ['matters', 'matter']],
  ['/bags', '全部锦囊', ['bags', 'bag']],
  ['/data', '数据', ['data']],
];

const TITLE: Record<Page, string> = {
  today: '今天', add: '装一只', pour: '一次倒进来', open: '拆一只', matters: '手头的事', matter: '手头的事', bags: '全部锦囊', bag: '一只锦囊', data: '数据与设置',
};

export function App() {
  useEffect(() => void boot(), []);
  const r = route.value;
  useEffect(() => {
    document.title = `${TITLE[r.page]}${DEMO ? '（示例）' : ''} · 锦囊`;
  }, [r]);

  // 在任何页面直接粘贴，就当作要装一只
  useEffect(() => {
    const paste = (e: ClipboardEvent) => {
      if ((e.target as HTMLElement).closest('input,textarea,dialog')) return;
      const text = e.clipboardData?.getData('text/plain').trim();
      if (!text) return;
      e.preventDefault();
      go(`/add?${new URLSearchParams({ text })}`);
    };
    addEventListener('paste', paste);
    return () => removeEventListener('paste', paste);
  }, []);

  if (phase.value === 'broken') return <Broken />;
  return (
    <>
      {DEMO && <DemoBar />}
      <header class="bar">
        <a class="skip" href="#main" onClick={(e) => (e.preventDefault(), document.getElementById('main')?.focus())}>
          跳到正文
        </a>
        <a class="brand" href="#/" aria-label="锦囊，回到今天">
          <Pouch id="brand-7" />
          <span>锦囊</span>
        </a>
        <nav aria-label="主导航">
          {NAV.map(([to, name, pages]) => (
            <Link key={to} to={to} class={pages.includes(r.page) ? 'on' : ''}>
              {name}
            </Link>
          ))}
        </nav>
        <Link to="/add" class="btn main add">
          装一只
        </Link>
      </header>
      {trouble.value && r.page !== 'add' && (
        <p class="alarm" role="alert">
          刚才的改动没能存进浏览器：{trouble.value}。现在关掉页面会丢，请先到“数据”里导出备份。
        </p>
      )}
      {phase.value === 'loading' ? <main id="main" tabIndex={-1} class="page narrow loading" aria-busy="true" /> : <Current />}
      <Toasts />
      <Asker />
    </>
  );
}

function Current() {
  const { page, id, query, visit } = route.value;
  switch (page) {
    case 'today':
      return <TodayPage key={visit} />;
    case 'add':
      return <AddPage key={visit} incoming={id === 'in'} query={query} />;
    case 'pour':
      return <PourPage />;
    case 'open':
      return <OpenPage key={id} id={id} />;
    case 'matters':
      return <MattersPage />;
    case 'matter':
      return <MatterPage key={id} id={id} />;
    case 'bags':
      return <BagsPage />;
    case 'bag':
      return <BagPage key={id} id={id} />;
    case 'data':
      return <DataPage />;
  }
}

/**
 * 从别处带着内容来的（网页书签、直接粘贴）单独放一格，
 * 不去碰你自己没写完的那份；地址里的内容取出来就抹掉，刷新也不会丢掉后来写的。
 */
function AddPage({ incoming, query }: { incoming: boolean; query: URLSearchParams }) {
  // 只在刚进来时取一次，之后重绘不能再拿地址里的旧内容盖掉新写的
  const [carried] = useState(() => {
    const get = (k: string) => query.get(k) ?? '';
    const start = { text: get('text'), when: get('when'), from: get('from'), url: get('url') };
    if (!start.text && !start.url) return false;
    keep('incoming', { ...start, touched: !!(start.from || start.url) });
    history.replaceState(null, '', '#/add/in');
    return true;
  });
  return (
    <main id="main" tabIndex={-1} class="page narrow">
      <h1>装一只</h1>
      <Capture big autofocus slot={carried || incoming ? 'incoming' : 'compose'} onAgain={() => go('/add')} />
    </main>
  );
}

function DemoBar() {
  const mine = bags.value.filter((b) => !b.sample).length + matters.value.filter((m) => !m.sample).length;
  const leave = async () => {
    if (!mine) {
      await leaveDemo(false);
      return;
    }
    const v = await ask('离开示例', `你在示例空间里自己写了 ${mine} 条。清除示例时，要把它们带回你自己的锦囊吗？`, [
      { name: '不要了，全部清除', value: 'drop', look: 'danger' },
      { name: '带回去', value: 'carry', look: 'main' },
    ]);
    if (v) await leaveDemo(v === 'carry');
  };
  return (
    <section class="demo-bar" aria-label="示例空间">
      <p>
        <b>示例空间</b>
        这里的内容是编写的，和你自己的分开存放。
        {shiftedDays.value > 0 && <span>时间已往后拨 {shiftedDays.value} 天。</span>}
      </p>
      <span class="row">
        <button type="button" onClick={() => fastForward(3)}>
          拨到 3 天后
        </button>
        <a href={location.pathname}>去我的锦囊</a>
        <button type="button" onClick={() => void leave()}>
          清除示例
        </button>
      </span>
    </section>
  );
}

function Broken() {
  return (
    <main id="main" tabIndex={-1} class="page narrow">
      <h1>打不开本机数据</h1>
      <p class="lead">{fatal.value}</p>
      <p>你的内容没有被改动。常见原因是无痕窗口、浏览器禁止了网站存储，或另一个标签页正在升级数据。处理后刷新再试。</p>
      <button type="button" class="btn main" onClick={() => location.reload()}>
        刷新
      </button>
    </main>
  );
}
