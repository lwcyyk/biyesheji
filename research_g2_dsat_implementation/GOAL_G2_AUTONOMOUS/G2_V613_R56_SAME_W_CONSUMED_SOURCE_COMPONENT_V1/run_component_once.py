"""Freeze one ordinary R56 W component and reconcile its raw outputs."""

from collections import Counter
import ctypes as ct
from ctypes import wintypes as wt
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V500=BASE/'G2_V500_R56_V26_VOLUME_ROOT_GUARD_COMPONENT_V1'
V501=BASE/'G2_V501_R56_W_OUTPUT_READBACK_CORRECTION_V1'
V586=BASE/'G2_V586_R56_W_EVIDENCE_COST_JOIN_V1'
V612=BASE/'G2_V612_R56_T01_CONSUMED_SOURCE_V1'


def need(value,label):
    if not value:
        raise ValueError(label)


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def pinned(path,expected):
    raw=path.read_bytes()
    need(sha256(raw).hexdigest()==expected,f'V613_PREDECESSOR_CHANGED:{path.name}')
    return raw


def create(path,raw):
    with path.open('xb') as stream:
        need(stream.write(raw)==len(raw),'V613_SHORT_WRITE')


def record(path,value):
    raw=(json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    create(path,raw)
    return ref(path,raw)


def once(text,before,after):
    need(text.count(before)==1,f'V613_CHANGE_SITE:{before}')
    return text.replace(before,after,1)


def capture(path,lane):
    kernel=ct.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
    query=kernel.GetProcessTimes
    query.argtypes=[wt.HANDLE]+[ct.POINTER(wt.FILETIME)]*4
    query.restype=wt.BOOL
    pid=kernel.GetProcessId
    pid.argtypes=[wt.HANDLE]
    pid.restype=wt.DWORD
    with subprocess.Popen([sys.executable,'-I','-S','-B','-u','-X','utf8',str(path)],cwd=HERE,
                          stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                          creationflags=subprocess.CREATE_NO_WINDOW) as process:
        stdout,stderr=process.communicate()
        handle=int(process._handle)
        values=[wt.FILETIME() for _ in range(4)]
        actual_pid=pid(handle)
        observed=query(handle,*(ct.byref(value) for value in values))
        created,exited=(value.dwHighDateTime*(1<<32)+value.dwLowDateTime for value in values[:2])
        result={'pid':actual_pid,'created':str(created),'exited':str(exited),
                'same_original_handle':bool(observed and actual_pid==process.pid),
                'exit':process.returncode,'stdout_EOF':True,'stderr_EOF':True}
    out_path,err_path=HERE/(lane+'.stdout.raw'),HERE/(lane+'.stderr.raw')
    create(out_path,stdout)
    create(err_path,stderr)
    result.update(stdout=ref(out_path,stdout),stderr=ref(err_path,stderr))
    record(HERE/(lane+'.terminal.json'),result)
    need(result['same_original_handle'] and 0<created<exited and result['exit']==0 and not stderr,
         f'{lane.upper()}_TERMINAL_UNKNOWN_OR_FAILED')
    return result,stdout


def join_witness(lines,observed,inventory,journal_ref):
    counts=Counter()
    sizes={}
    refused=set()
    variants=[row['variant_id'] for row in lines]
    need(variants==observed['variants'] and len(variants)==20 and len({v.split('/')[0] for v in variants})==14,
         'V613_TEMPLATE_AND_VARIANT_SET')
    for row in lines:
        tag=row['variant_id']
        witness=row['witness']
        need(witness['variant_id']==tag and row['result']['status']=='PASS' and witness['observation_complete'],
             'V613_WITNESS_ROW')
        prefix=tag.replace('/','__')
        for event in witness['events']:
            counts[event['event']]+=1
            if event['event']=='WRITE_ADMISSION_REFUSED':
                refused.add(prefix+'\\'+event['artifact'])
        for name,size in witness['output_charges'].items():
            need(Path(name).name==name,'V613_ARTIFACT_LEAF')
            sizes[prefix+'\\'+name]=size
    need((counts['INJECTED_FAILURE'],counts['SYNTHETIC_CALLBACK'],counts['RESULT_CONTAINER_CAPTURED'],
          sum(counts.values()))==(37,66,20,1121),'V613_RAW_COUNTS')
    files={r['relative']:r for r in inventory['files']}
    need(len(files)==len(inventory['files'])==77 and
         set(inventory['directories'])=={'.',*(v.replace('/','__') for v in variants)},'V613_INVENTORY_SHAPE')
    journal=files.pop('LOCAL_CONTROL_FLOW_WITNESS.jsonl')
    need(journal['bytes']==journal_ref['bytes'] and journal['sha256']==journal_ref['sha256'] and journal['link_count']==1,
         'V613_INVENTORY_JOURNAL')
    need(set(files)==set(sizes) and all(r['link_count']==1 for r in files.values()),'V613_INVENTORY_FILE_SET')
    short={name for name,size in sizes.items() if size!=files[name]['bytes']}
    need(short==refused and len(short)==2 and all(files[n]['bytes']==0 for n in short),'V613_INVENTORY_SHORT')
    retained=journal['bytes']+sum(row['bytes'] for row in files.values())
    payload=journal['bytes']+sum(sizes.values())
    need(payload==observed['budget']['payload'] and retained==inventory['total_retained_bytes']==
         payload-sum(sizes[n] for n in short),'V613_PAYLOAD_JOIN')
    return {'templates':14,'variants':20,'injections':37,'callbacks':66,'events':1121,
            'inventory_files':77,'retained_bytes':retained,'charged_payload':payload,'refused':sorted(short)}


def main():
    need(not (HERE/'run.intent.json').exists() and not (HERE/'outputs').exists(),'V613_ONE_ATTEMPT_SLOT_ALREADY_USED')
    evidence=V612/'T01_consume.actual.json'
    v612_raw=pinned(evidence,'28d55b78151ad39aadbaa9bbddfe3301692bc85a126d7d490778fe41d13d0651')
    v612=json.loads(v612_raw)
    old_w=Path(v612['W_candidate']['path'])
    w=pinned(old_w,v612['W_candidate']['sha256'])
    probe=HERE/'w_probe.py'
    old_observer=V500/'observe.py'
    obs_raw=pinned(old_observer,'c8bebd26e0af974f2b2179d3ad092c64e1e542039e4c829e992ec725e00ee416')
    obs=once(obs_raw.decode('utf-8'),
             'PROBE: (11137, "e226f50d8745d44e7d35958977c85af341f269d6c3db8002150530a25bb3ab62"),',
             f'PROBE: ({len(w)}, "{sha256(w).hexdigest()}"),').encode('utf-8')
    guard=HERE/'observe.py'
    old_inventory=V501/'inventory.py'
    inventory_raw=pinned(old_inventory,'1990d477c1ab466458f65240fd93ef004b24fb0d723f94b8412d974f5b9d39f2')
    inventory_code=once(inventory_raw.decode('utf-8'),
                        'ROOT = HERE.parent / "G2_V500_R56_V26_VOLUME_ROOT_GUARD_COMPONENT_V1" / "outputs"',
                        'ROOT = HERE / "outputs"').encode('utf-8')
    inventory_py=HERE/'inventory.py'
    for path,source in ((probe,w),(guard,obs),(inventory_py,inventory_code)):
        compile(source,str(path),'exec')
        create(path,source)
    metadata=record(HERE/'run.intent.json',{'schema':'g2-v613-one-w-component-intent/1',
                    'scope':ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),
                    'parents':[ref(old_observer,obs_raw),ref(old_inventory,inventory_raw),ref(evidence,v612_raw)],
                    'observer':ref(guard,obs),'W':ref(probe,w),'inventory':ref(inventory_py,inventory_code),
                    'W_max_starts':1,'inventory_max_starts':1,'automatic_retries':0,'formal_starts':0})
    outer_terminal,outer_stdout=capture(guard,'observer')
    outer=json.loads(outer_stdout)
    need(outer['state']=='PASS_PROTECTED_V26_SINGLE_W_COMPONENT' and outer['terminal_recheck'] and
         outer['formal_starts']==outer['protected_writes']==outer['automatic_retries']==0 and outer['named_budget']['live_handles']==0,
         'V613_GUARDS_OR_CLOSURES')
    observed_w=outer['W']
    observed=observed_w['observed']
    need(observed_w['exit']==0 and observed_w['original_process_closed'] and observed_w['child_create_issued'] and
         observed_w['resume_issued'] and observed_w['terminal']['same_original_handle'] and
         observed_w['birth']['pid']==observed_w['terminal']['pid']==observed['pid'] and
         observed_w['birth']['created']==observed_w['terminal']['created'] and
         observed_w['terminal']['exited']>observed_w['terminal']['created'] and
         not observed['formal_loader_ready'] and not observed['formal_main_called'],'V613_ORIGINAL_W_TERMINAL')
    lanes={}
    for lane,metadata_row in zip(('stdout','stderr'),observed_w['streams'],strict=True):
        data=bytes.fromhex(observed_w[lane+'_hex'])
        path=HERE/('W.'+lane+'.raw')
        need(metadata_row['EOF'] and metadata_row['issue'] is None and
             len(data)==metadata_row['bytes'] and sha256(data).hexdigest()==metadata_row['sha256'],'V613_W_RAW_STREAM')
        create(path,data)
        lanes[lane]=ref(path,data)

    journal=HERE/'outputs'/'LOCAL_CONTROL_FLOW_WITNESS.jsonl'
    journal_bytes=pinned(journal,observed['journal']['sha256'])
    journal_ref=ref(journal,journal_bytes)
    need(journal_ref==observed['journal'] and observed_w['journal_readback']['sha256']==journal_ref['sha256'],
         'V613_ORIGINAL_JOURNAL_BINDING')
    lines=[json.loads(line) for line in journal_bytes.splitlines()]
    first=lines[0]
    need(first['variant_id']=='R52-MF-T01/BASE' and all('t01_python_consumed' not in row for row in lines[1:]),
         'V613_T01_ONLY')
    consumed=first['t01_python_consumed']
    need(consumed['selected_calls']==20 and consumed['read_requested']==87007,'V613_BYTE_CONSUMPTION_COSTS')
    old_same=V586/'archive_cost_join.actual.json'
    prior_raw=pinned(old_same,'4c9f15eb1e08b41f402a7bbe76d24a4164125ac6733796c5a7cf89380b3b194d')
    previous=json.loads(prior_raw)
    six=previous['same_W_T01_origin_and_extension_join']
    need(consumed['rows']==v612['raw']['successful_imports'],'V613_T01_FOUR_PHYSICAL_SOURCES')
    maps={Path(row['path']).name.casefold():row for row in observed['post_T01_mappings']['rows']}
    extensions={}
    for name in ('_bz2','_lzma'):
        row=maps[name+'.pyd']
        need(row['status']==0 and row['identity']==six[name]['identity'] and row['path']==six[name]['path'],
             'V613_T01_EXTENSION_SOURCE')
        extensions[name]=row
    inv_terminal,inv_stdout=capture(inventory_py,'inventory')
    inventory=json.loads(inv_stdout)
    joined=join_witness(lines,observed,inventory,journal_ref)

    old_parts={p['owner']:p for p in previous['corrected_named_costs']['owners']}
    meter=outer['named_budget']
    current_parts={
        'guard_sdk':(meter['calls']+meter['tail_calls'],meter['read_requests']+meter['tail_read_requests']),
        'W_fixture_and_explicit_source':(observed['budget']['io'],observed['explicit_source']['read_bytes']+87007+192),
        'W_loader_calls_already_in_explicit_source_bytes':(observed['loader_charge']['io'],0),
        'W_post_T01_image_observation':(sum(observed['post_T01_mappings'][k] for k in ('abi_calls','file_opens','handle_closes')),
                                       observed['post_T01_mappings']['read_requests']),
        'guard_system_input_documents':(outer['system_input_meter']['calls'],outer['system_input_meter']['read_requests']),
        'guard_direct_locked_reads':(18,old_parts['guard_direct_locked_reads']['read_requested']),
        'W_direct_locked_reads':(20,old_parts['W_direct_locked_reads']['read_requested']),
    }
    costs={name:{'calls':v[0],'read_requested':v[1]} for name,v in current_parts.items()}
    selected_calls=sum(v[0] for v in current_parts.values())
    selected_reads=sum(v[1] for v in current_parts.values())
    result={'schema':'g2-v613-one-W-t01-source-and-batch-component/1','state':'PASS_ONE_ORDINARY_W_SIX_T01_AND_20_VARIANTS',
            'attempt':metadata,'V612':ref(evidence,v612_raw),'V586':ref(old_same,prior_raw),
            'observer_terminal':outer_terminal,'inventory_terminal':inv_terminal,
            'W':{'birth':observed_w['birth'],'terminal':observed_w['terminal'],'streams':lanes,
                 'exit':observed_w['exit'],'original_process_closed':observed_w['original_process_closed']},
            'same_W_t01':{'compiled_python':consumed,'mapped_extensions':extensions},
            'journal':journal_ref,'counts':joined,'selected_R2':{'calls':selected_calls,'reads':selected_reads,'owners':costs,
                 'post_inventory_calls':inventory['named_calls'],'post_inventory_read_requested':inventory['read_requested_bytes'],
                 'calls_including_inventory':selected_calls+inventory['named_calls'],
                 'read_requested_including_inventory':selected_reads+inventory['read_requested_bytes'],
                 'source_credit':0},
            'ordinary_W_starts':1,'formal_R56':'NOT_RUN','formal_28_54':'NOT_RUN',
            'formal_native_starts':0,'formal_native_remaining':1,'protected_writes':0}
    record(HERE/'same_W.actual.json',result)
    print(json.dumps({'state':result['state'],'W_pid':observed['pid'],'counts':joined,'R2':result['selected_R2']}))


if __name__=='__main__':
    main()
