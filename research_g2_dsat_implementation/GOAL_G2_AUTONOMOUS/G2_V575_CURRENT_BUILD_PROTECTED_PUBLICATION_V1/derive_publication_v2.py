"""Preserve reviewed V1; correct terminal custody and bind an external exit fact."""
from pathlib import Path
from hashlib import sha256
import ast
import json

HERE=Path(__file__).resolve().parent
source=(HERE/'publish_frozen.py').read_text(encoding='utf-8')
source=source.replace("PREFLIGHT=HERE/'ordinary_preflight.actual.json'", "PREFLIGHT=HERE/'ordinary_preflight.actual.json'\nEXIT_RECORD=HERE/'publisher.exit.actual.json'")
start=source.index('def retain_if_unknown(api):')
end=source.index('\ndef ordinary_preflight',start)
source=source[:start]+'''def retain_if_unknown(api):
    if api.budget.retained or api.budget.live_handles:
        try:
            print(json.dumps({'state':'UNKNOWN_CUSTODY_NO_RETRY','retained_handles':api.budget.live_handles,
                              'formal_native_starts':0}),flush=True)
        except Exception:pass
        finally:threading.Event().wait()

def exists(api,path):
    api.budget.charge('Path_exists_explicit_preflight')
    return path.exists()

def emit(api,value):
    text=json.dumps(value,ensure_ascii=True)
    need(len(text)+1<=16384,'V575_STDOUT_WIDTH')
    api.budget.charge('diagnostic_print_flush',calls=2,write=len(text)+1,tail=True)
    print(text,flush=True)

def external_exit(api):
    api.budget.charge('external_exit_record_open_read_close',calls=3,read=4097)
    with EXIT_RECORD.open('rb',buffering=0) as stream:raw=stream.read(4097)
    need(len(raw)<=4096,'V575_EXIT_RECORD_WIDTH')
    record=json.loads(raw)
    with Path(__file__).open('rb',buffering=0) as stream:source=stream.read(32769)
    need(len(source)<=32768 and record['schema']=='g2-v575-independent-native-exit/1' and
         record['native_exit']==0 and record['parent_pid']==30756 and
         str(record['parent_created'])=='134406621264898708' and
         record['publisher_source_sha256']==sha256(source).hexdigest() and
         record['input_sha256']==INPUT_SHA,'V575_INDEPENDENT_PUBLISHER_EXIT_REQUIRED')
    return record
''' +source[end:]
source=source.replace("not PREFLIGHT.exists()", "not exists(api,PREFLIGHT)")
source=source.replace("path.exists() for path in (JOURNAL,OUTPUT,READBACK)",
                      "exists(api,path) for path in (JOURNAL,OUTPUT,READBACK)")
source=source.replace("not READBACK.exists()", "not exists(api,READBACK)")
source=source.replace("    journal=None\n    try:", "    journal=None;copy_facts_complete=False\n    try:")
source=source.replace("        result['state']='PASS_PUBLICATION_CURRENT_FIVE_ONLY'", "        copy_facts_complete=True")
source=source.replace("            api.budget.charge('journal_close',tail=True)\n            try:journal.close();api.budget.released()", 
    "            try:\n                api.budget.charge('journal_close',tail=True)\n                journal.close();api.budget.released()")
source=source.replace("api.budget.retained.append(journal);result['journal_close_issue']=type(error).__name__", 
    "api.budget.retained.append(journal);result['journal_close_issue']=type(error).__name__\n"
    "                result['state']='UNKNOWN_CUSTODY_NO_RETRY'")
anchor="    result['meter_snapshot_before_final_record']=api.budget.snapshot()\n    result['final_record_suffix']="
promotion="""    if copy_facts_complete and not api.budget.retained and api.budget.live_handles==0:
        result['state']='PASS_PUBLICATION_CURRENT_FIVE_ONLY'
    elif api.budget.retained or api.budget.live_handles:
        result['state']='UNKNOWN_CUSTODY_NO_RETRY'
    result['receipt_scope']='facts before own final-record flush/close; require bound independent native exit0'
"""
point=source.index(anchor,source.index('def publish('))
source=source[:point]+promotion+source[point:]
source=source.replace("    with OUTPUT.open('rb',buffering=0) as source:raw=source.read(16385)",
    "    independent_exit=external_exit(api)\n"
    "    api.budget.charge('publication_record_open_read_close',calls=3,read=16385)\n"
    "    with OUTPUT.open('rb',buffering=0) as source:raw=source.read(16385)")
source=source.replace("'publication_sha256':sha256(raw).hexdigest(),'objects':[],'formal_native_starts':0}",
    "'publication_sha256':sha256(raw).hexdigest(),'independent_exit':independent_exit,'objects':[],'formal_native_starts':0}")
source=source.replace("    print(json.dumps({'state':result['state'],'path':str(PREFLIGHT)},ensure_ascii=True),flush=True)",
                      "    emit(api,{'state':result['state'],'path':str(PREFLIGHT)})")
