'use strict';
const $=id=>document.getElementById(id),e=x=>String(x??'').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;').replaceAll("'","&#39;");
const key=location.hash.slice(1)||sessionStorage.getItem('lcKey');
if(key){sessionStorage.setItem('lcKey',key);history.replaceState(null,'',location.pathname)}
const paths={
 box:'M4 4H20V20H4Z M4 8H20 M10 12H14 M8 16H16',key:'M14 3a7 7 0 0 0-6.6 9.3L2 18v4h4v-3h3v-3l1.2-1.2A7 7 0 1 0 14 3Z M16 8h.1',globe:'M2 12a10 10 0 1 0 20 0a10 10 0 1 0-20 0 M2 12H22 M12 2C5 9 5 15 12 22C19 15 19 9 12 2',agent:'M3 7H21V20H3Z M8 12V14 M16 12V14 M12 7V3 M10 3h4 M1 11v5 M23 11v5 M9 17h6',layers:'M12 2L22 7L12 12L2 7Z M2 12L12 17L22 12 M2 17L12 22L22 17',
 cycle:'M3 11a9 9 0 0 1 16-5l2 2 M21 3V8H16 M21 13A9 9 0 0 1 5 18L3 16 M3 21V16H8',clock:'M3 12A9 9 0 1 0 21 12A9 9 0 1 0 3 12M12 6V12L16 14',lab:'M8 3H16 M10 3V10L3 20Q3 21 5 21H19Q21 21 21 20L14 10V3 M8 14H16',folder:'M2 5H10L12 7H22V20H2Z M2 11H22',down:'M12 3V16 M7 11L12 16L17 11 M3 15V21H21V15',lock:'M5 10H19V21H5Z M8 10V7a4 4 0 0 1 8 0V10 M12 14v3',add:'M12 5V19M5 12H19',go:'M9 6L15 12L9 18',eye:'M2 12Q12 -3 22 12 Q12 27 2 12Z M9 12a3 3 0 1 0 6 0a3 3 0 1 0-6 0',search:'M3 10a7 7 0 1 0 14 0a7 7 0 1 0-14 0M15 15L21 21',power:'M12 2V12 M6 5A9 9 0 1 0 18 5',ok:'M5 12L10 17L20 6',x:'M6 6L18 18 M6 18L18 6',up:'M12 16V3L6 9 M12 3L18 9 M3 15V21H21V15',pin:'M7 3H17L15 10L19 15H5L9 10Z M12 15V22',book:'M3 4Q8 2 12 5 Q16 2 21 4V20Q16 18 12 21Q8 18 3 20Z M12 5V21',ext:'M13 4H20V11 M20 4L10 14 M10 5H4V20H19V14',copy:'M8 8H20V21H8Z M16 5V3H4V16H5'};
