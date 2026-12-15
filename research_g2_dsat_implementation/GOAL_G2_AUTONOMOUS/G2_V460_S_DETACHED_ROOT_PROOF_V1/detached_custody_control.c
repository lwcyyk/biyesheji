#define wmain v460_formal_entry_not_called
#include "supervisor_candidate.c"
#undef wmain

#define ROOT_ID "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
#define ROOT_SHA "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
#define MANIFEST "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd"
#define JPROOF "eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee"
#define OTHER "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"

static char frozen[16384];
static char late[4096];
static Tok tokens[128];

static BOOL fixed_proof(BOOL approved, BOOL credit, BOOL early, size_t rows, BOOL wrong_source)
{
    C.report_used = 0;
    C.report_overflow = FALSE;
    appendf("{\"approved\":%s,\"supervisor_provider_custody\":{\"source_read_credit_approved\":%s,"
            "\"root_file_id\":\"" ROOT_ID "\",\"root_sha256\":\"" ROOT_SHA "\",%s\"ordered_provider_refs\":[",
            approved ? "true" : "false", credit ? "true" : "false", early ? "\"root_pid\":41000," : "");
    for (size_t i = 0; i < rows; ++i) {
        appendf("%s{\"path\":", i ? "," : "");
        wide_json(g2_formal_providers[i].path);
        appendf(",\"bytes\":%llu,\"identity\":\"%s\",\"sha256\":\"%s\"}",
                (unsigned long long)g2_formal_providers[i].bytes, g2_formal_providers[i].id,
                wrong_source && i == 0 ? OTHER : g2_formal_providers[i].sha256);
    }
    appendf("]}}");
    if (C.report_overflow || C.report_used >= sizeof(frozen))
        return FALSE;
    memcpy(frozen, C.report, C.report_used);
    return parse(&C.dj, frozen, C.report_used, C.dt);
}

static BOOL late_proof(Json *witness, DWORD pid, const char *born, DWORD self, const char *self_born,
                       DWORD observer, const char *manifest, const char *joint, BOOL held)
{
    int length = sprintf_s(late, sizeof(late),
        "{\"schema\":\"g2-independent-root-custody/1\",\"scope\":\"%s\","
        "\"independent_issuer_and_root_custody_confirmed\":true,\"original_process_handles_observed\":true,"
        "\"original_provider_guards_held_through_S_binding\":%s,"
        "\"root_pid\":%lu,\"root_created\":\"%s\",\"supervisor_pid\":%lu,\"supervisor_created\":\"%s\","
        "\"observer_pid\":%lu,\"observer_created\":\"134406899999000000\","
        "\"root_file_id\":\"" ROOT_ID "\",\"root_sha256\":\"" ROOT_SHA "\","
        "\"manifest_sha256\":\"%s\",\"joint_proof_sha256\":\"%s\"}",
        SCENARIO, held ? "true" : "false", pid, born, self, self_born, observer, manifest, joint);
    return length > 0 && parse(witness, late, (size_t)length, tokens);
}

static BOOL test(const char *label, Json *receipt, BOOL expected, const char *static_digest)
{
    char digest[65];
    C.issue[0] = '\0';
    g2_s_issuer_actual_verified = TRUE; /* A previous true value must be cleared on rejection. */
    if (supervisor_source_custody_qualified(receipt) != expected ||
        g2_s_issuer_actual_verified != expected)
        return FALSE;
    hash_memory(frozen, C.dj.length, digest);
    if (strcmp(digest, static_digest))
        return FALSE;
    printf("{\"case\":\"%s\",\"accepted\":%s,\"same_frozen_sha\":true}\n",
           label, expected ? "true" : "false");
    return TRUE;
}

