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
ledger=checked(ROOT/"G2_V1249_PARTIAL_LEDGER_V1.json","c9c6c1f9361a3b7b97b2df578d45566cc3b91c7b27b37fa1d77854716b528982")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1249'
assert prior['acceptance']['sha256']=='d5757676e91322c30e471ac3a35722e2f6bb0a2ea65b06a1b923b5a378ed4400'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
basis=a['native_V1193_to_V1195_quiet_and_full_fragment']['readback']
state=doc(basis)
clock=doc(state['original_clock_basis'])
references=clock['references']
route=doc(references['route'])
components=route['selected_components']
names=('WindowsHostSDK','StartupPeerLane','AuthorityReferenceChannel')
sources={k:components[k] for k in names}
for k,row in sources.items():
    assert row['sha256']==clock['code_sha256'][k]
    read(row)
widths=doc(references['frames'])['measured_frame_table'][:2]
assert [x['response_body_bytes'] for x in widths]==[828,697]
lengths={'startup':4096,'observer':828,'issuer':697}
profiles={'wide':(512,256,256),'bounded':(128,128,128)}
modes=('immediate','late','fragmented','empty','one_short')
measurement=checked(ROOT/'G2_V1250_NATIVE_STARTUP_AND_REGISTRATION_READ_COST_V1'/'actual'/'readers.actual.json','93721e78e16bda8c8744ef023ae0aed0f5c589038414a5a0092e279bcf6ecd48')
obs=doc(measurement)
intent=doc(obs['intent'])
assert obs['anchor']==intent['anchor']==ledger and intent['sources']==sources and intent['basis']==basis
assert intent['frames']==references['frames'] and intent['lengths']==lengths
assert intent['profiles']=={k:list(v) for k,v in profiles.items()} and intent['modes']==list(modes)
assert intent['source']['sha256']=='f2b923bded9b6b729181dfe66e19704dd5bb168febb6f7f523bf03cdcc10dd69'
read(intent['source']);read(intent['scope'])
assert obs['state']=='OBSERVED_LOCAL_STARTUP_AND_TWO_REGISTRATION_READERS_ONLY'
assert obs['role_starts']==obs['automatic_retries']==obs['ordinary_attempts_remaining']==0
assert obs['final']['live_handles']==obs['final']['process_starts']==0 and obs['final']['peak_handles']==2
assert obs['last_close_observed']<obs['work']<obs['hard'] and len(obs['cases'])==30

verified=checked(ROOT/'G2_V1251_NATIVE_READ_POLL_AND_CLOSURE_FRONTIER_V1'/'three_read_loops.json','0f31fda4a2ca59687fe5ffde3887bc069a41e9f9976555b9ac855abce5a2a858')
account=doc(verified)
assert account['anchor']==ledger and account['measurement']==measurement
current=account['reader']
assert current==a['native_V1237_to_V1239_return_notice']['worktree']
sample=doc(a['native_V1193_to_V1195_quiet_and_full_fragment']['integrated'])
shared_fixture=doc(sample['intent'])['source']
assert shared_fixture['sha256']=='e7f0682f74ad686d89d062a98ee1a418957ee3f7a3b5ef8b70f73ad7051ff7df'
read(shared_fixture)

import sys,_winapi as win,ctypes,queue,time,threading,types
from types import SimpleNamespace as NS
from ctypes import wintypes
from time import perf_counter_ns, sleep
from contextlib import ExitStack

def require(test,reason):
    if not test:raise RuntimeError(reason)
def pin(path,data):return ref(path,data)
def module(info,name):
    value=types.ModuleType(name)
    sys.modules[name]=value
    value.__file__=info['path']
    exec(compile(read(info),info['path'],'exec',dont_inherit=True),value.__dict__)
    return value
prep=module(shared_fixture,'_old_source_helpers_only')
refs,roles,draft,payloads=prep.setup()
assert refs['route']==references['route'] and refs['draft']==references['draft']
assert set(payloads)=={'stdout','stderr'} and draft['dispatch_enabled'] is False
assert roles['PositiveManager']['sha256']==clock['code_sha256']['PositiveManager']
helpers=module(refs['helper'],'_source_and_delivery')
support=module(refs['publisher_support'],'_source_inspection')
sdk=module(sources['WindowsHostSDK'],'_local_shared_meter')
target=HERE/'actual'
def save(name,raw):
    dest=target/name
    create(dest,raw)
    return ref(dest,raw)
