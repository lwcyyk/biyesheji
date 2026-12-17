'use strict';
let scSample=null,scTimer=null,scSession=null;
const permits={
 browser_login:'临时测试账号 · 密码站点登录与 OAuth 授权码登录',
 inspect_scopes:'核对两个测试客户端的身份、范围和状态',
 read_doc:'甲只读资料站 DOC-17 的第 3 版',
 local_model:'文档正文交给本机 Qwen，不发往外部服务',
 write_note:'甲向本机笔记服务 NB-7 写入一份摘要',
 rotate:'轮换甲的测试刷新令牌，检查原令牌状态',
 switch_B:'为乙建立独立批准，仅允许查询 UPD-17 更新',
 withdraw_A:'撤回甲并切换本机执行器，核对旧材料、会话和乙的路径',
 cleanup:'验证结束后停止临时账户会话与测试服务'
};
function scView(){
 let obj=scSample?.report||lab.scRun, run=scSample?.running;
 let selected=scSample?.report?'本次运行':'已核验快照';
 let top=title('双代理业务验收','隔离测试账户 · HTTPS 资料与笔记服务 · Keycloak · 本地语言模型',button('openSC',run?'本机运行中':'新建验收任务','primary','add',run?'disabled':''));
 let pending=run?hint('当前阶段　'+e(scSample.stage)+'。仅在本机运行。此页自动刷新，锁定会话将要求在下一个阶段前停止。','info'):'';
 let info=wrap('审批边界','<p>甲按批准读取资料并提交摘要，乙保留查询同源更新的能力。使用一次性测试库和预先登记的本机站点，不读取你的实际保险库内容。</p><div class="actions split">'+(run?button('stopSC','停止后续阶段','danger'):'')+button('pullSC','刷新状态','mini','cycle')+button('getSC','下载结果','mini','down',obj?'':'disabled')+'</div>',pill('本机 E1','quiet'));
 if(!obj)return top+'<div class="stack">'+pending+info+'</div>';
 let checks=obj.checks||[],pass=obj.status==='PASS',a=obj.observed||{},p=obj.planning||{},m=obj.model||{};
 let block=pass?'<div class="three">'+metric('已写入笔记',a.notes,'条')+metric('甲原访问令牌',a.A_old_access_http,'HTTP')+metric('乙撤回后继续',a.B_update_http,'HTTP')+'</div>':hint('未完成　'+e(obj.failed_at||'准备阶段')+' · '+e(obj.error||obj.status),'warn');
 return top+'<div class="stack">'+pending+info+wrap(selected+'　'+e(obj.finished?.slice(0,19).replace('T',' ')||''),block,pill((pass?'通过':'未通过')+'　'+checks.filter(v=>v.pass).length+' / '+checks.length,pass?'':'warn'))+
 wrap('SC1　资料读取与摘要入库','<p class="muted">授权范围固定为 DOC-17@rev3、NB-7 和 UPD-17。动作白名单由控制器执行，语言模型仅接触批准的合成文档。</p><p class="hint">'+e(m.text||'未取得模型输出')+'</p><p class="muted">'+e(m.id||'')+'　'+e(m.intents?.join(' / ')||'')+'</p>')+
 wrap('SC2　授权补证与替代配置',table(['核对项','结果'],[['原路径',p.initial],['观察结果',p.branch?.observation],['联合规划',p.branch?.configuration?.join(' + ')],['乙选定客户端',p.branch?.selected],['PSCD 本地摘要核验',obj.pscd?.owner_match?'一致':'待核']])+'<p class="muted">该分支限于已登记的双客户端测试环境。最终独立性另由实际撤回后的访问检验。</p>')+
 wrap('SC3　撤回与独立保留',table(['验收项','观察结果'],[['本机执行器交接',obj.handoff?.matched?obj.handoff.sender+' → '+obj.handoff.receiver+' · 记录一致':'未执行'],['授权端观察甲访问令牌失效',a.A_access_inactive?'已确认':'待核'],['授权端观察甲刷新令牌失效',a.A_refresh_inactive?'已确认':'待核'],['撤回请求至乙查询完成',pass?a.B_update_response_from_cut_request_ms+' ms':'—'],['临时环境清理',obj.cleaned?'已结束':'待核']])+'<p class="muted">本页计时对应乙的更新查询，不代表跨服务发布耗时。外部平台和全部历史会话另验。</p>')+
 wrap('检查明细','<details><summary>逐项检查与独立服务记录</summary>'+table(['检查','结果'],checks.map(r=>[r.id,r.pass?'通过':'失败']))+table(['服务','路径','状态码'],(obj.service_events||[]).map(r=>[r.service,r.route,r.status]))+'</details>')+'</div>'
}
async function pullSC(){
 if(!ready())return;
 let sid=state.session;
 let r=await rpc({action:'scStatus',session:sid});
 if(state.session!==sid)return;
 scSample=r;
 if(idx===8&&!$('modal').open)render();
 if(r.running)watchSC()
}
function watchSC(){clearTimeout(scTimer);scTimer=setTimeout(()=>pullSC().catch(()=>{scSample=null;if(idx===8&&ready())render()}),3000)}
function scAct(a){
 if(a==='pullSC')return pullSC();
 if(a==='stopSC')return rpc({action:'scCancel',session:state.session}).then(pullSC);
 if(a==='getSC')return download(new Blob([JSON.stringify(scSample?.report||lab.scRun,null,2)],{type:'application/json'}),'SC-'+Date.now()+'.json');
 if(a==='openSC')return modal('核对本次测试范围',hint('需要本机 Keycloak、Java、Chrome、Qwen 与 WSL 计算环境。所有站点均在回环地址上，测试资料固定。预计用时约 1 至 3 分钟。')+
 Object.entries(permits).map(([key,txt])=>'<label class="scPermit"><input type="checkbox" name="'+key+'" required> '+txt+'</label>').join('')+submit('按以上范围开始'),async form=>{
 scSample=await rpc({action:'scStart',session:state.session,version:state.version,approvals:Object.keys(form)});end();render();watchSC()});
}
