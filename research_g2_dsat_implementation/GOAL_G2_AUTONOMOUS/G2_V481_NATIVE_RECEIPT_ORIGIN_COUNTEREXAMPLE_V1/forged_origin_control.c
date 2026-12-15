/* A scoped negative control for the existing V467 receipt predicate. */
#define main v467_existing_control_main
#include "../G2_V467_S_RECEIPT_JOIN_REPORT_V1/receipt_report_control.c"
#undef main

int main(void)
{
    HANDLE phantom = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, FALSE, 0xfffffffeUL);
    DWORD error = GetLastError();
    BOOL accepted;
    if (phantom) {
        CloseHandle(phantom);
        return 90;
    }
    if (error != ERROR_INVALID_PARAMETER) return 91;
    accepted = run_case("nonexistent_observer_pid", 10, "{\"schema\":\"g2-independent-root-custody/1\",\"scope\":\"R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE\",\"independent_issuer_and_root_custody_confirmed\":true,\"original_provider_guards_held_through_S_binding\":true,\"original_process_handles_observed\":true,\"root_pid\":39836,\"root_created\":\"134406875125231419\",\"supervisor_pid\":22940,\"supervisor_created\":\"134406875125476049\",\"observer_pid\":4294967294,\"observer_created\":\"134406875121788047\",\"root_file_id\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"root_sha256\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"manifest_sha256\":\"4c5a0278f29a2b28e5b330bd2c5cbbf85652e476425023eff8d3bb6a368e6d8d\",\"joint_proof_sha256\":\"a9c009c2c8972f97037be2eb220dce0a58ea0d0ea1f0f9b51fc207fc7747315f\"}",
                        TRUE, 22940U, 134406875125476049ULL, S_RECEIPT_ACCEPTED);
    printf("{\"phantom_pid\":4294967294,\"open_error\":%lu,\"control\":\"%s\"}\n",
           error, accepted ? "PREDICATE_ACCEPTED" : "CONTROL_FAILED");
    return accepted && fflush(stdout) == 0 ? 0 : 92;
}
