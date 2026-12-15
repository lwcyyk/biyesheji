#ifndef G2_COMMIT_WITNESS_EMITTER_V1_H
#define G2_COMMIT_WITNESS_EMITTER_V1_H

#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

typedef BOOL (*G2WitnessCharge)(void *context, const char *name, DWORD read, DWORD write, BOOL tail);

typedef struct {
    HANDLE original;
    DWORD pid;
    ULONGLONG created;
    const wchar_t *image;
    BOOL in_job;
} G2WitnessAuthority;

typedef struct {
    BOOL spent, write_issued, write_returned, close_issued;
    HANDLE retained_pipe;
    DWORD written, frame_bytes, issue;
} G2CommitWitnessEmission;

static BOOL g2_witness_hex(const char *value)
{
    if (!value || strnlen_s(value, 65) != 64)
        return FALSE;
    for (size_t i = 0; i < 64; ++i)
        if (!((value[i] >= '0' && value[i] <= '9') || (value[i] >= 'a' && value[i] <= 'f')))
            return FALSE;
    return TRUE;
}

static BOOL g2_witness_endpoint(const wchar_t *name)
{
    static const wchar_t prefix[] = L"\\\\.\\pipe\\g2-native-authority-v670-";
    const size_t fixed = _countof(prefix) - 1;
    if (!name || wcsnlen_s(name, fixed + 33) != fixed + 32 || wcsncmp(name, prefix, fixed))
        return FALSE;
    for (size_t i = fixed; i < fixed + 32; ++i)
        if (!((name[i] >= L'0' && name[i] <= L'9') || (name[i] >= L'a' && name[i] <= L'f')))
            return FALSE;
    return TRUE;
}

static BOOL g2_witness_live_authority(const G2WitnessAuthority *authority, G2WitnessCharge charge, void *context)
{
    FILETIME created, exited, kernel, user;
    wchar_t image[512];
    DWORD width = _countof(image);
    BOOL in_job = FALSE;
    if (!authority->original || !authority->pid || !authority->created || !authority->image)
        return FALSE;
    if (!charge(context, "witness authority PID", sizeof(DWORD), 0, FALSE) ||
        GetProcessId(authority->original) != authority->pid ||
        !charge(context, "witness authority times", sizeof(FILETIME) * 4, 0, FALSE) ||
        !GetProcessTimes(authority->original, &created, &exited, &kernel, &user) ||
        (((ULONGLONG)created.dwHighDateTime << 32) | created.dwLowDateTime) != authority->created ||
        exited.dwHighDateTime || exited.dwLowDateTime ||
        !charge(context, "witness authority wait", 0, 0, FALSE) ||
        WaitForSingleObject(authority->original, 0) != WAIT_TIMEOUT ||
        !charge(context, "witness authority image", sizeof(image), 0, FALSE) ||
        !QueryFullProcessImageNameW(authority->original, 0, image, &width) ||
        _wcsicmp(image, authority->image) ||
        !charge(context, "witness authority Job", sizeof(in_job), 0, FALSE) ||
        !IsProcessInJob(authority->original, NULL, &in_job) || in_job != authority->in_job)
        return FALSE;
    return TRUE;
}

static BOOL g2_witness_close_known(G2CommitWitnessEmission *state, G2WitnessCharge charge, void *context)
{
    if (!state->retained_pipe || state->close_issued ||
        !charge(context, "witness close original", 0, 0, TRUE))
        return FALSE;
    state->close_issued = TRUE;
    if (!CloseHandle(state->retained_pipe))
        return FALSE;
    state->retained_pipe = NULL;
    return TRUE;
}

/* Call only after validating the Commit on the issuer's retained original.
 * Keep the pipe for the original custodian after a successful or uncertain
 * write, so the independent reader can recheck the sender after its read.
 */
static BOOL g2_emit_commit_witness(G2CommitWitnessEmission *state, const G2WitnessAuthority *authority,
                                   const wchar_t *endpoint, const char *commit_sha, const char *challenge,
                                   G2WitnessCharge charge, void *context)
{
    BYTE frame[4 + 512];
    DWORD peer = 0, mode = PIPE_NOWAIT, width;
    HANDLE pipe;
    int length;
    if (!state || state->spent || !authority || !charge)
        return FALSE;
    state->spent = TRUE;
    state->issue = 1;
    if (!g2_witness_endpoint(endpoint) || !g2_witness_hex(commit_sha) || !g2_witness_hex(challenge))
        return FALSE;
    length = snprintf((char *)frame + 4, sizeof(frame) - 4,
        "{\"challenge\":\"%s\",\"commit_sha256\":\"%s\",\"entry_resumes\":0,\"event\":\"COMMIT_OBSERVED\"}",
        challenge, commit_sha);
    if (length <= 0 || (size_t)length >= sizeof(frame) - 4)
        return FALSE;
    width = (DWORD)length;
    frame[0] = (BYTE)width;
    frame[1] = (BYTE)(width >> 8);
    frame[2] = (BYTE)(width >> 16);
    frame[3] = (BYTE)(width >> 24);
    state->frame_bytes = width + 4;

    state->issue = 2;
    if (!g2_witness_live_authority(authority, charge, context))
        return FALSE;
    state->issue = 3;
    if (!charge(context, "witness open named endpoint once", 0, 0, FALSE))
        return FALSE;
    pipe = CreateFileW(endpoint, GENERIC_READ | GENERIC_WRITE, 0, NULL, OPEN_EXISTING,
                       SECURITY_SQOS_PRESENT | SECURITY_IDENTIFICATION, NULL);
    if (!pipe || pipe == INVALID_HANDLE_VALUE)
        return FALSE;
    state->retained_pipe = pipe;

    state->issue = 4;
    if (!charge(context, "witness endpoint type", sizeof(DWORD), 0, FALSE) ||
        GetFileType(pipe) != FILE_TYPE_PIPE ||
        !charge(context, "witness endpoint server PID", sizeof(peer), 0, FALSE) ||
        !GetNamedPipeServerProcessId(pipe, &peer) || peer != authority->pid ||
        !g2_witness_live_authority(authority, charge, context)) {
        (void)g2_witness_close_known(state, charge, context);
        return FALSE;
    }

    state->issue = 5;
    if (!charge(context, "witness endpoint nowait set", 0, 0, FALSE) ||
        !SetNamedPipeHandleState(pipe, &mode, NULL, NULL) ||
        !charge(context, "witness endpoint nowait confirm", sizeof(mode), 0, FALSE) ||
        !GetNamedPipeHandleStateW(pipe, &mode, NULL, NULL, NULL, NULL, 0) ||
        (mode & (PIPE_NOWAIT | PIPE_READMODE_MESSAGE)) != PIPE_NOWAIT) {
        (void)g2_witness_close_known(state, charge, context);
        return FALSE;
    }

    state->issue = 6;
    if (!charge(context, "witness single frame", 0, state->frame_bytes, FALSE)) {
        (void)g2_witness_close_known(state, charge, context);
        return FALSE;
    }
    state->write_issued = TRUE;
    state->write_returned = WriteFile(pipe, frame, state->frame_bytes, &state->written, NULL);
    if (!state->write_returned || state->written != state->frame_bytes)
        return FALSE;
    state->issue = 0;
    return TRUE;
}

#endif
