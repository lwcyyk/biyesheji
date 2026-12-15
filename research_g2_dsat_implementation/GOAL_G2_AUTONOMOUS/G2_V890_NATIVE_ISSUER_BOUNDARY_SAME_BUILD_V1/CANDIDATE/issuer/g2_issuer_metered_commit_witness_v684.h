#ifndef G2_ISSUER_METERED_COMMIT_WITNESS_V684_H
#define G2_ISSUER_METERED_COMMIT_WITNESS_V684_H

#define LIVE_WITNESS_PIPE_TYPE ((Op)(O_LAST+190))
#define LIVE_WITNESS_SERVER_PID ((Op)(O_LAST+191))
#define LIVE_WITNESS_PIPE_MODE ((Op)(O_LAST+192))

struct IssuerCommitWitness {
    HANDLE authority, pipe;
    DWORD authority_pid, written, frame_bytes;
    uint64_t authority_created;
    wchar_t endpoint[96];
    BOOL spent, write_issued, write_returned;
};

static struct IssuerCommitWitness commit_witness;

static BOOL issuer_commit_witness_name(const wchar_t *name)
{
    static const wchar_t prefix[] = L"\\\\.\\pipe\\g2-native-commit-v684-";
    const size_t fixed = _countof(prefix) - 1;
    if (wcsnlen_s(name, _countof(commit_witness.endpoint)) != fixed + 32 || wcsncmp(name, prefix, fixed))
        return FALSE;
    for (size_t i = fixed; i < fixed + 32; ++i)
        if (!((name[i] >= L'0' && name[i] <= L'9') || (name[i] >= L'a' && name[i] <= L'f')))
            return FALSE;
    return TRUE;
}

static BOOL issuer_commit_witness_authority_live(void)
{
    wchar_t image[PATH_CAP];
    DWORD width = PATH_CAP;
    BOOL in_job = TRUE;
    return issuer_same_instance(commit_witness.authority, commit_witness.authority_pid,
                                commit_witness.authority_created, FALSE) &&
        CALL(O_IMAGE, sizeof(image), 0, QueryFullProcessImageNameW(commit_witness.authority, 0, image, &width)) &&
        width && width < PATH_CAP && !_wcsicmp(image, G2_LIVE_OBSERVER_PYTHON) &&
        CALL(O_JOB_MEMBER, sizeof(in_job), 0, IsProcessInJob(commit_witness.authority, NULL, &in_job)) &&
        !in_job;
}

static BOOL issuer_accept_witness_contract(Json *contract)
{
    int record = member(contract, 0, "commit_witness");
    uint64_t pid = 0, created = 0;
    wchar_t born[32];
    DWORD integrity = 0;
    HANDLE token = NULL;
    if (record < 0 || !number_member(contract, record, "authority_pid", &pid) ||
        !pid || pid > MAXDWORD || pid == observer_pid || pid == C.self.pid ||
        !wide_string(contract, member(contract, record, "authority_created"), born, _countof(born)) ||
        !root_decimal(born, &created) || !created || created > C.self.created ||
        !wide_string(contract, member(contract, record, "endpoint"), commit_witness.endpoint,
                     _countof(commit_witness.endpoint)) ||
        !issuer_commit_witness_name(commit_witness.endpoint) ||
        !exact_handle_access(commit_witness.authority, PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE) ||
        !issuer_clear_inheritance(commit_witness.authority))
        return fail("LIVE_WITNESS_CONTRACT_OR_ORIGINAL_GRANT", C.last_error);

    commit_witness.authority_pid = (DWORD)pid;
    commit_witness.authority_created = created;
    if (!issuer_commit_witness_authority_live() ||
        !CALL(O_TOKEN_OPEN, 0, 0, OpenProcessToken(commit_witness.authority, TOKEN_QUERY, &token)))
        return fail("LIVE_WITNESS_AUTHORITY_IDENTITY", C.last_error);
    hold(token, "issuer_witness_authority_primary_query");
    if (!token_identity(token, TRUE, &integrity) || integrity < SECURITY_MANDATORY_HIGH_RID ||
        !close_held(token))
        return fail("LIVE_WITNESS_AUTHORITY_PRIMARY_ROLE", C.last_error);
    return TRUE;
}

