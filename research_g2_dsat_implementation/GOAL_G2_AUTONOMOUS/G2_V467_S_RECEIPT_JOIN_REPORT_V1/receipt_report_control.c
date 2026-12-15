#define wmain v467_formal_entry_not_used
#include "supervisor_candidate.c"
#undef wmain

#define ROOT_ID "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
#define ROOT_SHA "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
static char frozen[16384];
static BOOL proof_set(char joint_sha[65], char manifest[512])
{
    int len;
    C.report_used = 0;
    appendf("{\"approved\":true,\"supervisor_provider_custody\":{\"source_read_credit_approved\":true,"
            "\"root_file_id\":\"" ROOT_ID "\",\"root_sha256\":\"" ROOT_SHA "\",\"ordered_provider_refs\":[");
    for (size_t i = 0; i < G2_FORMAL_PROVIDER_COUNT; ++i) {
        appendf("%s{\"path\":", i ? "," : "");
        wide_json(g2_formal_providers[i].path);
        appendf(",\"bytes\":%llu,\"identity\":\"%s\",\"sha256\":\"%s\"}",
                (unsigned long long)g2_formal_providers[i].bytes, g2_formal_providers[i].id,
                g2_formal_providers[i].sha256);
    }
    appendf("]}}");
    if (C.report_overflow || C.report_used >= sizeof(frozen))
        return FALSE;
    memcpy(frozen, C.report, C.report_used);
    hash_memory(frozen, C.report_used, joint_sha);
    if (!parse(&C.dj, frozen, C.report_used, C.dt))
        return FALSE;
    len = sprintf_s(manifest, 512,
        "{\"approved\":true,\"root_immutable_file_id\":\"" ROOT_ID "\","
        "\"root_entry\":{\"sha256\":\"" ROOT_SHA "\"},\"joint_proof\":{\"sha256\":\"%s\"}}", joint_sha);
    if (len <= 0)
        return FALSE;
    hash_memory(manifest, (size_t)len, C.manifest_sha);
    return parse(&C.mj, manifest, (size_t)len, C.mt);
}


static BOOL run_case(const char *label, unsigned sequence, const char *message, BOOL writer_closes,
                     DWORD self, uint64_t self_born, SDetachedReceiptState expected)
{
    HANDLE input=INVALID_HANDLE_VALUE, writer=INVALID_HANDLE_VALUE;
    char body[G2_S_FRAME_CAP], joint[65], manifest[512];
    wchar_t name[128];
    DWORD n=0, ready_mode=PIPE_NOWAIT|PIPE_READMODE_MESSAGE, written, message_bytes=0;
    BOOL closed=TRUE, pass=FALSE, accepted=FALSE;
    ZeroMemory(&C,sizeof(C));
    if (!proof_set(joint,manifest)) return FALSE;
    RB.parent=(HANDLE)(UINT_PTR)7;
    RB.verified=TRUE; RB.expected_pid=39836U; RB.expected_created=134406875125231419ULL;
    C.self.pid=self; C.self.created=self_born; g2_s_provider_bound=TRUE;
    C.work_cap=40; C.native_work_cap=250; C.clock_cap=160;
    C.read_cap=C.work_read_cap=4096; C.deadline=1e100;
    if (!QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart<=0) return FALSE;
    C.epoch=now(); C.deadline=C.epoch+2.0;
    if (message) {
        if (swprintf_s(name,_countof(name),L"\\\\.\\pipe\\g2-v467-%lu-%llu-%u",
            GetCurrentProcessId(),(unsigned long long)C.frequency.QuadPart+GetTickCount64(),sequence)<=0) goto done;
        writer=CreateNamedPipeW(name,PIPE_ACCESS_OUTBOUND|FILE_FLAG_FIRST_PIPE_INSTANCE,
            PIPE_TYPE_MESSAGE|PIPE_REJECT_REMOTE_CLIENTS,1,4096,4096,0,NULL);
        if (writer==INVALID_HANDLE_VALUE) goto done;
        input=CreateFileW(name,GENERIC_READ|FILE_WRITE_ATTRIBUTES,0,NULL,OPEN_EXISTING,0,NULL);
        if (input==INVALID_HANDLE_VALUE ||
            (!ConnectNamedPipe(writer,NULL) && GetLastError()!=ERROR_PIPE_CONNECTED) ||
            !SetNamedPipeHandleState(input,&ready_mode,NULL,NULL)) goto done;
        message_bytes=(DWORD)strlen(message);
        if (!WriteFile(writer,message,message_bytes,&written,NULL) || written!=message_bytes) goto done;
        if (writer_closes) {
            if (!CloseHandle(writer)) goto done;
            writer=INVALID_HANDLE_VALUE;
        }
    }
    accepted=supervisor_check_custody_delivery(message ? input : NULL,body,&n);
    pass=s_detached_receipt.state==expected && accepted==(expected==S_RECEIPT_ACCEPTED)
         && accepted==g2_s_issuer_actual_verified && n==message_bytes;
done:
    if (input!=INVALID_HANDLE_VALUE) closed=CloseHandle(input);
    if (writer!=INVALID_HANDLE_VALUE && !CloseHandle(writer)) closed=FALSE;
    C.report_used=0;
    appendf("{\"case\":\"%s\",\"fixture_pass\":%s,\"handles_closed\":%s",label,
            pass&&closed?"true":"false",closed?"true":"false");
    detached_receipt_json();
    appendf("}\n");
    if (C.report_overflow || fwrite(C.report,1,C.report_used,stdout)!=C.report_used) return FALSE;
    return pass&&closed;
}

