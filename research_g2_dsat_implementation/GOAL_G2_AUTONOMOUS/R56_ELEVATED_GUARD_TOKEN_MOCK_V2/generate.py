"""Extract the candidate token gate for deterministic Win32 test doubles."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "R56_NATIVE_GUARD_V19_ELEVATED_CANDIDATE_V2" / "guard_fixture.c"
text = SOURCE.read_text(encoding="utf-8")
helper = text[text.index("static void token_retain_unknown"):text.index("static int charge_close")]
assert "TokenLinkedToken" in helper and "CheckTokenMembership" in helper

prefix = r'''#define _WIN32_WINNT 0x0601
#include <windows.h>
#include <sddl.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>
#include <setjmp.h>
static HANDLE primary_token, ordinary_token, linked_primary;
static PSID admin_sid, installer_sid, user_sid;
static unsigned linked_validated, linked_closed, linked_type_value, linked_level_value;
static const char *token_stage = "INITIAL";
static unsigned long long security_calls;
static DWORD problem;
static int mode, linked_queries, duplicate_calls, close_calls;
static jmp_buf escape_point;
static BOOL fake_sid(LPCWSTR value, PSID *out) {
    if (wcscmp(value, L"S-1-5-32-544") == 0) *out = (PSID)(ULONG_PTR)0x101;
    else if (wcsstr(value, L"S-1-5-80-") == value) *out = (PSID)(ULONG_PTR)0x102;
    else *out = (PSID)(ULONG_PTR)0x103;
    return TRUE;
}
static HANDLE fake_current(void) { return (HANDLE)(ULONG_PTR)0x501; }
static BOOL fake_open_process(HANDLE p, DWORD access, PHANDLE out) {
    (void)p; (void)access; *out = (HANDLE)(ULONG_PTR)0x201; return TRUE;
}
static BOOL fake_info(HANDLE token, TOKEN_INFORMATION_CLASS kind, LPVOID out, DWORD size, PDWORD length) {
    (void)size;
    int linked = token == (HANDLE)(ULONG_PTR)0x202;
    if (kind == TokenUser) {
        if (mode == 16 && linked) { SetLastError(ERROR_ACCESS_DENIED); return FALSE; }
        ((TOKEN_USER *)out)->User.Sid = (PSID)(ULONG_PTR)((mode == 2 && !linked) || (mode == 6 && linked) ? 0x104 : 0x103);
        *length = sizeof(TOKEN_USER); return TRUE;
    }
    if (kind == TokenElevation) {
        ((TOKEN_ELEVATION *)out)->TokenIsElevated = linked ? (mode == 7) : (mode != 1);
        *length = sizeof(TOKEN_ELEVATION); return TRUE;
    }
    if (kind == TokenType) {
        *(TOKEN_TYPE *)out = (mode == 8 && linked) ? (TOKEN_TYPE)0 :
                             ((mode == 3 && !linked) || (linked && mode >= 17)) ? TokenImpersonation : TokenPrimary;
        *length = sizeof(TOKEN_TYPE); return TRUE;
    }
    if (kind == TokenImpersonationLevel) {
        if (mode == 19) { SetLastError(ERROR_ACCESS_DENIED); return FALSE; }
        *(SECURITY_IMPERSONATION_LEVEL *)out = mode == 18 ? SecurityImpersonation : SecurityIdentification;
        *length = sizeof(SECURITY_IMPERSONATION_LEVEL); return TRUE;
    }
    if (kind == TokenIsAppContainer) {
        *(DWORD *)out = ((mode == 4 && !linked) || (mode == 9 && linked)) ? 1 : 0;
        *length = sizeof(DWORD); return TRUE;
    }
    if (kind == TokenLinkedToken) {
        ++linked_queries;
        if (mode == 10) { SetLastError(ERROR_ACCESS_DENIED); return FALSE; }
        ((TOKEN_LINKED_TOKEN *)out)->LinkedToken = mode == 11 ? NULL : (HANDLE)(ULONG_PTR)0x202;
        *length = sizeof(TOKEN_LINKED_TOKEN); return TRUE;
    }
    SetLastError(ERROR_INVALID_PARAMETER); return FALSE;
}
static BOOL fake_equal(PSID a, PSID b) { return a == b; }
static BOOL fake_open_thread(HANDLE t, DWORD access, BOOL self, PHANDLE out) {
    (void)t; (void)access; (void)self;
    if (mode == 5) { *out = (HANDLE)(ULONG_PTR)0x203; return TRUE; }
    SetLastError(mode == 15 ? ERROR_ACCESS_DENIED : ERROR_NO_TOKEN); return FALSE;
}
static BOOL fake_membership(HANDLE t, PSID sid, PBOOL member) {
    (void)t; (void)sid; *member = mode != 14; return TRUE;
}
static BOOL fake_duplicate(HANDLE in, DWORD access, LPSECURITY_ATTRIBUTES attributes,
                           SECURITY_IMPERSONATION_LEVEL level, TOKEN_TYPE type, PHANDLE out) {
    (void)in; (void)access; (void)attributes; (void)level; (void)type; ++duplicate_calls;
    if (mode == 12) { SetLastError(ERROR_ACCESS_DENIED); return FALSE; }
    *out = (HANDLE)(ULONG_PTR)0x204; return TRUE;
}
static BOOL fake_close(HANDLE handle) {
    ++close_calls;
    if (mode == 13 && handle == (HANDLE)(ULONG_PTR)0x202) { SetLastError(ERROR_INVALID_HANDLE); return FALSE; }
    return TRUE;
}
static void fake_sleep(DWORD ms) { (void)ms; longjmp(escape_point, 1); }
#define ConvertStringSidToSidW fake_sid
#define GetCurrentProcess fake_current
#define GetCurrentThread fake_current
#define OpenProcessToken fake_open_process
#define GetTokenInformation fake_info
#define EqualSid fake_equal
#define OpenThreadToken fake_open_thread
#define CheckTokenMembership fake_membership
#define DuplicateTokenEx fake_duplicate
#define CloseHandle fake_close
#define Sleep fake_sleep
'''
suffix = r'''
int main(void) {
    volatile int ok, retained, passed = 0;
    for (mode = 0; mode <= 19; ++mode) {
        primary_token = ordinary_token = linked_primary = NULL;
        admin_sid = installer_sid = user_sid = NULL;
        linked_validated = linked_closed = linked_type_value = linked_level_value = 0;
        token_stage = "INITIAL";
        security_calls = problem = 0;
        linked_queries = duplicate_calls = close_calls = 0;
        ok = retained = 0;
        if (setjmp(escape_point) == 0) ok = prepare_ordinary_token();
        else retained = 1;
        switch (mode) {
          case 0: passed += ok && !retained && linked_queries == 1 && duplicate_calls == 1 &&
                            linked_validated == 1 && linked_closed == 1 && linked_primary == NULL && ordinary_token != NULL; break;
          case 1: case 2: case 3: case 4: case 5: case 14: case 15:
            passed += !ok && !retained && linked_queries == 0; break;
          case 6: case 7: case 8: case 9: case 16:
            passed += !ok && !retained && linked_queries == 1 && linked_primary != NULL && ordinary_token == NULL; break;
          case 10: case 11: case 12: case 13:
            passed += !ok && retained && linked_queries == 1; break;
          case 17: passed += ok && !retained && linked_type_value == TokenImpersonation &&
                             linked_level_value == SecurityIdentification && linked_validated == 1 && linked_closed == 1; break;
          case 18: case 19: passed += !ok && !retained && linked_queries == 1 && linked_primary != NULL; break;
        }
    }
    printf("{\"state\":\"%s\",\"cases\":20,\"passed\":%d}\n", passed == 20 ? "PASS" : "FAIL", (int)passed);
    return passed == 20 ? 0 : 1;
}
'''

target = HERE / "mock_control.c"
with target.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(prefix + "\n" + helper + "\n" + suffix)
with (HERE / "generation.json").open("x", encoding="utf-8") as stream:
    json.dump({"schema": "r56-elevated-guard-token-mock-generation/1",
               "candidate_source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
               "extracted_helper_sha256": hashlib.sha256(helper.encode()).hexdigest(),
               "mock_source_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
               "cases": 20, "formal_native_starts": 0}, stream, indent=2)
    stream.write("\n")
print("MOCK_SOURCE_STAGED")
