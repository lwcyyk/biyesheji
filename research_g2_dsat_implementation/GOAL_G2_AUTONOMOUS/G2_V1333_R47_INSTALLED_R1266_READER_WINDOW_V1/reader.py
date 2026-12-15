from pathlib import Path
from hashlib import sha256
import ast,sys,os,json,time

def method(src,key):
    return next(t for t in ast.parse(src).body if getattr(t,'name',None)==key)

def main():
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
    cfg=json.loads(sys.stdin.buffer.read(8193))
    assert cfg['holder']==os.getppid() and cfg['child']==os.getpid() and time.perf_counter_ns()<cfg['deadline']
    ref=cfg['reader']
    code=Path(ref['path']).read_bytes()
    assert len(code)==ref['bytes'] and sha256(code).hexdigest()==ref['sha256']=='99942f826b0ec09d4805ac6ef9041c9d3e54a09160e7ec5b745a25eae8cd27d2'
    env=dict(ast=ast,os=os,json=json,Path=Path,sha256=sha256)
    exec(compile(ast.Module([method(code,k) for k in ('check','read','read_summary','load_reader')],type_ignores=[]),'<retained reader>', 'exec',dont_inherit=True),env)
    def guard(event,args):
        if event.startswith(('socket.','subprocess.','sqlite3.')) or event in ('os.exec','os.spawn','os.system','os.remove','os.rename','os.mkdir','os.rmdir','os.link','os.symlink'):
            raise RuntimeError('UNEXPECTED_ACTION')
        if event=='open' and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            raise RuntimeError('WRITE_FORBIDDEN')
    sys.addaudithook(guard)
    sup=env['load_reader'](cfg['supervisor'])
    image=Path(sys.executable)
    assert image==sup['PYTHON'] and Path(cfg['supervisor']['path'])==sup['SUPERVISOR']
    assert Path.cwd()==sup['PROJECT'] and tuple(map(Path,sys.path))==(image.parent/'DLLs',image.parent/'Lib',image.parent)
    assert Path(cfg['driver']['path'])==sup['DRIVER'] and cfg['driver']['sha256']==sup['DRIVER_SHA']
    policy_ref=cfg['policy']
    raw=json.loads(env['read'](policy_ref))
    assert not raw['approved'] and not raw['execution_authorized'] and all(x['approved_maximum'] is None for x in raw['resources'])
    assert not Path(raw['output_root']).exists()
    rejected=sup['PolicyValidator']()
    try:rejected.validate(Path(policy_ref['path']))
    except sup['AdmissionError'] as exc:reason=str(exc)
    else:raise AssertionError('PENDING_POLICY_ACCEPTED')
    assert reason=='RESOURCE_LIMIT_NOT_APPROVED'
    assert len(rejected.source_reads)==1 and rejected.source_reads[0]['sha256']==policy_ref['sha256']
    reader=sup['PolicyValidator']()
    def read_group(name,ref):
        start=len(reader.source_reads)
        result=reader.document(ref)
        assert len(reader.source_reads)==start+1 and not result['approved']
        return result
    policy=read_group('policy',policy_ref)
    assert policy==raw
    runtime=read_group('origins',policy['runtime_origin_lock'])
    assert len(runtime['files'])==154 and not runtime['closure_verified']
    for row in runtime['files']:
        reader.verify_source_file(row['path'],row['sha256'],row['bytes'])
    assert len(reader.source_reads)==156
    for k in ('RUNNER','DRIVER','PYTHON'):
        reader.read(sup[k],policy['python_sha256'] if k=='PYTHON' else sup[k+'_SHA'])
    reader.read_pe_header()
    reader.read(sup['SUPERVISOR'],policy['supervisor_sha256'])
    manifest=json.loads(reader.read(sup['MANIFEST'],sup['MANIFEST_SHA']))
    assert [x['test_id'] for x in manifest['rows']]==policy['test_ids'] and len(policy['test_ids'])==28
    lock=read_group('driver_lock',policy['driver_execution_lock'])
    assert len(lock['input_pins'])==8 and not lock['execution_authorized']
    for path,expected in lock['input_pins'].items():reader.read(path,expected)
    meter=env['read_summary'](reader)
    assert meter['attempts']<=8192 and meter['read_requested']<=67108864 and meter['read_returned']<=67108864
    assert not Path(policy['output_root']).exists() and not Path(lock['output_root']).parent.exists()
    assert time.perf_counter_ns()<cfg['deadline']
    observation=dict(schema='g2-r1266-original-explicit-input-reads/1',begin=cfg['begin'],end=time.perf_counter_ns(),
        holder=cfg['holder'],child=cfg['child'],policy=policy_ref,supervisor=cfg['supervisor'],refusal=reason,
        unsigned_gate=env['read_summary'](rejected),first_read=rejected.source_reads,
        measured=meter,sources=reader.source_reads,snapshot=reader.io.snapshot(pre_qpc=True),
        test_ids=policy['test_ids'],role_starts=0,formal_native_starts=0,formal_R47_starts=0,approved=False)
    summary=(json.dumps(observation,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
    assert len(summary)<=1048576
    assert sys.stdout.buffer.write(summary)==len(summary)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
