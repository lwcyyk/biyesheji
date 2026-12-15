/* Read-only prototype for an observed source set. No target is launched. */
#define UNICODE
#define _UNICODE
#define _WIN32_WINNT 0x0601
#include <windows.h>
#include <winternl.h>
#include <bcrypt.h>
#include <sddl.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
NTSYSAPI NTSTATUS NTAPI NtAreMappedFilesTheSame(PVOID, PVOID);

typedef struct {
    const WCHAR *path;
    ULONGLONG size;
    ULONGLONG volume;
    BYTE file_id[16];
    BYTE sha256[32];
} source_row;
#include "source_plan.h"
#include "receipt_plan.h"

typedef struct { ULONGLONG volume; BYTE id[16]; } file_id_info;
static HANDLE held[128];
static HANDLE sections[20];
static unsigned sections_opened, sections_closed;
static ULONGLONG fs_calls, read_requests, crypto_calls, clock_calls, security_calls;
static ULONGLONG descriptor_initial_requests, descriptor_final_requests;
static ULONGLONG access_initial_requests, access_fallback_requests;
static unsigned access_fallbacks;
static unsigned descriptor_probes;
static unsigned security_first, security_final;
static BYTE descriptor_hash[128][32];
static DWORD descriptor_length[128];
static HANDLE primary_token, ordinary_token, linked_primary;
static unsigned linked_validated, linked_closed, linked_type_value, linked_level_value;
static const char *token_stage = "INITIAL";
static PSID admin_sid, installer_sid, user_sid;
static HANDLE self_section;
static unsigned self_section_closed, self_close_attempted;
static DWORD self_same = 0xffffffffUL, self_negative = 0xffffffffUL;
static DWORD problem;
static unsigned problem_index;
static const char *stage = "INITIAL";
static ULONGLONG started;

static int charge(ULONGLONG bytes) {
    /* Keep 192 calls for 92 files, sections, tokens, child and pipe cleanup. */
    if (fs_calls >= 9808 || bytes > 33554432ULL - read_requests) {
        problem = ERROR_NOT_ENOUGH_QUOTA;
        return 0;
    }
    ++fs_calls;
    read_requests += bytes;
    return 1;
}