int main(void)
{
    unsigned passed=0;
    passed+=!!run_case("complete_match",1,"{\"schema\":\"g2-independent-root-custody/1\",\"scope\":\"R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE\",\"independent_issuer_and_root_custody_confirmed\":true,\"original_provider_guards_held_through_S_binding\":true,\"original_process_handles_observed\":true,\"root_pid\":39836,\"root_created\":\"134406875125231419\",\"supervisor_pid\":22940,\"supervisor_created\":\"134406875125476049\",\"observer_pid\":26012,\"observer_created\":\"134406875121788047\",\"root_file_id\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"root_sha256\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"manifest_sha256\":\"4c5a0278f29a2b28e5b330bd2c5cbbf85652e476425023eff8d3bb6a368e6d8d\",\"joint_proof_sha256\":\"a9c009c2c8972f97037be2eb220dce0a58ea0d0ea1f0f9b51fc207fc7747315f\"}",TRUE,22940U,134406875125476049ULL,S_RECEIPT_ACCEPTED);
    passed+=!!run_case("complete_root_birth_mismatch",2,"{\"schema\":\"g2-independent-root-custody/1\",\"scope\":\"R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE\",\"independent_issuer_and_root_custody_confirmed\":true,\"original_provider_guards_held_through_S_binding\":true,\"original_process_handles_observed\":true,\"root_pid\":39836,\"root_created\":\"134406875125231420\",\"supervisor_pid\":28464,\"supervisor_created\":\"134406875125965764\",\"observer_pid\":26012,\"observer_created\":\"134406875121788047\",\"root_file_id\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"root_sha256\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"manifest_sha256\":\"4c5a0278f29a2b28e5b330bd2c5cbbf85652e476425023eff8d3bb6a368e6d8d\",\"joint_proof_sha256\":\"a9c009c2c8972f97037be2eb220dce0a58ea0d0ea1f0f9b51fc207fc7747315f\"}",TRUE,28464U,134406875125965764ULL,S_RECEIPT_CUSTODY_REFUSED);
    passed+=!!run_case("malformed_body",3,"{not JSON",TRUE,22940U,134406875125476049ULL,S_RECEIPT_JSON_REFUSED);
    passed+=!!run_case("frame_no_EOF",4,"{\"schema\":\"g2-independent-root-custody/1\",\"scope\":\"R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE\",\"independent_issuer_and_root_custody_confirmed\":true,\"original_provider_guards_held_through_S_binding\":true,\"original_process_handles_observed\":true,\"root_pid\":39836,\"root_created\":\"134406875125231419\",\"supervisor_pid\":22940,\"supervisor_created\":\"134406875125476049\",\"observer_pid\":26012,\"observer_created\":\"134406875121788047\",\"root_file_id\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\",\"root_sha256\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\",\"manifest_sha256\":\"4c5a0278f29a2b28e5b330bd2c5cbbf85652e476425023eff8d3bb6a368e6d8d\",\"joint_proof_sha256\":\"a9c009c2c8972f97037be2eb220dce0a58ea0d0ea1f0f9b51fc207fc7747315f\"}",FALSE,22940U,134406875125476049ULL,S_RECEIPT_CARRIER_REFUSED);
    passed+=!!run_case("no_reader",5,NULL,FALSE,22940U,134406875125476049ULL,S_RECEIPT_NO_READER);
    return passed==5 && fflush(stdout)==0 ? 0 : 9;
}
