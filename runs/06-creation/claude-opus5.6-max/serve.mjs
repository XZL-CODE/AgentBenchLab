#!/usr/bin/env node
/**
 * 本地静态服务器，不依赖任何第三方包。
 *
 * 端口固定为 6174，被占用时不会自动换：浏览器按"地址 + 端口"区分数据，
 * 换了端口，看到的就是另一个空的锦囊袋。
 */
import { createReadStream, existsSync, statSync } from 'node:fs';
import { createServer, get } from 'node:http';
import { extname, join, normalize, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = join(fileURLToPath(new URL('.', import.meta.url)), 'dist');
const PORT = Number(process.env.PORT) || 6174;
const URL_ = `http://localhost:${PORT}`;
const TYPES = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.woff2': 'font/woff2', '.bin': 'application/octet-stream', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.txt': 'text/plain; charset=utf-8',
};

if (!existsSync(join(ROOT, 'index.html'))) {
  console.error('还没有构建好的页面。先运行：\n\n  npm install\n  npm run build\n');
  process.exit(1);
}

function handle(req, res) {
  res.setHeader('X-App', 'jinnang');
  const host = (req.headers.host ?? '').replace(/:\d+$/, '');
  // 127.0.0.1 和 localhost 在浏览器看来是两个网站、两份数据，统一到 localhost
  if (host === '127.0.0.1' || host === '[::1]') {
    res.writeHead(302, { Location: URL_ + req.url }).end();
    return;
  }
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    res.writeHead(405).end();
    return;
  }
  let path;
  try {
    path = decodeURIComponent(new URL(req.url, URL_).pathname);
  } catch {
    res.writeHead(400).end();
    return;
  }
  const file = normalize(join(ROOT, path.endsWith('/') ? path + 'index.html' : path));
  if (!file.startsWith(ROOT + sep) || !existsSync(file) || !statSync(file).isFile()) {
    res.writeHead(404, { 'Content-Type': 'text/plain; charset=utf-8' }).end('没有这个文件');
    return;
  }
  res.writeHead(200, {
    'Content-Type': TYPES[extname(file)] ?? 'application/octet-stream',
    'Content-Length': statSync(file).size,
    'Cache-Control': path.startsWith('/assets/') ? 'public, max-age=31536000, immutable' : 'no-cache',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
  });
  if (req.method === 'HEAD') res.end();
  else createReadStream(file).pipe(res);
}

const ready = () => console.log(`\n  锦囊已经打开：${URL_}\n\n  以后也请用这个地址。按 Ctrl+C 停止；装好离线版以后，停了也能打开。\n`);

function busy() {
  get(`${URL_}/`, (r) => {
    r.resume();
    if (r.headers['x-app'] === 'jinnang') {
      console.log(`\n  锦囊已经在运行：${URL_}\n`);
      process.exit(0);
    }
    fail();
  }).on('error', fail);
}
function fail() {
  console.error(`\n  端口 ${PORT} 被别的程序占用了，没有启动。\n\n  请先关掉占用它的程序。不会自动换端口，因为换了端口，浏览器里会是另一份空的数据。\n  确实要换：PORT=其他端口 npm start，再用"数据"页的备份把内容搬过去。\n`);
  process.exit(1);
}

// 有的系统把 localhost 解析成 IPv6，两个都听；没有 IPv6 的机器忽略第二个
const main = createServer(handle);
main.on('error', (e) => (e.code === 'EADDRINUSE' ? busy() : (console.error(e.message), process.exit(1))));
main.listen(PORT, '127.0.0.1', () => {
  createServer(handle).on('error', () => {}).listen(PORT, '::1');
  ready();
});
