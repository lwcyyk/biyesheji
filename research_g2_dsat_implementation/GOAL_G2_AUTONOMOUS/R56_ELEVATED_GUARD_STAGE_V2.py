"""Stage a protected-token diagnostic successor; no formal authority is granted."""
import ast
import base64
import ctypes
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zlib

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "R56_NATIVE_GUARD_V19_GUARDED_BOUNDED_WRITE_V1"
NEW = ROOT / "R56_NATIVE_GUARD_V19_ELEVATED_CANDIDATE_V2"
OUTPUT = ROOT / "R56_W_V19_ELEVATED_CANDIDATE_T02_T12_V2"
assert not NEW.exists() and not OUTPUT.exists()
locked = json.loads((ROOT / "R56_RECEIPT_BOUNDED_WRITER_LEDGER_V1.json").read_bytes())
for name in ("guard_fixture.c", "role_spawn.h", "receipt_plan.h", "commands.h", "source_plan.h",
             "held_rows.json", "child_payload.py.txt", "w_batch_payload.py.txt"):
    path = OLD / name
    expected = next(row for row in locked["items"] if row["path"].casefold() == str(path).casefold())
    data = path.read_bytes()
    assert len(data) == expected["bytes"] and hashlib.sha256(data).hexdigest() == expected["sha256"]


def once(text, before, after):
    assert text.count(before) == 1, (before[:100], text.count(before))
    return text.replace(before, after, 1)


guard = (OLD / "guard_fixture.c").read_text(encoding="utf-8")
guard = once(guard, 'static HANDLE primary_token, ordinary_token;',
             'static HANDLE primary_token, ordinary_token, linked_primary;\nstatic unsigned linked_validated, linked_closed, linked_type_value, linked_level_value;\nstatic const char *token_stage = "INITIAL";')