int main(void)
{
    const char manifest[] = "{\"approved\":true,\"root_immutable_file_id\":\"" ROOT_ID "\","
                            "\"root_entry\":{\"sha256\":\"" ROOT_SHA "\"},\"joint_proof\":{\"sha256\":\"" JPROOF "\"}}";
    char locked[65], trial[65];
    Json witness;
    if (!parse(&C.mj, manifest, sizeof(manifest) - 1, C.mt) ||
        !fixed_proof(TRUE, TRUE, FALSE, G2_FORMAL_PROVIDER_COUNT, FALSE))
        return 2;
    hash_memory(frozen, C.dj.length, locked);
    strcpy_s(C.manifest_sha, sizeof(C.manifest_sha), MANIFEST);
    RB.parent = (HANDLE)(UINT_PTR)7;
    RB.verified = TRUE;
    g2_s_provider_bound = TRUE;
    RB.expected_pid = 41000;
    RB.expected_created = 134406900000000000ULL;
    C.self.pid = 42000;
    C.self.created = 134406900000010000ULL;
    if (!test("no_live_receipt", NULL, FALSE, locked) ||
        !late_proof(&witness, 41000, "134406900000000000", 42000, "134406900000010000", 40000, MANIFEST, JPROOF, TRUE) ||
        !test("birth_A", &witness, TRUE, locked))
        return 3;
    RB.expected_pid = 41001;
    RB.expected_created = 134406900000100000ULL;
    C.self.pid = 42001;
    C.self.created = 134406900000110000ULL;
    if (!test("A_receipt_swapped_into_B", &witness, FALSE, locked) ||
        !late_proof(&witness, 41001, "134406900000100000", 42001, "134406900000110000", 40000, MANIFEST, JPROOF, TRUE) ||
        !test("birth_B_same_frozen_body", &witness, TRUE, locked) ||
        !late_proof(&witness, 41001, "134406900000000000", 42001, "134406900000110000", 40000, MANIFEST, JPROOF, TRUE) ||
        !test("reused_pid_mismatched_birth", &witness, FALSE, locked) ||
        !late_proof(&witness, 41001, "134406900000100000", 42000, "134406900000110000", 40000, MANIFEST, JPROOF, TRUE) ||
        !test("wrong_supervisor_pid", &witness, FALSE, locked) ||
        !late_proof(&witness, 41001, "134406900000100000", 42001, "134406900000010000", 40000, MANIFEST, JPROOF, TRUE) ||
        !test("wrong_supervisor_birth", &witness, FALSE, locked) ||
        !late_proof(&witness, 41001, "134406900000100000", 42001, "134406900000110000", 40000, OTHER, JPROOF, TRUE) ||
        !test("wrong_manifest_hash", &witness, FALSE, locked) ||
        !late_proof(&witness, 41001, "134406900000100000", 42001, "134406900000110000", 40000, MANIFEST, OTHER, TRUE) ||
        !test("wrong_joint_proof_hash", &witness, FALSE, locked) ||
        !late_proof(&witness, 41001, "134406900000100000", 42001, "134406900000110000", 40000, MANIFEST, JPROOF, FALSE) ||
        !test("guards_not_continuous", &witness, FALSE, locked) ||
        !late_proof(&witness, 41001, "134406900000100000", 42001, "134406900000110000", 41001, MANIFEST, JPROOF, TRUE) ||
        !test("observer_is_root", &witness, FALSE, locked) ||
        !late_proof(&witness, 41001, "134406900000100000", 42001, "134406900000110000", 40000, MANIFEST, JPROOF, TRUE))
        return 4;

    if (!fixed_proof(FALSE, TRUE, FALSE, G2_FORMAL_PROVIDER_COUNT, FALSE)) return 5;
    hash_memory(frozen, C.dj.length, trial);
    if (!test("frozen_approval_false", &witness, FALSE, trial)) return 5;
    if (!fixed_proof(TRUE, FALSE, FALSE, G2_FORMAL_PROVIDER_COUNT, FALSE)) return 6;
    hash_memory(frozen, C.dj.length, trial);
    if (!test("source_read_credit_unapproved", &witness, FALSE, trial)) return 6;
    if (!fixed_proof(TRUE, TRUE, TRUE, G2_FORMAL_PROVIDER_COUNT, FALSE)) return 7;
    hash_memory(frozen, C.dj.length, trial);
    if (!test("early_dynamic_field_refused", &witness, FALSE, trial)) return 7;
    if (!fixed_proof(TRUE, TRUE, FALSE, G2_FORMAL_PROVIDER_COUNT - 1, FALSE)) return 8;
    hash_memory(frozen, C.dj.length, trial);
    if (!test("missing_provider", &witness, FALSE, trial)) return 8;
    if (!fixed_proof(TRUE, TRUE, FALSE, G2_FORMAL_PROVIDER_COUNT, TRUE)) return 9;
    hash_memory(frozen, C.dj.length, trial);
    if (!test("wrong_vector_digest", &witness, FALSE, trial)) return 9;
    return 0;
}
