// node serve.mjs <entry.js> : bundle, open headless Edge, save posted PNGs to out/, exit on /done
import http from 'http';import fs from 'fs';import {spawn} from 'child_process';import {createRequire} from 'module';
const esb=createRequire(import.meta.url)('./app/node_modules/esbuild');
const entry=process.argv[2],port=8100+Math.floor(Math.random()*800),qs=process.argv[4]||'',name=(entry+qs).replace(/\W/g,'');
await esb.build({entryPoints:[entry],bundle:true,outfile:`b_${name}.js`,format:'esm',nodePaths:['app/node_modules']});
fs.mkdirSync('out',{recursive:true});let ed;
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);
 if(q.method=='POST'){const c=[];q.on('data',d=>c.push(d));q.on('end',()=>{const b=Buffer.concat(c);
  if(u=='/log'){console.log(b+'');if(/^(ERR|REJ)/.test(b+'')){ed.kill();process.exit(1)}}else if(u=='/done'){r.end();ed.kill();setTimeout(()=>process.exit(),200);return}
  else fs.writeFileSync('out'+u,b);r.end()});return}
 if(u=='/'){r.setHeader('content-type','text/html');r.end(`<body><script>const L=(...a)=>fetch('/log',{method:'POST',body:a.join(' ')});onerror=(m,s,l)=>L('ERR',m,l);onunhandledrejection=e=>L('REJ',e.reason?.stack||e.reason);window.L=L</script><script type=module src=/b_${name}.js></script>`);return}
 fs.readFile('.'+u,(e,d)=>{if(e){r.statusCode=404;r.end();return}if(u.endsWith('.js'))r.setHeader('content-type','text/javascript');r.end(d)})}).listen(port,'127.0.0.1',()=>{
 ed=spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',['--headless','--enable-unsafe-swiftshader','--no-first-run',`--user-data-dir=${process.cwd()}/ed_${name}`,`http://127.0.0.1:${port}/?${qs}`],{stdio:'ignore'})});
if(process.argv[2])setTimeout(()=>{console.log('timeout');ed.kill();process.exit(1)},(+process.argv[3]||100)*1000);