start = guard.index('static int prepare_ordinary_token(void) {')
end = guard.index('static int charge_close(void) {', start)
replacement = r'''/* A failed token-producing call has uncertain ownership; keep this process alive. */
static void token_retain_unknown(const char *reason, DWORD error) {
    printf("{\"phase\":\"TOKEN_UNKNOWN_RETAINED\",\"reason\":\"%s\",\"error\":%lu}\n",
           reason, (unsigned long)error);
    fflush(stdout);
    for (;;) Sleep(30000);
}

static int prepare_ordinary_token(void) {
    union { BYTE data[1024]; TOKEN_USER alignment; } token_user, linked_user;
    TOKEN_ELEVATION elevation;
    TOKEN_TYPE type;
    SECURITY_IMPERSONATION_LEVEL linked_level;
    TOKEN_LINKED_TOKEN linked;
    HANDLE thread_token = NULL;
    BOOL is_admin = FALSE;
    DWORD length = 0, appcontainer = 0;
    memset(&linked, 0, sizeof(linked));
    ++security_calls;
    if (!ConvertStringSidToSidW(L"S-1-5-32-544", &admin_sid)) { problem = GetLastError(); return 0; }
    ++security_calls;
    if (!ConvertStringSidToSidW(L"S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464", &installer_sid)) {
        problem = GetLastError(); return 0;
    }
    ++security_calls;
    if (!ConvertStringSidToSidW(L"S-1-5-21-3999791725-3004789629-844009965-1001", &user_sid)) {
        problem = GetLastError(); return 0;
    }
    ++security_calls;
    if (!OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY | TOKEN_DUPLICATE, &primary_token)) { problem = GetLastError(); return 0; }
    ++security_calls;
    if (!GetTokenInformation(primary_token, TokenUser, token_user.data, sizeof(token_user.data), &length)) { problem = GetLastError(); return 0; }
    ++security_calls;
    if (!EqualSid(((TOKEN_USER *)token_user.data)->User.Sid, user_sid)) { problem = ERROR_INVALID_SID; return 0; }
    ++security_calls;
    if (!GetTokenInformation(primary_token, TokenElevation, &elevation, sizeof(elevation), &length) || !elevation.TokenIsElevated) {
        problem = ERROR_ACCESS_DENIED; return 0;
    }
    ++security_calls;
    if (!GetTokenInformation(primary_token, TokenType, &type, sizeof(type), &length) || type != TokenPrimary) {
        problem = ERROR_ACCESS_DENIED; return 0;
    }
    ++security_calls;
    if (!GetTokenInformation(primary_token, TokenIsAppContainer, &appcontainer, sizeof(appcontainer), &length) || appcontainer) {
        problem = ERROR_ACCESS_DENIED; return 0;
    }
    ++security_calls;
    SetLastError(ERROR_SUCCESS);
    if (OpenThreadToken(GetCurrentThread(), TOKEN_QUERY, TRUE, &thread_token)) {
        if (!CloseHandle(thread_token)) token_retain_unknown("THREAD_TOKEN_CLOSE", GetLastError());
        problem = ERROR_ACCESS_DENIED; return 0;
    }
    if (GetLastError() != ERROR_NO_TOKEN) { problem = GetLastError(); return 0; }
    ++security_calls;
    if (!CheckTokenMembership(NULL, admin_sid, &is_admin) || !is_admin) { problem = ERROR_ACCESS_DENIED; return 0; }
    token_stage = "LINKED_QUERY";
    ++security_calls;
    if (!GetTokenInformation(primary_token, TokenLinkedToken, &linked, sizeof(linked), &length))
        token_retain_unknown("LINKED_TOKEN_QUERY", GetLastError());
    linked_primary = linked.LinkedToken;
    if (length != sizeof(linked) || !linked_primary || linked_primary == INVALID_HANDLE_VALUE)
        token_retain_unknown("LINKED_TOKEN_SLOT", ERROR_INVALID_DATA);
    ++security_calls;
    if (!GetTokenInformation(linked_primary, TokenUser, linked_user.data, sizeof(linked_user.data), &length)) { problem = GetLastError(); return 0; }
    ++security_calls;
    if (!EqualSid(((TOKEN_USER *)linked_user.data)->User.Sid, user_sid)) { problem = ERROR_INVALID_SID; return 0; }
    ++security_calls;
    if (!GetTokenInformation(linked_primary, TokenElevation, &elevation, sizeof(elevation), &length) || elevation.TokenIsElevated) {
        problem = ERROR_ACCESS_DENIED; return 0;
    }
    token_stage = "LINKED_TYPE";
    ++security_calls;
    if (!GetTokenInformation(linked_primary, TokenType, &type, sizeof(type), &length)) { problem = GetLastError(); return 0; }
    linked_type_value = (unsigned)type;
    if (type == TokenImpersonation) {
        token_stage = "LINKED_IMPERSONATION_LEVEL";
        ++security_calls;
        if (!GetTokenInformation(linked_primary, TokenImpersonationLevel, &linked_level, sizeof(linked_level), &length)) {
            problem = GetLastError(); return 0;
        }
        linked_level_value = (unsigned)linked_level;
        if (linked_level != SecurityIdentification) { problem = ERROR_ACCESS_DENIED; return 0; }
    } else if (type != TokenPrimary) { problem = ERROR_ACCESS_DENIED; return 0; }
    ++security_calls;
    if (!GetTokenInformation(linked_primary, TokenIsAppContainer, &appcontainer, sizeof(appcontainer), &length) || appcontainer) {
        problem = ERROR_ACCESS_DENIED; return 0;
    }
    token_stage = "ORDINARY_DUPLICATE";
    ++security_calls;
    if (!DuplicateTokenEx(linked_primary, TOKEN_QUERY, NULL, SecurityIdentification, TokenImpersonation, &ordinary_token))
        token_retain_unknown("ORDINARY_TOKEN_DUPLICATE", GetLastError());
    linked_validated = 1;
    ++security_calls;
    if (!CloseHandle(linked_primary)) token_retain_unknown("LINKED_TOKEN_CLOSE", GetLastError());
    linked_primary = NULL;
    linked_closed = 1;
    token_stage = "READY";
    return 1;
}

'''
guard = guard[:start] + replacement + guard[end:]
guard = once(guard, '    if (ordinary_token) { ++security_calls;',
             '    if (linked_primary) { ++security_calls; if (!CloseHandle(linked_primary)) token_retain_unknown("LINKED_TOKEN_CLEANUP", GetLastError()); linked_primary = NULL; linked_closed = 1; }\n    if (ordinary_token) { ++security_calls;')
guard = once(guard, '        self_section_closed && self_same == 0 && self_negative == 0xC00000D4UL &&',
             '        self_section_closed && linked_validated && linked_closed && self_same == 0 && self_negative == 0xC00000D4UL &&')
