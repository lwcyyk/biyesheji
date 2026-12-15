"""Local ordinary data validation only. No role invocation and no imports from the stream."""
from _sha2 import sha256
from pathlib import Path
from contextlib import contextmanager
import os, sys, json, stat, types, _winapi
import importlib.util
from time import perf_counter_ns

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
TEST=HERE/'actual'
PROGRAM=ROOT/'G2_V1229_R56_GROUPED_VERIFICATION_INPUTS_V1'/'verify_only.py'
ABI=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V941\g2_platform_abi.cp312-win_amd64.pyd')
CODE_ID='6e3958e8692474b03cbc5dd5524ec17bfc4c7e25ef9ef01a8dff49acdeb16634'
ABI_ID='6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079'
def need(test,name):
    if not test:raise ValueError(name)
def sha(b):return sha256(b).hexdigest()
def verified_input(p,n,h):
    with p.open('rb',buffering=0) as handle:
        data=handle.read(n+1)
    need(len(data)==n and sha(data)==h,'INPUT_CHANGED')
    return data
def backend():
    verified_input(ABI,34816,ABI_ID)
    spec=importlib.util.spec_from_file_location('g2_platform_abi',ABI)
    mod=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=mod
    spec.loader.exec_module(mod)
    return mod
def meter():
    return dict(lstat=0,opened=0,closed=0,identity_calls=0,metadata=0,body_calls=0,
                body_requests=0,body_returns=0,source_items=0,logical_hashed=0)
class Window:
    def __init__(self,api,due):
        self.api=api
        self.op=api.API_NAMES.index('GetFileInformationByHandleEx')
        self.due=due
        self.count=meter()
        self.ids=[]
        self.live=0
        self.maximum=0
    def facts(self,h):
        vals=[]
        for kind in (18,1):
            data=bytearray(24)
            slot=self.api.Frame()
            self.count['metadata']+=len(data)
            self.count['identity_calls']+=1
            self.api.invoke(slot,self.op,(h,kind,data,len(data)))
            saved=slot.snapshot()
            need(saved['stage']==2 and saved['raw_return']==1,'FILE_INFO_RETURN')
            slot.ack()
            vals.append(data)
        fid,info=vals
        need(not any(info[20:22]),'FILE_STATE')
        return (f'{int.from_bytes(fid[:8],"little"):016x}'+fid[8:].hex(),
                int.from_bytes(info[8:16],'little',signed=True),int.from_bytes(info[16:20],'little'))
    @contextmanager
    def opened(self,p,expected):
        need(perf_counter_ns()<self.due,'TIME_BEFORE')
        c=self.count
        for elem in reversed((p,*p.parents)):
            c['lstat']+=1
            st=elem.lstat()
            need(not stat.S_ISLNK(st.st_mode) and not(st.st_file_attributes&0x400),'REPARSE')
        need(st.st_size==expected[1] and st.st_nlink==1 and stat.S_ISREG(st.st_mode),'NOT_REGULAR')
        c['opened']+=1
        h=_winapi.CreateFile(str(p),0x80000000,1,0,3,0x00200000,0)
        self.live+=1
        self.maximum=max(self.maximum,self.live)
        try:
            before=self.facts(h)
            need(before==expected,'PINNED_ID')
            yield h,before
            need(self.facts(h)==before,'ORIGINAL_AT_END')
        finally:
            _winapi.CloseHandle(h)
            self.live-=1
            c['closed']+=1
        need(perf_counter_ns()<self.due,'TIME_AFTER')
    def bytes_of(self,h,width):
        c=self.count
        c['body_calls']+=1
        c['body_requests']+=width+1
        data,status=_winapi.ReadFile(h,width+1)
        need(status==0 and len(data)==width,'BODY_SIZE_OR_EOF')
        c['body_returns']+=len(data)
        return data
    def plain(self,records):
        for row in records:
            with self.opened(Path(row['path']),(row['identity'],row['bytes'],1)) as (h,_):
                data=self.bytes_of(h,row['bytes'])
                need(sha(data)==row['sha256'],'PLAIN_DIGEST')
                self.count['logical_hashed']+=len(data)
                self.ids.append(row['identity'])
        self.count['source_items']=len(self.ids)
    @contextmanager
    def check_source(self,row):
        with self.opened(Path(row['path']),(row['identity'],row['bytes'],1)) as (_,info):
            yield info
        self.ids.append(row['identity'])
    def packed(self,codec,group,records,archive):
        p=TEST/(group+'.deflate')
        need(p==Path(archive['path']) and 0<archive['bytes']<=codec.PROFILES[group][3],'ARCHIVE_SCOPE')
        with self.opened(p,(archive['identity'],archive['bytes'],1)) as (h,_):
            raw=self.bytes_of(h,archive['bytes'])
            stats=codec.verify_only(group,records,raw,archive['sha256'],self.check_source)
        self.count['logical_hashed']=stats['logical_bytes']
        self.count['source_items']=stats['files']
        return stats