const icon=(name,size=18)=>'<svg aria-hidden="true" width="'+size+'" height="'+size+'" viewBox="0 0 24 24" stroke="currentColor" fill="none" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="'+paths[name]+'"/></svg>';
const draw=`<svg viewBox="0 0 360 235" fill="none" aria-hidden="true">
<circle cx="174" cy="116" r="107" fill="#f0fbf7"/><path d="M33 77H321M30 174H326" stroke="#8ec8b9" stroke-dasharray="4 5"/>
<rect x="80" y="36" width="187" height="158" rx="25" fill="#153b42"/><rect x="87" y="30" width="187" height="158" rx="25" fill="#fff" stroke="#163c44" stroke-width="3"/>
<rect x="103" y="45" width="155" height="126" rx="15" stroke="#96baae" stroke-width="2" fill="#d6f2e8"/>
<rect x="99" y="62" width="12" height="26" rx="4" fill="#317766"/><rect x="99" y="125" width="12" height="26" rx="4" fill="#317766"/>
<circle cx="178" cy="108" r="43" fill="#f6fffd" stroke="#153b42" stroke-width="3"/><circle cx="178" cy="108" r="33" stroke="#1c6b61" stroke-width="6" stroke-dasharray="2 11"/><path d="M178 108L194 88" stroke="#113e41" stroke-width="5"/><circle cx="178" cy="108" r="12" fill="#113e41"/>
<g transform="rotate(-10 77 145)"><rect x="16" y="125" width="120" height="59" rx="13" fill="#166d5d"/><circle cx="43" cy="153" r="9" stroke="#f0bf65" stroke-width="5"/><path d="M52 153H75M66 153V160M74 153V158" stroke="#f0bf65" stroke-width="5"/><path d="M86 150h31M86 159h20" stroke="#d3f1e5" stroke-width="4" stroke-linecap="round"/></g>
<path d="M269 113L312 130V158Q312 191 269 210Q226 191 226 158V130Z" fill="#f3c26b" stroke="#163c44" stroke-width="3"/><path d="M249 158L264 173L290 145" stroke="#163c44" stroke-linejoin="round" stroke-linecap="round" stroke-width="6"/><path d="M312 48V68M302 58H322M48 30V48M39 39H57" stroke="#238374" stroke-width="3"/></svg>`;
const button=(op,name,cl='',ic='',attrs='')=>'<button type="button" data-act="'+op+'" class="'+cl+'" '+attrs+'>'+(ic?icon(ic,16):'')+name+'</button>';
const link=(url,name)=>'<a class="btn mini" href="'+url+'" target="_blank" rel="noopener">'+icon('ext',15)+name+'</a>';
const pill=(s,c='')=>'<span class="pill '+c+'">'+e(s)+'</span>', hint=(s,c='')=>'<div class="hint '+c+'">'+s+'</div>';
const table=(h,r)=>'<div class="sheet"><table><tr>'+h.map(v=>'<th>'+e(v)+'</th>').join('')+'</tr>'+r.map(line=>'<tr>'+line.map(c=>'<td>'+e(c??'—')+'</td>').join('')+'</tr>').join('')+'</table></div>';
const badge=(k,t=false)=>'<span class="icon '+(k==='密码'?'violet':k==='令牌'?'blue':'')+(t?' tall':'')+'">'+icon(k==='密码'?'lock':k==='令牌'?'layers':'key',t?25:21)+'</span>';
const title=(name,desc,b='')=>'<div class="bar"><div><h1>'+e(name)+'</h1><p>'+e(desc)+'</p></div>'+b+'</div>';
const wrap=(name,body,right='')=>'<section><div class="spread"><h2>'+name+'</h2>'+right+'</div>'+body+'</section>';
const sel=(id,data,k)=>'<select aria-label="选择" id="'+id+'">'+Object.entries(data).map(([v,l])=>'<option value="'+e(v)+'" '+(v===k?'selected':'')+'>'+e(l)+'</option>').join('')+'</select>';
const optAgent=['甲','乙'],navItems=[['box','保险库'],['agent','任务委托'],['cycle','更新与接管'],['clock','操作记录'],['folder','归档与备份'],['lab','研究验证'],['book','系统说明'],['layers','联合交接'],['globe','双代理验收']];
let state={mode:'locked'},idx=0,chosen='',filter='',busy=false,timer,expires=0,lab,model='joint_planning_cheaper_than_early_configure',proof='AUTO_A02_A',trace='effect_before_registration',testtab=0,formAction=null,closeSecret;
function tell(s,bad=false){clearTimeout(timer);$('toast').textContent=s;$('toast').className=bad?'bad':'';$('toast').hidden=false;timer=setTimeout(()=>$('toast').hidden=true,4800)}
const ready=()=>state.mode!=='locked',current=()=>state.items?.find(x=>x.id===chosen&&!x.archived),activeItems=()=>state.items?.filter(x=>!x.archived)||[];
async function rpc(data,path='/api'){
 let r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-Local-Session':key||''},body:JSON.stringify(data)});
 let v=await r.json();if(!r.ok)throw Error(v.error||'操作失败');return v;
}
function accept(z){
 if(z.mode){state=z;delete state.value;delete state.backup;
 if(z.focus)chosen=z.focus;if(!current())chosen=activeItems()[0]?.id||''; if(ready())expires=Date.now()+state.ttl*1000}
}
function modal(t,content,action){
 clearTimeout(closeSecret);let m=$('modal');formAction=action;
 m.innerHTML='<div class="spread"><h2 id="caption">'+e(t)+'</h2>'+button('cancel','关闭','plain','x')+'</div><form id="dlgform">'+content+'<div id="err" class="errors" role="alert"></div></form>';
 if(!m.open)m.showModal()
}
function end(){if($('modal').open)$('modal').close();$('modal').innerHTML='';formAction=null;clearTimeout(closeSecret)}
function download(data,name){let a=document.createElement('a');a.href=URL.createObjectURL(data);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
async function send(a,opt={},message='正在提交本地操作'){
 let z=await rpc({action:a,id:chosen,session:state.session,version:state.version,...opt});
 if(z.closed){end();document.body.innerHTML='<main><section><h1>本机服务已结束</h1><p>可以关闭此页面。</p></section></main>';state={mode:'locked'};sessionStorage.removeItem('lcKey');return}
 if(a==='generate'){let field=$('dlgform').elements.secret;field.value=z.generated;field.type='password';return}
 if(a==='backup'){let bytes=Uint8Array.from(atob(z.backup),s=>s.charCodeAt(0));download(new Blob([bytes],{type:'application/octet-stream'}),'vault-'+Date.now()+'.lcv')}
 let value=z.value;accept(z);end();if(a==='lock'||a==='changeMaster'){scSample=null;clearTimeout(scTimer)}if(a==='lock'||a==='changeMaster'||a==='add'||['create','open','demo'].includes(a)){idx=0;filter=''}
 render();if(z.message)tell(z.message,z.message.includes('未放行')||z.message.includes('本地操作未执行'));
 if(value){modal('本人查看 · 20 秒后隐藏','<input id="exposed" readonly autocomplete="off"><div class="actions">'+button('copy','复制','primary','copy')+button('cancel','隐藏')+'</div><p class="muted">剪贴板由操作系统管理，复制后请及时清空。</p>');$('exposed').value=value;closeSecret=setTimeout(end,20000)}
}
async function task(fn,label='正在读取本机状态…'){
 if(busy)return;busy=true;$('wait').textContent=label;let spinner=setTimeout(()=>$('busy').hidden=false,210);
 try{await fn()}catch(ex){
 let msg=ex.message||'请求失败';
 if(msg==='Failed to fetch')msg='本机服务不可用。请重新启动系统。';
 if(msg.includes('已锁定')||msg.includes('页面已经过期')){end();try{accept(await rpc({action:'state'}));render()}catch{}}
 if($('modal')?.open&&$('err'))$('err').textContent=msg;else if($('toast'))tell(msg,true)
 }finally{busy=false;clearTimeout(spinner);if($('busy'))$('busy').hidden=true}
}
function login(){
 return '<div class="hero"><div class="illustration">'+draw+'<h1>凭据由你保管，授权由你决定</h1><p>从一次本人使用到两项独立委托，在同一条目上查看版本、审批、撤回和接管记录。</p></div><div class="login"><h2>'+(state.exists?'解锁本地保险库':'创建本地保险库')+'</h2><p class="muted">本机加密存储 · 研究原型，请使用测试数据</p><form id="signin">'+(state.legacy?'<label class="scPermit"><input type="checkbox" name="upgrade" required>确认保留原加密副本并升级为 V2 格式</label>':'')+'<label>主密码<input type="password" name="password" placeholder="'+(state.exists?'请输入主密码':'至少 12 个字符')+'" required maxlength="512" autocomplete="off"></label>'+(state.exists?'':'<label>确认主密码<input type="password" name="repeat" required autocomplete="off" placeholder="再次输入主密码"></label>')+'<button class="primary">'+icon('lock')+(state.exists?'解锁保险库':'创建并打开')+'</button></form><div class="divider"></div>'+button('demo','体验示例库','soft','layers')+'<p class="muted">示例库自带 3 个合成账户，锁定或退出时清空，不会修改本地库。</p></div></div>'
}
const empty=(text='先创建一条凭据，再管理任务。')=>'<section class="empty">'+icon('box',35)+'<h2>还没有可用的凭据</h2><p>'+text+'</p>'+button('add','新增凭据','primary','add')+'</section>';
const selector=()=>sel('choose',Object.fromEntries(activeItems().map(it=>[it.id,it.name+' · '+it.account])),chosen);
function eventsView(ev){
 if(!ev.length)return '<small>当前没有记录。</small>';
 return ev.map(v=>'<div class="evt"><span class="icon">'+icon(v.action.includes('撤回')?'lock':v.action.includes('发布')?'up':'clock',17)+'</span><div class="meta"><div class="spread"><b>'+e(v.action)+'</b><time>'+e(v.at.slice(5,19).replace('T',' '))+'</time></div><small>'+e(v.actor)+'　'+e(v.detail)+'</small></div></div>').join('')
}
function progress(x){
 let n=x.versions.length,cons=x.pub>0&&x.applied===x.head;
 return '<div class="progress">'+[['本地保存','v'+n,true],['仓库引用',x.pub?'v'+x.pub:'尚未发布',x.pub===n],['应用读取',cons?'v'+x.pub:'尚待核验',x.pub===n&&cons]].map(([k,v,done],i)=>'<div><span class="dot '+(done?'done':'')+'">'+(done?icon('ok',17):i+1)+'</span><b>'+k+'</b><small>'+e(v)+'</small></div>').join('')+'</div>'
}
function entries(){return activeItems().filter(x=>[x.name,x.site,x.account,x.kind,x.clientId].join(' ').toLowerCase().includes(filter.toLowerCase())).map(x=>'<button type="button" class="entry '+(x.id===chosen?'focus':'')+'" data-id="'+x.id+'">'+badge(x.kind)+'<div><b>'+e(x.name)+'</b><small>'+e(x.account)+'</small></div>'+icon('go',15)+'</button>').join('')||'<p class="muted">没有匹配的条目。</p>'}
function vault(){
 let x=current(),top=title('保险库','统一管理密码、API 密钥与令牌。',button('add','新增凭据','primary','add'));if(!x)return top+empty();
 let v=x.versions.at(-1),isNew=v.n>x.pub,readyRead=!!x.pub&&x.applied===x.head;
 const card='<section><div class="spread"><div class="row">'+badge(x.kind,true)+'<div class="meta"><h2>'+e(x.name)+'</h2><p>'+e(x.site)+(x.clientId?' · '+e(x.clientId):'')+'</p></div></div>'+pill(x.kind,'quiet')+'</div><div class="values">'+
 '<div><span>账户标识</span><b>'+e(x.account)+'</b></div><div><span>最近保存</span><b>v'+v.n+'　 ••••••••••••</b>'+button('show:'+v.write,'查看','mini','eye')+'</div>'+
 '<div><span>有效委托</span><b>'+Object.values(x.assign).filter(g=>g.active).length+' 项</b>'+button('tab:1','管理委托','plain','agent')+'</div></div>'+
 '<div class="spread"><div class="actions">'+button(isNew?'tab:2':'stage',isNew?'处理待发布版本':'更新凭据','primary','cycle')+button('tab:1','委托智能体','','agent')+button('tab:7','联合交接','soft','layers')+'</div>'+button('rename','重命名','plain')+button('archive','归档','plain','folder')+'</div></section>';
 return top+'<div class="layout"><div class="stack"><section class="list"><div class="spread"><h3>全部条目</h3>'+pill(activeItems().length+' 条','quiet')+'</div><div class="search">'+icon('search')+'<input aria-label="搜索保险库" id="search" value="'+e(filter)+'" placeholder="搜索条目、站点或账户"></div><div class="entries" id="entries">'+entries()+'</div></section>'+hint(state.mode==='demo'?'示例模式下使用随机合成材料。切换到本地库之前，请先锁定示例库。':'本地库使用主密码加密，锁定后任务授权结束。请妥善保存主密码及加密备份。','info')+'</div><div class="stack">'+card+wrap('版本状态',progress(x)+'<div class="split spread"><small>本机 Git　'+(x.head?'<code>'+e(x.head.slice(0,11))+'</code>':'未发布')+'</small>'+button('tab:2','查看接管详情','plain','go')+'</div>',isNew?pill('待发布','warn'):readyRead?pill('读取已核实'):pill('待应用确认','warn'))+
 wrap('最近操作',eventsView(state.events.filter(r=>r.item===x.id).slice(0,3)),button('tab:3','全部记录','plain','go'))+'</div></div>'
}
function preview(x){
 const t=x.study,fresh=t&&t.write===x.versions.at(-1).write;
 const profiles={separate:'可分别撤销两项授权',shared:'只能按账户整体撤销',local:'只要求停止本地放行'};
 let advise='<p class="muted">给定同一账户两项任务，能否停止甲并保留乙？选择一项服务假设，使用原有配置器和精确参考在有限模型中检查。</p>';
 if(t){let ok=t.rows.B.status==='FEASIBLE'&&t.rows.reference.status==='FEASIBLE',fail=t.rows.B.status==='IMPOSSIBLE'&&t.rows.reference.status==='IMPOSSIBLE';
 let message=ok?(t.mode==='local'?'可在本地单独停止甲。这不保证服务端的旧材料已经失效。':'在两项授权确实可以独立撤销时，模型允许停止甲并保留乙。'):fail?'两项任务受同一个撤销操作影响，模型无法同时满足远端停止甲、保留乙。请核实服务是否支持独立授权。':'请核对求解结果和模型范围。';
 advise+='<div class="split">'+hint('<b>v'+t.v+' · '+profiles[t.mode]+'　'+(fresh?'':'版本已变，请重新预检')+'</b><br>'+message+'<br>配置器 '+e(t.rows.B.status)+'　精确参考 '+e(t.rows.reference.status)+(ok?'　授权单位 '+t.rows.B.units:'') ,!fresh||!ok?'warn':'')+'</div>'}
 return wrap('委托前配置预检',advise+'<div class="actions split">'+sel('planMode',profiles,t?.mode||'separate')+button('project','运行预检','soft','lab')+'</div><p class="tiny">仅输入匿名条目标识和所选服务假设，不使用秘密值。预检没有查询真实站点，也不会授予权限。</p>',pill('条件分析','quiet'))
}
function agent(){
 let x=current();if(!x)return empty();let latest=x.versions.at(-1);
 let cards=['A','B'].map((r,i)=>{
  let g=x.assign[r],can=!g?.active,canPub=!!g?.write&&g.write===latest.write&&x.pub<latest.n;
  let acts=can?button('grant:'+r,'批准任务'+optAgent[i],'primary','ok',!i&&latest.n>x.pub?'disabled':''):'';
  if(g?.active){
   if(!i){if(!g.write)acts+=button('exec:A:stage','准备新版本','primary','add',latest.n===x.pub&&latest.n+1===g.v?'':'disabled');acts+=button('exec:A:observe','暂扣模拟回执','','clock')}
   if(canPub)acts+=button('exec:'+r+':publish','发布 v'+g.v+' 引用','primary','up');
   if(i&&x.pub===g.v)acts+=button('exec:B:consume','让测试应用读取','primary','ok');
   acts+=button('revoke:'+r,'撤回授权','danger');
  }else if(g?.present&&g.stop)acts+=button('exec:'+r+':'+(i?'consume':'publish'),'验证撤回');
  return '<section class="agent"><div class="spread"><div class="row"><span class="icon '+(i?'blue':'')+'">'+icon('agent',24)+'</span><div><h3>智能体'+optAgent[i]+'</h3><small>'+(i?'发布与使用':'准备与发布')+'</small></div></div>'+pill(g?.active?'已批准':g?.expired?'已到期':g?.stop?'已撤回':g?'会话已结束':'待批准',g?.active?'':'quiet')+'</div><p class="role muted">'+(i?'只使用批准时选定的版本，可发布这份引用并交给本机应用读取。':'准备一个新版本，发布自己准备的引用。可单独演示模拟回执延迟。')+'</p><div class="split spread"><b>'+(g?'批准范围 v'+g.v:'拟批准 v'+(i?latest.n:latest.n+1))+'</b><small>'+(g?'已用 '+g.spent+' / '+g.limit+' 次':'待确认额度')+'</small></div><progress max="'+(g?.limit||4)+'" value="'+(g?.spent||0)+'"></progress>'+(g?.active&&g?.until?'<p class="tiny">有效至 '+e(g.until.slice(0,19).replace('T',' '))+'</p>':'')+'<div class="actions">'+acts+'</div>'+(!i&&can&&latest.n>x.pub?'<p class="tiny">请先发布现有版本，再批准新一轮准备。</p>':'')+(i&&g?.active&&g.v!==latest.n?'<p class="tiny">乙保留原版本批准，使用新版本需另行确认。</p>':'')+'</section>'
 }).join('');
 return title('任务委托','每个角色独立批准、独立计费，授权仅限本次解锁。',selector())+'<div class="stack">'+
 hint(latest.n>x.pub?'<b>已有待发布版本</b>　批准乙或打开接管页，核对并发布 v'+latest.n+'。':'<b>建议演示</b>　批准甲 → 暂扣模拟回执 → 准备 v'+(x.pub+1)+' → 批准乙 → 撤回甲 → 由乙发布或由本人接管。')+
 '<div class="two">'+cards+'</div>'+wrap('本次更新',progress(x)+'<div class="spread split"><small>任务仅可使用本机测试适配器。</small>'+button('tab:2','进入接管页','soft','go')+'</div>',pill(x.name,'quiet'))+
  wrap('联合任务交接','<p>在同一版本检查乙的授权和可用额度，核对脱敏上下文，再由本人确认更换本机执行器。</p>',button('tab:7','联合交接','primary','layers'))+preview(x)+wrap('原控制器与待核事项',pending(x)+'<p class="muted split">重启只影响本次解锁的控制器进程，随后从现有权威库恢复。锁定整个保险库会结束本轮授权，模拟服务不再保留旧回执接口。</p>',button('restart','重启控制器','mini','cycle',state.online?'':'disabled'))+
 wrap('当前条目记录',eventsView(state.events.filter(v=>v.item===x.id).slice(0,7)))+'</div>'
}
function pending(x){return x.pending.length?x.pending.map(r=>'<div class="spread evt"><div class="meta"><b>任务'+(r.role==='A'?'甲':'乙')+' · '+(r.op==='observe'?'模拟回执':'未确认请求')+'</b>　<code>'+r.rid.slice(0,9)+'</code><p>'+({'UNKNOWN':r.present?'结果待核，可查询原回执。':'旧会话已结束，保留未核记录。','QUARANTINED':'原结果已隔离，原授权仍已撤回。','RESULT_AVAILABLE':'已找回模拟调用结果。'}[r.phase]||e(r.phase))+'</p></div>'+(r.phase==='UNKNOWN'&&r.present?button('settle:'+r.rid,'核对原回执','mini'):pill(r.phase==='QUARANTINED'?'已隔离':r.phase==='UNKNOWN'?'仍待核':'已核对',r.phase==='UNKNOWN'?'warn':'quiet'))+'</div>').join(''):'<p class="muted">没有暂扣或未确认的模拟回执。</p>'}
function recovery(){
 let x=current();if(!x)return empty();let v=x.versions.at(-1),draft=v.n>x.pub;
 return title('更新与接管','检查当前写入、Git 引用和本机测试进程的使用结果。',selector())+'<div class="stack">'+wrap(e(x.name)+' · v'+v.n,progress(x)+
 hint(draft?'v'+v.n+' 已保存在保险库，'+(x.pub?'当前引用仍指向 v'+x.pub:'当前尚无已发布版本')+'。由本人接手时只发布剩余引用，不再次生成凭据。':x.applied===x.head?'本机测试应用已读取此版本。其他站点、旧凭据与既有会话的状态需要各自核实。':'Git 已发布 v'+x.pub+'，还需由本机应用独立读取。',draft?'warn':'')+
 '<div class="actions split">'+(draft?button('send','本人确认发布','primary','up'):button('stage','保存新版本','','add'))+
 (x.pub?button('adopt','本人使用已发布版',!draft&&x.applied!==x.head?'primary':'','ok'):'')+button('check','核对 Git 引用','','cycle')+button('tab:1','查看委托','plain','go')+'</div>')+
 wrap('版本历史',x.versions.slice().reverse().map(r=>'<div class="evt"><span class="icon">'+icon('layers')+'</span><div class="meta"><b>v'+r.n+' · '+e(r.by)+'</b><p>'+e(r.at.slice(0,19).replace('T',' '))+'　写入 '+e(r.write.slice(0,10))+'</p></div>'+pill(r.n===x.pub?'已发布':r.n>x.pub?'待发布':'历史',r.n===x.pub?'':'quiet')+button('show:'+r.write,'查看','mini','eye')+'</div>').join(''))+
 wrap('核验依据','<p class="wrap">当前提交　<code>'+e(x.head||'尚未发布')+'</code></p><p class="wrap">最近读取　<code>'+e(x.applied||'尚无确认')+'</code></p><p class="muted">这里确认本机 Git 中的写入标识，以及独立测试进程读取该版本的结果。历史 OpenBao 与 Gitea 材料仅在研究验证页展示。</p>')+wrap('其他待核事项',pending(x))+'</div>'
}
const names={joint_planning_cheaper_than_early_configure:'高成本通用配置',simple_acquisition:'基本语义核验',irrelevant_scope_negative_control:'无关权限负对照',lost_probe_unknown_handle:'核验响应丢失',probe_after_configure:'配置后核验',local_only:'仅本地停止',shared_root_conflict:'共享撤销根冲突',static_groups:'静态分组',mixed_alternatives:'多条替代路径'};
const cases={normal:'正常撤回',pending_before_commit:'接纳前中断',release_before_send:'放行后发送前中断',effect_before_registration:'生效后登记前中断',revoke_before_commit:'撤回提交前中断',old_cache_after_ack:'撤回后恢复旧缓存',authority_outage:'授权服务离线'};
const auditSnapshotNote='导出使用当前页面已加载的事件。文件时间仅表示生成时间。如需查看后续变化，请先刷新记录。';
function audit(){
 const actions='<div class="actions">'+button('recheck','刷新记录','mini','cycle')+button('download','导出记录','','down')+'</div>';
 const scope=state.version>state.events.length
  ?'只列出全库最近 500 条事件，更早的记录未列入本次导出。'
  :'当前页面已加载全库 '+state.events.length+' 条本地事件。';
 return title('操作记录','导出文件排除凭据值、主密码和授权句柄。',actions)+
  hint(e(scope+' '+auditSnapshotNote),state.version>state.events.length?'warn':'info')+wrap('时间线',eventsView(state.events.map(v=>({...v,actor:(v.item?(state.items.find(x=>x.id===v.item)?.name||'已删除条目')+' · ':'')+v.actor}))))}
function archive(){return title('归档与备份','归档前请先撤回有效任务。导入备份会创建独立副本。')+'<div class="stack">'+wrap('已归档条目',state.items.filter(x=>x.archived).map(x=>'<div class="spread evt"><div class="meta"><b>'+e(x.name)+'</b><p>'+e(x.account)+'</p></div><div class="actions">'+button('unarc:'+x.id,'恢复条目','mini')+button('del:'+x.id,'删除','mini danger')+'</div></div>').join('')||'<p class="muted">暂无归档条目。</p>')+wrap('加密备份','<p>本地库可以导出加密备份。恢复时输入原主密码，按每个未归档条目的已发布版本建立新条目。若没有已发布版本，则使用第一个保存版本。</p><p class="muted">副本不会继承 Git 引用、旧批准、旧回执和审计历史。源库与原条目保留。仅导入你自己保存的备份。</p><div class="actions split">'+button('changeMaster','更换主密码','','key',state.mode==='local'?'':'disabled')+button('backup','导出加密备份','primary','down',state.mode==='local'?'':'disabled')+button('restore','导入备份副本','','up',state.mode==='local'?'':'disabled')+'</div>')+(state.mode==='demo'?hint('当前为临时示例库。锁定后创建或解锁本地库，才能使用持久备份。','warn'):'')+'</div>'}
const metric=(h,n,u)=>'<section><small>'+h+'</small><div class="metric">'+e(n)+'<span>'+e(u)+'</span></div></section>';
function research(){
 if(!lab)return '<section>正在打开实验材料…</section>';
 let content='',r=lab.models[model],p=lab.proofs[proof],t=lab.traces[trace],a=lab.archive;
 let replay=button('rerun','重新运行','primary','cycle');
 let lead=title('研究验证','保留原有算法与对照，离线输入不会产生实际授权。',link('/study','接续时间研究稿'))+'<div class="stack"><div class="subnav">'+['语义与配置','故障复核','G2 证据','跨服务恢复','准备预算'].map((s,i)=>button('lab:'+i,s,i===testtab?'on':'')).join('')+'</div>';
 if(testtab===0)content=wrap('A / B / AB　·　规划方法对照',table(['方法','结果','请求数','授权单位','策略检查'],r.rows.map(z=>[z.method,z.status,z.Q,z.G,z.check]))+'<p class="muted split">仅使用项目内 '+(r.kind==='a_ab'?'A/AB':'B')+' 有限输入。输入摘要 '+e(r.input_sha256.slice(0,14))+' · '+e(r.at.slice(0,19))+'</p>', '<div class="actions">'+sel('model',names,model)+replay+'</div>')+(model==='joint_planning_cheaper_than_early_configure'?hint('同一输入下，原 AB1 的最坏请求数为 5，已有精确参考 R-J 为 4。相对 AB1 节省 20%，与精确参考相比额外节省 0。'):'')+
 (r.kind==='a_ab'?wrap('执行路径',table(['方法','可能状态','路径','分步费用'],r.rows.filter(y=>['AB1','R-J'].includes(y.method)).flatMap(y=>(y.steps||[]).map(z=>[y.method,z.world,z.path?.join(' + '),z.costs.map(x=>x[1]).join(' + ')])))):'');
 if(testtab===1)content=wrap('原有进程中断验证','<div class="spread">'+pill(t.verdict+' · '+t.checks.filter(v=>v.pass).length+' / '+t.checks.length)+ '<small>'+e(t.at)+'</small></div>'+table(['检查点','控制器返回'],Object.entries(t.steps))+'<details><summary>展开检查项</summary>'+table(['判据','结果'],t.checks.map(x=>[x.name,x.pass?'通过':'失败']))+'</details>', '<div class="actions">'+sel('trace',cases,trace)+replay+'</div>')+wrap('21 条本机历史记录 · 中位数',table(['场景','撤回确认到乙返回 / ms','旧计时窗口 / ms'],lab.times.map(x=>[cases[x.scenario],(+x.local_ack_to_B_ms_median).toFixed(1),(+x.existing_recovery_window_ms_median).toFixed(1)]))+'<p class="muted split">每种预设各三次。两个时间窗口起点不同，差值不能当作优化收益。本表不随单次复跑变化。</p>');
 if(testtab===2)content=wrap('独立数学检查器',table(['判定','当前证明'],[['数学状态',p.status],['剩余容量',p.R_T],['风险上界',p.H_T],['条件性材料关闭',p.conditional_material_closed?'是':'否'],['全局完成',p.global_complete?'是':'否']])+'<small>复核已有的合成证明包，无法取代外部服务对当前材料的失效确认。</small>', '<div class="actions">'+sel('proof',Object.fromEntries(Object.keys(lab.proofs).map(k=>[k,k])),proof)+replay+'</div>')+hint('23 份归档证明中的 6 份支持条件性材料关闭，0 份支持全局完成。数学结论只在各自假设内有效。','warn');
 if(testtab===3)content=wrap('OpenBao 与 Gitea · 历史记录',table(['恢复方式','版本','原生写入摘要','与原引用关系'],a.restore.map((z,i)=>[['恢复快照 130','恢复快照 131','同值重写'][i],'v'+z.state_version,z.write_id_hash.slice(0,12)||'—',['缺少目标','原写入相符','另一次写入'][i]]))+'<p class="muted split">原实验固定一份 Git 引用。对照来自同一宿主的两个真实测试服务，独立于条目页的本机交接。</p>',pill('历史实证','quiet'))+
 '<div class="two">'+wrap('D1　责任交接','<p>交接时保留任务来源、额度、已放行的请求和未决责任。旧回执只归回对应任务。完整跨域共识接管仍为协议设计。</p>')+wrap('D2　配置与恢复','<p>核实独立支持、撤销范围和备份引用。来自相同业务值和版本的记录，可能指向不同写入。</p>')+'</div>';
 if(testtab===4)content='<div class="three">'+metric('逐项贪心',12,'模型单位')+metric('联合准备',8,'模型单位')+metric('通用精确对照',8,'模型单位')+'</div>'+hint('独立许可可能在旧写入排空前到期。许可和写入保护同时准备才会改变部分任务的最坏完成时间。通用方法同样可以选择这一组合。')+wrap('16 组既有模型结果',table(['编号','异构 / 共享 / 迟到 / 失联','无准备','一名额','两名额'],lab.matrix.map(v=>[v.id,[v.H_heterogeneous,v.R_shared,v.W_late,v.J_outage].map(k=>k==='1'?'有':'无').join(' / '),v.none,v.K1_min,v.K2_min]))+'<p class="muted split">静态输入，时间为模型单位。真实端到端收益尚未测定。</p>');
 return lead+content+'</div>'
}
function help(){return title('系统说明','面向用户与 AI 智能体的全生命周期密码与凭据管理系统')+'<div class="stack">'+
 wrap('用一条凭据走完流程','<p>① 在保险库选择示例条目，在任务委托页进行服务条件预检，批准甲执行准备与发布。甲可以先暂扣一次模拟回执，再保存新版本。</p><p>② 为乙独立批准当前新版本。撤回甲、重启控制器，点“验证撤回”，核对原回执。</p><p>③ 让乙发布引用并调用测试应用，或由你在“更新与接管”页核对后发布。到操作记录页检查每一步的执行者。</p>',button('tab:0','返回保险库','soft'))+
 wrap('本机运行边界','<p>保险库提供加密保存、版本管理、授权、撤回、恢复与审计。日常委托页使用固定角色。双代理验收页另行调用本机 Qwen 和临时 Keycloak 测试环境。原控制器记录的是模拟授权调用，后续本地 Git 及读取结果分别留痕。</p><p>Git 只保存随机条目标识、写入标识和版本号。受信测试子进程通过标准输入读取本次凭据，校验证据只说明本次读取成功。真实站点登录、远程会话终止和跨域自动接管尚未接入。</p><p>请勿录入真实生产凭据。临时授权仅限当前解锁，10 分钟没有受理保险库操作后自动锁定。用户和两名代理由同一操作台模拟，未实现多人安全隔离。联合交接复用本机独立进程、模型回放及受控计算，仍属单机研究版。</p>')+
 wrap('项目资料','<div class="actions">'+link('/contribution','联合研究说明')+link('/design','总体设计')+link('/study','接续时间研究')+link('/records','原研究工作台快照')+'</div>')+
 wrap('会话管理','<p>锁定后关闭临时服务，未查回执保留为待核。关闭标签页不会立即结束本地进程。建议使用下方按钮退出。</p><div class="actions split">'+button('quit','退出本机服务','danger','power')+'</div>')+'</div>'}
function render(){
 const show=ready()||[5,6].includes(idx);
 $('nav').innerHTML=[0,1,7,2,8,3,4,5,6].map(j=>(j===0?'<h4>凭据与授权</h4>':j===5?'<h4>研究资料</h4>':'')+button('tab:'+j,navItems[j][1]+(j===0&&ready()?'<span class="count">'+activeItems().length+'</span>':''),idx===j?'selected':'',navItems[j][0])).join('');
 $('info').innerHTML='<strong>'+(ready()?state.mode==='demo'?'示例会话':'本地加密库':'保险库已锁定')+'</strong><p>仅供本机测试 · 不连接真实站点</p>'+button('quit','结束服务','','power');
 $('top').innerHTML='<div class="row">全生命周期管理 '+icon('go',13)+' <strong>'+e(navItems[idx][1])+'</strong></div><div class="actions">'+pill(state.mode==='demo'?'临时示例库':state.mode==='local'?'本地库已解锁':'已锁定',ready()?'':'quiet')+(ready()?button('lock','锁定','mini','lock'):idx>=5?button('tab:0','打开保险库','mini','lock'):'')+'</div>';
 $('view').innerHTML=show?[vault,agent,recovery,audit,archive,research,help,jointPage,scView][idx]():login()
}
const submit=(t,c='primary')=>'<div class="actions">'+button('cancel','取消')+'<button type="submit" class="'+c+'">'+e(t)+'</button></div>';
const field=(label,k,ph,len=64,pass=false,required=true)=>'<label>'+e(label)+'<input name="'+k+'" type="'+(pass?'password':'text')+'" placeholder="'+e(ph)+'" maxlength="'+len+'" autocomplete="off" '+(required?'required':'')+'></label>';
const secretForm=()=>field('测试凭据','secret','留空时由本机自动生成',1024,true,false)+'<div class="spread">'+sel('genLength',{'16':'16 位','24':'24 位','28':'28 位','32':'32 位'},'28')+button('generate','生成随机凭据','mini','cycle')+button('toggle','显示 / 隐藏','plain','eye')+'</div>';
const confirmAction=(t,s,b,fn,danger=false)=>modal(t,'<p class="wrap">'+s+'</p>'+submit(b,danger?'danger':'primary'),fn);
async function route(op){
 let [a,b,c]=op.split(':'),x=current(),r=b==='A'?'甲':'乙';
 switch(a){
 case 'stopSC':case 'openSC':case 'getSC':case 'pullSC':return scAct(a);
 case 'changeMaster':return modal('更换主密码',hint('新密钥将重加密全部条目，完成后自动锁定。原备份仍需使用原主密码打开。','warn')+field('当前主密码','confirmPassword','再次确认',512,true)+field('新主密码','newPassword','至少 12 个字符',512,true)+field('重复新主密码','match','再输入一遍',512,true)+submit('确认更换'),f=>{if(f.match!==f.newPassword)throw Error('两次密码不一致');return send('changeMaster',f)});

 case 'transfer':case 'bundle':case 'jointCheck':case 'fiRecheck':case 'recheck':return jointAction(a);
 case 'tab':idx=Number(b);if(idx===8&&ready())watchSC();filter='';if(!ready()&&![5,6].includes(idx)){if(idx)tell('先打开本地库或示例库。');idx=0}render();window.scrollTo(0,0);return;
 case 'lab':testtab=Number(b);render();return;
 case 'demo':case 'check':case 'restart':case 'adopt':return send(a);
 case 'generate':return send('generate',{length:Number($('genLength')?.value||28)});
 case 'project':return send('project',{mode:$('planMode').value});
 case 'backup':return modal('导出加密备份',field('验证主密码','confirmPassword','当前主密码',512,true)+submit('确认导出'),f=>send('backup',f));
 case 'show':return state.mode==='local'?modal('查看敏感凭据',field('验证主密码','confirmPassword','当前主密码',512,true)+submit('确认查看'),f=>send('reveal',{...f,write:b})):send('reveal',{write:b});
 case 'copy':{let copied=$('exposed').value;await navigator.clipboard.writeText(copied);end();tell('已复制。30 秒后将尝试只清除此值，浏览器可能限制访问。');setTimeout(async()=>{try{if(document.hasFocus()&&await navigator.clipboard.readText()===copied)await navigator.clipboard.writeText('')}catch{}finally{copied=''}},30000);return;}
 case 'cancel':end();return;
 case 'toggle':{let i=$('dlgform').elements.secret;i.type=i.type==='text'?'password':'text';return}
 case 'lock':if(state.mode==='demo')return confirmAction('锁定示例库','示例数据和本轮临时批准将清除。本地库保持原样。','锁定',()=>send('lock'));return send('lock');
 case 'quit':return confirmAction('结束本机服务','本机服务将关闭，临时会话和示例数据将清除。本地库仍保存在当前用户目录。','结束服务',()=>send('quit'),true)
 case 'add':return modal('新增测试凭据',hint('请使用测试账户。新条目先保存到加密库，发布需要单独确认。')+
  field('名称','name','例如 项目管理后台')+'<label>类型'+sel('typeOfItem',{'密码':'密码','API 密钥':'API 密钥','令牌':'令牌'},'密码')+'</label>'+
  field('服务标识','site','例如 project.example.test',120)+field('账户','account','测试用户名',90)+field('客户端标识（可选）','clientId','区分同账户的不同授权应用',80,false,false)+secretForm()+submit('保存条目'),f=>send('add',{...f,kind:$('typeOfItem').value}));
 case 'stage':return modal('保存新版本',hint('将为 '+e(x.name)+' 创建 v'+(x.pub+1)+'，原引用暂时保持不变。')+secretForm()+submit('保存新版本'),data=>send('stage',data));
 case 'send':return confirmAction('确认由本人发布','将 <b>'+e(x.name)+'</b> 的引用由 '+(x.pub?'v'+x.pub:'未发布')+' 切换为 v'+x.versions.length+'。Git 只记录非秘密引用，原任务的权限保持原状。','确认发布',()=>send('send'));
 case 'grant':return modal('批准智能体'+r,hint('<b>'+e(x.name)+'</b>　'+e(x.site)+'<br>账户　'+e(x.account)+'<br>版本　v'+(b==='A'?x.pub+1:x.versions.length))+
 '<p>'+(b==='A'?'可准备并发布本次新版本，允许单独触发模拟回执测试。':'可发布指定版本的现有引用，并让本机测试应用读取该版本。')+'</p><label>允许调用次数<input name="budget" type="number" value="4" min="1" max="8" step="1" required></label><label>授权时长（分钟）<input name="duration" type="number" min="1" max="60" value="10" required></label><p class="muted">到期或本次解锁结束后停止新放行。每次放行扣一次额度，回执尚未确认也计费。</p>'+submit('确认批准'),f=>send('grant',{role:b,budget:Number(f.budget),duration:Number(f.duration)}));
 case 'exec':return send('execute',{role:b,op:c});
 case 'revoke':return confirmAction('撤回任务'+r,'立即阻止智能体'+r+'的新放行。已保存的版本和未核实的操作记录会保留，其他任务按原批准处理。','确认撤回',()=>send('revoke',{role:b}),true);
 case 'settle':return send('settle',{rid:b});
 case 'rename':return modal('重命名条目',field('新名称','name','输入新的显示名称')+submit('确认更名'),f=>send('rename',f));
 case 'archive':return confirmAction('归档 '+e(x.name),'归档后条目移出保险库列表，Git 引用和历史操作保留。','确认归档',()=>send('archive'));
 case 'unarc':return send('restoreItem',{id:b});
 case 'del':{let q=state.items.find(y=>y.id===b);return modal('删除归档条目',hint('仅删除本地库内的条目和各版本。已有导出副本、非秘密 Git 历史及审计记录仍会保留。','warn')+field('输入以下名称确认　'+q.name,'confirm','完整条目名称')+(state.mode==='local'?field('验证主密码','confirmPassword','当前主密码',512,true):'')+submit('删除条目','danger'),f=>send('delete',{id:b,...f}))}
 case 'restore':return modal('从加密备份恢复',hint('仅新增未归档条目的副本。现有权限和引用不会被恢复或覆盖。')+'<label>备份文件<input name="source" required type="file" accept=".lcv"></label>'+field('原主密码','backupPassword','备份导出时的主密码',512,true)+submit('导入独立副本'),async f=>{
   if(f.source.size>11500000)throw Error('演示版单次备份导入上限为 11.5 MB。');
   let payload=await new Promise((resolve,reject)=>{let reader=new FileReader();reader.onerror=()=>reject(Error('读取失败'));reader.onload=()=>resolve(reader.result.split(',')[1]);reader.readAsDataURL(f.source)});
   await send('restore',{file:payload,backupPassword:f.backupPassword})});
 case 'download':return download(new Blob([JSON.stringify({at:new Date(),scope:'本机最近 500 条脱敏事件，按最新优先',snapshotInfo:auditSnapshotNote,olderEventsOmitted:state.version>state.events.length,events:state.events},null,2)],{type:'application/json'}),'audit-'+Date.now()+'.json');
 case 'rerun':{
  let [p,n]=[['model',model],['trace',trace],['proof',proof]][testtab],data=await rpc({cmd:p+'/'+n},'/demo');lab[p+'s'][n]=data;render();tell('本次已重新运行 '+n);return
 }
 }}
document.addEventListener('click',ev=>{
 const btn=ev.target.closest('button');if(!btn||busy)return;
 if(btn.dataset.id){chosen=btn.dataset.id;render();return}
 if(btn.dataset.act)task(()=>route(btn.dataset.act),btn.dataset.act==='rerun'?'正在复跑原项目输入…':'正在处理本机操作…')
});
document.addEventListener('submit',ev=>{ev.preventDefault();if(busy)return;let f=Object.fromEntries(new FormData(ev.target));if(ev.target.id==='signin'){
 if(!state.exists&&f.password!==f.repeat)return tell('两次主密码不一致。',true);
 task(()=>send(state.exists?'open':'create',{password:f.password,upgrade:f.upgrade==='on'}))
}else if(formAction)task(()=>formAction(f),'正在处理请求，请稍候…')});
$('modal').addEventListener('cancel',v=>{v.preventDefault();if(!busy)end()});
document.addEventListener('change',ev=>{let el=ev.target;if(el.id==='choose')chosen=el.value;else if(el.id==='model')model=el.value;else if(el.id==='trace')trace=el.value;else if(el.id==='proof')proof=el.value;else return;render()});
document.addEventListener('input',v=>{if(v.target.id==='search'){filter=v.target.value;$('entries').innerHTML=entries()}});
setInterval(()=>{if(!busy&&ready()&&Date.now()>=expires){end();task(()=>send('lock'))}},2000);
task(async()=>{if(!key)throw Error('请使用“启动系统.cmd”打开本机系统。');let z=await rpc({action:'state'});accept(z);lab=await (await fetch('/research')).json();render()})
