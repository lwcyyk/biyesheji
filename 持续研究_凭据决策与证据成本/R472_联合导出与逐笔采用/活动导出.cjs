const fs=require("fs"),vm=require("vm");
const state=JSON.parse(fs.readFileSync(0,"utf8"));
const ctx={state,chosen:state.items.find(x=>x.joint).id,Blob,document:{addEventListener(){}},download:async blob=>process.stdout.write(await blob.text())};
const selector=fs.readFileSync("maintenance_app.js","utf8").split("\n").find(x=>x.includes("current=()=>state.items"));if(!selector)throw Error();
vm.runInNewContext(selector+"\n"+fs.readFileSync("maintenance_joint.js","utf8")+"\njointAction('bundle')",ctx);
