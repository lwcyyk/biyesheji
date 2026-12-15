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
ledger=checked(ROOT/"G2_V1403_PARTIAL_LEDGER_V1.json","a4591969a9b09ac526a9557462bc64fd9f7f7e516939e09a96342f4bd1974225")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1403'
assert prior['acceptance']['sha256']=='e6049477434b77b12c53e9e26a096d422c485563b71ebcd0f95cadd27658307c'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def acc(term):
    x,=[v for k,v in a.items()if term in k];return x
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]
prior_loop=acc('r47_V1358')
study=doc(prior_loop['current'])
price=doc(prior_loop['independent'])
sref=study['supervisor']
s=read(sref).decode('utf8')
source_tree=ast.parse(s)
driver_ref=study['driver']
drv=read(driver_ref).decode()
lock,roster,policy=map(doc,study['control'])
assert sref['sha256']==policy['supervisor_sha256']==roster['supervisor_sha256']
assert all(v['approved'] is False and v['execution_authorized'] is False for v in (policy,roster,lock))
assert not any(t['approved_maximum'] for t in policy['resources'])
assert study['formal_approved_resources']==a['formal_approved_resources']
assert not study['formal_dispatch_allowed']
numbers=doc(study['review'])['based_on_old_draft_except_these_two_fields']

sep=checked(d(1404)/'SEPARATION.md','5ce6d066628c489fd05a051346b1fa752242d036d4cf84e63bba9997c5497cbc')
assert study['timing']['last_9999_ticks']['zero_waits']==127
assert len([item for item in roster['files'] if item["path"].lower().endswith("\\system32\\ntdll.dll")])==1
def once(src,old,new):
    assert src.count(old)==1,old
    return src.replace(old,new)
name='run_dsat_poison28_supervisor_r1405.py'
t=once(s,Path(sref['path']).name,name)
t=once(t,'            self.functions[name] = function\n\n    def call(self, name, *args, cleanup=False):\n        # A fixed','''            self.functions[name] = function
        # Relative 100 ns waits on the original child. No new timer handle.
        self.ntdll = ctypes.WinDLL("ntdll.dll", use_last_error=True, winmode=0x00000800)
        wait = self.ntdll.NtWaitForSingleObject
        wait.argtypes = [HANDLE, ctypes.c_ubyte, ptr(LARGE_INTEGER)]
        wait.restype = ctypes.c_int32
        self.functions["NtWaitForSingleObject"] = wait

    def call(self, name, *args, cleanup=False):
        # A fixed''')
t=once(t,'    def terminate_owned(self):','''    def wait_period(self, maximum_ms, seconds):
        # One interval, including at most one early-timeout correction.
        # Recheck QPC without taking another resource sample in that interval.
        clock = self.deadline
        now = clock.elapsed_ticks()
        period = maximum_ms * clock.frequency // 1000
        end = min(seconds * clock.frequency, now + period)
        require(period > 0, "POLL_BELOW_CLOCK_RESOLUTION")
        for _ in range(2):
            if now >= end:
                return now
            units = (end - now) * 10_000_000 // clock.frequency
            require(0 < units <= maximum_ms * 10_000, "WAIT_PRECISION_UNAVAILABLE")
            timeout = LARGE_INTEGER(-units)
            status, _error = self.api.call("NtWaitForSingleObject", self.process, 0, ctypes.byref(timeout))
            if status == 0:
                self.exited = True
                result = DWORD()
                self.api.check("GetExitCodeProcess", self.process, ctypes.byref(result))
                self.exit_code = result.value
            elif status != 258:
                raise AdmissionError("PROCESS_NTWAIT_STATUS_%08X" % (status & 0xffffffff))
            observed = clock.elapsed_ticks()
            require(observed >= now, "WAIT_CLOCK_REGRESSED")
            now = observed
            if self.exited or now >= end:
                return now
        raise AdmissionError("WAIT_INTERVAL_UNCONFIRMED")

    def terminate_owned(self):''')