source=source.replace("    print(json.dumps(result,ensure_ascii=True),flush=True)", "    emit(api,result)")
source=source.replace("    print(json.dumps({'state':result['state'],'objects':5}),flush=True)",
                      "    emit(api,{'state':result['state'],'objects':5})")
start=source.index("    if sys.argv[1]=='--ordinary-preflight':return ordinary_preflight")
end=source.index("\nif __name__",start)
source=source[:start]+'''    try:
        if sys.argv[1]=='--ordinary-preflight':return ordinary_preflight(pub,sdk,api,entries)
        if sys.argv[1]=='--publish':return publish(pub,sdk,api,entries)
        return independent_readback(pub,sdk,api,entries)
    except Exception as error:
        try:
            emit(api,{'state':'UNKNOWN_NO_RETRY','issue':{'type':type(error).__name__,'message':str(error)[:192]},
                      'formal_native_starts':0})
        except Exception:pass
        return 2
    finally:
        # Includes journal, all source/API contexts, receipt writers and stdout.
        # Diagnostic failure never bypasses the emergency custody wait.
        retain_if_unknown(api)
''' +source[end:]
source=source.replace("'write_bytes':'actual final file length'}", "'write_bytes':'actual final file length','stdout_selected_operations':2}")
ast.parse(source)
path=HERE/'publish_frozen_v2.py'
with path.open('x',encoding='utf-8',newline='\n') as out:out.write(source)
raw=path.read_bytes();digest=sha256(raw).hexdigest();size=len(raw)
input_raw=(HERE/'inputs.json').read_bytes();input_sha=sha256(input_raw).hexdigest()
loader=("import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);f=p.open('rb',buffering=0);"
        f"b=f.read({size+1});f.close();assert len(b)=={size} and sha256(b).hexdigest()=='{digest}';"
        "sys.argv=[str(p),'--publish'];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})")
receipt=str(HERE/'publisher.exit.actual.json')
command=("if ($PID -ne 30756 -or ([Diagnostics.Process]::GetCurrentProcess().StartTime.ToFileTimeUtc().ToString() -cne '134406621264898708')) { throw 'V575_EXISTING_ADMIN_CONSOLE_REQUIRED' }; "
         "& 'C:\\Program Files\\Python314\\python.exe' -I -S -B -u -X utf8 -c \""+loader+"\" '"+str(path)+"'; "
         "$cc02PublishExit=$LASTEXITCODE; $cc02ExitBody=[Text.Encoding]::ASCII.GetBytes(([ordered]@{schema='g2-v575-independent-native-exit/1';"
         "native_exit=$cc02PublishExit;parent_pid=$PID;parent_created='134406621264898708';publisher_source_sha256='"+digest+"';"
         "input_sha256='"+input_sha+"';record_scope='native child exit observed after foreground return; this record precedes its own close'} | ConvertTo-Json -Compress)); "
         "$cc02ExitFile=[IO.FileStream]::new('"+receipt+"',[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read); "
         "try { $cc02ExitFile.Write($cc02ExitBody,0,$cc02ExitBody.Length); $cc02ExitFile.Flush($true) } finally { $cc02ExitFile.Dispose() }; "
         '\"V575 publication exit=$cc02PublishExit\"')
with (HERE/'SITE_COMMAND_V2.md').open('x',encoding='utf-8',newline='\n') as out:
    out.write('在既有 PID30756 管理员窗口执行下面整行一次。已有准备授权继续有效；该动作仅发布五件固定源码并记录真实前台原生命令退出码。正式角色启动0、凭据读取0。\n\n```powershell\n'+command+'\n```\n')
data={'schema':'g2-v575-publication-package/2','publisher':{'path':str(path),'bytes':size,'sha256':digest},
      'inputs':{'path':str(HERE/'inputs.json'),'bytes':len(input_raw),'sha256':input_sha},
      'previous_publisher_sha256':'8dcb9bea641b987fbcabff6ecfe5647f3ef3200c6fca5313f19736949893c557',
      'publication_attempted':False,'code_objects':5,'publisher_owned_files_max':7,
      'independent_console_exit_record_files':1,'console_exit_record_operations_bound':4,
      'independent_exit_required_for_complete_publication_claim':True,
      'unpriced_boundaries':['Python import/interpreter and SDK binding setup','Console infrastructure internal native I/O'],
      'source_self_hash_bootstrap_read_bytes_max':32769,
      'unknown_custody':'outermost finally plus output-failure-safe retained wait',
      'formal_native_starts':0,'automatic_retries':0}
with (HERE/'package.frozen.v2.json').open('x',encoding='utf-8',newline='\n') as out:json.dump(data,out,ensure_ascii=True,indent=2)
print(json.dumps({'publisher':data['publisher'],'site_command_path':str(HERE/'SITE_COMMAND_V2.md')}))
