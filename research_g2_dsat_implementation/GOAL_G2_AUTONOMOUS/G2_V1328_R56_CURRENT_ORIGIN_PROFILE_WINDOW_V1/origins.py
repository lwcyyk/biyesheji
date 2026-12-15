from pathlib import Path
from _sha2 import sha256
import json,os,sys,time,types

def raw(item):
    p=Path(item['path'])
    with p.open('rb',buffering=0) as f:
        data=f.read(item['bytes']+1)
    assert len(data)==item['bytes'] and sha256(data).hexdigest()==item['sha256']
    return data

def load_local(item,name):
    assert name not in sys.modules
    mod=types.ModuleType(name)
    mod.__file__=item['path']
    sys.modules[name]=mod
    exec(compile(raw(item),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
    return mod

def guard(event,args):
    if event.startswith(('subprocess.','sqlite3.','socket.')) or event in ('os.exec','os.spawn','os.system',
             'os.remove','os.rename','os.rmdir','os.link','os.symlink','os.mkdir'):
        raise RuntimeError('EXTERNAL_EVENT')
    if event=='open' and args[2] & (os.O_RDWR|os.O_WRONLY|os.O_TRUNC|os.O_CREAT|os.O_APPEND):
        raise RuntimeError('FILE_WRITE')

def modules():
    return [(k,str(getattr(v,'__file__',None) or ''),str(getattr(v,'__cached__',None) or '')) for k,v in tuple(sys.modules.items()) if v is not None]

def main():
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.utf8_mode and sys.dont_write_bytecode
    cfg=json.loads(sys.stdin.buffer.read(4097))
    assert os.getpid()==cfg['child']['pid'] and os.getppid()==cfg['parent']['pid'] and cfg['role'] in ('H','L','W')
    sys.addaudithook(guard)
    sheet=json.loads(raw(cfg['references']))
    assert not sheet['formal_dispatch_allowed'] and Path(sheet['python'])==Path(sys.executable) and Path.cwd()==Path(sheet['cwd'])
    role=cfg['role']
    assert time.perf_counter_ns()<cfg['deadline']
    assert not getattr(sys.modules['__main__'],'__file__',None)
    item=sheet['loader']
    prefix=load_local(item,'_g2_local_module_origin_check')
    assert not prefix._QUALIFIED_LOADER_READY and Path(prefix._ROOT)==Path(item['future_path']).parent
    prefix._ROOT=str(Path(item['path']).parent)
    target,initial=prefix.prepare(role)
    target.runtime()
    assert not prefix._QUALIFIED_LOADER_READY and target._prepared_role_arguments is None
    assert target.__file__==sheet['targets'][role]['path'] and target.SELF==sheet['targets'][role]['future_path']
    assert target.SELF!=target.__file__
    check=target.module_origins if role=='H' else target.verify_loaded_origins
    counter=target.IO_STATE if role=='H' else target.PRE_IO
    answer=dict(schema='r56-ordinary-origin-counter/1',role=role,child=cfg['child'],parent=cfg['parent'],
       references=cfg['references'],checks=[],loader=initial,formal_R56_starts=0,formal_native_starts=0,role_main=0,
       role_target=target.__file__,SELF=target.SELF,at=time.perf_counter_ns())
    def observe(phase,options):
        before=modules()
        view=dict(phase=phase,modules=before,probes={})
        for key in options:
            rows=sheet['candidates'][role][key]
            calls=counter['calls']
            normal=target.io_call
            cache=[]
            def meter(op,fn,*args,**kwargs):
                assert op=='cache.exists' and fn.__name__=='exists'
                seen=normal(op,fn,*args,**kwargs)
                cache.append((str(fn.__self__),seen))
                return seen
            target.io_call=meter
            error=None
            try:check({'files':rows})
            except Exception as exc:error=dict(type=type(exc).__name__,reason=str(exc)[:150])
            finally:target.io_call=normal
            increments=counter['calls']-calls
            assert increments==len(cache) and before==modules()
            view['probes'][key]=dict(issue=error,calls=increments,cache=cache)
        answer['checks'].append(view)
    observe('initial',['stage_only','one_loader','joint'])
    if role in ('H','L'):
        subject=load_local(sheet['provider'],'_g2_root_provider_origin')
        subject._DIRECT_COMPONENTS=target._DIRECT_COMPONENTS
        subject.runtime()
        observe('with_provider',['one_loader','joint'])
    else:
        assert not set(target.T01_FIXED_SOURCES).intersection(sys.modules)
        for name in ('shutil','bz2','lzma','_compression'):__import__(name)
        answer['T01']=target.observe_t01_loaded_paths()
        observe('with_six_modules',['one_loader','joint'])
    answer['end']=time.perf_counter_ns()
    assert answer['end']<cfg['deadline']
    proof=(json.dumps(answer,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
    assert len(proof)<=262144
    assert sys.stdout.buffer.write(proof)==len(proof)
    sys.stdout.buffer.flush()
main()
