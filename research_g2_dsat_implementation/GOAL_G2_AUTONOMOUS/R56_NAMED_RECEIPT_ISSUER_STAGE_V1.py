"""Stage a diagnostic named-pipe sender/receiver; keep formal source reads intact."""
import ast,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_NATIVE_GUARD_V20_CUSTODY109_CANDIDATE_V1'
D=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V1'
PROTECTED=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_NAMED_RECEIPT_ISSUER_V1\guard_fixture.exe')
assert not D.exists() and not PROTECTED.exists()
transport=json.loads((R/'R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V2'/'actual.json').read_bytes())
assert transport['state']=='PASS_SCOPED_DOCUMENTED_SERVER_ORIGIN_AND_EOF'
assert transport['child']['server_access']==0x120089 and transport['child']['eof_error']==109
build=json.loads((OLD/'build_actual.json').read_bytes())
for name in ('guard_fixture.c','role_spawn.h','source_plan.h','receipt_plan.h'):
    raw=(OLD/name).read_bytes();expected=build['inputs'][name]
    assert len(raw)==expected['bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256']
old_supervisor=(R/'R56_V20_CUSTODY109_LIVE_DIAGNOSTIC_V1'/'supervisor.py').read_text()
records=ast.literal_eval(next(n.value for n in ast.parse(old_supervisor).body if isinstance(n,ast.Assign)
  and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='EXPECTED_RECEIPT_RECORDS'))