guard = once(guard, '           "\\\"self_section_closed\\\":%u,\\\"self_same\\\":%lu,\\\"self_negative\\\":%lu,"',
             '           "\\\"linked_validated\\\":%u,\\\"linked_closed\\\":%u,\\\"self_section_closed\\\":%u,\\\"self_same\\\":%lu,\\\"self_negative\\\":%lu,"')
guard = once(guard, '           self_section_closed, (unsigned long)self_same, (unsigned long)self_negative,',
             '           linked_validated, linked_closed, self_section_closed, (unsigned long)self_same, (unsigned long)self_negative,')
guard = once(guard, '           "\\\"linked_validated\\\":%u,\\\"linked_closed\\\":%u,\\\"self_section_closed\\\":%u,\\\"self_same\\\":%lu,\\\"self_negative\\\":%lu,"',
             '           "\\\"token_stage\\\":\\\"%s\\\",\\\"linked_type\\\":%u,\\\"linked_level\\\":%u,\\\"linked_validated\\\":%u,\\\"linked_closed\\\":%u,\\\"self_section_closed\\\":%u,\\\"self_same\\\":%lu,\\\"self_negative\\\":%lu,"')
guard = once(guard, '           linked_validated, linked_closed, self_section_closed, (unsigned long)self_same, (unsigned long)self_negative,',
             '           token_stage, linked_type_value, linked_level_value, linked_validated, linked_closed, self_section_closed, (unsigned long)self_same, (unsigned long)self_negative,')

common = (OLD / "child_payload.py.txt").read_text(encoding="utf-8")
worker = (OLD / "w_batch_payload.py.txt").read_text(encoding="utf-8")
worker = once(worker, str(ROOT / "R56_W_V19_GUARDED_BOUNDED_T02_T12_V1").replace("\\", "\\\\"),
              str(OUTPUT).replace("\\", "\\\\"))
ast.parse(worker)
command_source = (OLD / "commands.h").read_text(encoding="utf-8")
literals = re.findall(r'^\s*L("(?:[^"\\]|\\.)*")\s*,?\s*$', command_source, re.M)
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
        packed = base64.b85encode(zlib.compress(worker.encode("utf-8"), 9)).decode("ascii")
        assert zlib.decompress(base64.b85decode(packed)).decode("utf-8") == worker
        payload = "exec(__import__('zlib').decompress(__import__('base64').b85decode(" + repr(packed) + ")).decode('utf-8'))"
    else:
        payload = common
    args[args.index("-c") + 1] = payload
    command = subprocess.list2cmdline(args)
    assert len(command) + (19 if role == "W" else 17) * 21 < 32000
    commands.append(command)
commands_header = '/* Nonformal elevated guard candidate; no formal admission. */\nstatic const WCHAR *ROLE_NAMES[4] = {L"ROOT",L"H",L"L",L"W"};\nstatic const WCHAR *ROLE_COMMANDS[4] = {\n'
commands_header += ",\n".join("    L" + json.dumps(c, ensure_ascii=False).replace("?", r"\077") for c in commands) + "\n};\n"

NEW.mkdir()
OUTPUT.mkdir()
for name, data in (("guard_fixture.c", guard.encode()), ("role_spawn.h", (OLD / "role_spawn.h").read_bytes()),
                   ("receipt_plan.h", (OLD / "receipt_plan.h").read_bytes()), ("source_plan.h", (OLD / "source_plan.h").read_bytes()),
                   ("held_rows.json", (OLD / "held_rows.json").read_bytes()), ("child_payload.py.txt", common.encode()),
                   ("w_batch_payload.py.txt", worker.encode()), ("commands.h", commands_header.encode())):
    with (NEW / name).open("xb") as stream:
        stream.write(data)
stage = {"schema": "r56-elevated-guard-candidate-stage/2", "state": "STAGED_NOT_BUILT",
         "linked_token_model": "full primary token -> linked ordinary primary or SecurityIdentification impersonation -> identification duplicate",
         "same_user_and_token_types_required": True, "ordinary_token_access_checks_preserved": True,
         "formal_authority": False, "formal_native_starts": 0, "prior_unknown_retried": False,
         "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in NEW.iterdir()}}
with (NEW / "stage_actual.json").open("x", encoding="utf-8") as stream:
    json.dump(stage, stream, indent=2, ensure_ascii=True)
    stream.write("\n")
print(json.dumps({"state": stage["state"], "formal_authority": False}))
