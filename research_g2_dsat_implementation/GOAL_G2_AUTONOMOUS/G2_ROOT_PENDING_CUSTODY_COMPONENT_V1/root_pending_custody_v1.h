#ifndef G2_ROOT_PENDING_CUSTODY_V1_H
#define G2_ROOT_PENDING_CUSTODY_V1_H
#include "root_inherited_vector_v1.h"

/* Uses the existing Root meter/held ledger. Requires an independently checked
   process and launch vector; this function cannot supply issuer authority. */
typedef struct {
    G2RootVector vector;
    BYTE claimed[G2_ROOT_VECTOR_COUNT];
    size_t registered;
    BOOL attempted, verified;
} G2RootPending;

static BOOL g2_root_pending_capture(int argc, const wchar_t *const *argv,
                                    const uintptr_t standard[3], G2RootPending *pending)
{
    size_t i, j;
    DWORD flags;
    if (!pending || pending->attempted || C.tail) {
        C.uncertain=TRUE; return fail("ROOT_PENDING_SCOPE_UNKNOWN",0);
    }
    pending->attempted=TRUE;
    if (!g2_root_vector_shape(argc,argv,standard,&pending->vector) ||
        C.live>C.handle_cap || G2_ROOT_VECTOR_COUNT>C.handle_cap-C.live ||
        C.held_count>HANDLE_CAP || G2_ROOT_VECTOR_COUNT>HANDLE_CAP-C.held_count ||
        C.work_calls>C.work_cap || G2_ROOT_VECTOR_COUNT>C.work_cap-C.work_calls ||
        C.tail_calls>C.tail_cap || G2_ROOT_VECTOR_COUNT>C.tail_cap-C.tail_calls ||
        C.native_work>C.native_work_cap || 6ULL*G2_ROOT_VECTOR_COUNT>C.native_work_cap-C.native_work ||
        C.native_tail>C.native_tail_cap || 6ULL*G2_ROOT_VECTOR_COUNT>C.native_tail_cap-C.native_tail ||
        (uint64_t)C.clocks+C.freq_calls>C.clock_cap ||
        6ULL*G2_ROOT_VECTOR_COUNT>(uint64_t)C.clock_cap-C.clocks-C.freq_calls) goto unknown;
    for (i=0;i<G2_ROOT_VECTOR_COUNT;++i) {
        HANDLE h=(HANDLE)pending->vector.handles[i];
        for (j=0;j<C.held_count;++j)
            if (!C.held[j].closed && C.held[j].value==h) goto unknown;
        flags=0;
        if (!CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(h,&flags)) ||
            (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE))!=HANDLE_FLAG_INHERIT) goto unknown;
    }
    for (i=0;i<G2_ROOT_VECTOR_COUNT;++i) {
        HANDLE h=hold((HANDLE)pending->vector.handles[i],"root_inherited_pending");
        if (!h || C.uncertain) goto unknown;
        ++pending->registered;
    }
    pending->verified=TRUE;
    return TRUE;
unknown:
    C.uncertain=TRUE;
    return fail("ROOT_PENDING_VECTOR_UNKNOWN",C.last_error);
}

/* Claiming changes only the ownership label; it must never duplicate hold. */
static BOOL g2_root_pending_claim(G2RootPending *pending, HANDLE h)
{
    size_t i,j;
    if (!pending || !pending->verified) return fail("ROOT_PENDING_NOT_VERIFIED",0);
    for (i=0;i<G2_ROOT_VECTOR_COUNT;++i) if (pending->vector.handles[i]==(uintptr_t)h) {
        if (pending->claimed[i]) return fail("ROOT_PENDING_DUPLICATE_CLAIM",0);
        for (j=0;j<C.held_count;++j) if (C.held[j].value==h && !C.held[j].closed) {
            pending->claimed[i]=1; return TRUE;
        }
        C.uncertain=TRUE; return fail("ROOT_PENDING_LEDGER_MISSING",0);
    }
    C.uncertain=TRUE; return fail("ROOT_PENDING_UNKNOWN_CLAIM",0);
}
#endif
