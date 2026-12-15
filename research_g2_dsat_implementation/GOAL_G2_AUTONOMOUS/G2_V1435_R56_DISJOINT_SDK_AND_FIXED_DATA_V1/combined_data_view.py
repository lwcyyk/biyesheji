"""R56 ordinary corpus control. Decode verification bytes only, never import or execute them."""
from _sha2 import sha256
import json
from pathlib import PureWindowsPath
import zlib

PROFILES={'A': (71, 1795751, 125930, 450560, '1708548d9f33e78d7265f5987963a4818a406b9cd0cdc61f0369ed902ae2c5ab'), 'B': (8, 182076, 64452, 49152, '459d1d48ef06940df079ef3d2625e8b2054b40d2c57a79ab8577b6a2c8c0504a')}
MEMBERS={'ROOT': ('A',), 'H': ('A', 'B'), 'L': ('A', 'B'), 'W': ('A', 'B')}
BLOCK=16384
LIB=PureWindowsPath(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\Lib')

def need(ok,message):
    if not ok:raise ValueError(message)

def canonical(rows):
    return json.dumps(rows,ensure_ascii=True,separators=(',',':'),sort_keys=True).encode('ascii')

def validate(group,rows):
    need(group in PROFILES,'PROFILE')
    _check_rows(rows,PROFILES[group])

def _check_rows(rows,profile):
    COUNT,TOTAL,MAX_ITEM,MAX_STREAM,CORPUS=profile
    need(type(rows) is list and len(rows)==COUNT,'FILE_COUNT')
    previous=None
    identifiers=set()
    total=0
    for row in rows:
        need(type(row) is dict and set(row)=={'path','identity','bytes','sha256'},'FIELDS')
        need(type(row['path']) is str and 0<len(row['path'])<=511,'PATH_WIDTH')
        p=PureWindowsPath(row['path'])
        need(p.is_absolute() and str(p)==row['path'] and p.suffix=='.py' and '..' not in p.parts,'SCOPE')
        need(previous is None or previous<p,'ORDER_OR_ALIAS')
        previous=p
        for key,size in [('identity',48),('sha256',64)]:
            v=row[key]
            need(type(v) is str and len(v)==size and all(c in '0123456789abcdef' for c in v),'IDENTIFIER')
        need(row['identity'] not in identifiers,'REPEATED_ID')
        identifiers.add(row['identity'])
        need(type(row['bytes']) is int and 0<=row['bytes']<=MAX_ITEM,'FILE_WIDTH')
        if row['bytes']==0:
            need(p==LIB/'urllib'/'__init__.py' and row['sha256']==sha256(b'').hexdigest(),'EMPTY_SOURCE')
        total+=row['bytes']
    need(total==TOTAL and sha256(canonical(rows)).hexdigest()==CORPUS,'LOCKED_CORPUS')

def verify_only(group,rows,packed,expected,check_original,*,fixed=None):
    validate(group,rows)
    return _decode(group,rows,packed,expected,check_original,PROFILES[group],fixed,None)

# Separate endpoint. Never extend the A/B membership or archive table.
_SDK_PROFILE=(1, 187148, 187148, 49152, '1395cc6d4883cd7b896f3307a94be60018bd437b8c43cf86236cb9552d3a3044')
_SDK_DIGEST='47ba81c07a73049069ae8df771a2951eac64353b148c9993f4a81ff4efc5df72'

def sdk_data(rows,packed,check_original):
    _check_rows(rows,_SDK_PROFILE)
    blocks=[]
    stats=_decode('C',rows,packed,_SDK_DIGEST,check_original,_SDK_PROFILE,None,blocks)
    raw=b''.join(blocks)
    need(len(raw)==_SDK_PROFILE[1] and sha256(raw).hexdigest()==rows[0]['sha256'],'RETURN_BODY')
    return raw,stats

def _decode(group,rows,packed,expected,check_original,profile,fixed,blocks):
    COUNT,TOTAL,MAX_ITEM,MAX_STREAM,CORPUS=profile
    need(type(packed) is bytes and 0<len(packed)<=MAX_STREAM,'TRANSPORT_WIDTH')
    need(sha256(packed).hexdigest()==expected,'TRANSPORT_DIGEST')
    decoder=zlib.decompressobj()
    pos=0
    pending=b''
    calls=0
    total=0
    largest=0
    def pull(limit):
        nonlocal pos,pending,calls,largest
        need(0<limit<=BLOCK and calls<256,'DECODE_LIMIT')
        if not pending and pos<len(packed):
            pending=packed[pos:pos+BLOCK]
            pos+=len(pending)
        size=len(pending)
        calls+=1
        try:out=decoder.decompress(pending,limit)
        except zlib.error as error:raise ValueError('TRANSPORT_FORMAT') from error
        pending=decoder.unconsumed_tail
        need(not decoder.unused_data,'TRAILING_DATA')
        need(out or len(pending)<size or decoder.eof,'PREMATURE_END')
        largest=max(largest,len(out))
        return out
    # The caller retains the original of each path from before till after digest comparison.
    with_verified=0
    for row in rows:
        with check_original(row) as fact:
            need(fact==(row['identity'],row['bytes'],1),'ORIGINAL_BINDING')
            if fixed is not None:fixed.enter(group,row,fact)
            h=sha256()
            left=row['bytes']
            while left:
                need(not decoder.eof,'PREMATURE_END')
                data=pull(min(left,BLOCK))
                h.update(data)
                if blocks is not None:blocks.append(data)
                if fixed is not None:fixed.update(row,data)
                left-=len(data)
                total+=len(data)
            need(h.hexdigest()==row['sha256'],'FILE_DIGEST')
            if fixed is not None:fixed.leave(row)
        with_verified+=1
    while not decoder.eof:
        need(not pull(1),'EXTRA_PLAINTEXT')
    need(not pending and not decoder.unused_data and pos==len(packed) and total==TOTAL,'TRANSPORT_EXACT_END')
    return dict(files=with_verified,logical_bytes=total,compressed_bytes=pos,decoder_calls=calls,
                largest_output_block=largest,stream_end=True)

import os,stat,_winapi
from contextlib import contextmanager
from pathlib import Path
from time import perf_counter_ns
TEST=Path('D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1386_R56_DEFLATE_PROVIDER_COMPARISON_V1\\actual')
def sha(b):return sha256(b).hexdigest()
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
    def packed(self,codec,group,records,archive,*,fixed=None):
        p=TEST/(group+'.zlib')
        need(p==Path(archive['path']) and 0<archive['bytes']<=codec.PROFILES[group][3],'ARCHIVE_SCOPE')
        with self.opened(p,(archive['identity'],archive['bytes'],1)) as (h,_):
            raw=self.bytes_of(h,archive['bytes'])
            stats=codec.verify_only(group,records,raw,archive['sha256'],self.check_source,fixed=fixed)
        self.count['logical_hashed']=stats['logical_bytes']
        self.count['source_items']=stats['files']
        return stats

# Transfer only verification data. Original loading stays on the original path.
EXPECTED_DIGEST = {'A': 'ec861f2fa23cc4ae176070e8903cc3aff02a13ec9852d7144176d12ced6ba029', 'B': '3617d69a0e55685965952ef6dd92b3684e0b08abb9f3da85264e678fd3d70529'}
class SourceBatch:
    def __init__(self,role,group_table,control,expected_control,deadline,api):
        need(role in MEMBERS and type(control)is bytes and len(control)<=49152 and
             sha(control)==expected_control,'CONTROL_BOUND')
        self.role=role
        self.data=json.loads(control,object_pairs_hook=unique)
        need(self.data['schema']=='g2-r56-current-ab-data/1' and self.data['fixture_only']is True and
             self.data['role_starts']==0 and self.data['eligible']is False,'DIAGNOSTIC_ONLY')
        need(set(self.data['groups'])==set(self.data['archives'])==set(PROFILES),'GROUP_NAMES')
        self.api=api
        self.until=deadline
        self.state='CREATED'
        self.parts={}
        self.current=None
        self.ordered=[]
        self.ctl=expected_control
        self.table=group_table
    def run(self,check,*,fixed=None):
        need(self.state=='CREATED','SOURCE_BATCH_SPENT')
        self.state='UNKNOWN_NO_RETRY'
        seen=set()
        owners=check()
        for key in MEMBERS[self.role]:
            inputs=self.data['groups'][key]
            pack=self.data['archives'][key]
            validate(key,inputs)
            need(pack['sha256']==EXPECTED_DIGEST[key],'GROUP_ARCHIVE_DIGEST')
            for item in inputs:
                need(item['identity']not in seen,'GROUP_ID_ALIAS')
                seen.add(item['identity'])
            self.current=Window(self.api,self.until)
            stats=self.current.packed(self.table,key,inputs,pack,fixed=fixed)
            need(self.current.ids==[r['identity'] for r in inputs] and self.current.live==0,'GROUP_ITEM_ORDER')
            c=self.current.count
            need(c['opened']==c['closed']==len(inputs)+1 and c['identity_calls']==4*c['opened'] and self.current.maximum==2,
                 'GROUP_ORIGINAL_CLOSURE')
            need(stats['stream_end']and stats['files']==len(inputs),'GROUP_COMPLETE')
            self.parts[key]={'stats':stats,'counts':dict(c),'max':self.current.maximum,'ids_sha256':sha(canonical(self.current.ids))}
            self.ordered.extend(self.current.ids)
            need(check()==owners,'HOLDER_CHANGED')
        self.state='BODIES_VERIFIED_ORIGINALS_HELD'
        return sha(canonical({'role':self.role,'control':self.ctl,'process':owners,'parts':self.parts}))
    def finish(self,check,expected):
        need(self.state=='BODIES_VERIFIED_ORIGINALS_HELD','BATCH_RELEASE_SCOPE')
        self.state='UNKNOWN_NO_RETRY'
        need(check()==expected,'BATCH_FINAL_PROCESS_IDENTITY')
        result=sha(canonical(self.ordered))
        self.state='DATA_VERIFIED_ONLY'
        return result

def unique(pairs):
    answer=dict(pairs)
    need(len(pairs)==len(answer),'DUPLICATE_MEMBER')
    return answer

# A data-only digest observer. Never hands out any decoded bytes.
_FIXED_BINDING='4c2cf8ea315a59f94e417af48df153e53906877fb101ae411cc5c06fc629b00f'

def live_pair(value):
    need(type(value)is dict and set(value)=={'recipient','holder'},'PROCESS_SET')
    for v in value.values():
        need(type(v)is dict and set(v)=={'pid','created'} and type(v['pid'])is int and 0<v['pid']<2**32
             and type(v['created'])is str and 0<len(v['created'])<=20 and v['created'].isascii() and
             v['created'].isdecimal() and 0<int(v['created'])<2**64 and str(int(v['created']))==v['created'],'PROCESS_INSTANCE')
    need(value['recipient']['pid']!=value['holder']['pid'],'DISTINCT_HOLDER')
    return canonical(value)

class FixedDataSession:
    """One ordinary consumer under a live holder. Never an approval or code loader."""
    def __init__(self,batch,role,certificate,holder_pair,rows,channel_pin,path_probe):
        need(type(batch) is SourceBatch and role in ('H','L','W') and batch.role==role and batch.state=='CREATED',
             'FIXED_MEMBER')
        need(type(certificate)is bytes and 0<len(certificate)<=49152 and
             type(channel_pin)is str and sha(certificate)==channel_pin,'FIXED_CONFIGURATION')
        report=json.loads(certificate,object_pairs_hook=unique)
        need(type(report)is dict and set(report)=={'schema','data_only','role','process','batch','fixed'} and
             report['schema']=='g2-v1396-data-digests/1' and report['data_only']is True and report['role']==role
             and report['batch']==batch.ctl,'FIXED_SCOPE')
        self.instances=live_pair(holder_pair)
        need(live_pair(report['process'])==self.instances and report['process']['holder']==batch.data['holder'],'FIXED_IDENTITY')
        need(type(rows)is list and canonical(rows)==canonical(report['fixed']) and sha(canonical(rows))==_FIXED_BINDING,
             'FIXED_ROWS')
        need(all(r in batch.data['groups']['A']and r not in batch.data['groups']['B']for r in rows),'MEMBERSHIP')
        self.batch=batch
        self.pin=channel_pin
        self.rows={r['path']:dict(r) for r in rows}
        self.path_probe=path_probe
        self.state='INITIAL'
        self.inflight=None
        self.counters=[]
        self.closed=set()
    def enter(self,key,row,evidence):
        need(self.state=='VERIFYING' and self.inflight is None,'FIXED_ORDER')
        if row['path']not in self.rows:return
        path=row['path']
        need(key=='A' and row==self.rows[path] and path not in self.closed,'FIXED_SOURCE')
        need(evidence==(row['identity'],row['bytes'],1),'FIXED_ORIGINAL')
        # Use the caller's current path predicate, including parent metadata checks.
        observed=self.path_probe(path,True)
        need(observed[2]==row['bytes'] and observed[4]==1,'FIXED_INITIAL_SHAPE')
        self.inflight=(path,observed,sha256(),0)
    def update(self,row,part):
        if self.inflight is None:
            need(row['path']not in self.rows,'FIXED_UNTRACKED')
            return
        path,observed,h,n=self.inflight
        need(row==self.rows[path] and type(part)is bytes and 0<len(part)<=BLOCK and n+len(part)<=row['bytes'],'FIXED_CHUNK')
        h.update(part)
        self.inflight=(path,observed,h,n+len(part))
    def leave(self,row):
        if self.inflight is None:
            need(row['path']not in self.rows,'FIXED_MISSING')
            return
        path,observed,h,n=self.inflight
        need(row==self.rows[path] and self.path_probe(path,False)==observed,'FIXED_PATH_DRIFT')
        need(n==row['bytes'] and h.hexdigest()==row['sha256'],'FIXED_DIGEST')
        self.closed.add(path)
        self.counters.append(dict(path=path,identity=row['identity'],bytes=n,sha256=h.hexdigest()))
        self.inflight=None
    def check_once(self,observe):
        need(self.state=='INITIAL','FIXED_ONCE')
        self.state='VERIFYING'
        def actual():
            v=observe()
            need(live_pair(v)==self.instances,'FIXED_PAIR_CHANGED')
            return v
        try:
            result=self.batch.run(actual,fixed=self)
            need(self.inflight is None and self.closed==set(self.rows) and
                 sha(canonical(self.counters))==_FIXED_BINDING,'FIXED_INCOMPLETE')
            end=self.batch.finish(actual,json.loads(self.instances))
            need(self.batch.state=='DATA_VERIFIED_ONLY','FIXED_END')
            receipt=dict(role=self.batch.role,channel=self.pin,proof=result,last=end,
                process=json.loads(self.instances),verified=[dict(t) for t in self.counters],
                data_only=True,formal_credit=0)
            self.state='COMPLETE_DATA_ONLY'
            return receipt
        except BaseException:
            self.inflight=None
            self.counters.clear()
            self.state='UNKNOWN_NO_RETRY'
            raise