static BOOL issuer_emit_metered_commit_witness(const char *commit_sha, const char *challenge)
{
    BYTE frame[4 + 512];
    DWORD peer = 0, mode = PIPE_NOWAIT, width;
    HANDLE pipe;
    int length;
    if (commit_witness.spent || !committed || !valid_digest(commit_sha) || !valid_digest(challenge))
        return fail("LIVE_WITNESS_EMISSION_SCOPE", 0);
    commit_witness.spent = TRUE;
    length = snprintf((char *)frame + 4, sizeof(frame) - 4,
        "{\"challenge\":\"%s\",\"commit_sha256\":\"%s\",\"entry_resumes\":0,\"event\":\"COMMIT_OBSERVED\"}",
        challenge, commit_sha);
    if (length <= 0 || (size_t)length >= sizeof(frame) - 4)
        return fail("LIVE_WITNESS_FRAME_WIDTH", 0);
    width = (DWORD)length;
    frame[0] = (BYTE)width;
    frame[1] = (BYTE)(width >> 8);
    frame[2] = (BYTE)(width >> 16);
    frame[3] = (BYTE)(width >> 24);
    commit_witness.frame_bytes = width + 4;

    if (now() >= issuer_commit_until || !issuer_commit_witness_authority_live())
        return fail("LIVE_WITNESS_BEFORE_OPEN_AUTHORITY", C.last_error);
    pipe = (HANDLE)(ULONG_PTR)CALL(O_OPEN, 0, 0,
        CreateFileW(commit_witness.endpoint, GENERIC_READ | GENERIC_WRITE, 0, NULL, OPEN_EXISTING,
                    SECURITY_SQOS_PRESENT | SECURITY_IDENTIFICATION, NULL));
    commit_witness.pipe = hold(pipe, "issuer_direct_commit_witness_pipe");
    if (!commit_witness.pipe || C.uncertain || C.issue[0])
        return fail("LIVE_WITNESS_OPEN_OR_CUSTODY", C.last_error);
    if ((DWORD)CALL(LIVE_WITNESS_PIPE_TYPE, sizeof(DWORD), 0, GetFileType(pipe)) != FILE_TYPE_PIPE ||
        !CALL(LIVE_WITNESS_SERVER_PID, sizeof(peer), 0, GetNamedPipeServerProcessId(pipe, &peer)) ||
        peer != commit_witness.authority_pid || !issuer_commit_witness_authority_live())
        return fail("LIVE_WITNESS_SERVER_ORIGINAL", C.last_error);
    if (!CALL(G2_ISSUER_PIPE_MODE, 0, 0, SetNamedPipeHandleState(pipe, &mode, NULL, NULL)) ||
        !CALL(LIVE_WITNESS_PIPE_MODE, sizeof(mode), 0,
              GetNamedPipeHandleStateW(pipe, &mode, NULL, NULL, NULL, NULL, 0)) ||
        (mode & (PIPE_NOWAIT | PIPE_READMODE_MESSAGE)) != PIPE_NOWAIT ||
        now() >= issuer_commit_until)
        return fail("LIVE_WITNESS_NOWAIT_OR_COMMIT_WINDOW", C.last_error);

    commit_witness.write_returned = (BOOL)CALL_IO_H(O_WRITE, 0, commit_witness.frame_bytes, pipe,
        (commit_witness.write_issued = TRUE,
         WriteFile(pipe, frame, commit_witness.frame_bytes, &commit_witness.written, NULL)),
        commit_witness.written);
    if (!commit_witness.write_returned || commit_witness.written != commit_witness.frame_bytes) {
        if (commit_witness.write_issued)
            C.uncertain = TRUE;
        return fail("LIVE_WITNESS_WRITE_UNKNOWN", C.last_error);
    }
    if (now() >= issuer_commit_until) {
        C.uncertain = TRUE;
        return fail("LIVE_WITNESS_AFTER_WRITE_COMMIT_WINDOW", WAIT_TIMEOUT);
    }
    /* The known writer remains in C.held through the original issuer's custody
       window, so the authority can recheck its peer after reading the frame. */
    return TRUE;
}

#endif
