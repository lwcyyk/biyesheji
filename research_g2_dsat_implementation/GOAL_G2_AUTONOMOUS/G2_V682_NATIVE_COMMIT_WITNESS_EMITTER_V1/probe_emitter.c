#include "g2_commit_witness_emitter_v1.h"

typedef struct {
    DWORD calls, read_bytes, write_bytes, tail_calls;
    DWORD written, frame_bytes, issue;
    BOOL write_issued, write_returned, close_issued, retained, second_refused;
} ProbeResult;

static G2CommitWitnessEmission state;

static BOOL probe_charge(void *context, const char *name, DWORD read, DWORD write, BOOL tail)
{
    ProbeResult *result = context;
    (void)name;
    if (tail)
        ++result->tail_calls;
    else
        ++result->calls;
    result->read_bytes += read;
    result->write_bytes += write;
    return result->calls <= 32 && result->tail_calls <= 4 && result->read_bytes <= 8192;
}

__declspec(dllexport) BOOL G2ProbeWitness(HANDLE authority_handle, DWORD pid, ULONGLONG created,
                                        const wchar_t *image, BOOL in_job, const wchar_t *endpoint,
                                        const char *commit_sha, const char *challenge, ProbeResult *result)
{
    G2WitnessAuthority authority = {authority_handle, pid, created, image, in_job};
    BOOL delivered;
    if (!result)
        return FALSE;
    ZeroMemory(result, sizeof(*result));
    delivered = g2_emit_commit_witness(&state, &authority, endpoint, commit_sha, challenge, probe_charge, result);
    result->written = state.written;
    result->frame_bytes = state.frame_bytes;
    result->issue = state.issue;
    result->write_issued = state.write_issued;
    result->write_returned = state.write_returned;
    result->close_issued = state.close_issued;
    result->retained = state.retained_pipe != NULL;
    result->second_refused = !g2_emit_commit_witness(&state, &authority, endpoint,
                                                    commit_sha, challenge, probe_charge, result);
    return delivered;
}

__declspec(dllexport) BOOL G2ProbeWitnessFinish(ProbeResult *result)
{
    if (!result || state.issue || !state.write_issued || !state.write_returned ||
        state.frame_bytes != state.written || !g2_witness_close_known(&state, probe_charge, result))
        return FALSE;
    result->close_issued = state.close_issued;
    result->retained = state.retained_pipe != NULL;
    return TRUE;
}
