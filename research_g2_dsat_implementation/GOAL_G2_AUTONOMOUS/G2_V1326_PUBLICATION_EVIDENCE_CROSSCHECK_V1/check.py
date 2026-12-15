from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1323_PARTIAL_LEDGER_V1.json","1f8c0421f78f43e572bb1cf8d3690f0b6112121c1f40eb29ed72b5c67ebfec1b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1323'
assert prior['acceptance']['sha256']=='5f6a0a15d2e33264ea9bb18eabe2ac06ad698dcae4f7e28ac4f951d5711f40e3'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

from copy import deepcopy
import stat
if not __debug__:raise RuntimeError('assertions required')
scope=checked(ROOT/'G2_V1326_PUBLICATION_EVIDENCE_CROSSCHECK_V1'/'SCOPE.md','fc86cd978518f4a1471534d7d1a2f0d33770845b9e46125ff63cc291221ec5b5')
handoff=checked(ROOT/'G2_V1325_BOUND_TWO_PUBLICATIONS_V1'/'handoff.checked.json','788e56d19dd901d7a704c967fd794aabc81f680f611f21b4189e82266d818109')
bridge=doc(handoff)
assert bridge['anchor']==ledger
current=bridge['packages_in_order']
assert list(current)==['V1324','V1274']
history={k:doc(v)['previous_package'] for k,v in zip(('V1103','V998'),current.values(),strict=True)}
expect=dict(V1103='NATIVE_V1101_TERMINAL_BINDER_ONLY',V998='R47_R997_SUPERVISOR_ONLY',
            V1324='NATIVE_V1317_CHECKPOINT_FOUR_SOURCES_ONLY',V1274='R47_R1266_PAIR_ONLY')
paths=dict(intent='publisher.outer.intent.json',journal='publication.journal.jsonl',output='publication.actual.json',
    stdout='publisher.stdout.raw',stderr='publisher.stderr.raw',readback='independent_readback.actual.json')
caps=dict(intent=8192,journal=65536,output=16384,stdout=16384,stderr=8192,readback=32768,exit=8192)
def check(x,reason):
    if not x:raise ValueError(reason)
def unique(data):
    d=dict(data)
    check(len(data)==len(d),'DUPLICATE_KEY')
    return d
def decode(raw):return json.loads(raw,object_pairs_hook=unique)
def exact(a,b):
    return json.dumps(a,ensure_ascii=True,sort_keys=True,allow_nan=False)==json.dumps(b,ensure_ascii=True,sort_keys=True,allow_nan=False)
