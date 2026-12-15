"""Stage a nonformal inherited-pipe observation, with formal admission closed."""
import ast
import base64
import ctypes
import hashlib
import json
import pathlib
import re
import subprocess
import zlib

ROOT = pathlib.Path(__file__).resolve().parent
OLD = ROOT / "R56_NATIVE_GUARD_V19_POST_WORKLOAD_IMAGES_V1"
NEW = ROOT / "R56_NATIVE_GUARD_V19_GUARDED_BOUNDED_WRITE_V1"
OUTPUT = ROOT / "R56_W_V19_GUARDED_BOUNDED_T02_T12_V1"
assert not NEW.exists() and not OUTPUT.exists()


def once(text, before, after):
    assert text.count(before) == 1, (before[:100], text.count(before))
    return text.replace(before, after, 1)


held = json.loads((OLD / "held_rows.json").read_bytes())
candidate = json.loads((ROOT / "R56_V19_OBSERVED_EIGHT_REFERENCE_CANDIDATE_V1.json").read_bytes())
indices = {row["path"].casefold(): i for i, row in enumerate(held)}
records = []
for item in candidate["items"]:
    index = indices[item["path"].casefold()]
    row = held[index]
    assert row["path"] == item["path"] and row["bytes"] == item["bytes"]
    assert row["sha256"] == item["sha256"] and row["identity"] == item["observed_guard_identity"]
    records.append({"index": index, "path": row["path"], "bytes": row["bytes"],
                    "sha256": row["sha256"], "identity": row["identity"]})
