from pathlib import Path
from hashlib import sha256
import json
import subprocess

HERE=Path(__file__).resolve().parent
target=HERE/'MODEL'
previous=json.loads((HERE/'ISSUER/build.7.actual.json').read_text(encoding='utf-8'))
args=[]
for value in previous['args']:
    if value.endswith('.c') or value.startswith(('/Fo','/OUT:')):continue
    args.append(value)
point=args.index('/link')
args[point:point]=['/I'+str(HERE/'ISSUER'),'/Fo'+str(target/'failure_model.obj'),str(target/'failure_model.c')]
args.append('/OUT:'+str(target/'failure_model.exe'))
result=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=60)
(target/'compiler.stdout.raw').write_bytes(result.stdout)
(target/'compiler.stderr.raw').write_bytes(result.stderr)
if result.returncode:
    print('\n'.join(line for line in result.stdout.decode('utf-8',errors='replace').splitlines()
                    if 'warning ' in line or 'error ' in line))
    raise SystemExit(result.returncode)
run=subprocess.run([str(target/'failure_model.exe')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
(target/'model.stdout.raw').write_bytes(run.stdout)
(target/'model.stderr.raw').write_bytes(run.stderr)
report={'scope':'API-return injection, no actual unknown process operations','build_exit':result.returncode,
        'exit':run.returncode,'result':json.loads(run.stdout),'args':args}
with (target/'model.actual.json').open('x',encoding='utf-8') as out:json.dump(report,out,ensure_ascii=True,indent=2)
print(json.dumps({'exit':run.returncode,'result':report['result']}))
raise SystemExit(run.returncode)
