
"use strict";
return async function runOneWinCredV3(tools, approval) {
    const root="D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS";
    const id="f18d5007df624ff59f0b5d4838d867da";
    const decisionField="CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_RUN_V3";
    const scope="CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V3.md";
    const target="G2/CC02/Descriptor/G2CC02SlotV1";
    const image="C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell\\pwsh.exe";
    const entry="CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V4.ps1";
    const gate="CC02_WINCRED_V3_GATE_READBACK_V1.ps1";
    const before = [
      [entry,"3daed68785c9a93aa2f426f41b9c78d974d950440c823c5011f375ebc63b263c"],
      ["CC02_SYNTHETIC_SLOT_RUNNER_V7.ps1","a4627e3414fd865398450a452dfc31e0c05fb5b44f265f207c102928421288be"],
      ["CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1","335f3ea203b591069a9c7c94a6fe0f78e25c81dd148477be6a04cbc7114926a6"],
      [gate,"ac80a67722d359d10a0a1ce6fafacbcce340724ba2d2cbbaad0d8a1637150b15"]
    ];
    const q=(s)=> "'"+s.replaceAll("'","''")+"'";
    const clean=(s)=>s.replace(/\x1b\][^\x07]*\x07/g,"").replace(/\x1b\[[0-?]*[ -\/]*[@-~]/g,"");
    if(!approval || approval.field!==decisionField || approval.decision!=="APPROVE" || !/^[a-f0-9]{64}$/.test(approval.sha)) throw Error("APPROVAL_FORMAT");
    const sha=approval.sha;
    const pins=[...before,[scope,sha]].map(([file, hash])=>
       "if((Get-FileHash -LiteralPath "+q(file)+").Hash.ToLowerInvariant() -cne "+q(hash)+"){throw 'SOURCE_PIN'}").join("\n");
    const receipt=JSON.stringify({schema:"cc02-wincred-v3-approval-v1",field:decisionField,decision:"APPROVE",id,scopeSha:sha,logonLimit:1});
    const prep=[
      "$ErrorActionPreference='Stop'",
      pins,
      "if(@(Get-ChildItem -LiteralPath $PWD.Path -Filter "+q("CC02_DESCRIPTOR_ADMISSION_V2_"+id+".*")+").Count){throw 'PREVIOUS_RUN'}",
      "if(Test-Path -LiteralPath "+q("CC02_WINCRED_V3_"+id+".release.json")+"){throw 'PREVIOUS_GATE'}",
      "$m=@(& 'C:\\Windows\\System32\\cmdkey.exe' "+q("/list:"+target)+" 2>&1|ForEach-Object{([string]$_).Trim()})",
      "if($LASTEXITCODE -ne 0 -or @($m|Where-Object{$_ -ceq "+q("Target: "+target)+"}).Count -ne 1 -or @($m|Where-Object{$_ -ceq 'Type: Generic'}).Count -ne 1 -or @($m|Where-Object{$_ -ieq ('User: '+[Environment]::MachineName+'\\G2CC02SlotV1')}).Count -ne 1){throw 'ORDINARY_METADATA'}",
      "$bytes=[Text.UTF8Encoding]::new($false,$true).GetBytes("+q(receipt)+")",
      "$f=[IO.FileStream]::new((Join-Path $PWD.Path "+q("CC02_WINCRED_V3_"+id+".approval.json")+"),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read,1,[IO.FileOptions]::WriteThrough)",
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
      "[Console]::WriteLine('CC02 WINCRED V3 DISPATCH ONCE')",
      "& "+q(image)+" -NoLogo -NoProfile -NonInteractive -File "+q(root+"\\"+entry)+" -Coordinator -EvidenceId "+q(id)+" -EntrySha256 "+q(before[0][1])+" -LaunchScopeSha256 "+q(sha),
      "$rc=$LASTEXITCODE",
      "[Console]::WriteLine(\"CC02 WINCRED V3 EXIT $rc\")",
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
       g.credentialTarget!==target||g.credentialReads!==0||g.logonCalls!==0||g.ageSec<0||g.ageSec>=72){
      return {state:"GATE_REPLY_MISMATCH",launch,polls,checked,sessionId:sid,releaseDispatches:0};
    }
    try {
      const release=await tools.write_stdin({session_id:sid,chars:"APPROVE "+bindingSha+"\r",yield_time_ms:1000,max_output_tokens:2500});
      return {state:"PUBLIC_RELEASE_SENT_ONCE",launch,polls,checked,release,sessionId:sid,releaseDispatches:1};
    } catch (error) {
      return {state:"PUBLIC_RELEASE_OUTCOME_UNKNOWN",launch,polls,checked,sessionId:sid,releaseDispatches:1,errorType:error?.name??"UNKNOWN"};
    }
};
