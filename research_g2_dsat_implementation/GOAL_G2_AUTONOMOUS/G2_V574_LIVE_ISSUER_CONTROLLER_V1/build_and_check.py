"""Build engineering successor; run only explicitly frozen ordinary inputs."""
from pathlib import Path
from hashlib import sha256
import json
import subprocess
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parent

def dump(path, value):
    with path.open('x',encoding='utf-8',newline='\n') as out:
        json.dump(value,out,ensure_ascii=False,indent=2)
        out.write('\n')

def ref(path):
    data=path.read_bytes()
    return {'path':str(path),'bytes':len(data),'sha256':sha256(data).hexdigest()}

def build(kind):
    old=BASE/('G2_V562_LIVE_ENTRY_OFFER_AND_TERMINAL_JOIN_V1' if kind=='CONTROL'
              else 'G2_V573_AUDIT_CORRECTIONS_V1/ISSUER')
    prior=json.loads((old/'build.actual.json').read_text(encoding='utf-8'))
    directory=HERE/kind
    source=directory/('control.c' if kind=='CONTROL' else 'live_issuer.c')
    binary=directory/('control.exe' if kind=='CONTROL' else 'g2_native_source_issuer_v572.exe')
    args=[]
    for arg in prior['args']:
        if arg.lower().endswith('.c') or arg.startswith('/Fo') or arg.startswith('/OUT:'):
            continue
        args.append(arg)
    link=args.index('/link')
    args[link:link]=['/I'+str(HERE),'/I'+str(old),'/Fo'+str(directory/'candidate.obj'),str(source)]
    args.append('/OUT:'+str(binary))
    attempt=1
    while (directory/f'build.{attempt}.actual.json').exists():attempt+=1
    process=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=directory)
    out,err=process.communicate(timeout=60)
    (directory/f'compiler.{attempt}.stdout.raw').write_bytes(out)
    (directory/f'compiler.{attempt}.stderr.raw').write_bytes(err)
    result={'exit':process.returncode,'args':args,'source':ref(source),
            'shared_controller':ref(HERE/('g2_live_entry_controller_v1.h' if kind=='CONTROL'
                                          else 'g2_live_entry_controller_v2.h')),
            'scope':'engineering source; formal starts 0'}
    if binary.exists():result['binary']=ref(binary)
    dump(directory/f'build.{attempt}.actual.json',result)
    print(json.dumps({'exit':process.returncode,'attempt':attempt,'binary':result.get('binary')},ensure_ascii=True))
    if process.returncode:
        print('\n'.join(line for line in out.decode('utf-8',errors='replace').splitlines()
                        if 'error ' in line or 'warning ' in line))
        raise SystemExit(process.returncode)

if __name__=='__main__':
    build(sys.argv[1])
