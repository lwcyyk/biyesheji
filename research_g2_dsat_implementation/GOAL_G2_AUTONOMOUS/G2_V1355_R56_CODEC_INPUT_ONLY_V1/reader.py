"""Test only the public codec and archived module tables. No candidate main is imported."""
import sys, os
from _sha2 import sha256
import json
from pathlib import Path
def protect(event,args):
    if event.startswith(('subprocess.','socket.','sqlite3.')) or event in ('os.exec','os.spawn','os.system','os.remove','os.rename','os.mkdir','os.rmdir','os.link','os.symlink'):
        raise RuntimeError(event)
    if event=='open' and args[2] & (os.O_WRONLY|os.O_RDWR|os.O_TRUNC|os.O_CREAT|os.O_APPEND):
        raise RuntimeError('READ_ONLY')
def read(x):
    with Path(x['path']).open('rb',buffering=0) as f:
        data=f.read(x['bytes']+1)
    assert len(data)==x['bytes'] and sha256(data).hexdigest()==x['sha256']
    return data
def wire(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii')
def check():
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.utf8_mode and sys.dont_write_bytecode
    sys.addaudithook(protect)
    cmd=json.loads(sys.stdin.buffer.read(4097))
    assert cmd['pid']==os.getpid() and cmd['parent']==os.getppid()
    cfg=json.loads(read(cmd['inputs']))
    assert cfg['diagnostic_only'] and not cfg['execution_authorized'] and Path(sys.executable)==Path(cfg['python'])
    table=json.loads(read(cfg['tables']))
    old=table['initial'];new=table['after_catalogue']
    assert [sha256(wire(x)).hexdigest() for x in [old,new]]==cfg['observed']
    key='encodings.utf_16_le'
    assert key not in sys.modules
    events=[]
    def watch(event,args):
        if event=="open" and type(args[0]) is str and 'utf_16_le' in args[0]:events.append(args[0])
    sys.addaudithook(watch)
    assert b'G\x002\x00'.decode('utf-16-le')=='G2'
    m=sys.modules[key]
    actual=[key,m.__file__,m.__cached__]
    assert actual==new[-1] and new[:-1]==old and cfg['source']['path']==actual[1]
    assert actual[1] in events and not Path(actual[2]).exists()
    import ast,hashlib,stat
    from types import SimpleNamespace as NS
    def extract(body,name):return next(x for x in ast.parse(body).body if getattr(x,'name',None)==name)
    env=dict(Path=Path,ast=ast,os=os,stat=stat,hashlib=hashlib,NS=NS)
    exec(compile(ast.Module([extract(read(cfg['extractor']),'instrument')],type_ignores=[]),'<readers>','exec'),env)
    result=dict(inputs=cmd,codec=actual,opened=events,reader={},checks={},formal_role_starts=0)
    for k in ('H','L','W'):
        body=read(cfg['host'] if k=='H' else cfg['validator'])
        r=env['instrument'](body,k)
        raw=r.read(cfg['source'])
        assert len(raw)==cfg['source']['bytes'] and sha256(raw).hexdigest()==cfg['source']['sha256']
        assert r.counter['read_bytes']==len(raw)+1
        result['reader'][k]=dict(sites=[x['site'] for x in r.calls],requests=r.counter['read_bytes'],calls=r.counter['calls'])
        code='module_origins' if k=='H' else 'verify_loaded_origins'
        exec(compile(ast.Module([extract(body,code)],type_ignores=[]),'<origin predicate>','exec'),r.context)
        def replay(rows,allow):
            r.context['sys']=NS(modules={n:NS(__file__=file,__cached__=cache) for n,file,cache in rows})
            start=len(r.calls)
            error=None
            try:r.context[code]({'files':allow})
            except r.context['AdmissionError'] as exc:error=str(exc)
            fresh=r.calls[start:]
            assert all(x['site']=='cache.exists' and x['ok'] for x in fresh)
            return dict(reason=error,cache_calls=len(fresh))
        # Both validators see the same H observations. L and W are predicate tests only.
        allow=cfg['prior_allow']
        amended=allow+[cfg['source']]
        probes=dict(initial=replay(old,allow),current=replay(new,allow),amended_initial=replay(old,amended),
            amended=replay(new,amended),wrong_path=replay(new,allow+[{'path':actual[1]+'.different'}]),
            unlisted=replay(new+[['synthetic',actual[1]+'.different','']],amended))
        refusal='RUNTIME_ORIGIN_UNKNOWN' if k=='H' else 'IMPORTED_ORIGIN_NOT_PINNED'
        assert [x['reason'] for x in probes.values()]==[None,refusal,None,None,refusal,refusal]
        assert probes['amended']['cache_calls']==47 and probes['initial']['cache_calls']==46
        result['checks'][k]=probes
    payload=wire(result)+b'\n'
    assert len(payload)<=262144 and sys.stdout.buffer.write(payload)==len(payload)
    sys.stdout.buffer.flush()
if __name__=='__main__':check()
