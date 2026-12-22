/**
 * 第 6 步：把语料切成两三百字的小段并分词，供话题向量统计"哪些词会出现在同一段话里"。
 * 分词直接用产品里的 tokenize()，保证口径一致。
 * 用法： node 6_topic.mjs <分片.json.gz> <词表.bin> <输出前缀>
 */
import { createReadStream, readFileSync, writeFileSync } from 'node:fs';
import { createGunzip } from 'node:zlib';
import { createInterface } from 'node:readline';
import { parseLexicon, tokenize } from '../../src/core/lexicon.ts';
import { STOP } from '../../src/core/stopwords.ts';

const [shard, lexFile, out] = process.argv.slice(2);
const b = readFileSync(lexFile);
const lex = parseLexicon(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
const SPAM = /彩票|娱乐|赌|棋牌|真人|注册|代理|厂家|批发|客服|官网|点击|下载|扫码|版权|转载|来源[:：]|编辑[:：]|记者|讯|股份|有限公司|招聘|报价|价格表|电话[:：\d]|(?:咨询|联系|热线)电话|QQ|加盟|博彩|成人|包邮|直销|型号|参数|上一篇|下一篇|本站|习近平|总书记|党委|主席/;
const TRAD = /[們這個國學會說對時實經電後來發現點開關於過還讓給為與從當應該種樣麼]/g;
const HAN = /[\u4e00-\u9fff]/g;
const ids = [];
const off = [0];
let windows = 0;
const flush = (text) => {
  const seen = new Set();
  for (const t of tokenize(lex, text)) if (t.id >= 0 && !STOP.has(t.w)) seen.add(t.id);
  if (seen.size < 8) return;
  ids.push(...seen);
  off.push(ids.length);
  windows++;
};
for await (const line of createInterface({ input: createReadStream(shard).pipe(createGunzip()), crlfDelay: Infinity })) {
  const text = JSON.parse(line).text;
  if ((text.slice(0, 600).match(TRAD) ?? []).length >= 3) continue;
  let buf = '';
  let kept = 0;
  for (const p of text.split('\n')) {
    const s = p.trim();
    if (s.length < 20 || SPAM.test(s) || !/[。！？!?]/.test(s) || (s.match(HAN) ?? []).length / s.length < 0.75) {
      if (buf.length > 60) flush(buf), kept++;
      buf = '';
      continue;
    }
    for (const q of s.split(/(?<=[。！？!?])/)) {
      buf += q;
      if (buf.length > 160) flush(buf), (buf = ''), kept++;
    }
    if (kept > 40) break;
  }
  if (buf.length > 60) flush(buf);
}
writeFileSync(out + '.ids', Int32Array.from(ids));
writeFileSync(out + '.off', Int32Array.from(off));
console.log(shard.split('/').pop(), 'windows', windows, 'tokens', ids.length);