assert len(records)==16
plan=json.loads((OLD/'stage_actual.json').read_bytes())
PLAN_SHA=plan['source_plan_sha256']
record_sha=hashlib.sha256(json.dumps(records,sort_keys=True,separators=(',',':')).encode()).hexdigest()
assert record_sha=='6229e93c5b0da613b1d5072c4de30cc20ec4681f4b793531ca403023a923afd9'
parser='''def verify_receipt(raw, expected_role, expected_pid, expected_created, expected_issuer_created):
    if type(raw) is not bytes or not 0 < len(raw) <= 4096:
        raise ValueError("RECEIPT_LENGTH")
    def unique_pairs(pairs):
        value = {}
        for key, item in pairs:
            if key in value:
                raise ValueError("RECEIPT_DUPLICATE_KEY")
            value[key] = item
        return value
    def bad_constant(value):
        raise ValueError("RECEIPT_NONFINITE")
    item = json.loads(raw, object_pairs_hook=unique_pairs, parse_constant=bad_constant)
    keys = {"schema", "role", "pid", "created", "issuer_created", "plan_sha256", "records"}
    if type(item) is not dict or set(item) != keys:
        raise ValueError("RECEIPT_SHAPE")
    if item["schema"] != "r56-nonformal-guard-receipt/2" or item["role"] != expected_role or expected_role not in ("ROOT", "H", "L", "W"):
        raise ValueError("RECEIPT_SCHEMA_OR_ROLE")
    if type(item["pid"]) is not int or not 0 < item["pid"] < (1 << 32) or item["pid"] != expected_pid:
        raise ValueError("RECEIPT_PID")
    for key, expected in (("created", expected_created), ("issuer_created", expected_issuer_created)):
        value = item[key]
        if (type(value) is not str or not 1 <= len(value) <= 20 or not value.isascii()
                or not value.isdecimal() or not 0 < int(value) < (1 << 64) or str(int(value)) != value or value != expected):
            raise ValueError("RECEIPT_BIRTH")
    if item["plan_sha256"] != EXPECTED_PLAN_SHA or type(item["records"]) is not list or len(item["records"]) != 16:
        raise ValueError("RECEIPT_PLAN")
    for row in item["records"]:
        if type(row) is not dict or set(row) != {"index", "path", "identity", "bytes", "sha256"}:
            raise ValueError("RECEIPT_RECORD_SHAPE")
        if type(row["index"]) is not int or type(row["bytes"]) is not int:
            raise ValueError("RECEIPT_RECORD_SCALAR")
    if item["records"] != EXPECTED_RECORDS:
        raise ValueError("RECEIPT_RECORD_BINDING")
    body = json.dumps(item["records"], sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    if _sha2.sha256(body).hexdigest() != EXPECTED_RECORDS_SHA:
        raise ValueError("RECEIPT_RECORD_DIGEST")
    expected = {"schema": "r56-nonformal-guard-receipt/2", "role": expected_role, "pid": expected_pid,
                "created": expected_created, "issuer_created": expected_issuer_created,
                "plan_sha256": EXPECTED_PLAN_SHA, "records": [dict(sorted(row.items())) for row in EXPECTED_RECORDS]}
    canonical = json.dumps(expected, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    if raw != canonical:
        raise ValueError("RECEIPT_NONCANONICAL")
    return item
'''
prefix='''"""Diagnostic receiver: actual named client PID/birth/token; formal authority remains unqualified."""
import _sha2,json,msvcrt,sys,time
from pathlib import Path
'''
prefix+='EXPECTED_PLAN_SHA = '+repr(PLAN_SHA)+'\nEXPECTED_RECORDS_SHA = '+repr(record_sha)+'\nEXPECTED_RECORDS = '+repr(records)+'\n'
body=r'''
assert sys.argv[1] in ('ROOT','H','L','W')
role=sys.argv[1];section_values=[int(value) for value in sys.argv[2:]]
assert len(section_values)==(20 if role=='W' else 18) and len(set(section_values))==len(section_values)
root=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20')
abi_file=root/'g2_platform_abi.cp312-win_amd64.pyd'
assert _sha2.sha256(abi_file.read_bytes()).hexdigest()=='b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f'
sys.path.insert(0,str(root));import g2_platform_abi as abi
owned=list(section_values);pending=[];calls=0;requested=0
def call(op,*args,read=0):
    global calls,requested
    if calls>=200 or requested+read>32768:raise RuntimeError('RECEIVER_BUDGET')
    calls+=1;requested+=read
    frame=abi.Frame();pending.append(frame);abi.invoke(frame,op,args);saved=frame.snapshot()
    if saved['stage']!=2:raise RuntimeError('RECEIVER_CALL_UNKNOWN')
    frame.ack();pending.remove(frame);return saved
def owned_result(op,*args):
    saved=call(op,*args)
    if saved['effect']!=2 or not saved['handle0']:raise RuntimeError('RECEIVER_HANDLE_UNKNOWN')
    owned.append(saved['handle0']);return saved['handle0']
def live_birth(process):
    values=[bytearray(8) for _ in range(4)]
    if call(13,process,*values,read=32)['raw_return']!=1:raise RuntimeError('RECEIVER_TIMES')
    if int.from_bytes(values[1],'little')!=0 or call(16,process,0)['raw_return']!=258:raise RuntimeError('RECEIVER_ISSUER_TERMINAL')
    return str(int.from_bytes(values[0],'little'))
result={'schema':'r56-named-receipt-diagnostic-receiver/1','state':'UNKNOWN','role':role,
        'formal_authority':False,'formal_admission_called':False,'source_body_reads_replaced':False,
        'issuer_source_authorization':'PENDING_INDEPENDENT_PROFILE_AND_WINDOW',
        'new_job_objects':0,'credential_reads':0}
wire=b''
try:
    stdin=msvcrt.get_osfhandle(sys.stdin.fileno())
    flags,basic=bytearray(4),bytearray(56)
    assert call(38,stdin,flags,read=4)['raw_return']==1 and int.from_bytes(flags,'little')==1
    assert call(45,stdin,basic,read=56)['raw_return']==0 and int.from_bytes(basic[4:8],'little')==0x120089
    assert call(4,stdin,1,0)['raw_return']==1
    peer=bytearray(4);assert call(54,stdin,peer,read=4)['raw_return']==1
    issuer_pid=int.from_bytes(peer,'little');assert 0<issuer_pid<(1<<32)
    issuer=owned_result(20,0x101000,False,issuer_pid)
    assert call(12,issuer)['raw_return']==issuer_pid
    issuer_created=live_birth(issuer)
    image,width=bytearray(1024),bytearray((512).to_bytes(4,'little'))
    assert call(14,issuer,0,image,width,read=1024)['raw_return']==1
    size=int.from_bytes(width,'little');assert 0<size<512
    issuer_image=bytes(image[:size*2]).decode('utf-16-le')
    assert issuer_image.casefold()==EXPECTED_ISSUER_IMAGE.casefold()
    token=owned_result(28,issuer,8,bytearray(8))
    token_fields={}
    for kind,label in ((8,'type'),(20,'elevated'),(29,'appcontainer')):
        value,used=bytearray(4),bytearray(4)
        saved=call(29,token,kind,value,4,used,read=4)
        assert saved['raw_return']==1 and int.from_bytes(used,'little')==4
        token_fields[label]=int.from_bytes(value,'little')
    assert token_fields=={'type':1,'elevated':1,'appcontainer':0}
    user,used=bytearray(512),bytearray(4)
    assert call(29,token,1,user,512,used,read=512)['raw_return']==1
    used_size=int.from_bytes(used,'little');assert 8<=used_size<=512
    offset=int.from_bytes(user[:8],'little')-abi.address(user)
    assert 8<=offset and offset+8<=used_size and user[offset]==1 and user[offset+1]<=15
    end=offset+8+user[offset+1]*4;assert end<=used_size
    sid='S-1-'+str(int.from_bytes(user[offset+2:offset+8],'big'))+''.join('-'+str(int.from_bytes(user[i:i+4],'little')) for i in range(offset+8,end,4))
    assert sid=='S-1-5-21-3999791725-3004789629-844009965-1001'
    current=call(11)['raw_return'];pid=call(12,current)['raw_return'];created=live_birth(current)
    data,count=bytearray(4097),bytearray(4)
    first=call(22,stdin,data,4097,count,None,read=4097)
    amount=int.from_bytes(count,'little')
    assert first['raw_return']==1 and 0<amount<=4096
    wire=bytes(data[:amount])
    tail,tail_count=bytearray(1),bytearray(4)
    eof=call(22,stdin,tail,1,tail_count,None,read=1)
    assert eof['raw_return']==0 and eof['last_error']==109 and int.from_bytes(tail_count,'little')==0
    received=verify_receipt(wire,role,pid,created,issuer_created)
    peer_after=bytearray(4);assert call(54,stdin,peer_after,read=4)['raw_return']==1
    assert int.from_bytes(peer_after,'little')==issuer_pid and live_birth(issuer)==issuer_created
    result.update(state='PASS_DIAGNOSTIC_NAMED_CLIENT_PID_BIRTH_TOKEN',pid=pid,created=created,
        issuer_pid=issuer_pid,issuer_created=issuer_created,issuer_image=issuer_image,issuer_token=token_fields,
        issuer_sid=sid,stdin_access=0x120089,stdin_origin='inherited narrowed CreateNamedPipe server',
        receipt_bytes=len(wire),receipt_sha256=_sha2.sha256(wire).hexdigest(),receipt_raw_hex=wire.hex(),
        receipt_records_sha256=EXPECTED_RECORDS_SHA,receipt_eof_error=109)
except BaseException as error:
    result.update(issue_type=type(error).__name__[:96],observed_wire_prefix_hex=wire.hex(),completeness='UNKNOWN')
finally:
    result['native_closes']=[]
    while owned:
        handle=owned[-1]
        saved=call(19,handle)
        if not saved['raw_return']:
            result['native_closes'].append({'returned':False});break
        result['native_closes'].append({'returned':True});owned.pop()
    try:
        sys.stdin.close();result['stdin_closed_by_owning_wrapper']=sys.stdin.closed
    except BaseException as error:result['stdin_close_unknown']=type(error).__name__[:96]
    result.update(receiver_native_calls=calls,receiver_requested_bytes=requested,remaining_owned=len(owned),pending_frames=len(pending))
    if owned or pending or result.get('stdin_close_unknown'):
        result['state']='UNKNOWN_RETAINED'
    print(json.dumps(result,separators=(',',':'),ensure_ascii=True),flush=True)
    if result['state']=='UNKNOWN_RETAINED':
        while True:time.sleep(30)
raise SystemExit(0 if result['state']=='PASS_DIAGNOSTIC_NAMED_CLIENT_PID_BIRTH_TOKEN' else 1)
'''
prefix+='EXPECTED_ISSUER_IMAGE = '+repr(str(PROTECTED))+'\n'
payload=prefix+parser+body;ast.parse(payload)
helper=r'''
static ULONGLONG receipt_issuer_created, receipt_pipe_calls, receipt_pipe_read_requests;
static DWORD receipt_issuer_pid;

static int named_receipt_charge(ULONGLONG bytes) {
    if (!charge(bytes)) return 0;
    ++receipt_pipe_calls; receipt_pipe_read_requests += bytes; return 1;
}

static int receipt_prepare_identity(void) {
    FILETIME created, exited, kernel, user;
    if (!named_receipt_charge(32) || !GetProcessTimes(GetCurrentProcess(), &created, &exited, &kernel, &user)) {
        if (!problem) problem = GetLastError(); return 0;
    }
    if (!named_receipt_charge(0)) return 0;
    receipt_issuer_pid = GetCurrentProcessId();
    receipt_issuer_created = filetime_value(&created);
    if (!receipt_issuer_pid || !receipt_issuer_created || filetime_value(&exited)) {
        problem = ERROR_INVALID_DATA; return 0;
    }
    return 1;
}

static int create_named_receipt(unsigned index, HANDLE *reader, HANDLE *writer) {
    static const WCHAR sddl[] = L"O:BAG:BAD:P(A;;GA;;;SY)(A;;GA;;;BA)(A;;GR;;;S-1-5-21-3999791725-3004789629-844009965-1001)";
    WCHAR name[256];
    PSECURITY_DESCRIPTOR sd = NULL;
    DWORD sd_size = 0, error = 0, reader_flags = 0, writer_flags = 0, used = 0;
    DWORD privilege_size = 1024, granted = 0, revision = 0;
    SECURITY_DESCRIPTOR_CONTROL control = 0;
    PSID owner = NULL; BOOL defaulted = FALSE, allowed = FALSE;
    SECURITY_ATTRIBUTES attributes = {sizeof(SECURITY_ATTRIBUTES), NULL, FALSE};
    HANDLE server = NULL;
    union { BYTE bytes[512]; SECURITY_DESCRIPTOR alignment; } observed_sd;
    union { BYTE bytes[1024]; PRIVILEGE_SET alignment; } privileges;
    GENERIC_MAPPING mapping = {FILE_GENERIC_READ, FILE_GENERIC_WRITE, FILE_GENERIC_EXECUTE, FILE_ALL_ACCESS};
    int count = swprintf(name, 256, L"\\\\.\\pipe\\G2R56Receipt-%lu-%llu-%u", (unsigned long)receipt_issuer_pid, receipt_issuer_created, index);
    *reader = *writer = NULL;
    if (count <= 0 || count >= 256) { problem = ERROR_BUFFER_OVERFLOW; return 0; }
    if (!named_receipt_charge(0) || !ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl, SDDL_REVISION_1, &sd, &sd_size)) {
        if (!problem) problem = GetLastError(); return 0;
    }
    if (!sd || sd_size < 20 || sd_size > sizeof(observed_sd.bytes))
        receipt_retain_unknown("NAMED_SD_SHAPE", ERROR_INVALID_SECURITY_DESCR);
    attributes.lpSecurityDescriptor = sd;
    if (!named_receipt_charge(0)) return 0;
    server = CreateNamedPipeW(name, PIPE_ACCESS_INBOUND | FILE_FLAG_FIRST_PIPE_INSTANCE,
        PIPE_TYPE_BYTE | PIPE_READMODE_BYTE | PIPE_WAIT | PIPE_REJECT_REMOTE_CLIENTS,
        1, 0, 8192, 0, &attributes);
    error = server == INVALID_HANDLE_VALUE ? GetLastError() : ERROR_SUCCESS;
    if (!named_receipt_charge(0) || LocalFree(sd) != NULL)
        receipt_retain_unknown("NAMED_SD_FREE", GetLastError());
    sd = NULL;
    if (server == INVALID_HANDLE_VALUE) { server = NULL; problem = error; return 0; }
    if (!named_receipt_charge(0)) { (void)role_close(&server); return 0; }
    *writer = CreateFileW(name, GENERIC_WRITE, 0, NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (*writer == INVALID_HANDLE_VALUE) { *writer = NULL; problem = GetLastError(); (void)role_close(&server); return 0; }
    if (!named_receipt_charge(0)) { (void)role_close(&server); return 0; }
    SetLastError(ERROR_SUCCESS);
    if (!ConnectNamedPipe(server, NULL) && GetLastError() != ERROR_PIPE_CONNECTED) {
        problem = GetLastError(); (void)role_close(&server); return 0;
    }
    if (!named_receipt_charge(0) || !DuplicateHandle(GetCurrentProcess(), server, GetCurrentProcess(),
            reader, FILE_GENERIC_READ, TRUE, 0) || !*reader)
        receipt_retain_unknown("NAMED_READ_COPY_OUTPUT", GetLastError());
    ++receipt_pipe_calls;
    if (!role_close(&server)) receipt_retain_unknown("NAMED_ORIGINAL_SERVER_CLOSE", problem);
    if (!named_receipt_charge(4) || !GetHandleInformation(*reader, &reader_flags) || reader_flags != HANDLE_FLAG_INHERIT ||
        !named_receipt_charge(4) || !GetHandleInformation(*writer, &writer_flags) || writer_flags != 0) {
        if (!problem) problem = GetLastError() ? GetLastError() : ERROR_INVALID_DATA; return 0;
    }
    if (!named_receipt_charge(sizeof(observed_sd.bytes)) ||
        !GetKernelObjectSecurity(*reader, OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
                                observed_sd.bytes, sizeof(observed_sd.bytes), &used) || used < 20 || used > sizeof(observed_sd.bytes)) {
        if (!problem) problem = GetLastError(); return 0;
    }
    if (!named_receipt_charge(0) || !GetSecurityDescriptorControl(observed_sd.bytes, &control, &revision) ||
        !(control & SE_DACL_PROTECTED) || !named_receipt_charge(0) ||
        !GetSecurityDescriptorOwner(observed_sd.bytes, &owner, &defaulted) || !owner ||
        !named_receipt_charge(0) || !EqualSid(owner, admin_sid)) {
        if (!problem) problem = ERROR_INVALID_OWNER; return 0;
    }
    if (!named_receipt_charge(sizeof(privileges.bytes)) || !AccessCheck(observed_sd.bytes, ordinary_token, MAXIMUM_ALLOWED,
            &mapping, (PPRIVILEGE_SET)privileges.bytes, &privilege_size, &granted, &allowed) ||
        !allowed || granted != FILE_GENERIC_READ) {
        if (!problem) problem = ERROR_ACCESS_DENIED; return 0;
    }
    return 1;
}
'''
role=(OLD/'role_spawn.h').read_text()
needle='static int run_role(unsigned index) {'
assert role.count(needle)==1;role=role.replace(needle,helper+'\n'+needle,1)
old_pipe='''    if (!charge(0)) goto done;
    if (!CreatePipe(&null_in, &receipt_w, &sa, 8192))
        receipt_retain_unknown("PIPE_CREATE_OUTPUT_SLOTS", GetLastError());
    if (!charge(0) || !SetHandleInformation(receipt_w, HANDLE_FLAG_INHERIT, 0)) {
        if (!problem) problem = GetLastError();
        goto done;
    }'''
