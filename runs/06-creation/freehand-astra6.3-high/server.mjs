import http from 'node:http';
import {readFile} from 'node:fs/promises';
const root = new URL('./',import.meta.url);
const mime = {html:'text/html',css:'text/css',js:'text/javascript',svg:'image/svg+xml'};
export const server=http.createServer(async(req,res)=>{
  const path=req.url.split('?')[0].replace(/^\/$/,'/index.html');
  if(/^\/(index\.html|style\.css|(core|app|icons)\.js|art\/(mark|ridge|grove|tide)\.svg)$/.test(path)) {
    try {
      const content=await readFile(new URL('.'+path,root));
      res.writeHead(200,{'Content-Type':mime[path.split('.').pop()]+'; charset=utf-8','Cache-Control':'no-cache'});
      res.end(content);return;
    }catch {}
  }
  res.writeHead(404);res.end('Not Found');
});
if(import.meta.main)server.listen(Number(process.env.PORT||4173),'127.0.0.1',()=>console.log('回响：http://127.0.0.1:'+server.address().port));
