import type { Day } from './day.ts';

/** 一只锦囊：一段原文，加上（可以不写的）什么时候拆 */
export interface Bag {
  id: string;
  /** 原文，一字不改地保存 */
  text: string;
  /** 用户自己写的"什么时候拆"，没写是空字符串 */
  when: string;
  /** 这行签是哪天写的。"下周三""三天后"要从那天算起；没有记录就按装进来那天 */
  whenDay?: Day;
  /** 用户说过"这不是日子"：签里的字只当处境看，不再读出日期 */
  plain?: true;
  /** 出处：书名、作者、谁说的。空字符串表示没写 */
  from: string;
  /** 原文链接，只收 http/https */
  url: string;
  /** 用户点出来的、最打动自己的句子，记录在原文中的位置 */
  marks: [number, number][];
  /** 装进来的时刻（毫秒） */
  created: number;
  /** 最后一次改动的时刻，导入合并时用来判断新旧 */
  updated: number;
  /** live 会主动来找你；rest 已放下，不再主动来 */
  state: 'live' | 'rest';
  /** 下一次来找你的日子 */
  due: Day;
  /** 当前间隔（天） */
  gap: number;
  /** 连续几次"今天先不拆" */
  skips: number;
  /** 后来：装进去以后发生过的事，按时间先后 */
  log: Later[];
  /** 示例空间里自带的内容 */
  sample?: true;
}

export type Later =
  /** was：拆之前的间隔。同一天改答案时，从它重新算 */
  | { t: number; k: 'open'; ok: boolean; guess?: string; was?: number }
  | { t: number; k: 'note'; text: string }
  /** was：用之前排定的日子。引文拿掉时恢复 */
  | { t: number; k: 'use'; matter: string; title: string; quote: string; was?: { due: Day; gap: number; skips: number } }
  | { t: number; k: 'again' }
  /** 换了签；was 是原来写的那行，你写过的字都留着 */
  | { t: number; k: 'when'; was: string }
  /** was：改之前的原文 */
  | { t: number; k: 'edit'; was?: string }
  | { t: number; k: 'rest' }
  | { t: number; k: 'wake' };

/** 手头的事：一句描述，加一份边写边用的草稿 */
export interface Matter {
  id: string;
  text: string;
  created: number;
  updated: number;
  /** 办完的时刻；没办完为 0 */
  done: number;
  blocks: Block[];
  /** 用户说过"不相关"的锦囊 */
  no: string[];
  sample?: true;
}

export type Block =
  | { id: string; k: 'mine'; text: string }
  /** 引用的原句：连同出处一起存一份，锦囊以后被删掉也不影响草稿 */
  | { id: string; k: 'quote'; text: string; bag: string; from: string; url: string };

export interface Settings {
  /** 每天最多来几只 */
  daily: number;
  /** 上次导出备份的时刻 */
  backedUp: number;
}

/** 今天来找你的几只。选定后当天不变，刷新也一样 */
export interface Today {
  day: Day;
  picks: string[];
  done: string[];
}

export const DEFAULT_SETTINGS: Settings = { daily: 3, backedUp: 0 };
