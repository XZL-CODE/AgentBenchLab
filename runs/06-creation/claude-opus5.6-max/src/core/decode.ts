/** 认出文本文件的编码。Windows 上存的旧笔记常是 GBK 或 UTF-16，按 UTF-8 硬读会变成乱码。 */

const strict = (label: string, buf: ArrayBuffer): string | null => {
  try {
    return new TextDecoder(label, { fatal: true }).decode(buf);
  } catch {
    return null;
  }
};

/** 最常用的字，简繁各取一些。解码对了，它们会大量出现；错了就几乎没有 */
const COMMON = new Set('的一是不了在人有我他这中大来上个国到说们为子和你地出道也时年得就那要下以生会自着去之过家学对可她里后小么心多天而能好都然没日于起还发成事只作当想看文无开手十用主行方又如前所本见经头面公同三已老从动两长知民样现分将外但身些与高意进把法此实回二理美点月明其种声全工己话儿者向情部正名定女问力机给等几很业最间新什打便位因重被走电四第門們這個國學會說對時實經後來發現點開關於過還讓給為與從當應該種樣麼');

const plain = (s: string): number => {
  let han = 0;
  let hit = 0;
  for (const c of s.slice(0, 20_000)) {
    if (c >= '\u3400' && c <= '\u9fff') {
      han++;
      if (COMMON.has(c)) hit++;
    }
  }
  return han ? hit / han : 0;
};

/** 不是文本的文件，按开头几个字节认出来，告诉人怎么办，不要倒进来一堆乱码 */
export function notText(buf: ArrayBuffer): string {
  const b = new Uint8Array(buf, 0, Math.min(8, buf.byteLength));
  const head = String.fromCharCode(...b);
  if (head.startsWith('PK\x03\x04') || head.startsWith('\xd0\xcf\x11\xe0')) return '这是 Word、Excel 或压缩文件，读不出文字。先在原来的软件里另存为纯文本（.txt）';
  if (head.startsWith('%PDF')) return '这是 PDF，读不出文字。先把要留的段落复制出来，贴进上面的框里';
  if (head.startsWith('\x89PNG') || head.startsWith('\xff\xd8\xff') || head.startsWith('GIF8') || head.startsWith('RIFF')) return '这是图片，认不出里面的字。先把文字抄出来或复制出来';
  return '';
}

export function decodeText(buf: ArrayBuffer): string {
  const b = new Uint8Array(buf);
  if (b[0] === 0xff && b[1] === 0xfe) return new TextDecoder('utf-16le').decode(buf);
  if (b[0] === 0xfe && b[1] === 0xff) return new TextDecoder('utf-16be').decode(buf);
  const utf8 = strict('utf-8', buf);
  // 中间夹着大量零字节的，是没写标记的 UTF-16
  let even = 0;
  let odd = 0;
  const n = Math.min(b.length, 4000);
  for (let i = 0; i < n; i++) if (b[i] === 0) i % 2 ? odd++ : even++;
  if (even + odd > n * 0.05) return new TextDecoder(odd >= even ? 'utf-16le' : 'utf-16be').decode(buf);
  if (utf8 !== null) return utf8.replace(/^\ufeff/, '');
  const guesses = ['gb18030', 'big5'].map((label) => strict(label, buf)).filter((s): s is string => s !== null);
  if (guesses.length) return guesses.reduce((a, c) => (plain(c) > plain(a) ? c : a));
  // 都不完全合法：夹了几个坏字节，按坏得最少的来
  return ['utf-8', 'gb18030', 'big5'].map((label) => new TextDecoder(label).decode(buf)).reduce((a, c) => (a.split('\ufffd').length <= c.split('\ufffd').length ? a : c));
}