assert len(records) == 8 and len({r["index"] for r in records}) == 8
records_json = json.dumps(records, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
records_sha = hashlib.sha256(records_json.encode()).hexdigest()
plan_sha = hashlib.sha256((OLD / "source_plan.h").read_bytes()).hexdigest()


def byte_array(value):
    return "{" + ",".join("0x" + value[i:i + 2] for i in range(0, len(value), 2)) + "}"


header = '''/* Nonformal diagnostic receipt; not a formal issuer or authorization. */
typedef struct { unsigned index; ULONGLONG size, volume; BYTE id[16], sha[32]; const WCHAR *path; } receipt_expected;
static const receipt_expected RECEIPT_EXPECTED[8] = {
'''
for row in records:
    header += " {%d,%dULL,0x%sULL,%s,%s,L%s},\n" % (
        row["index"], row["bytes"], row["identity"][:16], byte_array(row["identity"][16:]),
        byte_array(row["sha256"]), json.dumps(row["path"], ensure_ascii=True))
header += "};\nstatic const char RECEIPT_RECORDS[] = " + json.dumps(records_json) + ";\n"
header += 'static const char RECEIPT_PLAN_SHA[] = "' + plan_sha + '";\n'
header += '''static int receipt_plan_matches(void) {
    unsigned i;
    for (i = 0; i < 8; ++i) {
        const receipt_expected *e = &RECEIPT_EXPECTED[i];
        const source_row *s;
        if (e->index >= SOURCE_COUNT) return 0;
        s = &SOURCES[e->index];
        if (s->size != e->size || s->volume != e->volume || wcscmp(s->path, e->path) ||
            memcmp(s->file_id, e->id, 16) || memcmp(s->sha256, e->sha, 32)) return 0;
    }
    return 1;
}
'''

guard = (OLD / "guard_fixture.c").read_text(encoding="utf-8")
guard = once(guard, '#include "source_plan.h"', '#include "source_plan.h"\n#include "receipt_plan.h"')
spawn = (OLD / "role_spawn.h").read_text(encoding="utf-8")
spawn = once(spawn, 'err_w = NULL, null_in = NULL;', 'err_w = NULL, null_in = NULL, receipt_w = NULL;')
spawn = once(spawn, 'DWORD image_width = 1024, out_len = 0, err_len = 0, exit_code = STILL_ACTIVE;',
             'DWORD image_width = 1024, out_len = 0, err_len = 0, exit_code = STILL_ACTIVE;\n    char receipt[8192]; int receipt_len; DWORD receipt_written = 0;')
spawn = once(spawn, '''    if (!charge(0)) goto done;
    null_in = CreateFileW(L"NUL", GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, &sa, OPEN_EXISTING, 0, NULL);
    if (null_in == INVALID_HANDLE_VALUE) { null_in = NULL; problem = GetLastError(); goto done; }''', '''    if (!receipt_plan_matches()) { problem = ERROR_INVALID_DATA; goto done; }
    if (!charge(0) || !CreatePipe(&null_in, &receipt_w, &sa, 8192) ||
        !charge(0) || !SetHandleInformation(receipt_w, HANDLE_FLAG_INHERIT, 0)) {
        if (!problem) problem = GetLastError();
        goto done;
    }''')
spawn = once(spawn, '''    for (i = 0; i < section_count; ++i) if (!role_close(&duplicates[i])) { closed = 0; goto done; }
    if (!role_close(&out_w) || !role_close(&err_w) || !role_close(&null_in)) { closed = 0; goto done; }
    stage = "ROLE_RESUME";''', '''    for (i = 0; i < section_count; ++i) if (!role_close(&duplicates[i])) { closed = 0; goto done; }
    if (!role_close(&out_w) || !role_close(&err_w)) { closed = 0; goto done; }
    stage = "NONFORMAL_RECEIPT_WRITE";
    receipt_len = snprintf(receipt, sizeof(receipt),
        "{\\\"schema\\\":\\\"r56-nonformal-guard-receipt/1\\\",\\\"role\\\":\\\"%ls\\\",\\\"pid\\\":%lu,"
        "\\\"created\\\":\\\"%llu\\\",\\\"plan_sha256\\\":\\\"%s\\\",\\\"records\\\":%s}",
        ROLE_NAMES[index], (unsigned long)process.dwProcessId, filetime_value(&created), RECEIPT_PLAN_SHA, RECEIPT_RECORDS);
    if (receipt_len <= 0 || receipt_len > 4096 || !charge(0) ||
        !WriteFile(receipt_w, receipt, (DWORD)receipt_len, &receipt_written, NULL) || receipt_written != (DWORD)receipt_len) {
        if (!problem) problem = GetLastError() ? GetLastError() : ERROR_INVALID_DATA;
        goto done;
    }
    if (!role_close(&receipt_w) || !role_close(&null_in)) { closed = 0; goto done; }
    printf("{\\\"phase\\\":\\\"RECEIPT_SENT\\\",\\\"role\\\":\\\"%ls\\\",\\\"pid\\\":%lu,\\\"created\\\":\\\"%llu\\\",\\\"bytes\\\":%lu}\\n",
           ROLE_NAMES[index], (unsigned long)process.dwProcessId, filetime_value(&created), (unsigned long)receipt_written);
    if (fflush(stdout) != 0) { problem = ERROR_WRITE_FAULT; goto done; }
    stage = "ROLE_RESUME";''')
spawn = once(spawn, 'if (!role_close(&out_w) || !role_close(&err_w) || !role_close(&null_in)) closed = 0;',
             'if (!role_close(&out_w) || !role_close(&err_w) || !role_close(&null_in) || !role_close(&receipt_w)) closed = 0;')

thread_helper = '''
typedef struct {
    HANDLE pipe;
    const char *data;
    DWORD length, written, error;
    BOOL ok;
} receipt_write_context;

static DWORD WINAPI receipt_writer_main(LPVOID value) {
    receipt_write_context *context = (receipt_write_context *)value;
    SetLastError(ERROR_SUCCESS);
    context->ok = WriteFile(context->pipe, context->data, context->length, &context->written, NULL);
    context->error = context->ok ? ERROR_SUCCESS : GetLastError();
    return 0;
}

static void receipt_retain_unknown(const char *reason, DWORD error) {
    printf("{\\\"phase\\\":\\\"RECEIPT_UNKNOWN_RETAINED\\\",\\\"reason\\\":\\\"%s\\\",\\\"error\\\":%lu}\\n",
           reason, (unsigned long)error);
    fflush(stdout);
    for (;;) Sleep(30000);
}

static int receipt_bounded_write(HANDLE pipe, const char *data, DWORD length, DWORD *written) {
    receipt_write_context context;
    HANDLE thread;
    DWORD wait = WAIT_FAILED, thread_exit = STILL_ACTIVE;
    memset(&context, 0, sizeof(context));
    context.pipe = pipe; context.data = data; context.length = length;
    /* Reserve the synchronous write and thread creation before dispatch. */
    if (!charge(0) || !charge(0)) return 0;
    thread = CreateThread(NULL, 0, receipt_writer_main, &context, 0, NULL);
    if (!thread) { problem = GetLastError(); return 0; }
    if (charge(0)) wait = WaitForSingleObject(thread, 1500);
    if (wait != WAIT_OBJECT_0) {
        if (!charge_close()) receipt_retain_unknown("CANCEL_BUDGET", problem);
        (void)CancelSynchronousIo(thread);
        if (!charge_close()) receipt_retain_unknown("WAIT_BUDGET", problem);
        wait = WaitForSingleObject(thread, 2000);
        if (wait != WAIT_OBJECT_0) receipt_retain_unknown("WRITER_TERMINAL", wait);
        if (!role_close(&thread)) receipt_retain_unknown("WRITER_CLOSE", problem);
        problem = ERROR_TIMEOUT;
        return 0;
    }
    if (!charge(4) || !GetExitCodeThread(thread, &thread_exit) || thread_exit == STILL_ACTIVE)
        receipt_retain_unknown("WRITER_EXIT", GetLastError());
    if (!role_close(&thread)) receipt_retain_unknown("WRITER_CLOSE", problem);
    if (thread_exit != 0 || !context.ok || context.written != length) {
        problem = context.error ? context.error : ERROR_INVALID_DATA;
        return 0;
    }
    *written = context.written;
    printf("{\\\"phase\\\":\\\"RECEIPT_WRITER_TERMINAL\\\",\\\"bytes\\\":%lu}\\n", (unsigned long)*written);
    if (fflush(stdout) != 0) { problem = ERROR_WRITE_FAULT; return 0; }
    return 1;
}

'''
spawn = once(spawn, 'static int run_role(unsigned index) {', thread_helper + 'static int run_role(unsigned index) {')
spawn = once(spawn, '''    if (!charge(0) || !CreatePipe(&null_in, &receipt_w, &sa, 8192) ||
        !charge(0) || !SetHandleInformation(receipt_w, HANDLE_FLAG_INHERIT, 0)) {
        if (!problem) problem = GetLastError();
        goto done;
    }''', '''    if (!charge(0)) goto done;
    if (!CreatePipe(&null_in, &receipt_w, &sa, 8192))
        receipt_retain_unknown("PIPE_CREATE_OUTPUT_SLOTS", GetLastError());
    if (!charge(0) || !SetHandleInformation(receipt_w, HANDLE_FLAG_INHERIT, 0)) {
        if (!problem) problem = GetLastError();
        goto done;
    }''')
spawn = once(spawn, '''if (receipt_len <= 0 || receipt_len > 4096 || !charge(0) ||
        !WriteFile(receipt_w, receipt, (DWORD)receipt_len, &receipt_written, NULL) || receipt_written != (DWORD)receipt_len)''',
             '''if (receipt_len <= 0 || receipt_len > 4096 ||
        !receipt_bounded_write(receipt_w, receipt, (DWORD)receipt_len, &receipt_written) || receipt_written != (DWORD)receipt_len)''')

receiver = '''
def verify_nonformal_receipt(raw, expected_role, expected_pid, expected_created):
    if type(raw) is not bytes or not 0 < len(raw) <= 4096:
        raise ValueError("RECEIPT_LENGTH")
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("RECEIPT_DUPLICATE_KEY")
            result[key] = value
        return result
    item = json.loads(raw, object_pairs_hook=unique_pairs)
    if type(item) is not dict or set(item) != {"schema", "role", "pid", "created", "plan_sha256", "records"}:
        raise ValueError("RECEIPT_SHAPE")
    if item["schema"] != "r56-nonformal-guard-receipt/1" or item["role"] != expected_role or type(item["pid"]) is not int or item["pid"] != expected_pid:
        raise ValueError("RECEIPT_ROLE_OR_PID")
    if type(item["created"]) is not str or len(item["created"]) > 20 or not item["created"].isdigit() or not 0 < int(item["created"]) < (1 << 64) or item["created"] != expected_created:
        raise ValueError("RECEIPT_BIRTH")
    if item["plan_sha256"] != "PLAN_SHA_PLACEHOLDER" or type(item["records"]) is not list or len(item["records"]) != 8:
        raise ValueError("RECEIPT_PLAN")
    body = json.dumps(item["records"], ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("ascii")
    if _sha2.sha256(body).hexdigest() != "RECORD_SHA_PLACEHOLDER":
        raise ValueError("RECEIPT_RECORDS")
    return item

wire = sys.stdin.buffer.read(4097)
'''.replace("PLAN_SHA_PLACEHOLDER", plan_sha).replace("RECORD_SHA_PLACEHOLDER", records_sha)

identity_gate = '''
def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    saved = frame.snapshot()
    frame.ack()
    return saved

current = call(11)["raw_return"]
observed_pid = call(12, current)["raw_return"]
assert observed_pid == os.getpid()
birth_buffer, exit_buffer, kernel_buffer, user_buffer = (bytearray(8) for _ in range(4))
birth_result = call(13, current, birth_buffer, exit_buffer, kernel_buffer, user_buffer)
assert birth_result["raw_return"] == 1 and int.from_bytes(exit_buffer, "little") == 0
observed_birth = str(int.from_bytes(birth_buffer, "little"))
receipt = verify_nonformal_receipt(wire, role, observed_pid, observed_birth)
print(json.dumps({"phase": "NONFORMAL_RECEIPT", "role": role, "pid": receipt["pid"],
                  "created": receipt["created"], "bytes": len(wire), "plan_sha256": receipt["plan_sha256"],
                  "records_sha256": "RECORD_SHA_PLACEHOLDER", "raw_hex": wire.hex(),
                  "raw_sha256": _sha2.sha256(wire).hexdigest(), "formal_authority": False,
                  "birth_verified_before_workload": True}), flush=True)
'''.replace("RECORD_SHA_PLACEHOLDER", records_sha)

payloads = []
for name in ("child_payload.py.txt", "w_batch_payload.py.txt"):
    source = (OLD / name).read_text(encoding="utf-8")
    source = once(source, 'role = sys.argv[1]\n', 'role = sys.argv[1]\n' + receiver)
    source = once(source, 'wire = b""\nsections = manifest["sections"]', 'sections = manifest["sections"]')
    source = once(source, '''def call(op, *args):
    frame = abi.Frame()
    abi.invoke(frame, op, args)
    saved = frame.snapshot()
    frame.ack()
    return saved

''', '')
    source = once(source, 'current = call(11)["raw_return"]\nmodules, needed = bytearray(4096), bytearray(4)',
                  'modules, needed = bytearray(4096), bytearray(4)')
    source = once(source, 'assert Path(abi.__file__).parent == root\n',
                  'assert Path(abi.__file__).parent == root\n' + identity_gate)
    if name.startswith("w_"):
        source = once(source, str(ROOT / "R56_W_V19_POST_WORKLOAD_T02_T12_LOCAL_V1").replace("\\", "\\\\"),
                      str(OUTPUT).replace("\\", "\\\\"))
    source = once(source, '"module_source_coverage": coverage, "ctypes_loaded": False, "formal_native_starts": 0,',
                  '"module_source_coverage": coverage, "nonformal_receipt": {"pid": receipt["pid"], "created": receipt["created"], "bytes": len(wire), "records_sha256": "' + records_sha + '", "formal_authority": False, "birth_verified_before_workload": True, "identity_calls": 2, "identity_buffer_bytes": 32}, "ctypes_loaded": False, "formal_native_starts": 0,')
    ast.parse(source)
    payloads.append(source)

commands_source = (OLD / "commands.h").read_text(encoding="utf-8")
literals = re.findall(r'^\s*L("(?:[^"\\]|\\.)*")\s*,?\s*$', commands_source, re.M)
assert len(literals) == 4
shell, kernel = ctypes.WinDLL("shell32"), ctypes.WinDLL("kernel32")
shell.CommandLineToArgvW.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_int)]
shell.CommandLineToArgvW.restype = ctypes.POINTER(ctypes.c_wchar_p)
kernel.LocalFree.argtypes = [ctypes.c_void_p]
commands = []
for literal, role in zip(literals, ("ROOT", "H", "L", "W")):
    n = ctypes.c_int()
    pointer = shell.CommandLineToArgvW(ast.literal_eval(literal), ctypes.byref(n))
    assert pointer
    args = [pointer[i] for i in range(n.value)]
    kernel.LocalFree(pointer)
    assert args[-1] == role
    if role == "W":
        packed = base64.b85encode(zlib.compress(payloads[1].encode("utf-8"), 9)).decode("ascii")
        assert zlib.decompress(base64.b85decode(packed)).decode("utf-8") == payloads[1]
        payload = "exec(__import__('zlib').decompress(__import__('base64').b85decode(" + repr(packed) + ")).decode('utf-8'))"
    else:
        payload = payloads[0]
    args[args.index("-c") + 1] = payload
    command = subprocess.list2cmdline(args)
    assert len(command) + (19 if role == "W" else 17) * 21 < 32000
    commands.append(command)