t=once(t,'''        while not child.exited:
            elapsed_ticks = deadline.elapsed_ticks()''','''        elapsed_ticks = deadline.elapsed_ticks()
        while not child.exited:''')
t=once(t,'''            if elapsed_ticks >= READ_SECONDS * deadline.frequency: break''','''            require(elapsed_ticks < READ_SECONDS * deadline.frequency, "SUPERVISOR_DEADLINE")''')
t=once(t,'''            child.wait(deadline.wait_ms(policy["observer"]["poll_ms"], WORK_SECONDS if not job.termination_requested else READ_SECONDS))
        if child.exited and deadline.remaining_ticks(READ_SECONDS) > 0:
            while not all(output.eof.values()):
                deadline.admit()
                output.drain(child)''','''            elapsed_ticks = child.wait_period(policy["observer"]["poll_ms"],
                READ_SECONDS if job.termination_requested else WORK_SECONDS)
        if child.exited:
            deadline.admit()
            while not all(output.eof.values()):
                deadline.admit()
                previous = sum(output.raw_counts.values())
                output.drain(child)
                require(all(output.eof.values()) or sum(output.raw_counts.values()) > previous,
                        "TERMINAL_PIPE_STALLED")''')
t=once(t,'''            if child.exit_code==0 and not job.termination_requested:''','''            require(job.termination_requested or elapsed_ticks < WORK_SECONDS * deadline.frequency,
                    "WORK_EXIT_NOT_CONFIRMED_IN_TIME")
            if child.exit_code==0 and not job.termination_requested:''')
# A zero-byte read after a positive Peek is not EOF. Preserve its prefix then reject.
t=once(t,'                progress = True\n            if not progress: break','                require(returned.value > 0, "PIPE_NO_PROGRESS")\n                progress = True\n            if not progress: break')
compile(t,name,'exec')
tree=ast.parse(t,feature_version=(3,12))
def body(n): return ast.dump(n,include_attributes=False)
def declarations(tree):
    return {n.name:body(n) for n in tree.body if hasattr(n,'name')}
old,new=map(declarations,(source_tree,tree))
assert old.keys()==new.keys() and {k for k in old if old[k]!=new[k]}=={'WindowsApi','ChildProcessController','OutputController','supervise'}
for obj,changed in (('WindowsApi','__init__'),('ChildProcessController','wait_period'),('OutputController','drain')):
    x,y=[declarations(pick(node,obj)) for node in (source_tree,tree)]
    assert {n for n in x.keys()|y.keys() if x.get(n)!=y.get(n)}=={changed}
def final_body(node):
    return [body(n)for n in next(n for n in pick(node,'supervise').body if isinstance(n,ast.Try)).finalbody]
assert final_body(source_tree)==final_body(tree)
assert t.count("NtWaitForSingleObject")==3
assert not (HERE/name).exists() and not (HERE/'candidate.json').exists()
create(HERE/name,t.encode())
meta=dict(schema='g2-r47-r1405-wait/1',scope='local source only, unpublished, unapproved',
    anchor=ledger,statement=sep,prior=prior_loop['current'],reference=sref,driver=driver_ref,creator=make(Path(__file__)),
    candidate=make(HERE/name),target=str(Path(sref['path']).with_name(name)),
    delta_bytes=len(t.encode())-sref['bytes'],same_cleanup=True,same_policy_validator=True,
    additional_source_binding='NtWaitForSingleObject from system32 ntdll already in runtime catalogue; new reference and process origin still need actual custody',
    limits='No formal eligibility, fresh source identity or publication inferred. Only production changes specified by source diff.',
    formal_approved_resources=a['formal_approved_resources'],formal_dispatch_allowed=False,role_starts=0,protected_writes=0,formal_native_starts=0,formal_native_remaining=1)
create(HERE/'candidate.json',encode(meta))
print(make(HERE/'candidate.json'),meta['candidate'],meta['delta_bytes'])
