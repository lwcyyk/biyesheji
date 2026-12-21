'use strict';
let reviewing=null,verifiedFI=null,pref={mode:'separate',profile:'P0'};
const privacyLabels={P0:'P0 · 仅指定接收方',P1:'P1 · 公开异常位置',P2:'P2 · 公开位置与幅值'};
const privacyText={
 P0:'外部验证者看到固定长度的掩码转录。接收端单独解码，界面仅向本机使用者显示一致性结果。',
 P1:'验证者可获得公开状态与异常位置，转录有统计隐藏条件。仅用于合成测试。',
 P2:'验证者可以看到公开状态、异常位置和残差幅值。仅用于合成测试。'
};
const domainLabels={separate:'两项授权可独立撤销',shared:'只能整账户撤销',local:'只要求本地停止'};
// Display only. Keep the existing version and reference fields for older readers.
function jointCurrentVersions(x){
 const version=x.versions.at(-1).n;
 const publishedVersion=x.pub||null;
 const latestApplied=!!x.head && version===publishedVersion && x.head===x.applied;
 return {version,reference:x.head,applied:x.applied,publishedVersion,latestApplied};
}
function jointVersionText(x){
 const v=jointCurrentVersions(x);
 const latest='最新准备 v'+v.version;
 if(v.publishedVersion===null)return latest+' · 尚未发布';
 const published='已发布 v'+v.publishedVersion;
 const status=v.latestApplied?'最新版已采用':v.version!==v.publishedVersion?'最新版待发布':'最新版待采用确认';
 return latest+' · '+published+' · '+status;
}
const jointSnapshotNote='导出使用当前页面快照。联合单记录复核时的目标版本，当前版本进度以本页记录为准。文件时间仅表示生成时间。事件从全库最近 500 条中筛选，空列表也可能有更早的记录。待核列表反映本地记录，交接计数对应切换当时的整个会话。';
function approvalText(receipt){
 if(!receipt)return '尚无回执';
 if(receipt.actor!=='智能体乙')return '不适用';
 if(receipt.usedReviewedApproval===true)return '沿用复核时批准';
 if(receipt.usedReviewedApproval===false)return '复核后另批';
 return '未记录';
}
function jsItem(){
 let x=current();if(!x)return empty('请先创建一个已发布条目，或体验示例库。');
 let a=x.assign.A,b=x.assign.B,v=x.versions.at(-1),j=x.joint,s=j?.switch;
 let approved=a?.active,withdrawn=a?.stop&&a?.present,prepared=a?.write===v.write&&v.n===x.pub+1;
 let retained=b?.active&&b.write===v.write,paired=withdrawn&&prepared&&retained,old=j?.write!==v.write;
 let applied=j?.state==='READ_CONFIRMED',moved=!!s&&!old&&j.sameWorker;
 let actionable=x.jointCurrent&&!old,working=state.reviewBusy||reviewing;
 let stage=(!old&&applied)?4:moved?3:actionable?2:paired?1:0;
 let summary=title('联合交接','围绕同一条凭据检查乙的批准、甲的未决责任和当前版本。',selector());
 let engine='<div class="jhero"><div class="spread"><div><div class="tiny">当前执行器　/　'+(state.worker||'未启动')+'</div><h2>'+e(x.name)+'　·　v'+v.n+'</h2></div>'+
 '<div class="nodes"><b class="'+(state.worker==='E1'?'lit':'')+'">E1</b><span>⇄</span><b class="'+(state.worker==='E2'?'lit':'')+'">E2</b></div></div>'+
 '<div class="rails">'+['确认任务','配置与诊断','确认交接','接续更新'].map((t,i)=>'<div class="'+(i<stage?'ready':i===stage?'current':'')+'"><i>'+(i<stage?'✓':i+1)+'</i>'+t+'</div>').join('')+'</div></div>';
 let actions='';
 if(!approved&&!withdrawn&&x.pub===v.n)actions+=button('grant:A','批准甲','primary','ok');
 if(approved&&!a.write&&x.pub===v.n){
  if(!x.pending.some(t=>t.present&&t.phase==='UNKNOWN'))actions+=button('exec:A:observe','暂扣一笔模拟回执','','clock');
  actions+=button('exec:A:stage','甲准备新版本','primary','add')
 }
 if(prepared&&!b?.active)actions+=button('grant:B','批准乙接续 v'+v.n,'primary','ok');
 if(approved)actions+=button('revoke:A','撤回甲','danger');
 if(b?.active)actions+=button('revoke:B','撤回乙','danger');
 if(withdrawn&&moved)actions+=button('exec:A:publish','验证甲已撤回','','lock');
 actions+=button('tab:1','任务详情','plain','go');
 const guide=(!old&&applied)?'交接记录已保留，甲的旧责任仍单列。':moved?'交接完成。可以查询旧回执，再由乙或本人操作。':actionable?'本次复核已完成，等待本人确认。':
 paired?'已具备核验输入。请确认假设和披露范围。':x.pub<v.n&&!prepared?'当前草稿不属于甲的本次准备，请先到接管页处理。':prepared?'请为乙批准当前 v'+v.n+'，再撤回甲。若乙仍绑定旧版本，先撤回乙后重新批准。':approved?'可先暂扣一笔独立的模拟回执，再让甲准备新版本。':'从已发布版本开始。依次批准甲、准备新版本、独立批准乙、撤回甲。';
 let intro=wrap('本次任务','<p>'+guide+'</p><div class="actions split">'+actions+'</div>',pill(working?'正在核验':stage===4?'读取已确认':stage===3?'已交接':stage===2?'待本人确认':paired?'待核验':'准备中',stage<3?'quiet':''));
 let form='<div class="two"><label>授权与撤销条件'+sel('domainMode',domainLabels,pref.mode)+'</label><label>PSCD 披露档位'+sel('privacy',privacyLabels,pref.profile)+'</label></div><div id="privInfo" class="hint info">'+privacyText[pref.profile]+'</div>'+
 '<p class="muted">核验对象为当前条目、写入、授权与账本快照的摘要测试记录。不会向计算进程发送凭据、主密码、账户名称或句柄。服务能力由你选定，实际站点来源仍待核实。</p>'+
 '<div class="actions">'+button('jointCheck',working?'二方计算与核对中…':'运行联合复核','primary','lab',(!paired||working||moved)?'disabled':'')+button('recheck','刷新记录','mini','cycle')+'</div>';
 let reviewBlock=wrap('核验条件',form,pill('D2 ＋ PSCD','quiet'));
 let result='';
 if(j){
  let z=j.diagnosis,c=j.allocation;
  let why=old?'已是历史版本，原复核只供追溯。':s?(moved?'执行器交接完成，原授权不会自动恢复。':'历史交接记录，当前会话或进程已变化。'):j.state==='REVIEWED'&&!actionable?'状态已改变，旧复核不可继续使用。':j.state==='INTERRUPTED'?'交接中断，请核对服务状态并重新复核。':j.reason;
  result=wrap('联合复核单 · v'+j.version,
    hint(e(why),(!actionable&&!moved)?'warn':'')+
    '<div class="two jchecks"><div><h3>授权与配置</h3><small>'+e(domainLabels[j.mode])+'</small><p>独立配置条件　<strong>'+(j.model_ok?'满足假设':'缺少支持')+'</strong></p><p>复核时乙可用于新请求的额度 '+c.remaining+' 次，发布与采用最低需要 '+(c.minimum??'不可达')+(c.minimum==null?'':' 次')+'。</p></div>'+
    '<div><h3>私密诊断</h3><small>'+e(privacyLabels[j.profile])+'</small><p>'+(z?z.status==='COMMITTED'?e(z.successful_parties)+' 个计算进程完成，接收端'+(z.owner_match?'核对一致':'发现差异'):'未建立结果 · '+e(z.status):'配置未满足，跳过二方计算')+'</p><p>加密库认证读回已通过</p></div></div>'+
    '<details><summary>查看模型范围与记录依据</summary><div class="split">'+table(['核验项','结果'],[
      ['记录编号',j.id.slice(0,12)],['加密库认证读回',j.vault_readback?'通过 · '+j.vault_snapshot.slice(0,12):'未取得'],['复核快照',j.scope.slice(0,20)],['目标写入',j.write.slice(0,16)],
      ['D2 · 本次乙两步路径',c.feasible?'额度满足':'不可行或额度不足'],['D2 · COST1 独立复算',j.cost.thresholds+' 个阈值，最小费用为不可达、15、10'],
      ['D1 · 有限模型',j.model?'投影路径 '+j.model.events.length+' 步，检查 INV1–INV8':'未执行'],
      ['PSCD · 公开输出',z?.fields?z.fields+' 个域元素，'+(z.public_status_hidden?'状态隐藏':'状态可见'):'无'],
      ['来源标识',z?.source_id||'无'],['密文更新选型',j.fi.decision==='EXCLUDED'?'FI 限定构造排除':'待定'],['外部站点来源','未验证'],['是否产生执行权限','否']])+
    '<p class="muted">D1 回放最多一笔甲的未决操作，采用固定提交假设。D2 的两步费用仅计乙成功发布和读取，未含故障、审批或计算成本。COST1 是独立模型对照。凭据仍由 Scrypt 和 AES-256-GCM 保护。</p>'+
    (j.model?'<p class="tiny wrap">'+e(j.model.events.join(' → '))+'</p>':'')+'</div></details>'+
    '<p data-joint-progress><strong>'+e(jointVersionText(x))+'</strong></p>'+
    '<p class="muted">'+e(jointSnapshotNote)+'</p>'+
    '<div class="actions split">'+(actionable?button('transfer','本人确认切换执行器','primary','cycle'):'')+button('bundle','导出联合证据','','down')+'</div>',pill(s?'已执行':actionable?'可核对':'保留记录',s||actionable?'':'quiet'));
  if(s)result+=wrap('交接与消费回执',table(['项目','观察值'],[
    ['执行进程',s.sender+'（'+s.previous_pid+'） → '+s.receiver+'（'+s.pid+'）'],
    ['切换前后投影',s.matched?'逐项一致':'待核对'],['权威版本与记录数',s.version+'　/　'+s.grants+' 项批准，'+s.requests+' 项请求'],
    ['已扣 / 预留',s.charged+' / '+s.reserved],['交接时未决与隔离',s.open+' 项'],['交接耗时',s.elapsed_ms+' ms（本次进程切换）'],
    ['发布结果',j.publication?j.publication.actor+' · '+j.publication.commit.slice(0,12):'尚无本次发布回证'],
    ['发布时乙批准',approvalText(j.publication)],
    ['读取结果',j.consumption?j.consumption.actor+' · '+j.consumption.commit.slice(0,12):'尚无本次读取回证'],
    ['读取时乙批准',approvalText(j.consumption)]])+
    '<p class="muted">乙批准归属只说明当时使用的批准。当前权限请查看任务详情。</p>'+
    '<p class="muted">两个工作目录与进程共用同一授权权威、模拟提供方与物理主机。本次核对覆盖本次解锁会话的全部授权，未模拟真实跨主机拜占庭共识。</p>',pill('本机实测'));
 }
 let flow='';
 if(moved){
  let buttons='';
  if(retained&&v.n>x.pub)buttons+=button('exec:B:publish','乙发布 v'+v.n,'primary','up');
  if(retained&&v.n===x.pub&&!applied)buttons+=button('exec:B:consume','乙确认应用读取','primary','ok');
  buttons+=button('tab:2','由本人接管','','go');
  flow=wrap('接续当前版本',progress(x)+'<div class="actions split">'+buttons+'</div>'+pending(x),pill('执行器 '+state.worker));
 }
 return summary+'<div class="stack">'+engine+intro+flow+(!moved?reviewBlock:'')+result+componentView()+'</div>'
}
function componentView(){
 const c=lab.components,fi=c.fi;
 return wrap('Frodo-FI · 密文更新组件选型','<p>保险库保持本机认证加密。原研究在特定构造、采样及解码条件下发现一次更新可靠性问题，当前排除此候选。来源隐藏结论另限 CF-1 参数族。</p>'+
 table(['配置','消息位数','逐矩阵错误率下界','均匀设置错误率下界'],Object.entries(fi.profiles).map(([k,v])=>[k,...v]))+
 '<p class="muted split">模型下界与生产软件测量分别看待。结论限定于 FI 发表的特定可更新加密构造，不外推到标准 FrodoKEM。原验证器复算需保留对应的原始研究目录。</p>'+
 '<div class="actions">'+button('fiRecheck','重新核对原证书','mini','cycle')+'<small>'+(verifiedFI?'本次复算通过 '+verifiedFI.count+' 项，来源 '+verifiedFI.sources+' 条。':'归档检查 '+fi.comparisons+' 项 · '+e(fi.cert.slice(0,12)))+'</small></div>',pill('保留现有加密','quiet'))+
 wrap('研究依据与使用范围','<p>原 PSCD 矩阵 '+c.pscd.planned_cells+' 格，保留 '+c.pscd.attempts_recorded+' 次尝试。当前复核仅运行 n=8 的合成上下文，使用 MP-SPDZ / MASCOT 两方计算。P0 只向接收端解码，P1、P2 的披露条件不同。</p><p>原 D1 验证探索了 '+c.f1+' 个模型状态，本次只核对一条路径。D1/D2、密码学诊断与组件选型不直接授予业务权限。存活权限由当前控制器再次核实。</p><div class="actions split">'+link('/contribution','联合研究说明')+link('/study','准备预算研究')+'</div>')
}
function jointPage(){
 if(!ready())return login();
 return jsItem();
}
async function runJoint(){
 let x=current(),sid=state.session;
 const body={action:'jointCheck',id:x.id,version:state.version,session:sid,mode:pref.mode,profile:pref.profile};
 if(reviewing)return;
 end();
 reviewing=x.id;
 render();
 let waiting=true;
 // Fetch the newly recorded revision without retaining a blocking modal.
 const update=setTimeout(async()=>{
   if(!waiting||!ready()||state.session!==sid)return;
   try{let v=await rpc({action:'state'});if(waiting&&v.session===sid&&state.version<=v.version){accept(v);if(!$('modal').open)render()}}catch{}
 },1050);
 try{
  const z=await rpc(body);
  if(state.session===sid&&state.version<=z.version){
   accept(z);tell(z.message,z.items.find(s=>s.id===body.id)?.joint?.state==='BLOCKED')
  }
 }catch(ex){
  if(state.session===sid){
    try{const s=await rpc({action:'state'});if(s.session===sid||s.mode==='locked')accept(s)}catch{}
    tell(ex.message||'复核中断，请刷新后重试。',true)
  }
 }finally{
  waiting=false;clearTimeout(update);reviewing=null;
  if($('view')&&!$('modal').open)render()
 }
}
function jointAction(a){
 let x=current();
 if(a==='recheck')return send('state');
 if(a==='fiRecheck')return rpc({cmd:'fi'},'/demo').then(z=>{verifiedFI=z;render();tell('FI 证书比较通过 '+z.count+' 项')});
 if(a==='bundle'){
  const r=x.joint,z={scope:'本机联合研究 · 无执行权限',snapshotInfo:jointSnapshotNote,exported:new Date().toISOString(),case:r,authority:'local synthetic',archive:'not a provider attestation',
    responsible:{B_publication:r.publication?.actor||null,B_read:r.consumption?.actor||null},pending:x.pending.map(y=>({role:y.role,state:y.phase})),
    current:jointCurrentVersions(x),
    events:state.events.filter(v=>v.item===x.id).map(({at,action,actor,detail})=>({at,action,actor,detail}))};
  return download(new Blob([JSON.stringify(z,null,2)],{type:'application/json'}),'joint-'+r.id.slice(0,10)+'.json')
 }
 if(a==='jointCheck'){
   pref.mode=$('domainMode').value;pref.profile=$('privacy').value;
   return confirmAction('确认本轮联合复核','<b>'+e(x.name)+' · v'+x.versions.length+'</b><br>'+e(domainLabels[pref.mode])+'<br>'+e(privacyLabels[pref.profile])+
     '<br><br>在本机 Ubuntu-24.04 运行两个测试计算进程，核对经摘要处理的上下文。只保留核验摘要。核验期间仍可撤回，任何记录变化都会使本次结果作废。','开始复核',()=>{runJoint()})
 }
 if(a==='transfer'){
    const ref=x.joint.id;
    return confirmAction('切换本机执行器','这会先停止当前工作进程，再在独立工作目录启动另一个进程，并重读同一权威状态。<b>作用于本次会话的全部条目</b>，不会迁移保险库主密钥，也不会重发原任务。','确认切换',()=>send('transfer',{ref,confirm:true}))
 }
}
document.addEventListener('change',event=>{
 if(event.target.id==='domainMode')pref.mode=event.target.value;
 if(event.target.id==='privacy'){pref.profile=event.target.value;$('privInfo').textContent=privacyText[pref.profile]}
});
