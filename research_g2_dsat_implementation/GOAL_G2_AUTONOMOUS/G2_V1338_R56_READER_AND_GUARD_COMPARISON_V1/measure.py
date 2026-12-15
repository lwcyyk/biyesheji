from pathlib import Path
from types import SimpleNamespace as NS
from collections import Counter
import ast,hashlib,json,os,stat,sys,time

def read(item):
    with Path(item['path']).open('rb',buffering=0) as f:
        raw=f.read(item['bytes']+1)
    assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
    return raw
def restrict(event,args):
    if event.startswith(('subprocess.','socket.','sqlite3.')) or event in ('os.exec','os.spawn','os.system','os.remove','os.rename','os.mkdir','os.rmdir','os.link','os.symlink'):
        raise RuntimeError(event)
    if event=='open' and args[2] & (os.O_WRONLY|os.O_RDWR|os.O_TRUNC|os.O_CREAT|os.O_APPEND):
        raise RuntimeError('READ_ONLY')
def measure(cfg,role,edition):
    target='trusted_h.py' if role=='H' else 'targeted_validator.py'
    lib=instrument(read(cfg['parts'][target][edition]),role)
    meter=lib.counter;steps=lib.calls
    observations=[]
    def capture(item,phase,whole):
        path=Path(item['path']);before=meter['read_bytes'];offset=len(steps)
        if phase=='variant_dir':
            assert not path.exists()
            value=lib.check(path,exists=False)
            assert value==path
        elif phase=='driver_path':
            assert lib.check(path,access='input')==path
        else:
            if phase=='artifact':assert lib.check(path)==path
            body=lib.read(item)
            assert len(body)==item['bytes'] and hashlib.sha256(body).hexdigest()==item['sha256']
        chain=steps[offset:]
        row=dict(path=item['path'],phase=phase,queries=len(chain),sites=Counter(e['site'] for e in chain),
            requested=meter['read_bytes']-before,exceptions=[e.get('failure') for e in chain if not e['ok']])
        assert row['requested']==(item['bytes']+1 if whole else 0)
        observations.append(row)
    for row in cfg['reads'][role]:capture(row['input'],row['site'],True)
    split=len(steps)
    if role=='W':
        for row in cfg['artifacts']:capture(row,'artifact',True)
        for name in cfg['absent']:capture(dict(path=name),'variant_dir',False)
        for n in range(21):capture(cfg['driver'],'driver_path',False)
    assert len(steps)==meter['calls']==sum(r['queries'] for r in observations)
    assert sum(r['requested'] for r in observations)==meter['read_bytes']
    return dict(role=role,edition=edition,items=observations,full_input_calls=split,total=meters(meter),
        sites=Counter(r['site'] for r in steps))
def meters(row):return dict(calls=row['calls'],read_bytes=row['read_bytes'])
def main():
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.utf8_mode and sys.dont_write_bytecode
    args=json.loads(sys.stdin.buffer.read(4097))
    assert args['child']==os.getpid() and args['owner']==os.getppid()
    sys.addaudithook(restrict)
    plan=json.loads(read(args['plan']))
    assert not plan['eligible'] and plan['python']==sys.executable and Path(plan['cwd'])==Path.cwd()
    node,=[x for x in ast.parse(read(plan['extractor'])).body if getattr(x,'name',None)=='instrument']
    exec(compile(ast.Module([node],type_ignores=[]),'<frozen-meter>','exec',dont_inherit=True),globals())
    cases=[measure(plan,k,v) for k in ('H','L','W') for v in ('old','new')]
    calls=sum(x['total']['calls'] for x in cases);requests=sum(x['total']['read_bytes'] for x in cases)
    assert calls<=24000 and requests<=67108864 and time.perf_counter_ns()<args['deadline']
    result=dict(origin=args,at=time.perf_counter_ns(),cases=cases,measured_calls=calls,measured_requests=requests,
        role_starts=0,formal_R56_starts=0,automatic_retries=0)
    raw=json.dumps(result,ensure_ascii=True,separators=(',',':')).encode()
    assert len(raw)<=1048576 and sys.stdout.buffer.write(raw)==len(raw)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