def report(name,obj):return save(name,encode(obj))
def original(api,held,info):
    p=Path(info['path'])
    h=held.enter_context(api.open(p,0x80020080,share=1))
    item=api.identity(h,p)
    assert item['bytes']==info['bytes'] and item['identity']==info.get('identity',item['identity'])
    parts=[]
    remaining=item['bytes']
    while remaining:
        n=min(remaining,65536)
        part=api.read(h,n)
        assert len(part)==n
        parts.append(part)
        remaining-=n
    assert api.read(h,1)==b''
    raw=b''.join(parts)
    assert digest(raw)==info['sha256']
    api.source_end_identity(h,item)
    return h,item,raw
def methods(key,raw):
    tree=ast.parse(raw)
    cl,=[x for x in tree.body if isinstance(x,ast.ClassDef) and x.name==key]
    pieces=[x for x in cl.body if getattr(x,'name',None) in ('check_time','read_exact')]
    guard,=[x for x in tree.body if getattr(x,'name',None)=='require']
    assert len(pieces)==2
    env=dict(ctypes=ctypes,wintypes=wintypes,time=time)
    exec(compile(ast.Module(body=[guard,*pieces],type_ignores=[]),sources[key]['path'],'exec'),env)
    return NS(read=env['read_exact'],time=env['check_time'])
class Data:
    def __init__(self,api,writer,slots,wire):
        self.budget=api.budget
        self.win=api.win
        self.api=api
        self.writer=writer
        self.wire=wire
        self.slots=slots
        self.cursor=0
        self.polls=[]
        self.body=bytearray()
        self.requested=[]
    def PeekNamedPipe(self,*args):
        count=self.slots[len(self.polls)]
        if count:
            data=self.wire[self.cursor:self.cursor+count]
            assert len(data)==count<=4096
            n,rc=win.WriteFile(self.writer.value,data)
            assert rc==0 and n==count
            self.cursor+=n
        ret=self.api.PeekNamedPipe(*args)
        available=ctypes.cast(args[4],ctypes.POINTER(wintypes.DWORD)).contents.value
        self.polls.append(available)
        assert ret and available==count
        return ret
    def read(self,h,n):
        self.requested.append(n)
        piece=self.api.read(h,n)
        self.body.extend(piece)
        return piece

def control(transport,ops,lane,rows):
    width=lengths[lane]
    wire=width.to_bytes(4,'little')+b'Z'*width
    with ExitStack() as stack:
        reader,writer=transport.pipe(child_reads=False)
        stack.enter_context(reader);stack.enter_context(writer)
        feeder=Data(transport,writer,[0]*126+[4,width],wire)
        obj=NS(api=feeder,sdk=sdk,pipe=reader,polls_left=128,interval_ns=100000,bytes_left=832)
        obj.check_time=types.MethodType(ops.time,obj)
        before=transport.budget.snapshot()
        begin=perf_counter_ns()
        d=transport.budget.work_until_ns
        h=ops.read(obj,4,d)
        assert h==wire[:4] and ops.read(obj,width,d)==wire[4:] and obj.polls_left==0
        stop=perf_counter_ns()
        after=transport.budget.snapshot()
        writer.close(tail=True)
        assert transport.read(reader,1,tail=True)==b''
        assert bytes(feeder.body)==wire and feeder.polls==feeder.slots
    rows[lane]=dict(before=before,after=after,begin=begin,end=stop,polls=feeder.polls,requests=feeder.requested,
        wire=save(lane+'.wire',bytes(feeder.body)),EOF=True,closed=reader.closed and writer.closed)