def held(p,cap):
    check(0<=cap<=2097152 and not p.lstat().st_file_attributes&0x400,'ORDINARY_OBJECT_REQUIRED')
    with p.open('rb',buffering=0) as f:
        st=os.fstat(f.fileno())
        check(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_size<=cap,'FILE_SHAPE')
        raw=f.read(st.st_size+1)
        check(len(raw)==st.st_size and not f.read(1),'FILE_EOF')
        after=os.fstat(f.fileno())
        check(all(getattr(st,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mtime_ns','st_nlink','st_size')),'FILE_CHANGED')
        identity=f'{st.st_dev:016x}'+st.st_ino.to_bytes(16,'little').hex()
    return dict(**ref(p,raw),identity=identity),raw
def plan_info(key):
    item=(current|history)[key]
    pkg=doc(item)
    directory=Path(item['path']).parent
    refs=pkg.get('preparation_artifacts',{})
    documents={k:(refs[name] if refs else pkg[k])for k,name in [('inputs','inputs.json'),('publisher','publish_frozen.py'),
      ('wrapper','publish_from_existing_console.ps1'),('ordinary_preflight','ordinary_preflight.actual.json')]}
    for rec in documents.values():read(rec)
    assert pkg['host']==bridge['host'] and not pkg['formal_dispatch_allowed']
    inputs=doc(documents['inputs'])
    rows=inputs['entries']
    pf=doc(documents['ordinary_preflight'])
    names={k:directory/v for k,v in paths.items()}
    names['exit']=Path(pkg['protected_exit'])
    for row in rows:names[row['role']]=Path(row['protected_target'])
    assert len(names)==7+len(rows)
    return dict(key=key,package=item,folder=directory,docs=documents,rows=rows,check=pf,names=names,host=pkg['host'])
def gather(spec):
    found={};info={};seen={}
    sizes={**caps,**{x['role']:x['frozen_source']['bytes'] for x in spec['rows']}}
    for k,p in spec['names'].items():
        try:p.lstat()
        except FileNotFoundError:continue
        entry,raw=held(p,sizes[k])
        check(entry['identity'] not in seen,'PHYSICAL_ALIAS')
        seen[entry['identity']]=k
        info[k]=entry
        if k in ('intent','output','exit','readback'):found[k]=decode(raw)
        if k=='journal':found[k]=[decode(y) for y in raw.splitlines()]
        if k in ('stdout','stderr'):found[k]=raw
    return info,found
def verify(key,spec,info,raw):
    docs=spec['docs'];pf=spec['check'];host=spec['host']
    entries=spec['rows'];n=len(entries)
    check(set(spec['names'])-{'readback'}<=set(info),'MISSING_PRE_READBACK_EVIDENCE')
    check(pf['state']=='PASS_ORDINARY_PREPUBLICATION_SOURCE_ONLY','PREFLIGHT')
    pub=raw['output'];stamp=raw['exit'];intent=raw['intent']
    check(exact(intent,dict(maximum_starts=1,parent_pid=host['pid'],schema='g2-'+key.lower()+'-publication-launch-intent/1',
        publisher_sha256=docs['publisher']['sha256'],wrapper_sha256=docs['wrapper']['sha256'],
        input_sha256=docs['inputs']['sha256'],automatic_retries=0)),'INTENT_PIN')
    check(pub['state']=='PASS_PUBLICATION_'+expect[key] and all(type(pub[x]) is int and pub[x]==0 for x in
         ('formal_native_starts','role_starts','automatic_retries')),'PUBLISHER_STATE')
    check(pub['intents']==pub['returned_creates']==len(pub['objects'])==n,'COUNT')
    parent=pub['original_console'];actor=pub['publisher_identity']
    check(exact(parent,dict(pid=host['pid'],created=int(host['created']),image=host['image'],in_job=False,exited=0)),'HOST_INSTANCE')
    check(stamp['schema']=='g2-'+key.lower()+'-protected-original-exit/1' and stamp['native_exit']==0 and
          stamp['parent_pid']==host['pid'] and str(stamp['parent_created'])==host['created'],'EXIT_ORIGIN')
    check(stamp['child_pid']==actor['pid'] and str(stamp['child_created'])==str(actor['created']) and
          int(stamp['child_exited'])>actor['created']>=parent['created'] and actor['exited']==0 and
          stamp['child_image']==actor['image']==r'C:\Program Files\Python314\python.exe' and
          stamp['child_job'] is actor['in_job'] is False,'CHILD_INSTANCE')
    check(stamp['original_terminal'] is True and stamp['original_close_returned'] is True,'ORIGINAL_CLOSE')
    check(stamp['publisher_source_sha256']==intent['publisher_sha256'] and stamp['wrapper_source_sha256']==intent['wrapper_sha256']
          and stamp['input_sha256']==intent['input_sha256'] and stamp['publication_path']==info['output']['path']
          and stamp['publication_sha256']==info['output']['sha256'],'EXIT_LINK')
    for lane in ('stdout','stderr'):
        check(stamp[lane+'_eof'] is True and all(stamp[lane+'_'+v]==info[lane][v] for v in ('path','bytes','sha256'))
             and digest(raw[lane])==info[lane]['sha256'],'RAW_'+lane)
        check(stamp[lane+'_read_requests']>=len(raw[lane]) and stamp[lane+'_read_requests']%4096==0,'REQUEST_WIDTH')
    check(stamp['outer_read_requests']==stamp['stdout_read_requests']+stamp['stderr_read_requests']<=3145728 and
          0<stamp['outer_wait_calls']<=384,'OUTER_METER')
    check(raw['stderr']==b'' and exact(decode(raw['stdout']),pub),'REPORT_STREAM')
    check(exact(pub['parents'],pf['parents']),'PARENT_CHAIN')
    if key in ('V1324','V1103'):
        check(pub['predecessor_originals']==pf['predecessor_originals'],'PREDECESSOR_JOIN')
    events=[dict(stage='BEGIN_WITH_PINNED_SOURCES',value=[{k:x[k] for k in ('bytes','identity','directory')} for x in pf['source_objects']])]
    if 'predecessor_originals' in pub:events.append(dict(stage='PREDECESSORS_HELD',value=pub['predecessor_originals']))
    for row,actual,source in zip(entries,pub['objects'],pf['source_objects'],strict=True):
        role=row['role'];prior=row['frozen_source']
        check(actual['role']==role==source['role'] and actual['path']==info[role]['path']==row['protected_target'] and
              actual['identity']==info[role]['identity']!=source['identity'] and not actual['directory'],'OBJECT_ID')
        check(all(actual[k]==info[role][k]==prior[k]==source[k] for k in ('sha256','bytes')),'OBJECT_BYTES')
        check(actual['eof'] is actual['same_original_handle'] is actual['original_closed'] is True,'OBJECT_CLOSURE')
        check(actual['owner']=='S-1-5-32-544' and actual['ordinary_maximum']==1179817 and
              actual['descriptor_sha256']=='226a6add4c98313094c94a82945235a9c4a03bf7ba46659b746d5d199ef812b2','DESCRIPTOR_RECORD')
        for event in ('CREATE_NEW_INTENT','CREATE_NEW_RETURNED'):events.append(dict(stage=event,value=row['protected_target']))
        events.append(dict(stage='CLOSED_AND_READ_BACK',value={k:v for k,v in actual.items() if k!='role'}))
    if 'predecessor_originals' in pub:events.append(dict(stage='PREDECESSOR_END_IDENTITY_CONFIRMED',value=pub['predecessor_originals']))
    events.append(dict(stage='ALL_TARGETS_OBSERVED',value=n))
    check(exact(raw['journal'],events),'JOURNAL_ORDER')
    m=pub['meter_snapshot_before_final_record']
    check(m['live_handles']==m['process_starts']==0,'PUBLISHER_CUSTODY')
    completed='readback' in info
    if completed:
        independent=raw['readback']
        check(independent['state']=='PASS_INDEPENDENT_READBACK_'+expect[key] and independent['formal_native_starts']==0 and
              exact(independent['independent_exit'],stamp) and independent['publication_sha256']==info['output']['sha256'],'INDEPENDENT_EXIT_LINK')
        check(len(independent['objects'])==n and independent['meter_snapshot_before_final_record']['live_handles']==0,'READER_CUSTODY')
        for x,y in zip(independent['objects'],pub['objects'],strict=True):
            check(exact(x,{k:v for k,v in y.items() if k not in ('original_closed','same_original_handle')}),'READBACK_OBJECT')
    return dict(state='CORRELATED_WITH_RECORDED_INDEPENDENT_READBACK' if completed else 'PRE_READBACK_DATA_JOIN_ONLY',
        files=n,steps=len(events),origin=actor,exit_clock=stamp['child_exited'],independent_record_present=completed,
        mandatory_physical_verification_outstanding=not completed)

def status(key):
    spec=plan_info(key)
    found={}
    for k,path in spec['names'].items():
        try:found[k]=path.lstat().st_size
        except FileNotFoundError:pass
    used='readback' in found
    row=dict(visible=found,readback_file_seen=used,automatic_retries=0)
    if not found:return dict(**row,state='NO_EVIDENCE_AWAITING_ORIGINAL_CONSOLE')
    if not (set(spec['names'])-{'readback'}<=set(found)):
        return dict(**row,state='PARTIAL_PRESERVE_NO_RETRY')
    try:
        info,raw=gather(spec)
        return dict(**row,**verify(key,spec,info,raw))
    except Exception as exc:
        return dict(**row,state='UNKNOWN_PRESERVE_NO_RETRY',issue=type(exc).__name__,reason=str(exc)[:112])
def historical_controls():
    controls={}
    for key in history:
        spec=plan_info(key);info,values=gather(spec)
        joined=verify(key,spec,info,values)
        assert joined['independent_record_present']
        evidence={k:v for k,v in info.items() if k!='readback'}
        simulated=verify(key,spec,evidence,{k:v for k,v in values.items() if k!='readback'})
        assert simulated['mandatory_physical_verification_outstanding']
        trials={}
        for name in ('birth','terminal','close','stdout_eof','stderr_eof','content','journal','identity','input','wrapper','reader'):
            c=deepcopy(values);physical=deepcopy(info)
            if name=='birth':c['exit']['child_created']=str(int(c['exit']['child_created'])+1)
            if name=='terminal':c['exit']['original_terminal']=False
            if name=='close':c['exit']['original_close_returned']=False
            if name in ('stdout_eof','stderr_eof'):c['exit'][name]=False
            if name=='content':c['stdout']+=b' '
            if name=='journal':c['journal'][1],c['journal'][2]=c['journal'][2],c['journal'][1]
            if name=='identity':physical[spec['rows'][0]['role']]['identity']='0'*48
            if name=='input':c['intent']['input_sha256']='0'*64
            if name=='wrapper':c['exit']['wrapper_source_sha256']='0'*64
            if name=='reader':c['readback']['publication_sha256']='0'*64
            try:verify(key,spec,physical,c)
            except ValueError as exc:trials[name]=str(exc)
            else:raise AssertionError('unrejected '+name)
        assert len(trials)==11 and trials['birth']=='CHILD_INSTANCE' and trials['journal']=='JOURNAL_ORDER'
        controls[key]=dict(package=history[key],evidence=info,positive=joined,prior_stage_only=simulated,refusals=trials)
    return controls
def main():
    import sys
    if sys.argv[1:]==['--status']:
        print(json.dumps({k:status(k) for k in current},ensure_ascii=False))
        return
    assert sys.argv[1:]==['--archive-controls']
    result=dict(schema='g2-v1326-publication-preread-data-crosscheck/1',anchor=ledger,scope=scope,handoff=handoff,
        verifier=ref(Path(__file__),Path(__file__).read_bytes()),previous=historical_controls(),current_packages=current,
        official_readbacks_started=0,publication_starts=0,formal_native_starts=0,formal_native_remaining=1,
        formal_R56_starts=0,formal_R47_starts=0,protected_writes=0,formal_dispatch_allowed=False)
    data=encode(result);p=HERE/'history.checked.json'
    if p.exists():assert p.read_bytes()==data
    else:create(p,data)
    print(json.dumps(ref(p,data)))
if __name__=='__main__':main()
