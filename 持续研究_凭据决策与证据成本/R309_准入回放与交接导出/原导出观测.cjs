const fs=require('node:fs'),vm=require('node:vm')
const raw=fs.readFileSync('凭据管理系统_R153维护版/base/maintenance_joint.js','utf8')
const state=JSON.parse(fs.readFileSync(0,'utf8'))
const line=raw.split('\n').find(l=>l.startsWith('const jointSnapshotNote='))
const fragment=raw.slice(raw.indexOf('function jointAction('))
const source=fragment.slice(0,fragment.indexOf('\n}')+2)
const env={state,current:()=>state.items[0],Blob,download:async blob=>{
 const z=JSON.parse(await blob.text()),j=z.case
 process.stdout.write(JSON.stringify({status:j.state,explicit:j.unknown,steps:j.model?.events.length??null,
 selected:j.model?.selected_attempts??null,diagnosis:j.diagnosis?.status??null,
 pending:z.pending.filter(r=>r.state==='UNKNOWN').length,open:j.switch?.open??null, events:z.events.length}))
}}
vm.runInNewContext(line+'\n'+source+'\njointAction("bundle")',env)
