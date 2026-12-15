"""Stage a W successor and observe its exact source reader in one ordinary child."""

import ctypes as ct
from ctypes import wintypes as wt
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
W=BASE/'G2_V500_R56_V26_VOLUME_ROOT_GUARD_COMPONENT_V1'/'w_probe.py'
SCOPE=BASE/'G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1'/'scope.json'


def check(condition,label):
    if not condition:
        raise ValueError(label)


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def pin(path,digest):
    raw=path.read_bytes()
    check(sha256(raw).hexdigest()==digest,f'FROZEN_INPUT_CHANGED:{path.name}')
    return raw


def new(path,raw):
    with path.open('xb') as stream:
        check(stream.write(raw)==len(raw),'FIXTURE_WRITE')


def build_w(raw,source):
    text=raw.decode('utf-8')
    nl='\r\n' if '\r\n' in text else '\n'
    def edit(old,new):
        old=old.replace('\n',nl)
        check(text.count(old)==1,f'W_PATCH_SITE:{old[:65]}')
        return text.replace(old,new.replace('\n',nl),1)
    helper=source.decode('utf-8').split("T01_PYTHON_MODULES =",1)[1]
    text=edit('import json','import json\nimport msvcrt')
    text=edit('def main():','T01_PYTHON_MODULES ='+helper.rstrip()+'\n\n\n'+'def main():')
    text=edit('            item, witness, references = target.exercise(policy, budget, test_id, suffix)',
              '            source_finder = None\n'
              '            if test_id=="R52-MF-T01" and suffix=="BASE":\n'
              '                source_finder=T01SourceFinder(select_t01_rows(scope["sources"]),backend,target.io_call)\n'
              '                sys.meta_path.insert(0,source_finder)\n'
              '            try:\n'
              '                item, witness, references = target.exercise(policy, budget, test_id, suffix)\n'
              '            finally:\n'
              '                if source_finder is not None:sys.meta_path.remove(source_finder)\n'
              '            if source_finder is not None:\n'
              '                require_t01(set(source_finder.completed)==set(T01_PYTHON_MODULES),"T01_BYTE_EXECUTION_INCOMPLETE")')
    return edit('            line = target.canonical(record)',
                '            if source_finder is not None:\n'
                '                record["t01_python_consumed"]={"rows":source_finder.completed,\n'
                '                    "read_requested":source_finder.requested,"selected_calls":source_finder.calls}\n'
                '            line = target.canonical(record)').encode('utf-8')


def capture(exe, script):
    kernel=ct.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
    times=kernel.GetProcessTimes
    times.argtypes=[wt.HANDLE]+[ct.POINTER(wt.FILETIME)]*4
    times.restype=wt.BOOL
    pid=kernel.GetProcessId
    pid.argtypes=[wt.HANDLE]
    pid.restype=wt.DWORD
    with subprocess.Popen([str(exe),'-I','-S','-B','-u','-X','utf8',str(script)],cwd=HERE,
                          stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          creationflags=subprocess.CREATE_NO_WINDOW) as child:
        try:
            stdout,stderr=child.communicate(timeout=25)
        except subprocess.TimeoutExpired:
            child.kill()
            stdout,stderr=child.communicate(timeout=5)
            new(HERE/'probe.stdout.raw',stdout);new(HERE/'probe.stderr.raw',stderr)
            raise
        native=int(child._handle)
        fields=[wt.FILETIME() for _ in range(4)]
        observed=pid(native)
        got=times(native,*(ct.byref(f) for f in fields))
        ids=[f.dwHighDateTime*(1<<32)+f.dwLowDateTime for f in fields[:2]]
        receipt={'pid':observed,'created':str(ids[0]),'exited':str(ids[1]),'same_original_handle':bool(got and child.pid==observed),
                 'exit_code':child.returncode,'stdout_EOF':True,'stderr_EOF':True}
    new(HERE/'probe.stdout.raw',stdout);new(HERE/'probe.stderr.raw',stderr)
    check(receipt['same_original_handle'] and 0<ids[0]<ids[1] and receipt['exit_code']==0 and not stderr,
          'PROBE_ACTUAL_TERMINAL')
    return receipt,stdout,stderr


def main():
    original=pin(W,'e226f50d8745d44e7d35958977c85af341f269d6c3db8002150530a25bb3ab62')
    scope_raw=pin(SCOPE,'0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a')
    scope=json.loads(scope_raw)
    source=HERE/'t01_source_loader.py'
    patch=source.read_bytes()
    staged=HERE/'w_probe_t01_consumed_candidate_v612.py'
    candidate=build_w(original,patch)
    compile(candidate,str(staged),'exec')
    new(staged,candidate)
    python_path=Path(scope['interpreter']['path'])
    original_exe=pin(python_path,scope['interpreter']['sha256'])
    check(len(original_exe)==scope['interpreter']['bytes'],'ORDINARY_INTERPRETER_WIDTH')
    probe=HERE/'ordinary_probe.py'
    terminal,stdout,stderr=capture(python_path,probe)
    raw=json.loads(stdout)
    check(raw['state']=='PASS_ACTUAL_T01_SOURCE_INPUT_COMPONENT' and raw['formal_R56_starts']==0 and
          len(raw['successful_imports'])==4 and raw['negative']['executed']==0,'ORDINARY_IMPORT_RECEIPT')
    pins={row['path']:row for row in scope['sources']}
    for row in raw['successful_imports'].values():
        check(row['executed'] and all(row[key]==pins[row['path']][key] for key in ('identity','bytes','sha256')),
              'T01_PINNED_BYTES_ORIGINAL')
    result={'schema':'g2-v612-r56-actual-t01-python-source-consumption/1',
            'state':'ORDINARY_R56_INTERPRETER_FOUR_EXACT_SOURCE_IMPORTS',
            'source':ref(source,patch),'W_predecessor':ref(W,original),'W_candidate':ref(staged,candidate),
            'V472_scope':ref(SCOPE,scope_raw),'probe':ref(probe,probe.read_bytes()),
            'stdout':ref(HERE/'probe.stdout.raw',stdout),'stderr':ref(HERE/'probe.stderr.raw',stderr),
            'raw':raw,'terminal':terminal,'formal_R56':'NOT_RUN','formal_28_54':'NOT_RUN',
            'formal_run_starts':0,'formal_native_remaining':1,'continuous_formal_guard_qualified':False}
    new(HERE/'T01_consume.actual.json',(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps({'state':result['state'],'reads':raw['positive_read_requested'],
                      'selected_calls':raw['positive_selected_calls'],'modules':list(raw['successful_imports'])}))


if __name__=='__main__':
    main()
