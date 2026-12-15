#define wmain v460_production_entry_inaccessible
#include "supervisor_candidate.c"
#undef wmain
#include "issuer_carrier.h"
#include "g2_root_release_ack_v1.h"
#include "g2_ack_reader_identity_v1.h"
#include "g2_root_release_receive_v1.h"
#include "g2_s_birth_prefix_v1.h"
#include "fixture_provider_lifecycle.h"
#ifndef G2_FIXTURE_ROLE
#error G2_FIXTURE_ROLE must identify one synthetic role
#endif
#if G2_FIXTURE_ROLE < 1 || G2_FIXTURE_ROLE > 4
#error G2_FIXTURE_ROLE outside allowed scope
#endif
static volatile LONG g2_fixture_build_role=G2_FIXTURE_ROLE;

static char actual_root_id[49], actual_root_sha[65], actual_self_id[49], actual_self_sha[65];
static char frozen[16384];
static char observed[G2_S_FRAME_CAP];
static DWORD query_calls, read_calls, read_requests;

typedef struct { DWORD pid; uint64_t created, exited; } Stamp;

static uint64_t fixture_ft(FILETIME time)
{
    return (uint64_t)time.dwHighDateTime << 32 | time.dwLowDateTime;
}

static BOOL stamp(HANDLE handle, Stamp *result)
{
    FILETIME born, end, kernel, user;
    ++query_calls;
    result->pid = GetProcessId(handle);
    ++query_calls;
    if (!GetProcessTimes(handle, &born, &end, &kernel, &user) || !result->pid)
        return FALSE;
    result->created = fixture_ft(born);
    result->exited = fixture_ft(end);
    return result->created != 0;
}

static BOOL fixture_role_path(const wchar_t *leaf,wchar_t out[PATH_CAP])
{
    DWORD count=GetModuleFileNameW(NULL,out,PATH_CAP);wchar_t *last;
    if(!count||count>=PATH_CAP||!(last=wcsrchr(out,L'\\')))return FALSE;
    ++last;return wcscpy_s(last,PATH_CAP-(size_t)(last-out),leaf)==0;
}

static BOOL root_image_matches_self(HANDLE handle)
{
    wchar_t original[PATH_CAP],expected[PATH_CAP];DWORD width=PATH_CAP;
    ++query_calls;
    if(!QueryFullProcessImageNameW(handle,0,original,&width)||width>=PATH_CAP||
       !fixture_role_path(L"root.exe",expected))return FALSE;
    ++query_calls;return !_wcsicmp(original,expected);
}

static BOOL fixture_fingerprint(const wchar_t *path,BOOL compare_self,char out_id[49],char out_sha[65])
{
    DWORD got=0;HANDLE file=INVALID_HANDLE_VALUE,section=NULL;PVOID view=NULL;HMODULE module=NULL;
    FILE_ID_INFO before={0},after={0};LARGE_INTEGER size={0},end={0};
    BYTE *data=NULL;size_t done=0;BOOL ok=FALSE,cleanup=TRUE;
    MEMORY_BASIC_INFORMATION image_info={0},view_info={0};
    file=CreateFileW(path,GENERIC_READ,FILE_SHARE_READ,NULL,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,NULL);
    if(file==INVALID_HANDLE_VALUE)return FALSE;
    if(!GetFileInformationByHandleEx(file,FileIdInfo,&before,sizeof(before))||
       !GetFileSizeEx(file,&size)||size.QuadPart<=0||size.QuadPart>1048576)goto finish;
    if(compare_self){
        module=GetModuleHandleW(NULL);section=CreateFileMappingW(file,NULL,PAGE_READONLY,0,4096,NULL);
        if(!module||!section)goto finish;view=MapViewOfFile(section,FILE_MAP_READ,0,0,4096);
        if(!view||VirtualQuery(module,&image_info,sizeof(image_info))!=sizeof(image_info)||
           image_info.AllocationBase!=module||image_info.Type!=MEM_IMAGE||
           VirtualQuery(view,&view_info,sizeof(view_info))!=sizeof(view_info)||
           view_info.AllocationBase!=view||view_info.Type!=MEM_MAPPED||
           NtAreMappedFilesTheSame(module,view)!=0)goto finish;
    }
    data=(BYTE *)malloc((size_t)size.QuadPart);if(!data)goto finish;
    while(done<(size_t)size.QuadPart){DWORD n=(DWORD)((size_t)size.QuadPart-done);
        if(!ReadFile(file,data+done,n,&got,NULL)||!got)goto finish;done+=got;}
    {BYTE extra;if(!ReadFile(file,&extra,1,&got,NULL)||got)goto finish;}
    if(!GetFileInformationByHandleEx(file,FileIdInfo,&after,sizeof(after))||
       !GetFileSizeEx(file,&end)||memcmp(&before,&after,sizeof(before))||end.QuadPart!=size.QuadPart)goto finish;
    identity_text((const BYTE *)&before,out_id);hash_memory(data,(size_t)size.QuadPart,out_sha);ok=TRUE;
finish:
    free(data);if(view&&!UnmapViewOfFile(view))cleanup=FALSE;
    if(section&&!CloseHandle(section))cleanup=FALSE;if(!CloseHandle(file))cleanup=FALSE;
    if(!cleanup){puts("{\"stage\":\"IMAGE_GUARD_RETAINED_UNKNOWN\"}");fflush(stdout);Sleep(INFINITE);}
    return ok&&cleanup;
}