def measure(slot,expected_len,expected_hash):
    need(slot in ('ROOT','H','L','W') and 0<expected_len<=49152,'SLOT')
    need(sys.version_info[:2]==(3,12) and sys.flags.no_site and sys.flags.isolated and sys.flags.utf8_mode and sys.dont_write_bytecode,'RUNTIME')
    payload=verified_input(TEST/'control.json',expected_len,expected_hash)
    cfg=json.loads(payload)
    need(cfg['owner']==os.getppid() and cfg['official_roles']==0 and perf_counter_ns()<cfg['deadline_ns'],'WINDOW')
    codec=types.ModuleType('_r56_corpus_data_checks')
    exec(compile(verified_input(PROGRAM,4085,CODE_ID),str(PROGRAM),'exec'),codec.__dict__)
    original=backend()
    groups=codec.MEMBERS[slot]
    need(set(cfg['groups'])==set(codec.PROFILES),'PACKET_GROUPS')
    for group in groups:codec.validate(group,cfg['groups'][group]['rows'])
    begin=perf_counter_ns()
    parts={}
    order=['plain','packed'] if slot in ('ROOT','L') else ['packed','plain']
    for kind in order:
        parts[kind]={}
        for group in groups:
            start=perf_counter_ns()
            control=Window(original,cfg['deadline_ns'])
            rows=cfg['groups'][group]['rows']
            if kind=='plain':
                control.plain(rows)
                stats=None
            else:
                stats=control.packed(codec,group,rows,cfg['groups'][group]['archive'])
            stop=perf_counter_ns()
            need(control.ids==[r['identity'] for r in rows] and not control.live,'IDENTITY_SET')
            c=control.count
            need(c['source_items']==len(rows) and c['logical_hashed']==sum(r['bytes'] for r in rows),'BODY_TOTAL')
            need(c['opened']==c['closed'] and c['identity_calls']==4*c['opened'],'CALL_BALANCE')
            parts[kind][group]=dict(start=start,stop=stop,counts=c,peak_files=control.maximum,decode=stats,
                identity_order_sha256=sha(''.join(control.ids).encode('ascii')),
                named_requests=c['metadata']+c['body_requests'],
                calls=sum(c[k] for k in ('lstat','opened','closed','identity_calls','body_calls')))
    return dict(slot=slot,pid=os.getpid(),owner=cfg['owner'],order=order,
           control_sha256=expected_hash,begin=begin,end=perf_counter_ns(),results=parts,
           additional_input_requests=dict(control=len(payload)+1,codec=4085+1,ABI=34817),
           original_IO_set_released=True,formal_starts=0)
if __name__=='__main__':
    need(__debug__ and len(sys.argv)==5 and sys.argv[1]=='--ordinary-only','ARGUMENTS')
    print(json.dumps(measure(sys.argv[2],int(sys.argv[3]),sys.argv[4]),separators=(',',':')),flush=True)
