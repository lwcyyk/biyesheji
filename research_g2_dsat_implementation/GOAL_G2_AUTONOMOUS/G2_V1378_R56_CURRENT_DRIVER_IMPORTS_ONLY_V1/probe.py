"""Pinned import statements only, plus archived module table predicates."""
import sys,os,json
from _sha2 import sha256
from pathlib import Path
import ast
def protect(key,args):
    if key.startswith(('subprocess.','socket.','sqlite3.')) or key in ('os.remove','os.link','os.symlink','os.exec','os.spawn','os.mkdir','os.rename','os.rmdir','os.system'):
        raise RuntimeError(key)
    if key=='open' and args[2]&(os.O_RDWR|os.O_WRONLY|os.O_TRUNC|os.O_APPEND|os.O_CREAT):
        raise RuntimeError('READ_ONLY')
def fetch(r):
    with Path(r['path']).open('rb',buffering=0) as f:raw=f.read(r['bytes']+1)
    assert len(raw)==r['bytes'] and sha256(raw).hexdigest()==r['sha256']
    return raw
def selected(code,key):return next(t for t in ast.parse(code).body if getattr(t,'name',None)==key)
def wire(obj):return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def loaded():
    return [[k,str(getattr(v,'__file__',None)or ''),str(getattr(v,'__cached__',None)or '')]for k,v in tuple(sys.modules.items()) if v is not None]
def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode and sys.version_info[:2]==(3,12)
    sys.addaudithook(protect)
    message=json.loads(sys.stdin.buffer.read(4097))
    assert message['pid']==os.getpid() and message['parent']==os.getppid()
    cfg=json.loads(fetch(message['cfg']))
    assert not cfg['approved'] and cfg['python']==sys.executable and str(Path.cwd())==cfg['cwd']
    raw=fetch(cfg['driver']);guard_raw=fetch(cfg['guard'])
    root=selected(raw,'main')
    statements=[node for node in root.body if isinstance(node,(ast.Import,ast.ImportFrom))]
    assert [x.lineno for x in statements]==[1038,1039,1040,1041,1042] and all(type(x)in (ast.Import,ast.ImportFrom)for x in statements)
    assert all(isinstance(x,(ast.Global,ast.Import,ast.ImportFrom))for x in root.body if x.lineno<=1042)
    source=ast.Module(body=statements,type_ignores=[])
    assert sha256(ast.dump(source).encode('utf8')).hexdigest()==cfg['import_digest']
    context={'__name__':'_pinned_read_only_guard'}
    exec(compile(guard_raw,cfg['guard']['path'],'exec',dont_inherit=True),context)
    guard=context['DriverImportGuard'](raw)
    scope={'__builtins__':guard.make_builtins(),'__name__':'_read_only_imports'}
    before=loaded()
    attempts=[]
    def paths(key,args):
        if key=='open'and isinstance(args[0],str)and any(name in args[0] for name in ('struct.','base64.','machinery.')):
            attempts.append(args[0])
    sys.addaudithook(paths)
    exec(compile(source,'<pinned-five-imports>','exec',dont_inherit=True),scope)
    after=loaded()
    assert guard.hits==1 and scope['ctypes'] is guard.module and 'ctypes' not in sys.modules
    import stat,hashlib
    from types import SimpleNamespace as NS
    meta={}
    for name in cfg['module_names']:
        m=sys.modules[name];spec=m.__spec__
        loader=spec.loader if isinstance(spec.loader,type) else type(spec.loader)
        meta[name]=dict(path=m.__file__,cache=getattr(m,'__cached__',None)or'',provider=spec.origin,
            loader=loader.__module__+'.'+loader.__name__,has_location=spec.has_location)
    assert [meta[k]['path'] for k in cfg['module_names']]==[r['path']for r in cfg['new']]
    assert all(not m['cache'] or not Path(m['cache']).exists() for m in meta.values())
    result=dict(message=message,interpreter=sys.version,imports=[ast.unparse(node)for node in statements],guard_hits=guard.hits,
        module_facts=meta,open_events=attempts,before=before,after=after,readers={},tests={},formal_native_starts=0,formal_R56_starts=0,
        official_mains=0,role_starts=0,variants=0)
    table=json.loads(fetch(cfg['study']))
    observed=[table[k] for k in ('initial','prior_work','after_T01')]
    assert [sha256(wire(t)).hexdigest()for t in observed]==table['expected']
    body=fetch(cfg['validator'])
    ns=dict(Path=Path,ast=ast,stat=stat,os=os,hashlib=hashlib,NS=NS)
    helper=selected(fetch(cfg['instrument']),'instrument')
    exec(compile(ast.Module([helper],type_ignores=[]),'<stored-counter>','exec'),ns)
    for role in ('L','W'):
        counter=ns['instrument'](body,role)
        observed_reads=[]
        for item in cfg['new']:
            n=len(counter.calls);q=counter.counter['read_bytes']
            b=counter.read(item)
            assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']
            observed_reads.append(dict(path=item['path'],calls=len(counter.calls)-n,charged=counter.counter['read_bytes']-q,sites=[v['site']for v in counter.calls[n:]]))
        result['readers'][role]=observed_reads
        exec(compile(ast.Module([selected(body,'verify_loaded_origins')],type_ignores=[]),'<origin-check>','exec'),counter.context)
        def replay(rows,allow):
            counter.context['sys']=NS(modules={m:NS(__file__=p,__cached__=q)for m,p,q in rows})
            reason=None
            i=len(counter.calls)
            try:counter.context['verify_loaded_origins']({'files':allow})
            except counter.context['AdmissionError'] as exc:reason=str(exc)
            assert all(s['site']=='cache.exists'for s in counter.calls[i:])
            return dict(issue=reason,calls=len(counter.calls)-i)
        prior=cfg['prior_allow']
        amended=prior+cfg['new']
        probes={k:replay(rows,amended)for k,rows in zip(('initial','prior_work','after_T01'),observed,strict=True)}
        probes['prior_rejection']=replay(observed[2],prior)
        for bad in cfg['new']:
            probes[Path(bad['path']).name]=replay(observed[2],[r for r in amended if r!=bad])
        probes['unknown']=replay(observed[2]+[['synthetic_unknown',cfg['new'][0]['path']+'.unexpected','']],amended)
        probes['diagnostic_only']=replay(after,cfg['baseline']+cfg['new']+[cfg['probe']])
        result['tests'][role]=probes
    answer=wire(result)+b'\n'
    assert len(answer)<262144 and sys.stdout.buffer.write(answer)==len(answer)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
