/* Protected issuer preparation using the existing source, descriptor and
   local carrier routines. Independent observer and live dispatch stay separate. */
#define wmain v541_existing_core_unused_entry
#include "supervisor_candidate.c"
#undef wmain
#include "issuer_carrier.h"
#include "g2_native_entry_plan_sender_v1.h"
#include "g2_issuer_entry_launch_command_v1.h"
#define G2_ENTRY_SUMMARY_CAP REPORT_CAP
#define G2_ENTRY_OFFER_FILE_TYPE ((Op)(O_LAST+140))
#define G2_ENTRY_OFFER_PIPE_MODE ((Op)(O_LAST+141))
#define G2_ENTRY_OFFER_SERVER_PID ((Op)(O_LAST+142))
#include "g2_issuer_entry_status_grants_v1.h"

#define G2_ISSUER_PROTECTED_IMAGE CODE_PATH L"\\g2_native_source_issuer_v572.exe"
#define G2_ISSUER_SD_LENGTH ((Op)(O_LAST+130))
#define G2_ISSUER_SD_VALID ((Op)(O_LAST+131))
#define G2_ISSUER_ADMIN_SID ((Op)(O_LAST+132))
#define G2_ISSUER_SYSTEM_SID ((Op)(O_LAST+133))
#define G2_ISSUER_PRIVATE_PIPES L"O:BAG:BAD:P(A;;GA;;;SY)(A;;GA;;;BA)"

static const struct {
    const wchar_t *path;
    uint64_t bytes;
    const char *sha;
} roles[]={
#include "issuer_role_images_v1.inc"
};

typedef struct {
    Pin self, role[_countof(roles)], provider[G2_FORMAL_PROVIDER_COUNT];
    G2FormalProviders providers;
    G2IssuerCarrier carriers[2];
    HANDLE source_section, narrow[2];
    DWORD ordinary_process_allowed, loaded_initial, loaded_final;
    BOOL protected_image, no_job, private_process, both_ready, terminal_sources;
} G2ProtectedIssuerPrep;
static G2ProtectedIssuerPrep prep;
typedef struct {
    G2IssuerEntryLaunchGrants grants;
    G2IssuerCarrier plan;
    HANDLE status_reader, stderr_reader;
    HANDLE allow[G2_ISSUER_ENTRY_HANDLES];
    wchar_t command[G2_ISSUER_ENTRY_CMD_CAP];
    DWORD status_capacity;
    BOOL ready;
} G2IssuerEntryPreparation;
static G2IssuerEntryPreparation entry_preparation;

static BOOL exact_handle_access(HANDLE handle,DWORD expected)
{
    BYTE info[56]={0};ULONG used=0;DWORD access=0;
    if((LONG)CALL(O_ROOT_OBJECT,sizeof(info),0,NtQueryObject(handle,0,info,sizeof(info),&used))!=0 ||
       used!=sizeof(info))
        return fail("ISSUER_GRANTED_ACCESS_QUERY",C.last_error);
    memcpy(&access,info+sizeof(DWORD),sizeof(access));
    return access==expected || fail("ISSUER_GRANTED_ACCESS_MISMATCH",0);
}

static BOOL issuer_clear_inheritance(HANDLE handle)
{
    DWORD flags=0;
    if(!handle || !CALL(O_INHERIT,0,0,SetHandleInformation(handle,HANDLE_FLAG_INHERIT,0)) ||
       !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(handle,&flags)) ||
       (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE)))
        return fail("ISSUER_PRIVATE_HANDLE_FLAGS",C.last_error);
    return TRUE;
}