static int check_security(HANDLE file, unsigned index, int final, BCRYPT_ALG_HANDLE algorithm,
                          PUCHAR hash_object, DWORD object_size) {
    union { BYTE data[4096]; SECURITY_DESCRIPTOR alignment; } sd;
    BYTE digest[32];
    union { BYTE data[1024]; PRIVILEGE_SET alignment; } privileges;
    DWORD needed = 0, revision = 0, granted = 0, privilege_size = sizeof(PRIVILEGE_SET);
    SECURITY_DESCRIPTOR_CONTROL control;
    PSID owner = NULL;
    BOOL defaulted = FALSE, granted_status = FALSE;
    GENERIC_MAPPING mapping = { FILE_GENERIC_READ, FILE_GENERIC_WRITE, FILE_GENERIC_EXECUTE, FILE_ALL_ACCESS };
    BCRYPT_HASH_HANDLE hash = NULL;
    NTSTATUS status;
    unsigned needed_owner = EXPECTED_OWNER_KIND[index];
    PSID expected_owner = needed_owner == 1 ? admin_sid : needed_owner == 2 ? installer_sid : NULL;
    if (!expected_owner) { problem = ERROR_INVALID_OWNER; return 0; }
    {
        DWORD capacity = 0;
        if (!final) {
            DWORD required = 0;
            ++security_calls;
            if (!charge(0)) return 0;
            ++descriptor_probes;
            SetLastError(ERROR_SUCCESS);
            if (GetKernelObjectSecurity(file, OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION |
                                        DACL_SECURITY_INFORMATION, NULL, 0, &required)) {
                problem = ERROR_INVALID_DATA; return 0;
            }
            problem = GetLastError();
            if (problem != ERROR_INSUFFICIENT_BUFFER || required < 20 || required > sizeof(sd.data)) return 0;
            problem = 0;
            capacity = required;
        } else {
            capacity = descriptor_length[index];
            if (capacity < 20 || capacity > sizeof(sd.data)) { problem = ERROR_INVALID_SECURITY_DESCR; return 0; }
        }
        ++security_calls;
        if (!charge(capacity)) return 0;
        if (final) descriptor_final_requests += capacity;
        else descriptor_initial_requests += capacity;
        if (!GetKernelObjectSecurity(file, OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION |
                                     DACL_SECURITY_INFORMATION, (PSECURITY_DESCRIPTOR)sd.data,
                                     capacity, &needed)) {
            if (!problem) problem = GetLastError();
            return 0;
        }
        if (needed > capacity) { problem = ERROR_INVALID_SECURITY_DESCR; return 0; }
    }
    ++security_calls;
    if (needed < 20 || needed > sizeof(sd.data) || !IsValidSecurityDescriptor(sd.data)) {
        problem = ERROR_INVALID_SECURITY_DESCR; return 0;
    }
    ++security_calls;
    if (!GetSecurityDescriptorControl(sd.data, &control, &revision) || !(control & SE_DACL_PROTECTED)) {
        problem = ERROR_INVALID_SECURITY_DESCR; return 0;
    }
    ++security_calls;
    if (!GetSecurityDescriptorOwner(sd.data, &owner, &defaulted)) { problem = GetLastError(); return 0; }
    ++security_calls;
    if (!owner || !EqualSid(owner, expected_owner)) { problem = ERROR_INVALID_OWNER; return 0; }
    ++security_calls;
    if (!charge(privilege_size)) return 0;
    access_initial_requests += privilege_size;
    SetLastError(ERROR_SUCCESS);
    if (!AccessCheck(sd.data, ordinary_token, MAXIMUM_ALLOWED, &mapping,
                     (PPRIVILEGE_SET)&privileges, &privilege_size, &granted, &granted_status)) {
        DWORD error = GetLastError();
        if (error != ERROR_INSUFFICIENT_BUFFER || privilege_size <= sizeof(PRIVILEGE_SET) ||
            privilege_size > sizeof(privileges.data)) {
            problem = error ? error : ERROR_INVALID_DATA; return 0;
        }
        ++security_calls;
        if (!charge(privilege_size)) return 0;
        ++access_fallbacks;
        access_fallback_requests += privilege_size;
        granted = 0; granted_status = FALSE;
        SetLastError(ERROR_SUCCESS);
        if (!AccessCheck(sd.data, ordinary_token, MAXIMUM_ALLOWED, &mapping,
                         (PPRIVILEGE_SET)&privileges, &privilege_size, &granted, &granted_status)) {
            problem = GetLastError(); if (!problem) problem = ERROR_ACCESS_DENIED;
            return 0;
        }
    }
    if (!granted_status || (granted & 0xD0156) || granted != 0x1200a9) {
        problem = ERROR_ACCESS_DENIED; return 0;
    }
    ++crypto_calls; status = BCryptCreateHash(algorithm, &hash, hash_object, object_size, NULL, 0, 0);
    if (status < 0) { problem = (DWORD)status; return 0; }
    ++crypto_calls; status = BCryptHashData(hash, sd.data, needed, 0);
    if (status >= 0) { ++crypto_calls; status = BCryptFinishHash(hash, digest, sizeof(digest), 0); }
    ++crypto_calls;
    if (BCryptDestroyHash(hash) < 0 || status < 0) { problem = (DWORD)status; return 0; }
    if (!final) {
        descriptor_length[index] = needed;
        memcpy(descriptor_hash[index], digest, sizeof(digest));
        ++security_first;
    } else {
        if (descriptor_length[index] != needed || memcmp(descriptor_hash[index], digest, sizeof(digest))) {
            problem = ERROR_FILE_INVALID; return 0;
        }
        ++security_final;
    }
    return 1;
}

/* A failed token-producing call has uncertain ownership; keep this process alive. */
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

static int charge_close(void) {
    if (fs_calls >= 10000) { problem = ERROR_NOT_ENOUGH_QUOTA; return 0; }
    ++fs_calls;
    return 1;
}