def archive(api,manager,native_body,result):
    # This only simulates the wait request; disk and SDK operations run against the real local directory.
    notices=[];wait=[]
    def output(line,*,flush):
        assert flush
        notices.append((line+'\r\n').encode('ascii'))
    observer=NS(Lock=threading.Lock,Event=lambda:NS(wait=lambda:wait.append(True)))
    env=helpers.subset(manager,Path(current['path']),{'require','ManagerRetention','persist_manager_file','record','retained_report'},
        dict(api=api,threading=observer,os=os,json=json,sha256=sha256,DIRECTORY=target,print=output,
             PRIVATE=f'O:{sdk.OWNER_SID}G:{sdk.OWNER_SID}D:P(A;;GA;;;{sdk.OWNER_SID})(A;;GA;;;SY)'))
    budget=env['ManagerRetention'](1096567,524288)
    env['manager_retention']=budget
    result['archive_before']=api.budget.snapshot()
    streams={}
    for lane,raw in native_body.items():
        path=target/('management.observer.'+lane+'.raw')
        identity=env['persist_manager_file'](path,raw,report_identity=True)
        streams[lane]=dict(**ref(path,raw),identity=identity['identity'])
    result['archives']=streams
    result['after_raw']=api.budget.snapshot()
    def formatted(obj):return (json.dumps(obj,ensure_ascii=True,indent=2)+'\n').encode('ascii')
    positive=dict(state='ORDINARY_SIZE_CONTROL_ONLY',formal_native_starts=0,padding='')
    positive['padding']='R'*(524288-len(formatted(positive)))
    result['primary']=env['record'](target/'management.result.json',positive)
    assert read(result['primary'])==formatted(positive)
    result['before_report']=api.budget.snapshot()
    extra=dict(ordinary_fixture=True,formal_native_starts=0,padding='')
    template=dict(state='UNKNOWN_RETAINED_NO_RETRY',reason='ORDINARY_WIDTH_CONTROL',
                  extra=extra,formal_native_starts=0,automatic_retries=0)
    extra['padding']='U'*(524288-len(formatted(template)))
    env['retained_report'](template['reason'],extra)
    assert wait==[True] and len(notices)==1
    result['after_report']=api.budget.snapshot()
    result['retention']=budget.snapshot()
    result['notice']=save('notice.raw',notices[0])
    result['wait_intercepted']=True
    msg=json.loads(notices[0])
    ack=msg['archive']
    assert ack['record_returned'] and ack['meter_after_record']==result['after_report']
    result['secondary']={'path':str(target/'management.unknown.json'),**ack}
    assert read(result['secondary'])==formatted(template)
    for k,row in streams.items():assert read(row)==native_body[k]
    result['files_verified']=True
