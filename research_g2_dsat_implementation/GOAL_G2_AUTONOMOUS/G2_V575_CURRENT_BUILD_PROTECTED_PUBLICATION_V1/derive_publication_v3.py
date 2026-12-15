"""Tracked bounded readers and original-handle, protected exit authority."""
from pathlib import Path
from hashlib import sha256
import ast
import json
import subprocess

HERE=Path(__file__).resolve().parent
old=(HERE/'publish_frozen_v2.py').read_text(encoding='utf-8')
old=old.replace("EXIT_RECORD=HERE/'publisher.exit.actual.json'", "EXIT_RECORD=Path(r'D:\\G2-CC02-FormalHostCode-V1\\g2_native_publication_v575.exit.json')\nBOOTSTRAP_RETAINED=[]\nBOOTSTRAP_IO={'calls':0,'requested':0}")
start=old.index('def exact(path,size,digest):')
end=old.index('\ndef publisher():',start)
old=old[:start]+'''def owned_read(api,path,cap):
    stream=None;closed=False
    if api is not None:api.budget.hold()
    try:
        if api is not None:api.budget.charge('owned_reader_open')
        else:BOOTSTRAP_IO['calls']+=1
        stream=path.open('rb',buffering=0)
        BOOTSTRAP_RETAINED.append(stream)
        if api is not None:api.budget.charge('owned_reader_read',read=cap+1)
        else:BOOTSTRAP_IO['calls']+=1;BOOTSTRAP_IO['requested']+=cap+1
        raw=stream.read(cap+1)
        need(len(raw)<=cap,'V575_BOUNDED_READER_WIDTH')
        return raw
    finally:
        if stream is not None:
            try:
                if api is not None:api.budget.charge('owned_reader_close',tail=True)
                else:BOOTSTRAP_IO['calls']+=1
                stream.close();closed=True
            except Exception:
                if api is not None:api.budget.retained.append(stream)
                raise
            else:BOOTSTRAP_RETAINED.remove(stream)
        if api is not None and (stream is None or closed):api.budget.released()

def exact(path,size,digest):
    raw=owned_read(None,path,size)
    need(len(raw)==size and sha256(raw).hexdigest()==digest,'V575_FROZEN_INPUT')
    return raw
''' +old[end:]
old=old.replace("    if api.budget.retained or api.budget.live_handles:\n        try:\n            print(json.dumps({'state':'UNKNOWN_CUSTODY_NO_RETRY','retained_handles':api.budget.live_handles,", 
    "    if BOOTSTRAP_RETAINED or (api is not None and (api.budget.retained or api.budget.live_handles)):\n        try:\n            print(json.dumps({'state':'UNKNOWN_CUSTODY_NO_RETRY','retained_handles':api.budget.live_handles if api is not None else len(BOOTSTRAP_RETAINED),")
start=old.index('def external_exit(api):')
end=old.index('\ndef ordinary_preflight',start)
old=old[:start]+'''def external_exit(pub,api,stack,ordinary):
    handle=stack.enter_context(api.open(EXIT_RECORD,0x80020080,share=1))
    facts=pub.target_facts(api,handle,EXIT_RECORD,ordinary)
    need(0<facts['bytes']<=8192,'V575_PROTECTED_EXIT_WIDTH')
    raw=api.read(handle,facts['bytes'])
    need(len(raw)==facts['bytes'] and not api.read(handle,1),'V575_PROTECTED_EXIT_EOF')
    api.source_end_identity(handle,facts)
    value=json.loads(raw)
    source=owned_read(api,Path(__file__),32768)
    need(value['schema']=='g2-v575-protected-original-exit/1' and value['native_exit']==0 and
         value['parent_pid']==30756 and str(value['parent_created'])=='134406621264898708' and
         value['publisher_source_sha256']==sha256(source).hexdigest() and value['input_sha256']==INPUT_SHA and
         value['original_terminal'] and value['original_close_returned'] and
         value['stdout_eof'] and value['stderr_eof'] and not value['child_job'] and
         value['child_image']==str(pub.PYTHON),'V575_TRUSTED_ORIGINAL_EXIT_REQUIRED')
    for lane,cap in (('stdout',16384),('stderr',8192)):
        path=HERE/('publisher.'+lane+'.raw')
        need(value[lane+'_path']==str(path),'V575_OUTER_RAW_PATH')
        body=owned_read(api,path,cap)
        need(len(body)==value[lane+'_bytes'] and sha256(body).hexdigest()==value[lane+'_sha256'],
             'V575_OUTER_RAW_CONTENT_BINDING')
    return value
''' +old[end:]
old=old.replace("            console,result['original_console']=pub.attached_console(sdk,api,stack)",
    "            console,result['original_console']=pub.attached_console(sdk,api,stack)\n"
    "            result['publisher_identity']=api.fingerprint(types.SimpleNamespace(value=api.GetCurrentProcess()),expected_pid=os.getpid())")
