const fs=require("fs"),vm=require("vm");
const state=JSON.parse(fs.readFileSync(0,"utf8"));
const ctx={state,current:()=>state.items.find(x=>x.joint),Blob,document:{addEventListener(){}},download:async blob=>process.stdout.write(await blob.text())};
vm.runInNewContext(fs.readFileSync("maintenance_joint.js","utf8")+"\njointAction('bundle')",ctx);