static BOOL issuer_private_object(HANDLE handle,BOOL pipe,DWORD *ordinary)
{
    BYTE *sd=C.security_buffer;
    BYTE privileges[1024];
    DWORD needed=0,length=0,access=0,priv_len=sizeof(privileges);
    DWORD permitted=pipe?0:PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE|READ_CONTROL;
    GENERIC_MAPPING map=pipe?(GENERIC_MAPPING){FILE_GENERIC_READ,FILE_GENERIC_WRITE,FILE_GENERIC_EXECUTE,FILE_ALL_ACCESS}:
       (GENERIC_MAPPING){READ_CONTROL|PROCESS_QUERY_INFORMATION|PROCESS_VM_READ,
                         READ_CONTROL|PROCESS_SET_INFORMATION|PROCESS_VM_WRITE|PROCESS_VM_OPERATION,
                         READ_CONTROL|SYNCHRONIZE,PROCESS_ALL_ACCESS};
    SECURITY_DESCRIPTOR_CONTROL control=0;
    DWORD revision=0;PSID owner=NULL;
    BOOL allowed=FALSE,defaulted=FALSE;
    ZeroMemory(sd,sizeof(C.security_buffer));
    if(!CALL(O_SECURITY,sizeof(C.security_buffer),0,GetKernelObjectSecurity(handle,
            OWNER_SECURITY_INFORMATION|GROUP_SECURITY_INFORMATION|DACL_SECURITY_INFORMATION,
            sd,sizeof(C.security_buffer),&needed)) ||
       (needed!=0 && needed>sizeof(C.security_buffer)) ||
       !CALL(G2_ISSUER_SD_VALID,0,0,IsValidSecurityDescriptor(sd)) ||
       !(length=(DWORD)CALL(G2_ISSUER_SD_LENGTH,0,0,GetSecurityDescriptorLength(sd))) ||
       length>sizeof(C.security_buffer) || (needed!=0 && length>needed) ||
       !CALL(O_SD_CONTROL,0,0,GetSecurityDescriptorControl(sd,&control,&revision)) ||
       !(control&SE_DACL_PROTECTED) ||
       !CALL(O_SD_OWNER,0,0,GetSecurityDescriptorOwner(sd,&owner,&defaulted)) ||
       !owner || (!CALL(G2_ISSUER_ADMIN_SID,0,0,IsWellKnownSid(owner,WinBuiltinAdministratorsSid)) &&
                  !CALL(G2_ISSUER_SYSTEM_SID,0,0,IsWellKnownSid(owner,WinLocalSystemSid))) ||
       !CALL(O_ACCESS,sizeof(privileges),0,AccessCheck(sd,C.ordinary,MAXIMUM_ALLOWED,
                             &map,(PPRIVILEGE_SET)privileges,&priv_len,&access,&allowed)) ||
       (allowed && (access&~permitted)) || C.issue[0] || C.uncertain)
        return fail(pipe?"ISSUER_PIPE_ORDINARY_WRITER_SCOPE":"ISSUER_PROCESS_ORDINARY_ACCESS_SCOPE",C.last_error);
    *ordinary=allowed?access:0;
    return TRUE;
}

static BOOL issuer_pin_role(Pin *pin,const wchar_t *path,uint64_t bytes,const char *expected)
{
    if(!valid_digest(expected) || !safe_path(path) || !beneath(path,CODE_PATH) ||
       wcscpy_s(pin->path,PATH_CAP,path)!=0)
        return fail("ISSUER_ROLE_REFERENCE_SCOPE",0);
    pin->handle=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!pin->handle || !file_identity(pin->handle,path,&pin->identity,FALSE) ||
       pin->identity.links!=1 || pin->identity.bytes<=0 || (bytes && (uint64_t)pin->identity.bytes!=bytes) ||
       !acl_read_only(pin->handle,TRUE,NULL) ||
       !hash_handle(pin->handle,&pin->identity,pin->sha,NULL,0) || strcmp(pin->sha,expected))
        return fail("ISSUER_ROLE_PROTECTED_OBJECT",C.last_error);
    return TRUE;
}

static BOOL issuer_record_sources(const char *expected_self)
{
    if(!source_namespace() || !issuer_pin_role(&prep.self,G2_ISSUER_PROTECTED_IMAGE,0,expected_self))
        return FALSE;
    for(size_t i=0;i<_countof(roles);++i) {
        Pin *pin=&prep.role[i];
        if(!issuer_pin_role(pin,roles[i].path,roles[i].bytes,roles[i].sha) ||
           !memcmp(pin->identity.id,prep.self.identity.id,sizeof(pin->identity.id)))
            return fail("ISSUER_ROLE_ALIAS_OR_SOURCE",C.last_error);
        for(size_t j=0;j<i;++j)
            if(!memcmp(pin->identity.id,prep.role[j].identity.id,sizeof(pin->identity.id)))
                return fail("ISSUER_ROLE_ALIAS",0);
    }
    for(size_t i=0;i<G2_FORMAL_PROVIDER_COUNT;++i) {
        Pin *pin=&prep.provider[i];
        if(!g2_source_lease_acquire(pin,g2_formal_providers[i].path,g2_formal_providers[i].id,
                                   g2_formal_providers[i].bytes,g2_formal_providers[i].sha256) ||
           !acl_read_only(pin->handle,FALSE,NULL))
            return FALSE;
        prep.providers.handles[2*i]=g2_source_observer_duplicate(pin->handle,FALSE);
        prep.providers.handles[2*i+1]=g2_source_map_grant(pin->handle);
        if(!prep.providers.handles[2*i] || !issuer_clear_inheritance(prep.providers.handles[2*i+1]))
            return FALSE;
    }
    prep.source_section=g2_source_map_grant(prep.self.handle);
    if(!issuer_clear_inheritance(prep.source_section) ||
       !g2_formal_provider_bind(&prep.providers,prep.self.handle,prep.source_section))
        return FALSE;
    prep.loaded_initial=prep.providers.matched;
    return TRUE;
}