static BOOL image_fingerprint(void)
{
    wchar_t path[PATH_CAP];DWORD count=GetModuleFileNameW(NULL,path,PATH_CAP);
    if(!count||count>=PATH_CAP||!fixture_fingerprint(path,TRUE,actual_self_id,actual_self_sha))return FALSE;
    strcpy_s(actual_root_id,sizeof(actual_root_id),actual_self_id);
    strcpy_s(actual_root_sha,sizeof(actual_root_sha),actual_self_sha);return TRUE;
}

static BOOL root_source_fingerprint(void)
{
    wchar_t path[PATH_CAP];
    return fixture_role_path(L"root.exe",path)&&fixture_fingerprint(path,FALSE,actual_root_id,actual_root_sha);
}

static BOOL proof_set(char joint_sha[65], char manifest[512])
{
    int len;
    C.report_used = 0;
    appendf("{\"approved\":true,\"supervisor_provider_custody\":{\"source_read_credit_approved\":true,"
            "\"root_file_id\":\"%s\",\"root_sha256\":\"%s\",\"ordered_provider_refs\":[",actual_root_id,actual_root_sha);
    for (size_t i = 0; i < G2_FORMAL_PROVIDER_COUNT; ++i) {
        appendf("%s{\"path\":", i ? "," : "");
        wide_json(g2_formal_providers[i].path);
        appendf(",\"bytes\":%llu,\"identity\":\"%s\",\"sha256\":\"%s\"}",
                (unsigned long long)g2_formal_providers[i].bytes, g2_formal_providers[i].id,
                g2_formal_providers[i].sha256);
    }
    appendf("]}}");
    if (C.report_overflow || C.report_used >= sizeof(frozen)) return FALSE;
    memcpy(frozen,C.report,C.report_used);hash_memory(frozen,C.report_used,joint_sha);
    if (!parse(&C.dj,frozen,C.report_used,C.dt)) return FALSE;
    len=sprintf_s(manifest,512,"{\"approved\":true,\"root_immutable_file_id\":\"%s\","
        "\"root_entry\":{\"sha256\":\"%s\"},\"joint_proof\":{\"sha256\":\"%s\"}}",
        actual_root_id,actual_root_sha,joint_sha);
    if(len<=0)return FALSE;hash_memory(manifest,(size_t)len,C.manifest_sha);
    return parse(&C.mj,manifest,(size_t)len,C.mt);
}

static BOOL read_once(HANDLE input, void *buffer, DWORD want, DWORD *got)
{
    ++read_calls;
    read_requests += want;
    return ReadFile(input, buffer, want, got, NULL);
}

static BOOL fixture_read_exact(HANDLE input, char *out, DWORD length)
{
    DWORD bytes, done = 0;
    while (done < length) {
        if (!read_once(input, out + done, length - done, &bytes) || !bytes)
            return FALSE;
        done += bytes;
    }
    return TRUE;
}

static BOOL read_eof(HANDLE input)
{
    DWORD returned = 0;
    char extra;
    return !read_once(input, &extra, 1, &returned) && GetLastError() == ERROR_BROKEN_PIPE;
}

static int peer(void)
{
    HANDLE input = GetStdHandle(STD_INPUT_HANDLE);
    char stop;
    if (!input || input == INVALID_HANDLE_VALUE || !fixture_read_exact(input, &stop, 1) || stop != 'Q' || !read_eof(input))
        return 70;
    printf("{\"role\":\"peer\",\"released\":true,\"reads\":%lu,\"requests\":%lu}\n", read_calls, read_requests);
    return fflush(stdout) == 0 ? 0 : 71;
}

