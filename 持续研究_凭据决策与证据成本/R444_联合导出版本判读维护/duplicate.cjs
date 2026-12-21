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
  if(budget||['transfer','revoke:A','stage','send'].includes(k))await submit();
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
  const c=z.case;if(label==='read')report.originCase=c;else if(report.originCase)assert.deepEqual(c,report.originCase);report.refs??={};report.refs[label]=[z.current.reference,z.current.applied];
  assert.deepEqual(Object.keys(z.current).sort(),['applied','latestApplied','publishedVersion','reference','version']);
  const progress=page.locator('[data-joint-progress]');
  assert.ok(await progress.isVisible());
  report.exports[label]={publishedVersion:z.current.publishedVersion,latestApplied:z.current.latestApplied,progress:await progress.innerText(),target:c.version,receiptMatchesApplied:!!c.consumption&&c.consumption.commit===z.current.applied,historyNotice:(await page.locator('#view').innerText()).includes('已是历史版本'),targetPubByB:c.publication?.usedReviewedApproval===true,targetReadByB:c.consumption?.usedReviewedApproval===true,linked:!!c.consumption&&c.consumption.commit===c.publication?.commit,version:z.current.version,applied:z.current.reference===z.current.applied,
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

  await action('grant:A',1);
  await tab(1);
  await action('exec:A:stage');
  await action('revoke:A');
  await action('grant:B',2);
  await choose(0);
  await review();
  await capture('start');await action('exec:B:publish');
  const toast=page.locator('#toast');
  await toast.waitFor({state:'visible'});
  const message=await toast.innerText();
  const box=await toast.boundingBox();
  const css=await toast.evaluate(e=>({bad:e.classList.contains('bad'),background:getComputedStyle(e).backgroundColor,overflow:e.scrollWidth>e.clientWidth,visible:document.elementFromPoint(e.getBoundingClientRect().left+5,e.getBoundingClientRect().top+e.offsetHeight/2)===e}));
  assert.equal(css.bad,mode!=='duplicate');
  assert.ok(css.visible && !css.overflow && box.x>=0 && box.y>=0 && box.x+box.width<=1400 && box.y+box.height<=980);
  report.toast={message,box,css};
  report.browser=browser.version();
  await capture('publish');if(mode==='duplicate'){await action('exec:B:consume');await capture('read');}
  for(const [k,name] of [['stage','stage3'],['send','send3'],['adopt','adopt3'],['stage','stage4'],['send','send4'],['adopt','adopt4']]){
    await tab(2);await action(k);await choose(0);await capture(name)
  }
  report.caseUnchanged=!!report.originCase;delete report.originCase;console.log(JSON.stringify(report));
 }catch(e){console.error(JSON.stringify({step,error:e.name,controls:(await page.locator('#view [data-act]').evaluateAll(nodes=>nodes.map(n=>n.dataset.act.split(':')[0]))).slice(0,24)}));process.exitCode=1}
 finally{
  try{
   if(await page.locator('#modal[open]').count())await page.locator('#modal [data-act=cancel]').first().click();
   await page.locator('#info [data-act=quit]').click();await submit();
   await page.getByText('本机服务已结束').waitFor({timeout:5000})
  }finally{await ctx.close();await browser.close()}
 }
})().catch(e=>{console.error(e.name);process.exitCode=1})