static BOOL issuer_prepare_carriers(void)
{
    HANDLE self=(HANDLE)(LONG_PTR)-1;
    for(size_t i=0;i<_countof(prep.carriers);++i) {
        G2IssuerCarrier *lane=&prep.carriers[i];
        DWORD ordinary=0;
        wchar_t name[128];
        if(swprintf_s(name,_countof(name),L"\\\\.\\pipe\\g2-issuer-v541-%lu-%llu-%u",
            C.self.pid,(unsigned long long)C.self.created,(unsigned)i)<=0 ||
           !g2_issuer_carrier_prepare(lane,name,C.create_sd) ||
           !issuer_private_object(lane->writer,TRUE,&ordinary) || ordinary ||
           !CALL(O_DUPLICATE_HANDLE,0,0,DuplicateHandle(self,lane->reader,self,&prep.narrow[i],FILE_GENERIC_READ,FALSE,0)) ||
           !hold(prep.narrow[i],"protected_issuer_private_reader") ||
           !exact_handle_access(prep.narrow[i],FILE_GENERIC_READ) ||
           !issuer_clear_inheritance(prep.narrow[i]) || !close_held(lane->reader))
            return FALSE;
        lane->reader=NULL;
    }
    return TRUE;
}

static BOOL issuer_entry_reader_copy(HANDLE original, HANDLE *out)
{
    HANDLE self = (HANDLE)(LONG_PTR)-1;
    if (!original || !out || *out)
        return fail("ISSUER_ENTRY_READER_COPY_SCOPE",0);
    if (!CALL(O_DUPLICATE_HANDLE,0,0,
        DuplicateHandle(self,original,self,out,FILE_GENERIC_READ,TRUE,0)) ||
        !hold(*out,"issuer_entry_receipt_launch_reader"))
        return fail("ISSUER_ENTRY_READER_COPY",C.last_error);
    return TRUE;
}

/* Only prepares the source-bound ABI. Original Entry creation and the
   independently finalized birth/plan documents need their own admission. */