assert role.count(old_pipe)==1
role=role.replace(old_pipe,'    if (!create_named_receipt(index, &null_in, &receipt_w)) goto done;',1)
old_schema='r56-nonformal-guard-receipt/1';assert role.count(old_schema)==1
role=role.replace(old_schema,'r56-nonformal-guard-receipt/2')
old_format='''        "\\\"created\\\":\\\"%llu\\\",\\\"plan_sha256\\\":\\\"%s\\\",\\\"records\\\":%s}",
        ROLE_NAMES[index], (unsigned long)process.dwProcessId, filetime_value(&created), RECEIPT_PLAN_SHA, RECEIPT_RECORDS);'''
new_format='''        "\\\"created\\\":\\\"%llu\\\",\\\"issuer_created\\\":\\\"%llu\\\",\\\"plan_sha256\\\":\\\"%s\\\",\\\"records\\\":%s}",
        ROLE_NAMES[index], (unsigned long)process.dwProcessId, filetime_value(&created), receipt_issuer_created, RECEIPT_PLAN_SHA, RECEIPT_RECORDS);'''
assert role.count(old_format)==1;role=role.replace(old_format,new_format,1)
guard=(OLD/'guard_fixture.c').read_text()
needle='    if (!prepare_ordinary_token()) { ok = 0; goto cleanup; }'
assert guard.count(needle)==1
guard=guard.replace(needle,needle+'\n    if (!receipt_prepare_identity()) { stage = "RECEIPT_ISSUER_IDENTITY"; ok = 0; goto cleanup; }',1)
needle='''           "\\\"formal_native_starts\\\":0,\\\"target_launches\\\":0}\\n",'''
assert guard.count(needle)==1
guard=guard.replace(needle,'''           "\\\"receipt_pipe_calls\\\":%llu,\\\"receipt_pipe_read_requests\\\":%llu,"
           "\\\"formal_native_starts\\\":0,\\\"target_launches\\\":0}\\n",''',1)
