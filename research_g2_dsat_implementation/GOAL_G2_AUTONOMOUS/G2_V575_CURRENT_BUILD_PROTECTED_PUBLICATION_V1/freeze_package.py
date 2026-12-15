from pathlib import Path
from hashlib import sha256
import ast
import json

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
CODE=Path(r'D:\G2-CC02-FormalHostCode-V1')
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
def save(path,value):
    raw=(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')
    with path.open('xb') as out:out.write(raw)
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
items=[
    ('issuer',BASE/'G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/ISSUER/g2_native_source_issuer_v572.exe','g2_native_source_issuer_v572.exe'),
    ('Entry',BASE/'G2_V573_AUDIT_CORRECTIONS_V1/ENTRY/release.exe','g2_native_entry_authority_v572.exe'),
    ('ROOT',BASE/'G2_V572_ROOT_S_ISSUER_BINDING_V1/ROOT/root.exe','g2_native_outer_entry_v572.exe'),
    ('S',BASE/'G2_V572_ROOT_S_ISSUER_BINDING_V1/S/supervisor.exe','g2_native_supervisor_v572.exe'),
    ('Observer',BASE/'G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/independent_observer.py','g2_native_live_observer_v574.py')]
entries=[{'role':role,'frozen_source':ref(source),'protected_target':str(CODE/leaf),
          'desired_disposition':'CREATE_NEW_ONLY'} for role,source,leaf in items]
plan={'schema':'g2-v575-current-five-publication/1','entries':entries,
      'body_bytes':sum(row['frozen_source']['bytes'] for row in entries),
      'formal_native_starts':0,'automatic_retries':0,'create_new_per_leaf':1}
input_ref=save(HERE/'inputs.json',plan)
source=(HERE/'publish_current.py').read_text(encoding='utf-8')
assert source.count('__INPUT_SHA__')==1 and source.count('__INPUT_SIZE__')==1
source=source.replace('__INPUT_SHA__',input_ref['sha256']).replace('__INPUT_SIZE__',str(input_ref['bytes']))
ast.parse(source)
path=HERE/'publish_frozen.py'
with path.open('x',encoding='utf-8',newline='\n') as out:out.write(source)
script=ref(path)
loader=("import sys;from pathlib import Path;from _sha2 import sha256;"
        "p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read("+str(script['bytes']+1)+");f.close();"
        "assert len(b)=="+str(script['bytes'])+" and sha256(b).hexdigest()=='"+script['sha256']+"';"
        "sys.argv=[str(p),'--publish'];exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})")
command=("if ($PID -ne 30756) { throw 'V575_EXISTING_ADMIN_CONSOLE_REQUIRED' }; & 'C:\\Program Files\\Python314\\python.exe' "
         "-I -S -B -u -X utf8 -c \""+loader+"\" '"+str(path)+"'; \"V575 publication exit=$LASTEXITCODE\"")
text=('在既有 PID30756 管理员 Windows PowerShell 中执行下面整行一次；执行后只需回传退出码。'
      '该命令仅发布冻结五件输入，正式角色启动0，凭据读取0。\n\n```powershell\n'+command+'\n```\n')
with (HERE/'SITE_COMMAND.md').open('x',encoding='utf-8',newline='\n') as out:out.write(text)
record={'schema':'g2-v575-publication-package/1','publisher':script,'inputs':input_ref,
        'scope':ref(HERE/'SCOPE.md'),'site_command':ref(HERE/'SITE_COMMAND.md'),
        'body_bytes':plan['body_bytes'],'explicit_source_body_read_floor':3*plan['body_bytes'],
        'new_protected_files':5,'no_overwrite':True,'formal_native_starts':0,'automatic_retries':0}
save(HERE/'package.frozen.json',record)
print(json.dumps({'publisher':script,'body_bytes':plan['body_bytes'],'site_command':command},ensure_ascii=True))