static BOOL issuer_prepare_entry_launch(void)
{
    G2IssuerEntryPreparation *prepared=&entry_preparation;
    G2IssuerEntryLaunchGrants *grants=&prepared->grants;
    SECURITY_ATTRIBUTES attr={sizeof(attr),C.create_sd,FALSE};
    wchar_t name[128];
    DWORD flags=0,ordinary=0;
    BOOL pipe_issued=FALSE,pipe_returned;
    _Static_assert(G2_ISSUER_ENTRY_HANDLES==28,"current Entry inherited grant ABI");
    if(prepared->ready || !prep.both_ready || !prep.private_process ||
       !prep.terminal_sources || !C.create_sd || C.issue[0] || C.uncertain || C.tail)
        return fail("ISSUER_ENTRY_PREPARATION_PRECONDITION",0);
    if(swprintf_s(name,_countof(name),L"\\\\.\\pipe\\g2-issuer-v564-%lu-%llu-plan",
         C.self.pid,(unsigned long long)C.self.created)<=0 ||
       !g2_issuer_entry_plan_prepare(&prepared->plan,name,C.create_sd))
        return FALSE;
    grants->stdin_reader=prepared->plan.reader;
    if(swprintf_s(name,_countof(name),L"\\\\.\\pipe\\g2-issuer-v564-%lu-%llu-status",
         C.self.pid,(unsigned long long)C.self.created)<=0 ||
       !g2_issuer_prepare_entry_status(name,C.create_sd,G2_ISSUER_STATUS_REQUEST_CEILING,
            &prepared->status_capacity,&prepared->status_reader,&grants->stdout_writer))
        return FALSE;
    if(C.live>C.handle_cap || 2U>C.handle_cap-C.live)
        return fail("ISSUER_ENTRY_STDERR_HANDLE_RESERVE",ERROR_NOT_ENOUGH_QUOTA);
    pipe_returned=(BOOL)CALL(O_PIPE,0,0,
        (pipe_issued=TRUE,CreatePipe(&prepared->stderr_reader,&grants->stderr_writer,&attr,4096)));
    if(!pipe_issued)
        return fail("ISSUER_ENTRY_STDERR_NOT_ISSUED",C.last_error);
    if(!pipe_returned || !prepared->stderr_reader || !grants->stderr_writer ||
       prepared->stderr_reader==grants->stderr_writer) {
        C.uncertain=TRUE;
        return fail("ISSUER_ENTRY_STDERR_RETURN_UNKNOWN",C.last_error);
    }
    hold(prepared->stderr_reader,"issuer_entry_stderr_reader");
    hold(grants->stderr_writer,"issuer_entry_stderr_launch_writer");
    if(!CALL(O_INHERIT,0,0,SetHandleInformation(grants->stderr_writer,HANDLE_FLAG_INHERIT,HANDLE_FLAG_INHERIT)) ||
       !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(prepared->stderr_reader,&flags)) || flags ||
       !g2_issuer_prepare_entry_query_wait(&grants->issuer_query) ||
       !g2_formal_provider_forward(&prep.providers,grants->providers) ||
       !issuer_entry_reader_copy(prep.narrow[0],&grants->receipt_reader) ||
       !issuer_entry_reader_copy(prep.narrow[1],&grants->ack_reader) ||
       !g2_issuer_entry_launch_command(roles[0].path,C.self.pid,C.self.created,grants,
            prepared->allow,prepared->command))
        return FALSE;
    for(size_t i=0;i<_countof(prepared->allow);++i) {
        DWORD rights=(DWORD)(i==3?G2_ENTRY_ISSUER_QUERY_WAIT:
            i>=4 && i<4+2*G2_FORMAL_PROVIDER_COUNT?
                (i%2?SECTION_MAP_READ:G2_SOURCE_OBSERVER_ACCESS):FILE_GENERIC_READ);
        if(!CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(prepared->allow[i],&flags)) ||
           flags!=HANDLE_FLAG_INHERIT ||
           (i>=3 && !exact_handle_access(prepared->allow[i],rights)))
            return fail("ISSUER_ENTRY_LAUNCH_FLAGS_OR_ACCESS",C.last_error);
        if(i<3 && (DWORD)CALL(G2_ENTRY_OFFER_FILE_TYPE,0,0,GetFileType(prepared->allow[i]))!=FILE_TYPE_PIPE)
            return fail("ISSUER_ENTRY_STANDARD_PIPE_TYPE",C.last_error);
    }
    if(!issuer_private_object(prepared->plan.reader,TRUE,&ordinary) || ordinary ||
       !issuer_private_object(prepared->status_reader,TRUE,&ordinary) || ordinary ||
       !issuer_private_object(prepared->stderr_reader,TRUE,&ordinary) || ordinary ||
       C.issue[0] || C.uncertain)
        return fail("ISSUER_ENTRY_PIPE_ORDINARY_ACCESS",C.last_error);
    prepared->ready=TRUE;
    return TRUE;
}

static BOOL issuer_sources_end(void)
{
    prep.providers.matched=0;
    if(!same_file_end(prep.self.handle,&prep.self.identity) ||
       !g2_formal_provider_bind(&prep.providers,prep.self.handle,prep.source_section))
        return FALSE;
    prep.loaded_final=prep.providers.matched;
    for(size_t i=0;i<_countof(roles);++i)
        if(!same_file_end(prep.role[i].handle,&prep.role[i].identity))return FALSE;
    for(size_t i=0;i<G2_FORMAL_PROVIDER_COUNT;++i)
        if(!same_file_end(prep.provider[i].handle,&prep.provider[i].identity))return FALSE;
    for(size_t i=0;i<namespace_count;++i) {
        Identity actual;
        if(!file_identity(namespace_pins[i].handle,namespace_pins[i].path,&actual,TRUE) ||
           memcmp(actual.id,namespace_pins[i].id.id,sizeof(actual.id)))
            return fail("ISSUER_NAMESPACE_FINAL_ID",C.last_error);
    }
    return prep.loaded_initial==prep.loaded_final || fail("ISSUER_LOADED_SET_CHANGED",0);
}