static int receiver(HANDLE source, HANDLE pipe, HANDLE observer, wchar_t **provider_args)
{
    Stamp own, initial, end;
    DWORD length;
    char joint_sha[65], manifest[512], digest[65];
    BOOL accepted, bound, source_closed, pipe_closed, observer_closed;
    if (!fixture_meter_init()) return 74;
    if (!stamp(GetCurrentProcess(), &own) || !stamp(source, &initial) ||
        initial.exited || !root_image_matches_self(source) || !image_fingerprint() || !root_source_fingerprint() || !proof_set(joint_sha, manifest))
        return 72;
    ++query_calls;
    if (WaitForSingleObject(source, 0) != WAIT_TIMEOUT)
        return 73;
    RB.expected_pid = initial.pid; RB.expected_created = initial.created;
    RB.verified = TRUE; RB.parent = source;
    C.self.pid = own.pid; C.self.created = own.created;
    g2_s_provider_bound = TRUE;
    if (!fixture_provider_begin_inherited(provider_args)) return fixture_provider_retain();
    C.epoch = now(); C.deadline = C.epoch + 2.0;
    printf("{\"stage\":\"ready\",\"pid\":%lu,\"created\":\"%llu\","
           "\"root_pid\":%lu,\"root_created\":\"%llu\",\"self_backing_verified\":true,\"provider_initial_mask\":%lu,\"self_file_id\":\"%s\",\"self_sha256\":\"%s\",\"manifest\":\"%s\",\"joint\":\"%s\"}\n",
           own.pid, (unsigned long long)own.created, initial.pid, (unsigned long long)initial.created,
           fixture_providers.initial_mask,actual_self_id,actual_self_sha,C.manifest_sha, joint_sha);
    if (fflush(stdout))
        return 75;
    bound = supervisor_bind_receipt_sender(pipe, observer);
    if (!bound) return 79;
    /* TEST ONLY: isolate the subsequent predicate; this is not issuer qualification. */
    g2_receipt_exclusive_writer_qualified = TRUE;
    accepted = supervisor_check_custody_delivery(pipe, observed, &length);
    ++query_calls;
    if (WaitForSingleObject(source, 0) != WAIT_TIMEOUT || !stamp(source, &end) ||
        initial.pid != end.pid || initial.created != end.created || end.exited)
        return 76;
    C.tail=TRUE; if(!fixture_provider_end())return fixture_provider_retain();
    source_closed = CloseHandle(source);
    pipe_closed = CloseHandle(pipe);
    observer_closed = CloseHandle(observer);
    if (!source_closed || !pipe_closed || !observer_closed || accepted != g2_s_issuer_actual_verified)
        return 77;
    hash_memory(observed, length, digest);
    printf("{\"stage\":\"observed\",\"accepted\":%s,\"issue\":\"%s\","
           "\"same_live_root_handle\":true,\"query_handle_closed\":true,\"receipt_pipe_closed\":true,\"sender_bound\":true,\"observer_closed\":true,\"test_only_qualification_forced\":true,"
           "\"receipt_sha\":\"%s\",\"receipt_bytes\":%lu,\"identity_query_calls\":%lu,"
           "\"selected_calls\":%llu,\"tail_calls\":%llu,\"meter_native_with_setup\":%llu,\"native_tail\":%llu,\"provider_final_mask\":%lu,\"receipt_read_requests\":%llu}\n",
           accepted ? "true" : "false", C.issue, digest, length, query_calls,
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.native_work,
           (unsigned long long)C.native_tail,fixture_providers.final_mask,(unsigned long long)C.source_read_requests);
    if (fflush(stdout))
        return 78;
    return accepted && !C.issue[0] ? 0 : 11;
}

#include "root_fixture.inc"
#include "entry_fixture.inc"
#include "issuer_fixture.inc"

int wmain(int argc, wchar_t **argv)
{
    uint64_t input, pipe, error, root_in, root_out, root_err, observer;
    if(g2_fixture_build_role==1 && argc==2 && !wcscmp(argv[1],L"--fixture-issuer")) return issuer_fixture();
    if(g2_fixture_build_role==2 && argc==31 && !wcscmp(argv[1],L"--fixture-entry") &&
       root_decimal(argv[2],&input) && root_decimal(argv[3],&pipe) && root_decimal(argv[4],&error) &&
       root_decimal(argv[5],&root_in) && root_decimal(argv[6],&root_out) && root_decimal(argv[7],&root_err) && root_decimal(argv[8],&observer))
        return entry_fixture((HANDLE)(UINT_PTR)input,(HANDLE)(UINT_PTR)pipe,(HANDLE)(UINT_PTR)error,
                             (HANDLE)(UINT_PTR)root_in,(HANDLE)(UINT_PTR)root_out,(HANDLE)(UINT_PTR)root_err,(HANDLE)(UINT_PTR)observer,argv+9);
    if (g2_fixture_build_role==3 && argc == 28 && !wcscmp(argv[1], L"--fixture-root") &&
        root_decimal(argv[2], &input) && root_decimal(argv[3], &pipe) && root_decimal(argv[4], &error) &&
        root_decimal(argv[5],&observer) && input && pipe && error && observer &&
        input != UINT64_MAX && pipe != UINT64_MAX && error != UINT64_MAX && observer != UINT64_MAX)
        return root_fixture((HANDLE)(UINT_PTR)input, (HANDLE)(UINT_PTR)pipe, (HANDLE)(UINT_PTR)error, (HANDLE)(UINT_PTR)observer,argv+6);
    if (g2_fixture_build_role!=4) return 79;
    if (argc == 2 && !wcscmp(argv[1], L"--peer"))
        return peer();
    if (argc != 27 || wcscmp(argv[1], L"--check") || !root_decimal(argv[2], &input) ||
        !root_decimal(argv[3], &pipe) || !root_decimal(argv[4], &observer))
        return 79;
    return receiver((HANDLE)(UINT_PTR)input, (HANDLE)(UINT_PTR)pipe, (HANDLE)(UINT_PTR)observer,argv+5);
}
