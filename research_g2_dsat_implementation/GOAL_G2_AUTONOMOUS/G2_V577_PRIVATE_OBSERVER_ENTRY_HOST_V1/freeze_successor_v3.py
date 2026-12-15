from pathlib import Path
from hashlib import sha256
import ast
import json
import shutil

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
def save(path,value):
    raw=(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')
    with path.open('xb') as out:out.write(raw)
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
driver=(HERE/'observer_driver.py').read_bytes();ast.parse(driver)
with (HERE/'observer_driver.frozen.v3.py').open('xb') as out:out.write(driver)
plan=json.loads((HERE/'inputs.frozen.v2.json').read_text(encoding='utf-8'))
plan['driver']=ref(HERE/'observer_driver.frozen.v3.py')
plan['tail_semantics']={'Python_epoch':'shared managementSDK60/90','switch':'normal refusal or first failure selects cleanup before close/record',
    'blocking_wait':'clip to shared tail minus five-second finalization reserve','native_epoch':'own issuer60/90; native control frames3.2s'}
inputs=save(HERE/'inputs.frozen.v3.json',plan)
host=(HERE/'management_host.py').read_text(encoding='utf-8')
host=host.replace("INPUTS=HERE/'inputs.frozen.json'","INPUTS=HERE/'inputs.frozen.v3.json'")
host=host.replace('__INPUT_BYTES__',str(inputs['bytes'])).replace('__INPUT_SHA__',inputs['sha256'])
ast.parse(host)
with (HERE/'management_host.frozen.v3.py').open('x',encoding='utf-8',newline='\n') as out:out.write(host)
package={'schema':'g2-v577-fixed-candidate-source-package/3','management_host':ref(HERE/'management_host.frozen.v3.py'),
    'driver':ref(HERE/'observer_driver.frozen.v3.py'),'inputs':inputs,
    'scope':'one private observer -> issuer -> never-resumed Entry -> deliberate refusal; formal0/remaining1',
    'source_changes':['tail phase before cleanup','wait clipping/reserve','source-trace control read predicate','bounded child failure summary'],
    'formal_native_starts':0,'automatic_retries':0,'private_role_attempted':False}
save(HERE/'package.frozen.v3.json',package)

# Reuse the actual original-handle/dual-EOF manager capture from V575, with
# this candidate's exact program/input/result and a distinct protected receipt.
PUB=BASE/'G2_V575_CURRENT_BUILD_PROTECTED_PUBLICATION_V1'
shutil.copyfile(PUB/'PublicationInterop.dll',HERE/'PublicationInterop.dll')
ps=(PUB/'publish_from_existing_console_v5.ps1').read_text(encoding='utf-8')
ps=ps.replace(str(PUB),str(HERE))
ps=ps.replace("'publish_frozen_v3.py'","'management_host.frozen.v3.py'")
ps=ps.replace("$cc02Facts=Join-Path $cc02Base 'publication.actual.json'", 
    "$cc02Facts='"+str(BASE/'G2_NATIVE_FORMAL_ATTEMPT_577/management.result.json')+"'")
ps=ps.replace('g2_native_publication_v575.exit.json','g2_private_observer_entry_v577.exit.json')
ps=ps.replace('publisher.outer.intent.json','host.outer.intent.json').replace('publisher.stdout.raw','host.stdout.raw').replace('publisher.stderr.raw','host.stderr.raw')
ps=ps.replace('G2V575Publication','G2V577PrivateHost')
ps=ps.replace("'V575_","'V577_")
ps=ps.replace('V577_PUBLICATION_TERMINAL_EVIDENCE_READY','V577_PRIVATE_HOST_TERMINAL_EVIDENCE_READY')
ps=ps.replace('g2-v575-publication-launch-intent/1','g2-v577-private-host-launch-intent/1')
ps=ps.replace('g2-v575-protected-original-exit/1','g2-v577-protected-original-exit/1')
oldloader=next(line for line in ps.splitlines() if line.startswith('$cc02Loader='))
host_ref=package['management_host']
loader=("import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);"
        f"b=f.read({host_ref['bytes']+1});f.close();assert len(b)=={host_ref['bytes']} and sha256(b).hexdigest()=='{host_ref['sha256']}';"
        "sys.argv=[str(p),'--one-candidate-birth-refusal'];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})")
ps=ps.replace(oldloader,"$cc02Loader='"+loader.replace("'","''")+"'")
ps=ps.replace('1c494d701c96718f09d2340e9a5ec7e9f759ebb5de223510ccdb472b4169aaef',host_ref['sha256'])
ps=ps.replace('dec65d9204ed16863adb71756c8458d6f416f7aa7978956142c92224a2842639',inputs['sha256'])
ps=ps.replace("$value.state -cne 'PASS_PUBLICATION_CURRENT_FIVE_ONLY' -or $value.publisher_identity.pid -ne $childPid -or $value.publisher_identity.created.ToString() -cne $childCreated", 
    "$value.state -cne 'PASS_CANDIDATE_PRIVATE_HOST_AND_ENTRY_REFUSAL' -or $value.management_host_pid -ne $childPid -or $value.manager.process.created.ToString() -cne $childCreated")
ps=ps.replace('[Text.Encoding]::ASCII.GetBytes','[Text.UTF8Encoding]::new($false,$true).GetBytes')
wrapper=HERE/'run_from_existing_console_v1.ps1'
with wrapper.open('x',encoding='utf-8',newline='\n') as out:out.write(ps)
wrapper_ref=ref(wrapper)
command=("$g2Host='"+str(wrapper)+"'; $g2Source=[IO.FileStream]::new($g2Host,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { "
         f"$g2Bytes=[byte[]]::new({wrapper_ref['bytes']}); if($g2Source.Length -ne $g2Bytes.Length -or $g2Source.Read($g2Bytes,0,$g2Bytes.Length) -ne $g2Bytes.Length){{throw 'V577_WRAPPER_LENGTH'}}; "
         "$g2Sha=[Security.Cryptography.SHA256]::Create(); try {$g2Hash=([BitConverter]::ToString($g2Sha.ComputeHash($g2Bytes))).Replace('-','').ToLowerInvariant()} finally {$g2Sha.Dispose()}; "
         "if($g2Hash -cne '"+wrapper_ref['sha256']+"'){throw 'V577_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($g2Bytes))) -ExpectedWrapperSha256 '"+wrapper_ref['sha256']+"' } finally {$g2Source.Dispose()}")
with (HERE/'SITE_COMMAND.md').open('x',encoding='utf-8',newline='\n') as out:
    out.write('既有30756管理员控制台只执行一次。候选创建私有观察者/发行者/挂起Entry，随后明确拒绝，不发送Commit，不恢复Entry或启动ROOT/S/P。原件、旧Unknown及正式Native0/余1保留。\n\n```powershell\n'+command+'\n```\n')
save(HERE/'console.capture.frozen.json',{'schema':'g2-v577-console-capture/1','wrapper':wrapper_ref,
    'management':host_ref,'interop':ref(HERE/'PublicationInterop.dll'),'source_inputs':inputs,
    'protected_witness':'D:\\G2-CC02-FormalHostCode-V1\\g2_private_observer_entry_v577.exit.json',
    'formal_native_starts':0,'automatic_retries':0})
print(json.dumps({'package':package,'wrapper':wrapper_ref},ensure_ascii=True))
