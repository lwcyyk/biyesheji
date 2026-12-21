const {chromium}=require('playwright'),assert=require('node:assert/strict'),fs=require('node:fs');
(async()=>{
 let s='';for await(const b of process.stdin)s+=b;
 const {url,mode}=JSON.parse(s),origin=new URL(url).origin;
 assert.equal(new URL(url).hostname,'127.0.0.1');
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--disable-sync','--no-proxy-server']});
 const ctx=await browser.newContext({acceptDownloads:true,serviceWorkers:'block',viewport:{width:1400,height:980}});
 await ctx.route('**/*',r=>new URL(r.request().url()).origin===origin?r.continue():r.abort());
 const page=await ctx.newPage();page.setDefaultTimeout(10000);
 let step='init';const report={mode,scope:[],reviews:[],exports:{}};
 const act=k=>page.locator('#view [data-act="'+k+'"]');
 const tab=async n=>page.locator('#nav [data-act="tab:'+n+'"]').click();
 async function submit(){await page.locator('#dlgform button[type=submit]').click()}
 async function action(k,budget){
  step=k.split(':')[0];
  const done=page.waitForResponse(r=>r.url()===origin+'/api'&&r.request().method()==='POST',{timeout:30000});
  await act(k).click();
  if(budget)await page.locator('#dlgform input[name=budget]').fill(String(budget));
  if(k==='transfer')report.scope.push((await page.locator('#modal').innerText()).includes('作用于本次会话的全部条目'));
  if(budget||k==='transfer'||k==='revoke:A')await submit();
  const reply=await done;assert.ok(reply.ok());await reply.finished();if(k==='demo')await act('add').waitFor({state:'visible'});await page.waitForFunction(()=>!busy);
  await page.locator('#modal[open]').waitFor({state:'hidden'});
  await page.locator('body.busy').waitFor({state:'hidden'});
 }
 async function choose(i){
  step='choose';await tab(7);step='select';
  await page.locator('#choose').selectOption({index:i});
 }
 async function review(){
  step='review';
  assert.equal(await page.locator('#privacy').inputValue(),'P0');
  await act('jointCheck').click();await submit();
  await act('transfer').waitFor({state:'visible',timeout:150000});
  report.reviews.push((await page.locator('#view').innerText()).includes('2 个计算进程完成'));
  await action('transfer');
 }
 async function capture(label){
  step='export '+label;
  const dl=page.waitForEvent('download');await act('bundle').click();
  const doc=await dl,z=JSON.parse(fs.readFileSync(await doc.path(),'utf8'));
  await doc.delete();
  const c=z.case;
  report.exports[label]={version:z.current.version,applied:z.current.reference===z.current.applied,
   joint_state:c.state,publication:!!c.publication&&c.publication.commit===z.current.reference,
   consumed:!!c.consumption&&c.consumption.commit===z.current.reference,
   actor_B:z.responsible.B_read==='智能体乙',read_event_count:z.events.filter(e=>e.action==='本机测试应用已读取'&&e.actor==='智能体乙').length,
   sameWorker:c.sameWorker,sameSession:c.sameSession,generation:c.switch.generation,
   all:c.switch.scope==='all_current_session_entries',profile:c.profile,status:c.diagnosis.status,
   origin:c.provider_origin,fields:c.diagnosis.fields};
 }
 try{
  await page.goto(url);await action('demo');
  await choose(0);
  await action('grant:A',4);
  await tab(1);
  for(let j=0;j<4;j++) await action('exec:A:observe');
  await action('revoke:A');
  await action('grant:A',1);
  await action('exec:A:stage');
  await action('revoke:A');
  await action('grant:B',2);
  await choose(0);await review();await action('exec:B:publish');
  report.measured=[];
  report.network=[];
  const start=performance.now();
  let outstanding=0;
  const requests=new Map();
  page.on('request',r=>{if(r.url()===origin+'/api'&&r.method()==='POST'){requests.set(r,performance.now()-start);outstanding++;report.peak=Math.max(report.peak||0,outstanding)}});
  page.on('requestfinished',r=>{if(requests.has(r)){outstanding--;report.network.push([requests.get(r),performance.now()-start])}});
  async function business(type){
   step=type;
   const k=type==='settle'?await page.locator('#view [data-act^="settle:"]').first().getAttribute('data-act'):'exec:B:consume';
   const clock=performance.now();
   const wait=page.waitForResponse(r=>r.url()===origin+'/api'&&r.request().method()==='POST');
   await action(k);
   const resp=await wait,body=await resp.json();
   const item=body.items.find(x=>x.joint);
   assert.ok(item);
   report.measured.push({type,wall:performance.now()-clock,at:performance.now()-start,version:body.version,phases:item.pending.map(r=>r.phase),spent:item.assign.B.spent,state:item.joint.state,applied:item.applied===item.head});
  }
  if(mode==='read_first')await business('read');
  for(let j=0;j<4;j++)await business('settle');
  if(mode==='check_first')await business('read');
  await capture('final');
  assert.equal(report.exports.final.consumed,true);
  assert.equal(report.measured.length,5);
  assert.equal(report.measured.at(-1).phases.filter(x=>x==='QUARANTINED').length,4);
  console.log(JSON.stringify(report));
 }catch(e){console.error(JSON.stringify({step,error:e.name,controls:(await page.locator('#view [data-act]').evaluateAll(nodes=>nodes.map(n=>n.dataset.act.split(':')[0]))).slice(0,24)}));process.exitCode=1}
 finally{
  try{
   if(await page.locator('#modal[open]').count())await page.locator('#modal [data-act=cancel]').first().click();
   await page.locator('#info [data-act=quit]').click();await submit();
   await page.getByText('本机服务已结束').waitFor({timeout:5000})
  }finally{await ctx.close();await browser.close()}
 }
})().catch(e=>{console.error(e.name);process.exitCode=1})