static int inspect_self_section(void) {
    DWORD flags = 0, returned = 0, access = 0;
    BYTE basic[56];
    PVOID view = NULL, image = NULL;
    NTSTATUS status;
    if (!charge(sizeof(flags)) || !GetHandleInformation(self_section, &flags)) {
        if (!problem) problem = GetLastError();
        return 0;
    }
    if (!(flags & HANDLE_FLAG_INHERIT)) { problem = ERROR_INVALID_HANDLE; return 0; }
    if (!charge(sizeof(basic))) return 0;
    memset(basic, 0, sizeof(basic));
    status = NtQueryObject(self_section, ObjectBasicInformation, basic, sizeof(basic), &returned);
    memcpy(&access, basic + 4, sizeof(access));
    if (status != 0 || returned != sizeof(basic) || access != 4) { problem = ERROR_ACCESS_DENIED; return 0; }
    if (!charge(0) || !SetHandleInformation(self_section, HANDLE_FLAG_INHERIT, 0)) {
        if (!problem) problem = GetLastError();
        return 0;
    }
    if (!charge(0) || !(view = MapViewOfFile(self_section, FILE_MAP_READ, 0, 0, 0))) {
        if (!problem) problem = GetLastError();
        return 0;
    }
    if (!charge(0) || !(image = GetModuleHandleW(NULL))) {
        if (!problem) problem = GetLastError();
        if (charge_close()) UnmapViewOfFile(view);
        return 0;
    }
    if (!charge(0)) { if (charge_close()) UnmapViewOfFile(view); return 0; }
    self_same = (DWORD)NtAreMappedFilesTheSame(image, view);
    if (!charge(0) || !UnmapViewOfFile(view)) { if (!problem) problem = GetLastError(); return 0; }
    self_close_attempted = 1;
    if (!charge_close() || !CloseHandle(self_section)) { if (!problem) problem = GetLastError(); return 0; }
    self_section_closed = 1;
    if (self_same != 0) { problem = ERROR_FILE_INVALID; return 0; }
    return 1;
}

static int inspect_self_negative(HANDLE other_section) {
    PVOID view, image;
    if (!charge(0) || !(view = MapViewOfFile(other_section, FILE_MAP_READ, 0, 0, 0))) {
        if (!problem) problem = GetLastError();
        return 0;
    }
    if (!charge(0) || !(image = GetModuleHandleW(NULL))) {
        if (!problem) problem = GetLastError();
        if (charge_close()) UnmapViewOfFile(view);
        return 0;
    }
    if (!charge(0)) { if (charge_close()) UnmapViewOfFile(view); return 0; }
    self_negative = (DWORD)NtAreMappedFilesTheSame(image, view);
    if (!charge(0) || !UnmapViewOfFile(view)) { if (!problem) problem = GetLastError(); return 0; }
    if (self_negative != 0xC00000D4UL) { problem = ERROR_FILE_INVALID; return 0; }
    return 1;
}

static int deadline(void) {
    ++clock_calls;
    if (GetTickCount64() - started > 120000ULL) {
        problem = ERROR_TIMEOUT;
        return 0;
    }
    return 1;
}

static int metadata(HANDLE file, const source_row *expected) {
    file_id_info id;
    FILE_STANDARD_INFO standard;
    FILE_ATTRIBUTE_TAG_INFO tag;
    if (!charge(sizeof(id)) || !GetFileInformationByHandleEx(file, (FILE_INFO_BY_HANDLE_CLASS)18, &id, sizeof(id))) {
        if (!problem) problem = GetLastError();
        return 0;
    }
    if (!charge(sizeof(standard)) || !GetFileInformationByHandleEx(file, FileStandardInfo, &standard, sizeof(standard))) {
        if (!problem) problem = GetLastError();
        return 0;
    }
    if (!charge(sizeof(tag)) || !GetFileInformationByHandleEx(file, FileAttributeTagInfo, &tag, sizeof(tag))) {
        if (!problem) problem = GetLastError();
        return 0;
    }
    if (id.volume != expected->volume || memcmp(id.id, expected->file_id, 16) ||
        standard.EndOfFile.QuadPart < 0 || (ULONGLONG)standard.EndOfFile.QuadPart != expected->size ||
        standard.Directory || standard.DeletePending || (tag.FileAttributes & FILE_ATTRIBUTE_REPARSE_POINT)) {
        problem = ERROR_FILE_INVALID;
        return 0;
    }
    return 1;
}

