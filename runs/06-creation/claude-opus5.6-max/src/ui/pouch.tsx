/**
 * 锦囊的样子。颜色和织锦纹样由编号决定：同一只永远长一个样，不同的尽量不一样，
 * 这样人会先认出"那只青底水波的"，再想起里面写了什么。
 */
import type { JSX } from 'preact';
import { useMemo } from 'preact/hooks';
import { dice } from '../core/schedule.ts';

interface Dye {
  name: string;
  ground: string;
  motif: string;
  cord: string;
}

const DYES: Dye[] = [
  { name: '靛青', ground: '#21456b', motif: '#5684b0', cord: '#e2bd6d' },
  { name: '石榴红', ground: '#97303b', motif: '#cf7073', cord: '#f0d6a0' },
  { name: '松绿', ground: '#2b5a4a', motif: '#66997f', cord: '#e6c37d' },
  { name: '绛紫', ground: '#583059', motif: '#966394', cord: '#ecb79c' },
  { name: '秋香', ground: '#a07a24', motif: '#d6b765', cord: '#5e2c22' },
  { name: '黛色', ground: '#33434f', motif: '#6f8496', cord: '#dd8f6b' },
  { name: '赭石', ground: '#954a2b', motif: '#cf8a63', cord: '#f2dfb5' },
  { name: '天青', ground: '#3f7d90', motif: '#8dc0cd', cord: '#f3e3bd' },
  { name: '藕荷', ground: '#95617b', motif: '#cfa3b8', cord: '#f1e2c4' },
  { name: '竹青', ground: '#56763a', motif: '#9dbb78', cord: '#8a2f27' },
];

interface Weave {
  name: string;
  w: number;
  h: number;
  draw: (c: string) => JSX.Element;
}

const WEAVES: Weave[] = [
  {
    name: '龟背',
    w: 28,
    h: 48.5,
    draw: (c) => (
      <g fill="none" stroke={c} stroke-width="1.5">
        <path d="M14 0v8.1L0 16.2v16.1l14 8.1v8.1M14 8.1l14 8.1v16.1l-14 8.1" />
        <circle cx="14" cy="24.2" r="3.4" fill={c} stroke="none" />
        <circle cx="0" cy="0" r="3.4" fill={c} stroke="none" />
        <circle cx="28" cy="0" r="3.4" fill={c} stroke="none" />
        <circle cx="0" cy="48.5" r="3.4" fill={c} stroke="none" />
        <circle cx="28" cy="48.5" r="3.4" fill={c} stroke="none" />
      </g>
    ),
  },
  {
    name: '方胜',
    w: 26,
    h: 26,
    draw: (c) => (
      <g fill="none" stroke={c} stroke-width="1.5">
        <path d="M13 0 26 13 13 26 0 13Z" />
        <path d="M13 7.5 18.5 13 13 18.5 7.5 13Z" fill={c} stroke="none" />
      </g>
    ),
  },
  {
    name: '水波',
    w: 32,
    h: 16,
    draw: (c) => (
      <g fill="none" stroke={c} stroke-width="1.5">
        <path d="M0 16a16 16 0 0 1 32 0M5.5 16a10.5 10.5 0 0 1 21 0M11 16a5 5 0 0 1 10 0" />
        <path d="M-16 8a16 16 0 0 1 32 0M-10.500 8a10.500 10.500 0 0 1 21 0M16 8a16 16 0 0 1 32 0M21.500 8a10.500 10.500 0 0 1 21 0" opacity=".55" />
      </g>
    ),
  },
  {
    name: '回纹',
    w: 26,
    h: 26,
    draw: (c) => (
      <path d="M2 24V2h22v18H7V7h12v8h-7v-3" fill="none" stroke={c} stroke-width="1.8" />
    ),
  },
  {
    name: '连珠',
    w: 34,
    h: 34,
    draw: (c) => (
      <g fill={c}>
        <circle cx="17" cy="17" r="10.500" fill="none" stroke={c} stroke-width="1.5" />
        <path d="M17 11.500c1.600 2.700 2.800 3.900 5.500 5.500-2.700 1.600-3.900 2.800-5.500 5.500-1.600-2.700-2.800-3.900-5.500-5.500 2.700-1.600 3.900-2.800 5.500-5.500Z" />
        <circle cx="0" cy="0" r="2.600" />
        <circle cx="34" cy="0" r="2.600" />
        <circle cx="0" cy="34" r="2.600" />
        <circle cx="34" cy="34" r="2.600" />
      </g>
    ),
  },
  {
    name: '柿蒂',
    w: 36,
    h: 36,
    draw: (c) => {
      const petal = 'M0 0C-6-4-6-11 0-14 6-11 6-4 0 0Z';
      const flower = (x: number, y: number) => (
        <g transform={`translate(${x} ${y})`}>
          {[0, 90, 180, 270].map((r) => (
            <path key={r} d={petal} transform={`rotate(${r}) scale(.82)`} />
          ))}
        </g>
      );
      return (
        <g fill={c}>
          {flower(18, 18)}
          {flower(0, 0)}
          {flower(36, 0)}
          {flower(0, 36)}
          {flower(36, 36)}
        </g>
      );
    },
  },
  {
    name: '梅花',
    w: 38,
    h: 38,
    draw: (c) => {
      const flower = (x: number, y: number, r: number) => (
        <g transform={`translate(${x} ${y}) rotate(${r})`}>
          {[0, 72, 144, 216, 288].map((a) => (
            <circle key={a} cx="0" cy="-4.600" r="3.300" transform={`rotate(${a})`} />
          ))}
        </g>
      );
      return (
        <g fill={c}>
          {flower(10, 11, 8)}
          {flower(29, 30, 40)}
          <circle cx="30" cy="9" r="1.700" />
          <circle cx="9" cy="30" r="1.700" />
        </g>
      );
    },
  },
  {
    name: '间道',
    w: 22,
    h: 22,
    draw: (c) => (
      <g stroke={c} fill={c}>
        <path d="M4 0v22M8 0v22" stroke-width="1.500" fill="none" />
        <circle cx="16" cy="5.500" r="2" stroke="none" />
        <circle cx="16" cy="16.500" r="2" stroke="none" />
      </g>
    ),
  },
];