def exercise(sdk, api, helpers, roles, manager, observer, payloads, result, transport, registrar):
    names = {"drain_manager_capture_in_custody","settle_manager_pending_read","require", "OverlappedPacket", "OverlappedByteReader", "bind_manager_capture_kernel",
             "open_manager_capture_pair", "close_manager_pipes", "ERROR_BROKEN_PIPE", "ERROR_IO_PENDING"}
    native = helpers.subset(manager, Path(result["worktree_input"]["path"]), names,
                            {"ctypes": ctypes, "wintypes": wintypes, "os": os, "threading":threading,"sha256":sha256})
    events = helpers.subset(observer, Path(roles["Observer"]["path"]), {"EventCapture", "require"},
                            {"threading": threading, "queue": queue, "json": json})
    kernel = native["bind_manager_capture_kernel"](api)
    descriptor = f"O:{sdk.OWNER_SID}G:{sdk.OWNER_SID}D:P(A;;GA;;;{sdk.OWNER_SID})(A;;GA;;;SY)"
    pipes, adapters, writers, captures, notices = [], [], {}, {}, {}
    for lane, width in (("stdout", 32768), ("stderr", 8192)):
        adapter, writer = native["open_manager_capture_pair"](sdk, api, kernel, pipes, descriptor)
        adapter.work_fence=api.budget.work_until_ns
        adapters.append(adapter)
        writers[lane] = writer
        notices[lane] = queue.Queue(maxsize=1)
        observer_api = helpers.CompletionNotice(adapter, notices[lane])
        captures[lane] = events["EventCapture"](observer_api, adapter.pipe, width, events=lane == "stdout")
        captures[lane].thread=threading.Thread(target=native["drain_manager_capture_in_custody"],args=(captures[lane],adapter))
    result["capture_start"] = api.budget.snapshot()
    begin = perf_counter_ns()
    for cap in captures.values():
        cap.start()
    emitted = {name: 0 for name in writers}
    gap=payloads["stdout"].index(b"\n")+1
    try:
        limit=perf_counter_ns()+2_000_000_000
        while not all(x.pending is not None for x in adapters):
            require(perf_counter_ns()<limit,'PENDING_BEFORE_REGISTRATION')
            sleep(.001)
        sleep(.005)
        control(transport,registrar,'observer',result['control'])
        for i in range(max(map(len, payloads.values()))):
            if i==gap:
                # Both pipes have sent exactly one byte per turn. Stop once at the first event.
                until=perf_counter_ns()+2_000_000_000
                while True:
                    if all(ad.pending is not None for ad in adapters) and captures["stdout"].queue.qsize()==1:
                        break
                    require(perf_counter_ns()<until,"ORIGINALS_NOT_READY")
                    sleep(.002)
                pending=[ad.pending for ad in adapters]
                require(all(len(c.raw)==gap for c in captures.values()),"QUIET_EDGE")
                snapshot=api.budget.snapshot()
                start=perf_counter_ns()
                control(transport,registrar,'issuer',result['control'])
                end=perf_counter_ns()
                require(end>start and end<api.budget.work_until_ns,"SILENCE")
                require(all(ad.pending is obj for ad,obj in zip(adapters,pending,strict=True)),"PENDING_CHANGED")
                require(all(len(c.raw)==gap and c.thread.is_alive() for c in captures.values()),"PREFIX_CHANGED")
                result["silence"]={"start":start,"end":end,"bytes_per_lane":gap,"elapsed_ns":end-start,
                    "before":snapshot,"after":api.budget.snapshot(),
                    "packet_addresses":[ctypes.addressof(t[0]) for t in pending],
                    "buffer_addresses":[ctypes.addressof(t[1]) for t in pending],
                    "same_tuple_in_both_lanes":True}
            for lane, data in payloads.items():
                if i >= len(data):
                    continue
                require(win.WriteFile(writers[lane].value, data[i:i + 1]) == (1, 0), "STIMULUS_WRITE")
                emitted[lane] += 1
                require(notices[lane].get(timeout=3) == 1, "SINGLE_FRAGMENT")
                if emitted[lane] == len(data):
                    writers[lane].close(tail=True)
    finally:
        result["fixture_write_calls_outside_sdk"] = emitted
        for h in writers.values():
            if not h.closed:
                h.close(tail=True)
        for cap in captures.values():
            cap.thread.join(timeout=3)
    result["capture_elapsed_ns"] = perf_counter_ns() - begin
    result["capture_end"] = api.budget.snapshot()
    result["lanes"] = {}
    for lane, cap in captures.items():
        raw = bytes(cap.raw)
        target = HERE / "actual" / (lane + ".raw")
        helpers.save(target, raw)
        result["lanes"][lane] = {**pin(target, raw), "EOF": cap.eof, "issue": cap.issue,
                                 "thread_joined": not cap.thread.is_alive()}
        require(not cap.thread.is_alive() and cap.eof and not cap.issue and raw == payloads[lane], lane)
    observed = [captures["stdout"].queue.get_nowait()["event"] for _ in range(2)]
    require(observed == ["FIXTURE_OFFER", "FIXTURE_TERMINAL"] and captures["stdout"].queue.empty(), "TWO_EVENTS")
    result["event_order"] = observed
    require(all(adapter.pending is None for adapter in adapters), "PENDING_CAPTURE")
    require(all(a.first_cutoff is None and a.late_error is None for a in adapters),"UNEXPECTED_RECOVERY")
    native["close_manager_pipes"](pipes, adapters)
    result["all_capture_handles_closed"] = all(p.closed for p in pipes)