command_header = '/* Nonformal guarded receipt control. */\nstatic const WCHAR *ROLE_NAMES[4] = {L"ROOT",L"H",L"L",L"W"};\nstatic const WCHAR *ROLE_COMMANDS[4] = {\n'
command_header += ",\n".join("    L" + json.dumps(command, ensure_ascii=False).replace("?", r"\077") for command in commands) + "\n};\n"

NEW.mkdir()
OUTPUT.mkdir()
for name, data in (("guard_fixture.c", guard.encode()), ("role_spawn.h", spawn.encode()),
                   ("receipt_plan.h", header.encode()), ("child_payload.py.txt", payloads[0].encode()),
                   ("w_batch_payload.py.txt", payloads[1].encode()), ("commands.h", command_header.encode()),
                   ("source_plan.h", (OLD / "source_plan.h").read_bytes()), ("held_rows.json", (OLD / "held_rows.json").read_bytes())):
    with (NEW / name).open("xb") as stream:
        stream.write(data)
metadata = {"schema": "r56-guarded-receipt-stage/1", "state": "SOURCE_STAGED_NOT_BUILT",
            "selected_records": records, "records_sha256": records_sha, "source_plan_sha256": plan_sha,
            "preparation": "bounded receipt writer uses a separate thread, cancellation and confirmed termination; uncertain slots and termination retain the guard",
            "wrapper_scope": "W imports zlib and base64 before the payload audit hook; startup and buffer costs remain separate",
            "formal_authority": False, "formal_native_starts": 0, "prior_unknown_retried": False,
            "input_files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in NEW.iterdir()}}
with (NEW / "stage_actual.json").open("x", encoding="utf-8") as stream:
    json.dump(metadata, stream, indent=2, ensure_ascii=True)
    stream.write("\n")
print(json.dumps({"state": metadata["state"], "records_sha256": records_sha, "roles": 4}))