export function lookOf(id: string): { dye: Dye; weave: Weave; scale: number; turn: number } {
  const dye = DYES[Math.floor(dice(id + '·色') * DYES.length)]!;
  const weave = WEAVES[Math.floor(dice(id + '·纹') * WEAVES.length)]!;
  return { dye, weave, scale: 0.72 + dice(id + '·幅') * 0.4, turn: dice(id + '·向') < 0.3 ? 45 : 0 };
}

/** 读屏和悬停时用的名字，例如"靛青水波" */
export const lookName = (id: string): string => {
  const l = lookOf(id);
  return l.dye.name + l.weave.name;
};

const BODY_SHUT = 'M57 62C38 74 13 104 13 141c0 34 28 49 67 49s67-15 67-49c0-37-25-67-44-79Z';
const BODY_OPEN = 'M36 58C24 76 13 106 13 141c0 34 28 49 67 49s67-15 67-49c0-35-11-65-23-83-26 10-62 10-88 0Z';
const RUFFLE = 'M57 61C52 49 44 38 36 28c8 3 13-4 20 1 5-7 14-3 18-7 3-2 9-2 12 0 4 4 13 0 18 7 7-5 12 2 20-1-8 10-16 21-21 33Z';

let serial = 0;

export interface PouchProps {
  id: string;
  open?: boolean;
  /** 盖过几次"用"字印 */
  used?: number;
  rest?: boolean;
  class?: string;
  /** 换页时，同一只锦囊连续地移动过去 */
  follow?: boolean;
}