int wmain(int argc,wchar_t **argv)
{
    char expected[65]={0};
    DWORD width;
    BOOL member=TRUE,closed,ready=FALSE;
    char self_id[49]={0}, entry_id[49]={0}, root_id[49]={0}, s_id[49]={0};
    if(argc!=3 || wcscmp(argv[1],L"--prepare-protected-source-issuer") || wcslen(argv[2])!=64)
        return 2;
    for(size_t i=0;i<64;++i) {
        if(argv[2][i]>127)return 2;
        expected[i]=(char)argv[2][i];
    }
    if(!valid_digest(expected) || !g2_chain_open_meter(16777216ULL,128))return 2;
    C.tail_read_cap=C.read_cap;
    /* Candidate readiness ceilings, including source re-observation and close. */
    C.work_cap=1100;
    C.tail_cap=420;
    C.native_work_cap=6700;
    C.native_tail_cap=2600;
    C.clock_cap=5000;
    width=(DWORD)CALL(O_SELF_IMAGE,sizeof(C.self_path),0,GetModuleFileNameW(NULL,C.self_path,PATH_CAP));
    if(!width || width>=PATH_CAP || _wcsicmp(C.self_path,G2_ISSUER_PROTECTED_IMAGE)) {
        fail("ISSUER_EXACT_PROTECTED_IMAGE_REQUIRED",C.last_error);
        goto done;
    }
    prep.protected_image=TRUE;
    if(!prepare_authority() || !CALL(O_JOB_MEMBER,sizeof(member),0,
         IsProcessInJob((HANDLE)(LONG_PTR)-1,NULL,&member)) || member)
        goto done;
    prep.no_job=TRUE;
    if(!issuer_private_object((HANDLE)(LONG_PTR)-1,FALSE,&prep.ordinary_process_allowed))
        goto done;
    prep.private_process=TRUE;
    if(!issuer_record_sources(expected) ||
       !CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(G2_ISSUER_PRIVATE_PIPES,1,&C.create_sd,NULL)) ||
       !issuer_prepare_carriers())
        goto done;
    prep.both_ready=TRUE;
    if(!issuer_sources_end())goto done;
    prep.terminal_sources=TRUE;
    if(!issuer_prepare_entry_launch())goto done;
    C.tail=TRUE;
    if(!issuer_sources_end())goto done;
    identity_text(prep.self.identity.id,self_id);
    identity_text(prep.role[0].identity.id,entry_id);
    identity_text(prep.role[1].identity.id,root_id);
    identity_text(prep.role[2].identity.id,s_id);
    ready=TRUE;
done:
    closed=release_all();
    printf("{\"state\":\"%s\",\"issue\":\"%s\",\"protected_image\":%s,\"no_job\":%s,"
           "\"private_process\":%s,\"ordinary_process_allow\":%lu,\"paired_carriers_ready\":%s,"
           "\"terminal_sources\":%s,\"loaded_initial\":%lu,\"loaded_final\":%lu,\"closed\":%s,"
           "\"selected_work\":%llu,\"selected_tail\":%llu,\"source_read_requests\":%llu,"
           "\"peak_handles\":%zu,\"issuer_pid\":%lu,\"issuer_created\":\"%llu\","
           "\"source_file_ids\":[\"%s\",\"%s\",\"%s\",\"%s\"],"
           "\"entry_launch_grants_prepared\":%s,\"entry_launch_handle_count\":%u,"
           "\"entry_expected_argv_count\":33,\"entry_status_capacity\":%lu,"
           "\"entry_preparation_static_bytes\":%llu,"
           "\"entry_starts\":0,\"formal_starts\":0,\"formal_issuer_qualified\":false}\n",
           ready&&closed?"PROTECTED_PREPARATION_OBSERVED_ONLY":"REFUSED_OR_UNQUALIFIED",
           C.issue,prep.protected_image?"true":"false",prep.no_job?"true":"false",
           prep.private_process?"true":"false",prep.ordinary_process_allowed,prep.both_ready?"true":"false",
           prep.terminal_sources?"true":"false",prep.loaded_initial,prep.loaded_final,closed?"true":"false",
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
           (unsigned long long)C.source_read_requests,C.peak,C.self.pid,(unsigned long long)C.self.created,
           self_id,entry_id,root_id,s_id,entry_preparation.ready?"true":"false",
           entry_preparation.ready?28U:0U,
           entry_preparation.status_capacity,(unsigned long long)sizeof(entry_preparation));
    return fflush(stdout)==0 && ready && closed ? 0 : 2;
}
