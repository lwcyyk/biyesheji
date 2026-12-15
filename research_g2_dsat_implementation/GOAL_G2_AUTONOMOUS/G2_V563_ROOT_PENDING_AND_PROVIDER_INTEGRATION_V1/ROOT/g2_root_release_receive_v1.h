#ifndef G2_ROOT_RELEASE_RECEIVE_V1_H
#define G2_ROOT_RELEASE_RECEIVE_V1_H

/* Access and writer custody are established by the caller. This routine checks
   same-attempt identities and bytes, never derives authority from the framing. */
typedef struct {
    BOOL attempted, ack_eof, matched;
    DWORD ack_bytes, receipt_bytes;
    char receipt_sha[65], ack_sha[65];
} G2RootReleaseSeen;

static BOOL g2_release_live(HANDLE process, const G2AckProcessRef *expected)
{
    FILETIME born={0},gone={0},kernel={0},user={0};
    DWORD pid;
    if (!process || !expected->pid || !expected->created)
        return fail("ACK_ORIGINAL_PROCESS_MISSING",0);
    pid=(DWORD)CALL(O_PID,sizeof(pid),0,GetProcessId(process));
    if (pid!=expected->pid ||
        !CALL(O_TIMES,32,0,GetProcessTimes(process,&born,&gone,&kernel,&user)) ||
        ft64(born)!=expected->created || ft64(gone) ||
        (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0))!=WAIT_TIMEOUT ||
        C.issue[0] || C.uncertain)
        return fail("ACK_ORIGINAL_PROCESS_CHANGED",C.last_error);
    return TRUE;
}

static BOOL g2_receive_root_release(HANDLE ack, HANDLE receipt, HANDLE issuer,
                                    HANDLE child, G2RootReleaseBinding *binding,
                                    G2RootReleaseSeen *seen)
{
    char raw[G2_ROOT_RELEASE_ACK_BYTES], body[G2_S_FRAME_CAP];
    DWORD transferred=0, queued=0, remaining=0;

    if (seen->attempted || !ack || !receipt || ack==receipt)
        return fail("ACK_RECEIVE_ONCE_SCOPE",0);
    seen->attempted=TRUE;
    if (!g2_release_live(issuer,&binding->issuer) ||
        !g2_release_live(child,&binding->supervisor) ||
        !g2_detached_frame_bounded(ack,raw,sizeof(raw),TRUE,&seen->ack_bytes))
        return FALSE;

    seen->ack_eof=TRUE;
    hash_memory(raw,seen->ack_bytes,seen->ack_sha);
    if (!CALL(G2_S_FRAME_PIPE_PEEK,sizeof(body)+3*sizeof(DWORD),0,
              PeekNamedPipe(receipt,body,sizeof(body),&transferred,&queued,&remaining)) ||
        !transferred || transferred>sizeof(body) || queued!=transferred || remaining ||
        C.issue[0] || C.uncertain)
        return fail("ACK_ORIGINAL_RECEIPT_PEEK",C.last_error);
    seen->receipt_bytes=transferred;
    hash_memory(body,transferred,seen->receipt_sha);
    strcpy_s(binding->receipt_sha,sizeof(binding->receipt_sha),seen->receipt_sha);
    if (!g2_ack_matches(binding,raw,seen->ack_bytes))
        return fail("ACK_IDENTITY_OR_DIGEST_MISMATCH",0);
    if (!g2_release_live(issuer,&binding->issuer) || !g2_release_live(child,&binding->supervisor))
        return FALSE;
    seen->matched=TRUE;
    return TRUE;
}
#endif
