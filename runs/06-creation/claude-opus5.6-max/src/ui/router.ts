import { signal } from '@preact/signals';

export type Page = 'today' | 'add' | 'pour' | 'open' | 'matters' | 'matter' | 'bags' | 'bag' | 'data';

export interface Route {
  page: Page;
  id: string;
  query: URLSearchParams;
  /** 每次进入都加一，点当前页自己的链接时，页面也会重新开始 */
  visit: number;
}

const PAGES: Record<string, Page> = { '': 'today', add: 'add', pour: 'pour', open: 'open', matters: 'matters', m: 'matter', bags: 'bags', b: 'bag', data: 'data' };

let visits = 0;

/** 地址被手改坏时，按原样当编号用，不能让整个页面打不开 */
const decode = (s: string): string => {
  try {
    return decodeURIComponent(s);
  } catch {
    return s;
  }
};

function parse(): Route {
  const raw = location.hash.replace(/^#\/?/, '');
  const at = raw.indexOf('?');
  const [head = '', id = ''] = (at < 0 ? raw : raw.slice(0, at)).split('/');
  return { page: PAGES[head] ?? 'today', id: decode(id), query: new URLSearchParams(at < 0 ? '' : raw.slice(at + 1)), visit: ++visits };
}

export const route = signal<Route>(parse());

const calm = (): boolean => matchMedia('(prefers-reduced-motion: reduce)').matches;

let hushed = 0;
/** 画面刚换时，连点的第二下不该落到新按钮上 */
export function hush(ms = 380): void {
  document.documentElement.dataset.hush = '';
  clearTimeout(hushed);
  hushed = window.setTimeout(() => delete document.documentElement.dataset.hush, ms);
}

let turn = 0;
/** 让前后两个画面里的同一只锦囊连续地移动过去；浏览器不支持或用户不想要动画时直接切换 */
export function glide(update: () => void): void {
  hush();
  if (calm() || typeof document.startViewTransition !== 'function' || document.visibilityState !== 'visible') {
    update();
    return;
  }
  const mine = ++turn;
  const began = performance.now();
  // 动画没放完时，浏览器会把点击吞掉。先一直挡着，等真的能点了再放开
  hush(2000);
  const t = document.startViewTransition(() => {
    update();
    return new Promise<void>((r) => setTimeout(r, 0));
  });
  // 机器慢时动画会拖长，看着能点却没反应。最多等这么久，到点直接收尾
  const cut = setTimeout(() => t.skipTransition(), 420);
  // 连续点得太快时浏览器会放弃前一次动画，这不是错误
  t.ready.catch(() => {});
  void t.finished
    .catch(() => {})
    .then(() => {
      clearTimeout(cut);
      if (mine === turn) hush(Math.max(30, 380 - (performance.now() - began)));
    });
}

addEventListener('hashchange', () => {
  glide(() => {
    route.value = parse();
  });
  scrollTo(0, 0);
  // 换页后把焦点放到正文开头，用键盘和读屏的人不必从头再走一遍；页面自己要了焦点就不动
  setTimeout(() => {
    if (document.activeElement === document.body || !document.activeElement?.isConnected) document.getElementById('main')?.focus({ preventScroll: true });
  }, 60);
});

export const go = (path: string): void => {
  if (location.hash === `#${path}`) glide(() => (route.value = parse()));
  else location.hash = path;
};

// 点的是当前页自己的链接，地址不变，浏览器不会通知，自己重新进入一次
document.addEventListener('click', (e) => {
  const a = (e.target as HTMLElement).closest?.('a[href^="#"]');
  if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey) return;
  const to = a.getAttribute('href')!;
  if (to !== (location.hash || '#/')) return;
  e.preventDefault();
  go(to.slice(1));
  scrollTo(0, 0);
});

export const swap = (path: string): void => {
  history.replaceState(null, '', `#${path}`);
  route.value = parse();
};
