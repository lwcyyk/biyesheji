
"use strict";
return async function runOneWinCredV6(tools, approval) {
    const root="D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS";
    const id="e8f79fe7e5c14e968fd6831225cb3eea";
    const decisionField="CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_RUN_V6";
    const scope="CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V6.md";
    const target="G2/CC02/Descriptor/G2CC02SlotV1";
    const image="C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\pwsh.exe";
    const entry="CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V6.ps1";
    const gate="CC02_WINCRED_V6_GATE_READBACK_V1.ps1";
    const before = [
      [entry,"725b062218051f8286f36ac0492b12063bd4a97855f396dbaff11d51e1f1f7be"],
      ["CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1","5c0594d00ca0459b6089fe0477f456939710101715b6c0118a47050a9c55c83b"],
      ["CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1","335f3ea203b591069a9c7c94a6fe0f78e25c81dd148477be6a04cbc7114926a6"],
      [gate,"0bcc420295b7f4cf60ee0740117c0971c4af7ab2e09b2d2e2b9688f7547c2ad6"]
    ];
    const q=(s)=> "'"+s.replaceAll("'","''")+"'";
    const clean=(s)=>s.replace(/\x1b\][^\x07]*\x07/g,"").replace(/\x1b\[[0-?]*[ -\/]*[@-~]/g,"");
    if(!approval || approval.field!==decisionField || approval.decision!=="APPROVE" || !/^[a-f0-9]{64}$/.test(approval.sha)) throw Error("APPROVAL_FORMAT");
    const sha=approval.sha;
    const pins=[...before,[scope,sha]].map(([file, hash])=>
       "if((Get-FileHash -LiteralPath "+q(file)+").Hash.ToLowerInvariant() -cne "+q(hash)+"){throw 'SOURCE_PIN'}").join("\n");
    const receipt=JSON.stringify({schema:"cc02-wincred-v6-approval-v1",field:decisionField,decision:"APPROVE",id,scopeSha:sha,logonLimit:1});
    const prep=[
      "$ErrorActionPreference='Stop'",
      pins,
      "if(@(Get-ChildItem -LiteralPath $PWD.Path -Filter "+q("CC02_DESCRIPTOR_ADMISSION_V2_"+id+".*")+").Count){throw 'PREVIOUS_RUN'}",
      "if(Test-Path -LiteralPath "+q("CC02_WINCRED_V6_"+id+".release.json")+"){throw 'PREVIOUS_GATE'}",
      "$m=@(& 'C:\\Windows\\System32\\cmdkey.exe' "+q("/list:"+target)+" 2>&1|ForEach-Object{([string]$_).Trim()})",
      "if($LASTEXITCODE -ne 0 -or @($m|Where-Object{$_ -ceq "+q("Target: "+target)+"}).Count -ne 1 -or @($m|Where-Object{$_ -ceq 'Type: Generic'}).Count -ne 1 -or @($m|Where-Object{$_ -ieq ('User: '+[Environment]::MachineName+'\\G2CC02SlotV1')}).Count -ne 1){throw 'ORDINARY_METADATA'}",
      "$bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes("+q(receipt)+")",
      "$f=[IO.FileStream]::new((Join-Path $PWD.Path "+q("CC02_WINCRED_V6_"+id+".approval.json")+"),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read,1,[IO.FileOptions]::WriteThrough)",
      "try{$f.Write($bytes,0,$bytes.Length);$f.Flush($true)}finally{$f.Dispose()}",
      "[Console]::WriteLine('APPROVAL_FILE_CREATED')"
    ].join("\n");
    const prepared=await tools.exec_command({workdir:root,cmd:prep,max_output_tokens:900});
    if(prepared.exit_code!==0 || prepared.output.trim()!=="APPROVAL_FILE_CREATED") {
        return {state:"PRELAUNCH_STOP",prepared};
    }
    const cmd=[
      "$ErrorActionPreference='Stop'",
      "if([Console]::IsInputRedirected -or -not [Environment]::UserInteractive){throw 'CONSOLE_SCOPE'}",
      "$me=[Security.Principal.WindowsIdentity]::GetCurrent()",
      "try{if($me.User.Value -cne 'S-1-5-21-3999791725-3004789629-844009965-1001' -or ([Security.Principal.WindowsPrincipal]::new($me)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'ORDINARY_SCOPE'}}finally{$me.Dispose()}",
      "if(@(Get-ChildItem -LiteralPath $PWD.Path -Filter "+q("CC02_DESCRIPTOR_ADMISSION_V2_"+id+".*")+").Count){throw 'PREVIOUS_RUN'}",
      "[Console]::WriteLine('CC02 WINCRED V6 DISPATCH ONCE')",
      "& "+q(image)+" -NoLogo -NoProfile -NonInteractive -File "+q(root+"\\"+entry)+" -Coordinator -EvidenceId "+q(id)+" -EntrySha256 "+q(before[0][1])+" -LaunchScopeSha256 "+q(sha),
      "$rc=$LASTEXITCODE",
      "[Console]::WriteLine(\"CC02 WINCRED V6 EXIT $rc\")",
      "exit $rc"
    ].join("\n");
    const launch=await tools.exec_command({workdir:root,tty:true,cmd,yield_time_ms:1000,max_output_tokens:2600});
    if(!launch.session_id) return {state:"DISPATCH_TERMINAL",launch,releaseDispatches:0};
    const sid=launch.session_id;
    let visible=clean(launch.output);
    let m=visible.match(new RegExp("CC02 BOUND "+id+" ([a-f0-9]{64})"));
    const polls=[];
    for(let count=0;!m && count<4;count++){
      const chunk=await tools.write_stdin({session_id:sid,chars:"",yield_time_ms:1000,max_output_tokens:1500});
      polls.push(chunk);
      if(chunk.exit_code!==undefined)return {state:"DISPATCH_TERMINAL_BEFORE_GATE",launch,polls,releaseDispatches:0};
      visible+=clean(chunk.output);
      m=visible.match(new RegExp("CC02 BOUND "+id+" ([a-f0-9]{64})"));
    }
    if(!m)return {state:"BOUND_NOT_YET_PROVED",launch,polls,sessionId:sid,releaseDispatches:0};
    const bindingSha=m[1];
    const call=[
      "$ErrorActionPreference='Stop'",
      "if((Get-FileHash -LiteralPath "+q(gate)+").Hash.ToLowerInvariant() -cne "+q(before[3][1])+"){throw 'GATE_PIN'}",
      "& "+q(root+"\\"+gate)+" -EvidenceId "+q(id)+" -ScopeSha256 "+q(sha)+" -BindingSha256 "+q(bindingSha)+" -ConsoleSessionId "+sid
    ].join("\n");
    const checked=await tools.exec_command({workdir:root,cmd:call,max_output_tokens:1850});
    if(checked.exit_code!==0)return {state:"GATE_STOP",launch,polls,checked,sessionId:sid,releaseDispatches:0};
    const g=JSON.parse(checked.output);
    if(g.state!=="READY_FOR_ONE_PUBLIC_RELEASE"||g.id!==id||g.scopeSha!==sha||g.bindingSha!==bindingSha||g.consoleSessionId!==sid||
       g.credentialTarget!==target||g.credentialPersistencePolicy!=="SESSION_OR_LOCAL_MACHINE_SAME_WORKER"||g.credentialReads!==0||g.logonCalls!==0||g.ageSec<0||g.ageSec>=72){
      return {state:"GATE_REPLY_MISMATCH",launch,polls,checked,sessionId:sid,releaseDispatches:0};
    }
    try {
      const release=await tools.write_stdin({session_id:sid,chars:"APPROVE "+bindingSha+"\r",yield_time_ms:1000,max_output_tokens:2500});
      return {state:"PUBLIC_RELEASE_SENT_ONCE",launch,polls,checked,release,sessionId:sid,releaseDispatches:1};
    } catch (error) {
      return {state:"PUBLIC_RELEASE_OUTCOME_UNKNOWN",launch,polls,checked,sessionId:sid,releaseDispatches:1,errorType:error?.name??"UNKNOWN"};
    }
};
