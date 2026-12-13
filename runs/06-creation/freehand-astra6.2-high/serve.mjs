import http from 'node:http';
import {readFile} from 'node:fs/promises';
const files={'/':'index.html','/index.html':'index.html','/src/app.js':'src/app.js','/src/model.js':'src/model.js','/src/art.js':'src/art.js','/src/style.css':'src/style.css'};
const port=Number(process.env.PORT||4173);
const server=http.createServer(async(req,res)=>{const path=req.url.split('?')[0],file=Object.hasOwn(files,path)&&files[path];if(!file||!['GET','HEAD'].includes(req.method)){res.writeHead(404).end();return;}try{const b=await readFile(new URL(file,import.meta.url));res.writeHead(200,{'Content-Type':({'js':'text/javascript','css':'text/css','html':'text/html'})[file.split('.').pop()]+'; charset=utf-8','Cache-Control':'no-cache','X-Content-Type-Options':'nosniff'}).end(req.method==='HEAD'?undefined:b);}catch{res.writeHead(500).end();}});
server.on('error',e=>{console.error('启动失败：',e.message);process.exit(1);});server.listen(port,'127.0.0.1',()=>console.log(`回响 http://127.0.0.1:${server.address().port}`));