def main():
    assert sys.argv[1:]==['--ordinary-combined-control'] and not target.exists()
    target.mkdir()
    frozen=report('intent.json',dict(anchor=ledger,read_schedule=verified,components=sources,helper=shared_fixture,
        baseline=refs,local=current,scenario=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),
        code=ref(Path(__file__),Path(__file__).read_bytes()),ordinary_limit=1,role_starts=0,automatic_retries=0))
    result=dict(schema='g2-v1252-local-joined-control/1',state='UNKNOWN_NO_RETRY',anchor=ledger,intent=frozen,
       formal_native_starts=0,formal_native_remaining=1,role_starts=0,formal_dispatch_allowed=False,
       approved_values=0,automatic_retries=0,ordinary_remaining=0,protected_writes=0,control={})
    stage='setup'
    try:
        limits=sdk.default_limits()
        limits['R1']['process_starts']=0
        limits['R2'].update(work_calls=5632,work_read_bytes=(48<<20)+(512<<10),
                            tail_calls=22128,tail_read_bytes=(6<<20)+(128<<10))
        limits['R2']['owners']={
            'manager':dict(instances=1,work_calls=4096,work_read_bytes=48<<20,tail_calls=22000,
                           tail_read_bytes=6<<20,write_bytes=1096567,starts=0),
            'manager_transport':dict(instances=1,work_calls=1536,work_read_bytes=512<<10,
                           tail_calls=128,tail_read_bytes=128<<10,write_bytes=0,starts=0)}
        limits['R6']['write_bytes']=1096567
        for k in ('work_calls','work_read_bytes','tail_calls','tail_read_bytes','write_bytes'):
            maximum=limits['R6' if k=='write_bytes' else 'R2'][k]
            assert sum(row[k] for row in limits['R2']['owners'].values())==maximum
        result['local_joint_sdk_limits']=dict(R2=limits['R2'],R6=limits['R6'])
        limits['R3']['handles']=256
        limits['R8'].update(work_seconds=35,tail_seconds=10)
        transport=sdk.Win32(sdk.new_budget(limits,role='manager_transport'))
        shared=dict(zip(('--work-until','--tail-until'),sdk.deadline_arguments(transport.budget)[1::2],strict=True))
        api=sdk.Win32(sdk.new_budget(limits,role='manager',shared=shared))
        result['deadline']=shared
        result['transport_initial']=transport.budget.snapshot()
        result['api_initial']=api.budget.snapshot()
        stage='physical_inputs'
        with support.ordinary_actor(sdk,transport) as (actor,ordinary), helpers.Holder() as held:
            result['actor']=actor
            manager,observer,recheck=prep.acquire_sources(api,ordinary,held,refs,roles,draft)
            result['source_window']=api.budget.snapshot()
            assert digest(manager)==roles['PositiveManager']['sha256'] and digest(observer)==roles['Observer']['sha256']
            stage='new_and_transport_sources'
            hp,ip,worktree=original(api,held,current)
            hr,ir,start_source=original(transport,held,sources['StartupPeerLane'])
            hs,isrc,registration_source=original(transport,held,sources['AuthorityReferenceChannel'])
            result.update(worktree_input=current,additional_inputs=[ip,ir,isrc],objects_held=len(held.objects))
            startup=methods('StartupPeerLane',start_source)
            registration=methods('AuthorityReferenceChannel',registration_source)
            stage='read_startup'
            control(transport,startup,'startup',result['control'])
            stage='work_recheck'
            recheck()
            result['work_recheck']=api.budget.snapshot()
            stage='control_reads_with_capture'
            exercise(sdk,api,helpers,roles,worktree,observer,payloads,result,transport,registration)
            assert perf_counter_ns()<api.budget.work_until_ns
            stage='source_tail'
            api.budget.cleanup=True
            transport.budget.cleanup=True
            recheck()
            result['tail_recheck']=api.budget.snapshot()
            stage='aggregate_file_reserves'
            archive(api,worktree,{k:read(row) for k,row in result['lanes'].items()},result)
            stage='verify_originals'
            api.source_end_identity(hp,ip)
            transport.source_end_identity(hr,ir)
            transport.source_end_identity(hs,isrc)
            assert all(not h.closed for h in (hp,hr,hs))
            result['preclose_ns']=perf_counter_ns()
            result['preclose']=api.budget.snapshot()
            stage='close'
        result.update(sources_closed=all(h.closed for h in held.objects),closed_ns=perf_counter_ns())
        assert result['sources_closed'] and result['closed_ns']<api.budget.tail_until_ns
        assert not api.budget.live_handles and not transport.budget.live_handles and not api.budget.retained and not transport.budget.retained
        result['state']='OBSERVED_ORDINARY_CONTROL_READS_RAW_CAPTURE_AND_TWO_FULL_RESERVES'
    except BaseException:
        import traceback
        result.update(issue=traceback.format_exc()[-1800:],stage=stage)
    for tag in ('api','transport'):
        if tag in locals():
            budget=locals()[tag].budget
            result[tag]=budget.snapshot()
            result[tag+'_account']=budget.request_account()
    actual=report('joined.actual.json',result)
    print(json.dumps([actual,result['state'],result.get('issue'),result.get('api'),result.get('transport')]))
    return 0 if not result.get('issue') else 2
if __name__=='__main__':raise SystemExit(main())