needle='           role_process_starts, role_results, role_emit_bytes, role_poll_calls);'
assert guard.count(needle)==1
guard=guard.replace(needle,'           role_process_starts, role_results, role_emit_bytes, role_poll_calls, receipt_pipe_calls, receipt_pipe_read_requests);',1)
commands=[]
for name in ('ROOT','H','L','W'):
    cmd=subprocess.list2cmdline([r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe','-I','-S','-B','-u','-X','utf8','-c',payload,name])
    assert len(cmd)+20*21<32000
    commands.append(cmd)
header='static const WCHAR *ROLE_NAMES[4] = {L"ROOT",L"H",L"L",L"W"};\nstatic const WCHAR *ROLE_COMMANDS[4] = {\n'
header+=',\n'.join('L'+json.dumps(c,ensure_ascii=True).replace('?',r'\077') for c in commands)+'\n};\n'
D.mkdir()
files={"guard_fixture.c":guard.encode(),"role_spawn.h":role.encode(),"commands.h":header.encode(),
       "source_plan.h":(OLD/'source_plan.h').read_bytes(),"receipt_plan.h":(OLD/'receipt_plan.h').read_bytes(),
       "held_rows.json":(OLD/'held_rows.json').read_bytes(),"receiver_payload.py.txt":payload.encode(),
       "receipt_parser.py.txt":(prefix+parser).encode()}
items=[]
for name,data in files.items():
    with (D/name).open('xb') as f:f.write(data)
    items.append({'name':name,'path':str(D/name),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
record={'schema':'r56-named-receipt-issuer-stage/1','state':'STAGED_NOT_BUILT','items':items,
 'source_rows':109,'receipt_records':16,'receipt_record_digest':record_sha,'source_plan_sha256':PLAN_SHA,
 'wire_schema':'r56-nonformal-guard-receipt/2','wire_frame_cap':4096,'issuer_pid_origin':'GetNamedPipeClientProcessId on inherited narrowed CreateNamedPipe server',
 'receiver_access':0x120089,'sender_pipe_creation':'inbound server; local-only first instance; protected admin/system DACL; ordinary GR',
 'writer_kind':'same guard process bounded thread','full_hash_loops_unchanged':True,
 'diagnostic_roles':'metadata receipt only; historical W workload and formal role main are not invoked',
 'guard_source_profile':'PENDING_PROTECTED_PUBLICATION_AND_INDEPENDENT_READBACK','formal_authority':False,
 'formal_native_starts':0,'formal_quota_remaining':1,'compiled_issuer_sha256':None,'protected_identity':None,
 'new_research_mechanism':False,'whole_R1_R8':'UNKNOWN'}
with (D/'stage_actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps({'state':record['state'],'files':len(items),'receiver_bytes':len(payload.encode()),'max_command_chars':max(map(len,commands)),
 'record_digest':record_sha,'formal_native_starts':0}))