#include "role_spawn.h"

int main(int argc, char **argv) {
    unsigned i, opened = 0, verified = 0, final_verified = 0, closed = 0;
    BYTE buffer[65536], digest[32];
    DWORD object_size = 0, property_size = 0, received = 0;
    BCRYPT_ALG_HANDLE algorithm = NULL;
    BCRYPT_HASH_HANDLE hash = NULL;
    PUCHAR hash_object = NULL;
    NTSTATUS status = 0;
    int ok = 1;
    char *end = NULL;
    unsigned long long raw_section;
    if (argc != 4 || strcmp(argv[1], "--fixture-only") != 0 || strcmp(argv[2], "--self-section") != 0 ||
        SOURCE_COUNT != 109 || argv[3][0] < '0' || argv[3][0] > '9') return 2;
    raw_section = strtoull(argv[3], &end, 10);
    if (!end || *end || !raw_section || raw_section >= (unsigned long long)UINTPTR_MAX) return 2;
    self_section = (HANDLE)(uintptr_t)raw_section;
    memset(held, 0, sizeof(held));
    started = GetTickCount64(); ++clock_calls;
    stage = "SELF_IMAGE";
    if (!inspect_self_section()) { ok = 0; goto cleanup; }
    stage = "ORDINARY_TOKEN";
    if (!prepare_ordinary_token()) { ok = 0; goto cleanup; }
    if (!receipt_prepare_identity()) { stage = "RECEIPT_ISSUER_IDENTITY"; ok = 0; goto cleanup; }
    ++crypto_calls; status = BCryptOpenAlgorithmProvider(&algorithm, BCRYPT_SHA256_ALGORITHM, NULL, 0);
    if (status < 0) { stage = "ALGORITHM"; problem = (DWORD)status; ok = 0; goto cleanup; }
    ++crypto_calls; status = BCryptGetProperty(algorithm, BCRYPT_OBJECT_LENGTH, (PUCHAR)&object_size, sizeof(object_size), &property_size, 0);
    if (status < 0 || property_size != sizeof(object_size) || !object_size || object_size > 1048576) {
        stage = "HASH_OBJECT_SIZE"; problem = (DWORD)status; ok = 0; goto cleanup;
    }
    hash_object = HeapAlloc(GetProcessHeap(), 0, object_size);
    if (!hash_object) { stage = "HASH_ALLOC"; problem = ERROR_OUTOFMEMORY; ok = 0; goto cleanup; }
    for (i = 0; i < SOURCE_COUNT; ++i) {
        ULONGLONG remaining = SOURCES[i].size;
        problem_index = i;
        if (!deadline()) { stage = "DEADLINE"; ok = 0; goto cleanup; }
        stage = "OPEN";
        if (!charge(0)) { ok = 0; goto cleanup; }
        held[i] = CreateFileW(SOURCES[i].path, GENERIC_READ | READ_CONTROL | FILE_READ_ATTRIBUTES,
                              FILE_SHARE_READ, NULL, OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT, NULL);
        if (held[i] == INVALID_HANDLE_VALUE) { held[i] = NULL; problem = GetLastError(); ok = 0; goto cleanup; }
        ++opened;
        stage = "INITIAL_METADATA";
        if (!metadata(held[i], &SOURCES[i])) { ok = 0; goto cleanup; }
        ++crypto_calls; status = BCryptCreateHash(algorithm, &hash, hash_object, object_size, NULL, 0, 0);
        if (status < 0) { stage = "CREATE_HASH"; problem = (DWORD)status; ok = 0; goto cleanup; }
        while (remaining) {
            DWORD request = remaining < sizeof(buffer) ? (DWORD)remaining : (DWORD)sizeof(buffer);
            stage = "READ";
            if (!charge(request)) { ok = 0; goto cleanup; }
            if (!ReadFile(held[i], buffer, request, &received, NULL) || received != request) {
                problem = GetLastError(); if (!problem) problem = ERROR_HANDLE_EOF; ok = 0; goto cleanup;
            }
            ++crypto_calls; status = BCryptHashData(hash, buffer, received, 0);
            if (status < 0) { stage = "HASH_DATA"; problem = (DWORD)status; ok = 0; goto cleanup; }
            remaining -= received;
        }
        stage = "EOF";
        if (!charge(1)) { ok = 0; goto cleanup; }
        if (!ReadFile(held[i], buffer, 1, &received, NULL) || received != 0) {
            problem = GetLastError(); if (!problem) problem = ERROR_FILE_INVALID; ok = 0; goto cleanup;
        }
        ++crypto_calls; status = BCryptFinishHash(hash, digest, sizeof(digest), 0);
        if (status < 0 || memcmp(digest, SOURCES[i].sha256, sizeof(digest))) {
            stage = "HASH_MISMATCH"; problem = status < 0 ? (DWORD)status : ERROR_CRC; ok = 0; goto cleanup;
        }
        ++crypto_calls; status = BCryptDestroyHash(hash); hash = NULL;
        if (status < 0) { stage = "HASH_CLOSE"; problem = (DWORD)status; ok = 0; goto cleanup; }
        stage = "INITIAL_SECURITY";
        if (!check_security(held[i], i, 0, algorithm, hash_object, object_size)) { ok = 0; goto cleanup; }
        ++verified;
    }
    /* Read-only sections stay owned by this guard through all child exits. */
    for (i = 0; i < 20; ++i) {
        problem_index = i; stage = "SECTION_CREATE";
        if (!charge(0)) { ok = 0; goto cleanup; }
        sections[i] = CreateFileMappingW(held[i], NULL, PAGE_READONLY, 0, 0, NULL);
        if (!sections[i]) { problem = GetLastError(); ok = 0; goto cleanup; }
        ++sections_opened;
    }
    stage = "SELF_NEGATIVE";
    if (!inspect_self_negative(sections[0])) { ok = 0; goto cleanup; }
    printf("{\"phase\":\"GUARDS_HELD\",\"verified\":%u,\"sections\":[", verified);
    for (i = 0; i < 20; ++i) printf("%s%llu", i ? "," : "", (unsigned long long)(uintptr_t)sections[i]);
    printf("],\"source_handles\":[");
    for (i = 0; i < SOURCE_COUNT; ++i) printf("%s%llu", i ? "," : "", (unsigned long long)(uintptr_t)held[i]);
    printf("]}\n");
    if (fflush(stdout) != 0) { stage = "READY_OUTPUT"; ok = 0; goto cleanup; }
    {
        BYTE marker = 0; DWORD count = 0; HANDLE input = GetStdHandle(STD_INPUT_HANDLE);
        stage = "RELEASE_BARRIER";
        if (!input || input == INVALID_HANDLE_VALUE || !charge(1) ||
            !ReadFile(input, &marker, 1, &count, NULL) || count != 1 || marker != 'G') {
            problem = ERROR_INVALID_DATA; ok = 0; goto cleanup;
        }
    }
    for (i = 0; i < 4; ++i) {
        problem_index = i;
        if (!run_role(i)) { ok = 0; goto cleanup; }
    }
    for (i = 0; i < SOURCE_COUNT; ++i) {
        problem_index = i; stage = "FINAL_METADATA";
        if (!deadline() || !metadata(held[i], &SOURCES[i])) { ok = 0; goto cleanup; }
        stage = "FINAL_SECURITY";
        if (!check_security(held[i], i, 1, algorithm, hash_object, object_size)) { ok = 0; goto cleanup; }
        ++final_verified;
    }
cleanup:
    if (self_section && !self_close_attempted) {
        self_close_attempted = 1;
        if (!charge_close() || !CloseHandle(self_section)) ok = 0;
        else self_section_closed = 1;
    }
    if (hash) { ++crypto_calls; if (BCryptDestroyHash(hash) < 0) ok = 0; }
    if (hash_object && !HeapFree(GetProcessHeap(), 0, hash_object)) ok = 0;
    if (algorithm) { ++crypto_calls; if (BCryptCloseAlgorithmProvider(algorithm, 0) < 0) ok = 0; }
    for (i = 0; i < 20; ++i) {
        if (sections[i]) {
            if (!charge_close() || !CloseHandle(sections[i])) { ok = 0; if (!problem) problem = GetLastError(); }
            else ++sections_closed;
        }
    }
    for (i = 0; i < SOURCE_COUNT; ++i) {
        if (held[i]) {
            if (!charge_close() || !CloseHandle(held[i])) { ok = 0; if (!problem) problem = GetLastError(); }
            else ++closed;
        }
    }
    if (linked_primary) { ++security_calls; if (!CloseHandle(linked_primary)) token_retain_unknown("LINKED_TOKEN_CLEANUP", GetLastError()); linked_primary = NULL; linked_closed = 1; }
    if (ordinary_token) { ++security_calls; if (!charge_close() || !CloseHandle(ordinary_token)) ok = 0; }
    if (primary_token) { ++security_calls; if (!charge_close() || !CloseHandle(primary_token)) ok = 0; }
    if (admin_sid) { ++security_calls; if (LocalFree(admin_sid) != NULL) ok = 0; }
    if (installer_sid) { ++security_calls; if (LocalFree(installer_sid) != NULL) ok = 0; }
    if (user_sid) { ++security_calls; if (LocalFree(user_sid) != NULL) ok = 0; }
    if (ok && opened == SOURCE_COUNT && verified == SOURCE_COUNT && final_verified == SOURCE_COUNT && closed == SOURCE_COUNT &&
        security_first == SOURCE_COUNT && security_final == SOURCE_COUNT && sections_opened == 20 && sections_closed == 20 &&
        self_section_closed && linked_validated && linked_closed && self_same == 0 && self_negative == 0xC00000D4UL &&
        role_process_starts == 4 && role_results == 4) stage = "PASS_SCOPED";
    else ok = 0;
    printf("{\"schema\":\"r56-native-source-guard-fixture/1\",\"state\":\"%s\",\"stage\":\"%s\","
           "\"error\":%lu,\"error_index\":%u,\"opened\":%u,\"verified\":%u,\"final_verified\":%u,\"closed\":%u,"
           "\"fs_calls\":%llu,\"read_requests\":%llu,\"crypto_calls\":%llu,\"clock_calls\":%llu,"
           "\"security_calls\":%llu,\"security_first\":%u,\"security_final\":%u,\"sections_opened\":%u,\"sections_closed\":%u,"
           "\"descriptor_probes\":%u,\"descriptor_initial_requests\":%llu,\"descriptor_final_requests\":%llu,"
           "\"access_initial_requests\":%llu,\"access_fallback_requests\":%llu,\"access_fallbacks\":%u,"
           "\"token_stage\":\"%s\",\"linked_type\":%u,\"linked_level\":%u,\"linked_validated\":%u,\"linked_closed\":%u,\"self_section_closed\":%u,\"self_same\":%lu,\"self_negative\":%lu,"
           "\"role_process_starts\":%llu,\"role_results\":%llu,\"role_emit_bytes\":%llu,\"role_poll_calls\":%llu,"
           "\"receipt_pipe_calls\":%llu,\"receipt_pipe_read_requests\":%llu,"
           "\"formal_native_starts\":0,\"target_launches\":0}\n",
           ok ? "PASS_SCOPED" : "UNKNOWN_OR_FAIL", stage, (unsigned long)problem, problem_index, opened, verified,
           final_verified, closed, fs_calls, read_requests, crypto_calls, clock_calls, security_calls, security_first, security_final, sections_opened, sections_closed,
           descriptor_probes, descriptor_initial_requests, descriptor_final_requests,
           access_initial_requests, access_fallback_requests, access_fallbacks,
           token_stage, linked_type_value, linked_level_value, linked_validated, linked_closed, self_section_closed, (unsigned long)self_same, (unsigned long)self_negative,
           role_process_starts, role_results, role_emit_bytes, role_poll_calls, receipt_pipe_calls, receipt_pipe_read_requests);
    fflush(stdout);
    return ok ? 0 : 1;
}
