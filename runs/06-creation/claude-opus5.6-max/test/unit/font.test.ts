import { readdirSync, readFileSync } from 'node:fs';
import { expect, it } from 'vitest';

const root = new URL('../../', import.meta.url);
const read = (p: string) => readFileSync(new URL(p, root), 'utf8');

it('界面黑体覆盖了界面上的每一个字（漏了就重跑 tools/ui-font.py）', () => {
  const have = new Set(read('src/ui/fonts/jinnang-sans.txt'));
  const files = [
    ...readdirSync(new URL('src/ui', root)).filter((f) => f.endsWith('.tsx')).map((f) => `src/ui/${f}`),
    ...readdirSync(new URL('src/core', root)).filter((f) => !/^(sayings|stopwords|sample)\.ts$/.test(f)).map((f) => `src/core/${f}`),
    'src/state.ts',
    'index.html',
  ];
  const missing = new Set<string>();
  for (const f of files) {
    const text = read(f).replace(/\/\*[\s\S]*?\*\/|^\s*\/\/.*$/gm, '');
    for (const c of text) if (c.codePointAt(0)! > 0x7f && !have.has(c)) missing.add(c);
  }
  expect([...missing].join('')).toBe('');
});
