#ifndef G2_NATIVE_KEEPER_CLAIMED_RECEIPTS_V1_H
#define G2_NATIVE_KEEPER_CLAIMED_RECEIPTS_V1_H

#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_native_keeper_receipts_v1.h"
#include "g2_deferred_receipt_publication_v1.h"
#include "g2_root_receipt_budget_v1.h"
#include "g2_root_trace_receipt_contract_v1.h"
#include "g2_keeper_role_lineage_v1.h"

static BOOL g2_keeper_receipt_length_valid(const Identity *id,DWORD cap)
{
    return id && id->links==1 && id->bytes>0 && (uint64_t)id->bytes<=cap;
}

/* Successful reports have a protected original-identity and hash claim. */
static BOOL g2_keeper_join_claimed_receipts(const G2NativeRawKeeper *keeper,
                                              const char *root_sha, const char *s_sha,
                                              G2KeeperReceiptEvidence *evidence)
{
    G2ExternalRawSnapshot inner[4] = {0};
    G2KeeperSLineage lineage = {0};
    size_t index;
    if (!keeper->all_sealed || !keeper->root_exited || keeper->root_exit ||
        evidence->joined || evidence->original[0] || evidence->original[1])
        return fail("EXTERNAL_KEEPER_RECEIPT_SCOPE", 0);
    for (index = 0; index < 2; ++index) {
        wchar_t dir[PATH_CAP], *slash;
        Identity *id = &evidence->identity[index];
        HANDLE *original = &evidence->original[index];
        DWORD cap = index == 0 ? G2_ROOT_RECEIPT_CAP : REPORT_CAP - 1;
        wcscpy_s(dir, PATH_CAP, keeper->lanes[2 + 2 * index].path);
        slash = wcsrchr(dir, L'\\');
        if (!slash)
            return fail("EXTERNAL_KEEPER_RECEIPT_PARENT", 0);
        *slash = 0;
        if (!beneath(dir, RESEARCH_PATH) ||
            !join(evidence->path[index], dir, index == 0 ? L"ROOT_RECEIPT.json" : L"supervisor_receipt.json"))
            return fail("EXTERNAL_KEEPER_RECEIPT_PATH", 0);
        *original = open_file(evidence->path[index], GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                              OPEN_EXISTING, FALSE, FALSE, NULL);
        if (!*original || !file_identity(*original, evidence->path[index], id, FALSE) ||
            !g2_keeper_receipt_length_valid(id,cap) ||
            !g2_fixture_acl_only(*original, TRUE, NULL) ||
            !hash_handle(*original, id, evidence->sha[index], C.report, sizeof(C.report)) ||
            !g2_verify_protected_readback_claim(evidence->path[index], id, keeper->attempt,
                                                evidence->sha[index]) ||
            (index==0 && !g2_validate_root_trace_receipt(C.report,(size_t)id->bytes)) ||
            !g2_keeper_parse_role_receipt(keeper, index == 0, index == 0 ? root_sha : s_sha,
                                         C.report, (size_t)id->bytes, inner + 2 * index) ||
            (index==0 && !g2_lineage_root(keeper,C.report,(size_t)id->bytes,&lineage)) ||
            (index==1 && !g2_lineage_supervisor(keeper,C.report,(size_t)id->bytes,&lineage)))
            return fail("EXTERNAL_KEEPER_PROTECTED_RECEIPT", 0);
    }
    if (!g2_keeper_join_inner(keeper, inner))
        return fail("EXTERNAL_KEEPER_RECEIPT_JOIN", 0);
    for (index = 0; index < 2; ++index) {
        if (!same_file_end(evidence->original[index], &evidence->identity[index]) ||
            !close_held(evidence->original[index]))
            return FALSE;
        evidence->original[index] = NULL;
    }
    evidence->joined = TRUE;
    return TRUE;
}

#pragma warning(pop)
#endif
