/* global require, process, document, console, window, __dirname */
/**
 * node render.cjs [Faces.html] [output-directory] [actor] [JSON object or array of custom shots]
 * The regular run saves twelve raw WebGL captures and two six-view contact sheets.
 * The shots option skips boards, e.g. '[{"name":"blink","Blink_L":100,"Blink_R":100}]'.
 */
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const {pathToFileURL} = require('node:url');
const {createRequire} = require('node:module');
const runtime = createRequire(path.join(os.homedir(),'Desktop/AI Workspace/scripts/mcp/package.json'));
const {chromium} = process.env.PLAYWRIGHT_MODULE ? require(process.env.PLAYWRIGHT_MODULE) : runtime('playwright');
const [file, folder, requested, custom] = process.argv.slice(2);
const location = path.resolve(file || path.join(__dirname,'../Faces.html'));
const directory = path.resolve(folder || path.join(path.dirname(location),'proofs'));
const views = [['front','Анфас'],['three','Три четверти'],['side','Профиль']];
const modes = [['color','Материалы'],['clay','Глина']];
const width=600, height=678;
const scale=Number(process.env.PROOF_SCALE || 2);
function target(name) {
  if(!/^[a-z0-9_-]+$/i.test(name)) throw Error('Unexpected image name');
  return path.join(directory,name+'.png');
}
async function board(browser, key, title) {
  const page = await browser.newPage({viewport:{width:width*3+80,height:height*2+244}});
  const parts = modes.map(([mode,label])=>{
    const images = views.map(([view])=>{
      const f=target([key,mode,view].join('-'));
      return '<img src="data:image/png;base64,'+fs.readFileSync(f).toString('base64')+'" alt="">';
    });
    return '<h2>'+label+'</h2><section>'+images.join('')+'</section>';
  });
  const html = `<!DOCTYPE html><html lang="ru"><meta charset="utf-8"><style>
    *{box-sizing:border-box}
    body{background:#191e20;color:#f7f6f1;margin:0;padding:0 28px;font-family:"Helvetica Neue",Arial,sans-serif}
    header,section{display:flex;align-items:center;justify-content:space-between}
    header{height:92px}h1{font-size:52px;letter-spacing:-.05em;margin:0}
    b,h2{font:550 18px Menlo,monospace;text-transform:uppercase;letter-spacing:.08em}
    b{color:#d5dbd9}i{display:inline-block;width:28px;height:16px;background:repeating-linear-gradient(90deg,#f88262 0 7px,transparent 7px 10px);transform:skew(-22deg);margin-right:16px}
    h2{color:#f88262;height:48px;display:flex;align-items:center;margin:0}
    section{gap:12px}img{display:block;width:${width}px;height:${height}px}
    p{margin:0;width:${width}px;font-size:23px;font-weight:550;letter-spacing:-.02em;color:#d4dad9}
    </style><header><h1>${title}</h1><b><i></i>С.С.А &nbsp; / &nbsp; Студия лиц</b></header>
    <section>${views.map(([,v])=>'<p>'+v+'</p>').join('')}</section>${parts.join('')}</html>`;
  await page.setContent(html);
  await page.screenshot({path:target(key),fullPage:true});
  await page.close();
  console.log(target(key));
}
async function run(){
  fs.mkdirSync(directory,{recursive:true});
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']});
  try {
    const page=await browser.newPage({viewport:{width,height},deviceScaleFactor:scale});
    const errors=[];
    page.on('pageerror',err=>errors.push(err.message));
    page.on('console',ev=>{if(ev.type()==='error')errors.push(ev.text());});
    await page.goto(pathToFileURL(location).href+'?clean=1',{timeout:90000});
    await page.waitForFunction(()=>window.inspectFace || document.querySelector('#message')?.textContent.startsWith('Не удалось'),null,{timeout:90000});
    const list=await page.locator('[data-actor]').evaluateAll(el=>el.map(b=>[b.dataset.actor,b.textContent]));
    if (errors.length) throw Error(errors.join('\n'));
    if(requested && !list.some(([key])=>key===requested)) throw Error('Unknown character '+requested);
    for(const [key,title] of list) {
      if(requested && key!==requested) continue;
      const shots=custom ? [JSON.parse(custom)].flat() :
        modes.flatMap(([mode])=>views.map(([view])=>({name:mode+'-'+view,mode,view})));
      for(const {name, ...options} of shots){
        const shot={actor:key,mode:'clay',view:'front',...options};
        const state=await page.evaluate(opts=>window.inspectFace(opts),shot);
        if(state.clay && !state.neutral) throw Error('Clay must use one grey material with no maps or vertex colour');
        if(state.actor!==key || state.clay!==(shot.mode==='clay')) throw Error('Wrong actor or material');
        if (custom) console.log(name||'test',state.shapes.join(', '));
        await page.screenshot({timeout:90000,path:target(key+'-'+(name||'test'))});
        if(errors.length) throw Error(errors.join('\n'));
      }
      if(!custom) await board(browser,key,key==='sus_civil' ? 'Сус до армии' : title);
    }
  } finally { await browser.close(); }
}
run().catch(err=>{console.error(err); process.exitCode=1;});
