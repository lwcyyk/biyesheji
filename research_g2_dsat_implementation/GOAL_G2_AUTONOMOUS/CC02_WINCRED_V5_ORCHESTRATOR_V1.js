
"use strict";
return async function runOneWinCredV5(tools, approval) {
    const root="D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS";
    const id="7629af77436e45e0a9abb85209b9970a";
    const decisionField="CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_RUN_V5";
    const scope="CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V5.md";
    const target="G2/CC02/Descriptor/G2CC02SlotV1";
    const image="C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\pwsh.exe";
    const entry="CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V5.ps1";
    const gate="CC02_WINCRED_V5_GATE_READBACK_V1.ps1";
    const migrate="CC02_WINCRED_LOCAL_PERSISTENCE_MIGRATION_V1.ps1";
    const before = [
      [entry,"a1827b11bd12817b8908b8e9128cbea58f6353eb661f58347887df856e0cf558"],
      ["CC02_SYNTHETIC_SLOT_RUNNER_V8.ps1","fc84de6919a81dcf81bc16d549c8f422d4259101b19d1d5206b1868c1f95910f"],
      ["CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1","335f3ea203b591069a9c7c94a6fe0f78e25c81dd148477be6a04cbc7114926a6"],
      [gate,"76c0ac6dcf4096872eb778d54705014379699f7d63d2ab5d8eb6958accccd281"],
      [migrate,"10ac192cf6b2ae0a9bf50067db9eca4a3845d04e7ded6535bf52cf7bc0e16acd"]
    ];
    const q=(s)=> "'"+s.replaceAll("'","''")+"'";
    const clean=(s)=>s.replace(/\x1b\][^\x07]*\x07/g,"").replace(/\x1b\[[0-?]*[ -\/]*[@-~]/g,"");
    if(!approval || approval.field!==decisionField || approval.decision!=="APPROVE" || !/^[a-f0-9]{64}$/.test(approval.sha)) throw Error("APPROVAL_FORMAT");
    const sha=approval.sha;
    const pins=[...before,[scope,sha]].map(([file, hash])=>
       "if((Get-FileHash -LiteralPath "+q(file)+").Hash.ToLowerInvariant() -cne "+q(hash)+"){throw 'SOURCE_PIN'}").join("\n");
    const receipt=JSON.stringify({schema:"cc02-wincred-v5-approval-v1",field:decisionField,decision:"APPROVE",id,scopeSha:sha,logonLimit:1,credentialPersistenceWriteLimit:1});
    const prep=[
      "$ErrorActionPreference='Stop'",
      pins,
      "if(@(Get-ChildItem -LiteralPath $PWD.Path -Filter "+q("CC02_DESCRIPTOR_ADMISSION_V2_"+id+".*")+").Count){throw 'PREVIOUS_RUN'}",
      "if(Test-Path -LiteralPath "+q("CC02_WINCRED_V5_"+id+".release.json")+"){throw 'PREVIOUS_GATE'}",
      "$m=@(& 'C:\\Windows\\System32\\cmdkey.exe' "+q("/list:"+target)+" 2>&1|ForEach-Object{([string]$_).Trim()})",
      "if($LASTEXITCODE -ne 0 -or @($m|Where-Object{$_ -ceq "+q("Target: "+target)+"}).Count -ne 1 -or @($m|Where-Object{$_ -ceq 'Type: Generic'}).Count -ne 1 -or @($m|Where-Object{$_ -ieq ('User: '+[Environment]::MachineName+'\\G2CC02SlotV1')}).Count -ne 1){throw 'ORDINARY_METADATA'}",
      "$bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes("+q(receipt)+")",
      "$f=[IO.FileStream]::new((Join-Path $PWD.Path "+q("CC02_WINCRED_V5_"+id+".approval.json")+"),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read,1,[IO.FileOptions]::WriteThrough)",
      "try{$f.Write($bytes,0,$bytes.Length);$f.Flush($true)}finally{$f.Dispose()}",
      "[Console]::WriteLine('APPROVAL_FILE_CREATED')"
    ].join("\n");
    const prepared=await tools.exec_command({workdir:root,cmd:prep,max_output_tokens:900});
    if(prepared.exit_code!==0 || prepared.output.trim()!=="APPROVAL_FILE_CREATED") {
        return {state:"PRELAUNCH_STOP",prepared};
    }
    const migrationCommand=[
      "$ErrorActionPreference='Stop'",
      "if((Get-FileHash -LiteralPath "+q(migrate)+").Hash.ToLowerInvariant() -cne "+q(before[4][1])+"){throw 'MIGRATE_SOURCE_PIN'}",
      "& "+q(root+String.fromCharCode(92)+migrate)+" -EvidenceId "+q(id)+" -ScopeSha256 "+q(sha)
    ].join("\n");
    const migration=await tools.exec_command({workdir:root,cmd:migrationCommand,max_output_tokens:1600});
    if(migration.exit_code!==0) return {state:"LOCAL_MIGRATION_STOP",migration,releaseDispatches:0};
    const k=JSON.parse(migration.output);
    const verified=k.schema==="cc02-wincred-v5-local-persistence-v1" && k.id===id && k.scopeSha===sha &&
        k.target===target && k.afterPersistence===2 && k.targetAndUserVerified===true &&
        k.secretBodyRead===false && k.logonCalls===0 && k.nativeStatus===null;
    const already=k.state==="ALREADY_LOCAL"&&k.beforePersistence===2&&k.metadataReadCalls===1&&
        k.writeCalls===0&&k.freeCalls===1&&k.preserveBlobRequested===false;
    const updated=k.state==="LOCAL_PERSISTENCE_VERIFIED"&&k.beforePersistence===3&&k.metadataReadCalls===2&&
        k.writeCalls===1&&k.freeCalls===2&&k.preserveBlobRequested===true;
    if(!verified || !(already||updated))return {state:"LOCAL_MIGRATION_REPLY_MISMATCH",migration,releaseDispatches:0};
    const cmd=[
      "$ErrorActionPreference='Stop'",
      "if([Console]::IsInputRedirected -or -not [Environment]::UserInteractive){throw 'CONSOLE_SCOPE'}",
      "$me=[Security.Principal.WindowsIdentity]::GetCurrent()",
      "try{if($me.User.Value -cne 'S-1-5-21-3999791725-3004789629-844009965-1001' -or ([Security.Principal.WindowsPrincipal]::new($me)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'ORDINARY_SCOPE'}}finally{$me.Dispose()}",
      "if(@(Get-ChildItem -LiteralPath $PWD.Path -Filter "+q("CC02_DESCRIPTOR_ADMISSION_V2_"+id+".*")+").Count){throw 'PREVIOUS_RUN'}",
      "[Console]::WriteLine('CC02 WINCRED V5 DISPATCH ONCE')",
      "& "+q(image)+" -NoLogo -NoProfile -NonInteractive -File "+q(root+"\\"+entry)+" -Coordinator -EvidenceId "+q(id)+" -EntrySha256 "+q(before[0][1])+" -LaunchScopeSha256 "+q(sha),
      "$rc=$LASTEXITCODE",
      "[Console]::WriteLine(\"CC02 WINCRED V5 EXIT $rc\")",
      "exit $rc"
    ].join("\n");
    const launch=await tools.exec_command({workdir:root,tty:true,cmd,yield_time_ms:1000,max_output_tokens:2600});
    if(!launch.session_id) return {state:"DISPATCH_TERMINAL",migration,launch,releaseDispatches:0};
    const sid=launch.session_id;
    let visible=clean(launch.output);
    let m=visible.match(new RegExp("CC02 BOUND "+id+" ([a-f0-9]{64})"));
    const polls=[];
    for(let count=0;!m && count<4;count++){
      const chunk=await tools.write_stdin({session_id:sid,chars:"",yield_time_ms:1000,max_output_tokens:1500});
      polls.push(chunk);
      if(chunk.exit_code!==undefined)return {state:"DISPATCH_TERMINAL_BEFORE_GATE",migration,launch,polls,releaseDispatches:0};
      visible+=clean(chunk.output);
      m=visible.match(new RegExp("CC02 BOUND "+id+" ([a-f0-9]{64})"));
    }
    if(!m)return {state:"BOUND_NOT_YET_PROVED",migration,launch,polls,sessionId:sid,releaseDispatches:0};
    const bindingSha=m[1];
    const call=[
      "$ErrorActionPreference='Stop'",
      "if((Get-FileHash -LiteralPath "+q(gate)+").Hash.ToLowerInvariant() -cne "+q(before[3][1])+"){throw 'GATE_PIN'}",
      "& "+q(root+"\\"+gate)+" -EvidenceId "+q(id)+" -ScopeSha256 "+q(sha)+" -BindingSha256 "+q(bindingSha)+" -ConsoleSessionId "+sid
    ].join("\n");
    const checked=await tools.exec_command({workdir:root,cmd:call,max_output_tokens:1850});
    if(checked.exit_code!==0)return {state:"GATE_STOP",migration,launch,polls,checked,sessionId:sid,releaseDispatches:0};
    const g=JSON.parse(checked.output);
    if(g.state!=="READY_FOR_ONE_PUBLIC_RELEASE"||g.id!==id||g.scopeSha!==sha||g.bindingSha!==bindingSha||g.consoleSessionId!==sid||
       g.credentialTarget!==target||g.credentialPersistencePolicy!=="SESSION_OR_LOCAL_MACHINE_SAME_WORKER"||g.migrationState!==k.state||!/^[a-f0-9]{64}$/.test(g.migrationReceiptSha)||g.credentialReads!==0||g.logonCalls!==0||g.ageSec<0||g.ageSec>=72){
      return {state:"GATE_REPLY_MISMATCH",migration,launch,polls,checked,sessionId:sid,releaseDispatches:0};
    }
    try {
      const release=await tools.write_stdin({session_id:sid,chars:"APPROVE "+bindingSha+"\r",yield_time_ms:1000,max_output_tokens:2500});
      return {state:"PUBLIC_RELEASE_SENT_ONCE",migration,launch,polls,checked,release,sessionId:sid,releaseDispatches:1};
    } catch (error) {
      return {state:"PUBLIC_RELEASE_OUTCOME_UNKNOWN",migration,launch,polls,checked,sessionId:sid,releaseDispatches:1,errorType:error?.name??"UNKNOWN"};
    }
};