export function Pouch({ id, open = false, used = 0, rest = false, class: cls = '', follow = false }: PouchProps) {
  const look = useMemo(() => lookOf(id), [id]);
  const uid = useMemo(() => `p${(serial += 1)}`, []);
  const { dye, weave, scale, turn } = look;
  const fill = `url(#${uid}w)`;
  return (
    <svg class={`pouch ${open ? 'is-open' : ''} ${rest ? 'is-rest' : ''} ${cls}`} viewBox="0 0 160 200" aria-hidden="true" style={follow ? { viewTransitionName: `pouch-${id.replace(/[^\w-]/g, '')}` } : undefined}>
      <defs>
        <pattern id={`${uid}w`} width={weave.w} height={weave.h} patternUnits="userSpaceOnUse" patternTransform={`translate(80 126) rotate(${turn}) scale(${scale.toFixed(2)})`}>
          <rect width={weave.w} height={weave.h} fill={dye.ground} />
          {weave.draw(dye.motif)}
        </pattern>
        <radialGradient id={`${uid}s`} cx=".36" cy=".3" r=".85">
          <stop offset="0" stop-color="#fff" stop-opacity=".2" />
          <stop offset=".45" stop-color="#fff" stop-opacity="0" />
          <stop offset="1" stop-color="#0b1418" stop-opacity=".34" />
        </radialGradient>
      </defs>
      {open ? (
        <g>
          <path d="M34 63C26 54 24 46 27 40c7 5 12-2 19 2 6-7 13-2 18-6 5 3 10-2 16-2s11 5 16 2c5 4 12-1 18 6 7-4 12 3 19-2 3 6 1 14-7 23Z" fill={fill} />
          <path d="M34 63C26 54 24 46 27 40c7 5 12-2 19 2 6-7 13-2 18-6 5 3 10-2 16-2s11 5 16 2c5 4 12-1 18 6 7-4 12 3 19-2 3 6 1 14-7 23Z" fill="#0b1418" opacity=".42" />
          <g class="pouch-slip">
            <path d="M54 2h52v96H54Z" fill="#fbf8ee" />
            <path d="M54 2h52v96H54Z" fill="none" stroke="#0b1418" stroke-opacity=".16" />
            <path d="M97 12v32M88 12v32M79 12v24M70 12v32M61 12v16" stroke="#3a4a50" stroke-opacity=".5" stroke-width="2.400" stroke-dasharray="4 2.600" />
          </g>
          <path d={BODY_OPEN} fill={fill} />
          <path d={BODY_OPEN} fill={`url(#${uid}s)`} />
          <path d="M36 62c-7-2-12 1-15-4 8-1 10-8 17-6 26 9 58 9 84 0 7-2 9 5 17 6-3 5-8 2-15 4-26 11-62 11-88 0Z" fill={fill} />
          <path d="M36 62c-7-2-12 1-15-4 8-1 10-8 17-6 26 9 58 9 84 0 7-2 9 5 17 6-3 5-8 2-15 4-26 11-62 11-88 0Z" fill="#fff" opacity=".1" />
          <path d="M40 71c-9 12-12 24-8 41M120 71c7 9 9 17 8 28" fill="none" stroke={dye.cord} stroke-width="3" stroke-linecap="round" />
          <path d="M29 111l7-1 4 23-10 2ZM124 98l8 1-1 23-10-1Z" fill={dye.cord} />
        </g>
      ) : (
        <g>
          <path d={BODY_SHUT} fill={fill} />
          <path d={BODY_SHUT} fill={`url(#${uid}s)`} />
          <path d={RUFFLE} fill={fill} />
          <path d={RUFFLE} fill="#0b1418" opacity=".16" />
          <path d="M66 60c-3-10-7-20-11-28M80 59V25M94 60c3-10 7-20 11-28M65 66c-6 9-12 19-16 30M95 66c6 9 12 19 16 30M80 67v24" fill="none" stroke="#0b1418" stroke-opacity=".3" stroke-width="1.600" stroke-linecap="round" />
          <g class="pouch-cord" fill="none" stroke={dye.cord} stroke-linecap="round" stroke-width="3.200">
            <path d="M56 62c8 5 40 5 48 0" stroke-width="5.500" />
            <path d="M80 65C62 52 52 66 60 72c6 4 14-1 20-7ZM80 65c18-13 28 1 20 7-6 4-14-1-20-7Z" />
            <path d="M79 66c-3 14-9 22-13 35M81 66c4 15 8 25 11 41" />
          </g>
          <path d="M62 100l8 2-4 24-10-3ZM88 106l8-1 6 24-11 2Z" fill={dye.cord} />
          <circle cx="80" cy="65" r="4.200" fill={dye.cord} />
        </g>
      )}
      {used > 0 && (
        <g transform="translate(103 146) rotate(-7)">
          <rect x="0" y="0" width="31" height="31" rx="4" fill="#b3261e" />
          <rect x="2.600" y="2.600" width="25.800" height="25.800" rx="2.500" fill="none" stroke="#fbeee6" stroke-width="1.400" />
          <path d="M8.500 7.500h14v16.500M8.500 7.500v10c0 3-.6 5-2 7M8.500 12.800h14M8.500 18h14M15.500 7.500v16" fill="none" stroke="#fbeee6" stroke-width="2" stroke-linecap="round" />
        </g>
      )}
    </svg>
  );
}
