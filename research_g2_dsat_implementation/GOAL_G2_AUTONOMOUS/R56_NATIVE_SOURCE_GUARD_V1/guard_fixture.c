/* Read-only prototype for an observed source set. No target is launched. */
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <bcrypt.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

typedef struct {
    const WCHAR *path;
    ULONGLONG size;
    ULONGLONG volume;
    BYTE file_id[16];
    BYTE sha256[32];
} source_row;
#include "source_plan.h"

typedef struct { ULONGLONG volume; BYTE id[16]; } file_id_info;
static HANDLE held[100];
static ULONGLONG fs_calls, read_requests, crypto_calls, clock_calls;
static DWORD problem;
static unsigned problem_index;
static const char *stage = "INITIAL";
static ULONGLONG started;

static int charge(ULONGLONG bytes) {
    /* Keep 100 calls available for closing up to 92 file handles. */
    if (fs_calls >= 9900 || bytes > 33554432ULL - read_requests) {
        problem = ERROR_NOT_ENOUGH_QUOTA;
        return 0;
    }
    ++fs_calls;
    read_requests += bytes;
    return 1;
}

static int charge_close(void) {
    if (fs_calls >= 10000) { problem = ERROR_NOT_ENOUGH_QUOTA; return 0; }
    ++fs_calls;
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

int main(int argc, char **argv) {
    unsigned i, opened = 0, verified = 0, final_verified = 0, closed = 0;
    BYTE buffer[65536], digest[32];
    DWORD object_size = 0, property_size = 0, received = 0;
    BCRYPT_ALG_HANDLE algorithm = NULL;
    BCRYPT_HASH_HANDLE hash = NULL;
    PUCHAR hash_object = NULL;
    NTSTATUS status = 0;
    int ok = 1;
    if (argc != 2 || strcmp(argv[1], "--fixture-only") != 0 || SOURCE_COUNT != 92) return 2;
    memset(held, 0, sizeof(held));
    started = GetTickCount64(); ++clock_calls;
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
        ++verified;
    }
    for (i = 0; i < SOURCE_COUNT; ++i) {
        problem_index = i; stage = "FINAL_METADATA";
        if (!deadline() || !metadata(held[i], &SOURCES[i])) { ok = 0; goto cleanup; }
        ++final_verified;
    }
cleanup:
    if (hash) { ++crypto_calls; if (BCryptDestroyHash(hash) < 0) ok = 0; }
    if (hash_object && !HeapFree(GetProcessHeap(), 0, hash_object)) ok = 0;
    if (algorithm) { ++crypto_calls; if (BCryptCloseAlgorithmProvider(algorithm, 0) < 0) ok = 0; }
    for (i = 0; i < SOURCE_COUNT; ++i) {
        if (held[i]) {
            if (!charge_close() || !CloseHandle(held[i])) { ok = 0; if (!problem) problem = GetLastError(); }
            else ++closed;
        }
    }
    if (ok && opened == SOURCE_COUNT && verified == SOURCE_COUNT && final_verified == SOURCE_COUNT && closed == SOURCE_COUNT) stage = "PASS_SCOPED";
    else ok = 0;
    printf("{\"schema\":\"r56-native-source-guard-fixture/1\",\"state\":\"%s\",\"stage\":\"%s\","
           "\"error\":%lu,\"error_index\":%u,\"opened\":%u,\"verified\":%u,\"final_verified\":%u,\"closed\":%u,"
           "\"fs_calls\":%llu,\"read_requests\":%llu,\"crypto_calls\":%llu,\"clock_calls\":%llu,"
           "\"formal_native_starts\":0,\"target_launches\":0}\n",
           ok ? "PASS_SCOPED" : "UNKNOWN_OR_FAIL", stage, (unsigned long)problem, problem_index, opened, verified,
           final_verified, closed, fs_calls, read_requests, crypto_calls, clock_calls);
    fflush(stdout);
    return ok ? 0 : 1;
}