old=old.replace("    independent_exit=external_exit(api)\n    api.budget.charge('publication_record_open_read_close',calls=3,read=16385)\n    with OUTPUT.open('rb',buffering=0) as source:raw=source.read(16385)",
    "    raw=owned_read(api,OUTPUT,16384)")
old=old.replace("'publication_sha256':sha256(raw).hexdigest(),'independent_exit':independent_exit,'objects':[],'formal_native_starts':0}",
    "'publication_sha256':sha256(raw).hexdigest(),'objects':[],'formal_native_starts':0}")
old=old.replace("        result['actor']=actor;parents=pub.parents(api,stack,ordinary)",
    "        result['actor']=actor;parents=pub.parents(api,stack,ordinary)\n"
    "        independent_exit=external_exit(pub,api,stack,ordinary)\n"
    "        need(independent_exit['publication_path']==str(OUTPUT) and independent_exit['publication_sha256']==sha256(raw).hexdigest() and\n"
    "             independent_exit['child_pid']==before['publisher_identity']['pid'] and\n"
    "             str(independent_exit['child_created'])==str(before['publisher_identity']['created']),'V575_ORIGINAL_PUBLICATION_JOIN')\n"
    "        result['independent_exit']=independent_exit")
start=old.index('def main():')
old=old[:start]+'''def main():
    api=None
    try:
        need(sys.argv[1:] in (['--publish'],['--independent-readback'],['--ordinary-preflight']),'V575_MODE')
        pub=publisher()
        need(Path(sys.executable)==pub.PYTHON and sys.flags.isolated and sys.flags.no_site and
             sys.dont_write_bytecode and sys.flags.utf8_mode,'V575_PYTHON_FLAGS')
        exact(pub.PYTHON,106328,'467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec')
        sdk,api=api_for(pub);entries=rows(pub)
        if sys.argv[1]=='--ordinary-preflight':return ordinary_preflight(pub,sdk,api,entries)
        if sys.argv[1]=='--publish':return publish(pub,sdk,api,entries)
        return independent_readback(pub,sdk,api,entries)
    except Exception as error:
        try:
            value={'state':'UNKNOWN_NO_RETRY','issue':{'type':type(error).__name__,'message':str(error)[:192]},'formal_native_starts':0}
            if api is not None:emit(api,value)
            else:print(json.dumps(value,ensure_ascii=True),flush=True)
        except Exception:pass
        return 2
    finally:
        retain_if_unknown(api)

if __name__=='__main__':raise SystemExit(main())
'''
ast.parse(old)
source=HERE/'publish_frozen_v3.py'
with source.open('x',encoding='utf-8',newline='\n') as out:out.write(old)
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
csc=Path(r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe')
args=[str(csc),'/nologo','/target:library','/platform:x64','/optimize+',
      '/out:'+str(HERE/'PublicationInterop.dll'),str(HERE/'PublicationInterop.cs')]
run=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
(HERE/'interop.compiler.stdout.raw').write_bytes(run.stdout);(HERE/'interop.compiler.stderr.raw').write_bytes(run.stderr)
if run.returncode:
    print(run.stdout.decode('utf-8',errors='replace'));raise SystemExit(run.returncode)
script=ref(source);dll=ref(HERE/'PublicationInterop.dll')
input_sha=sha256((HERE/'inputs.json').read_bytes()).hexdigest()
loader=("import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);"
        f"b=f.read({script['bytes']+1});f.close();assert len(b)=={script['bytes']} and sha256(b).hexdigest()=='{script['sha256']}';"
        "sys.argv=[str(p),'--publish'];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})")
ps=(HERE/'publish_from_existing_console.template.ps1').read_text(encoding='utf-8')
ps=ps.replace("$null=Read-CC02Exact $cc02Interop __DLL_BYTES__ '__DLL_SHA__'\nAdd-Type -LiteralPath $cc02Interop", 
    "$cc02InteropBytes=Read-CC02Exact $cc02Interop __DLL_BYTES__ '__DLL_SHA__'\n$null=[Reflection.Assembly]::Load($cc02InteropBytes)")
ps=ps.replace('__DLL_BYTES__',str(dll['bytes'])).replace('__DLL_SHA__',dll['sha256'])
ps=ps.replace('__PUBLISHER_SHA__',script['sha256']).replace('__INPUT_SHA__',input_sha)
ps=ps.replace('__LOADER_LITERAL__',"'"+loader.replace("'","''")+"'")
wrapper=HERE/'publish_from_existing_console_v3.ps1'
with wrapper.open('x',encoding='utf-8',newline='\n') as out:out.write(ps)
wrapper_ref=ref(wrapper)
command=("$cc02Wrapper='"+str(wrapper)+"'; $cc02Handle=[IO.FileStream]::new($cc02Wrapper,[IO.FileMode]::Open,[IO.FileAccess]::Read,[IO.FileShare]::Read); try { "
         f"$cc02Bytes=[byte[]]::new({wrapper_ref['bytes']}); if($cc02Handle.Length -ne $cc02Bytes.Length -or $cc02Handle.Read($cc02Bytes,0,$cc02Bytes.Length) -ne $cc02Bytes.Length){{throw 'V575_WRAPPER_LENGTH'}}; "
         "$cc02Hash=[Security.Cryptography.SHA256]::Create(); try {$cc02Digest=([BitConverter]::ToString($cc02Hash.ComputeHash($cc02Bytes))).Replace('-','').ToLowerInvariant()} finally {$cc02Hash.Dispose()}; "
         "if($cc02Digest -cne '"+wrapper_ref['sha256']+"'){throw 'V575_WRAPPER_SHA'}; & ([ScriptBlock]::Create([Text.UTF8Encoding]::new($false,$true).GetString($cc02Bytes))) -ExpectedWrapperSha256 '"+wrapper_ref['sha256']+"' } finally {$cc02Handle.Dispose()}")
with (HERE/'SITE_COMMAND_V3.md').open('x',encoding='utf-8',newline='\n') as out:
    out.write('在既有PID30756管理员Windows PowerShell粘贴整行执行一次，回传最后一行。仅发布五件固定源码及独立保护退出回证，不启动验证角色或读取凭据。原柄或双流不明时保留全局保管对象，不自动重跑。\n\n```powershell\n'+command+'\n```\n')
package={'schema':'g2-v575-publication-package/3','publisher':script,'interop':dll,'interop_source':ref(HERE/'PublicationInterop.cs'),
    'interop_build_args':args,'interop_build_exit':run.returncode,'wrapper':wrapper_ref,'site_command':ref(HERE/'SITE_COMMAND_V3.md'),
    'input_sha256':input_sha,'protected_code_files':5,'protected_exit_receipt_files':1,'protected_creates_max':6,
    'parent_console_pid':30756,'parent_console_created':'134406621264898708','maximum_publisher_starts':1,
    'formal_native_starts':0,'automatic_retries':0,
    'terminal_authority':'real original child handle and dual EOF; independently written BA/SY-protected receipt, joined to exact publication SHA and publisher PID/birth',
    'unpriced_boundaries':['interpreter/import setup','managed implementation internal native calls','initial wrapper/interop source bootstrap']}
with (HERE/'package.frozen.v3.json').open('x',encoding='utf-8',newline='\n') as out:json.dump(package,out,ensure_ascii=True,indent=2)
print(json.dumps({'publisher':script,'wrapper':wrapper_ref,'interop':dll},ensure_ascii=True))
