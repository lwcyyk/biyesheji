#ifndef G2_BOUND_ISSUER_V1_H
#define G2_BOUND_ISSUER_V1_H
#include "g2_bound_issuer_types_v1.h"

#define G2_BOUND_ISSUER_IMAGE CODE_PATH L"\\g2_native_source_issuer_v610.exe"
#define G2_ISSUER_SOURCE_VALID_SD ((Op)(O_LAST+145))
#define G2_ISSUER_SOURCE_SD_LENGTH ((Op)(O_LAST+146))
#define G2_ISSUER_SOURCE_ADMIN_OWNER ((Op)(O_LAST+147))
#define G2_ISSUER_SOURCE_SYSTEM_OWNER ((Op)(O_LAST+148))
#define G2_ISSUER_SOURCE_PARENT_BASIC ((Op)(O_LAST+149))
#define G2_ISSUER_SOURCE_OPEN_PROCESS ((Op)(O_LAST+150))
#define G2_ISSUER_SOURCE_OP_COUNT 6U

typedef struct {
    PVOID reserved1, peb;
    PVOID reserved2[2];
    ULONG_PTR self_pid, parent_pid;
} G2IssuerRoleBasicInfo;
_Static_assert(sizeof(G2IssuerRoleBasicInfo)==48,"x64 process basic information");
__declspec(dllimport) LONG NTAPI NtQueryInformationProcess(HANDLE,ULONG,PVOID,ULONG,PULONG);

/* This establishes the actual parent relation. Approval of that parent's
   protected release code is an additional caller obligation. */
static BOOL g2_issuer_actual_parent(HANDLE parent,DWORD pid,uint64_t created,
                                     const wchar_t *expected)
{
    G2IssuerRoleBasicInfo basic={0};
    FILETIME born={0},ended={0},kernel={0},user={0};
    wchar_t image[PATH_CAP];
    DWORD width=PATH_CAP;
    ULONG used=0;
    LONG status;
    if(!parent || !pid || !created || !expected || !C.self.pid || !C.self.created ||
       pid==C.self.pid || created>C.self.created)
        return fail("ISSUER_ROLE_PARENT_SCOPE",0);
    status=(LONG)CALL(G2_ISSUER_SOURCE_PARENT_BASIC,sizeof(basic),0,
        NtQueryInformationProcess((HANDLE)(LONG_PTR)-1,0,&basic,sizeof(basic),&used));
    if(status!=0 || used!=sizeof(basic) ||
       basic.self_pid!=(ULONG_PTR)C.self.pid || basic.parent_pid!=(ULONG_PTR)pid)
        return fail("ISSUER_ROLE_ACTUAL_PARENT", (DWORD)status);
    if((DWORD)CALL(O_PID,sizeof(pid),0,GetProcessId(parent))!=pid ||
       !CALL(O_TIMES,32,0,GetProcessTimes(parent,&born,&ended,&kernel,&user)) ||
       ft64(born)!=created || ft64(ended) ||
       (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(parent,0))!=WAIT_TIMEOUT ||
       !CALL(O_IMAGE,sizeof(image),0,QueryFullProcessImageNameW(parent,0,image,&width)) ||
       !width || width>=PATH_CAP || _wcsicmp(image,expected))
        return fail("ISSUER_ROLE_PARENT_INSTANCE",C.last_error);
    return TRUE;
}

static BOOL g2_issuer_private_process(HANDLE process,DWORD *ordinary)
{
    BYTE privileges[1024];
    DWORD needed=0,length=0,revision=0,access=0,privilege_bytes=sizeof(privileges);
    SECURITY_DESCRIPTOR_CONTROL control=0;
    PSID owner=NULL;
    BOOL allowed=FALSE,defaulted=FALSE;
    GENERIC_MAPPING mapping={READ_CONTROL|PROCESS_QUERY_INFORMATION|PROCESS_VM_READ,
        READ_CONTROL|PROCESS_SET_INFORMATION|PROCESS_VM_WRITE|PROCESS_VM_OPERATION,
        READ_CONTROL|SYNCHRONIZE,PROCESS_ALL_ACCESS};
    PSECURITY_DESCRIPTOR descriptor=(PSECURITY_DESCRIPTOR)C.security_buffer;
    if(!CALL(O_SECURITY,sizeof(C.security_buffer),0,GetKernelObjectSecurity(process,
            OWNER_SECURITY_INFORMATION|GROUP_SECURITY_INFORMATION|DACL_SECURITY_INFORMATION,
            descriptor,sizeof(C.security_buffer),&needed)) ||
       needed>sizeof(C.security_buffer) ||
       !CALL(G2_ISSUER_SOURCE_VALID_SD,0,0,IsValidSecurityDescriptor(descriptor)) ||
       !(length=(DWORD)CALL(G2_ISSUER_SOURCE_SD_LENGTH,0,0,GetSecurityDescriptorLength(descriptor))) ||
       length>sizeof(C.security_buffer) ||
       !CALL(O_SD_CONTROL,0,0,GetSecurityDescriptorControl(descriptor,&control,&revision)) ||
       !(control&SE_DACL_PROTECTED) ||
       !CALL(O_SD_OWNER,0,0,GetSecurityDescriptorOwner(descriptor,&owner,&defaulted)) ||
       !owner ||
       (!CALL(G2_ISSUER_SOURCE_ADMIN_OWNER,0,0,IsWellKnownSid(owner,WinBuiltinAdministratorsSid)) &&
        !CALL(G2_ISSUER_SOURCE_SYSTEM_OWNER,0,0,IsWellKnownSid(owner,WinLocalSystemSid))) ||
       !CALL(O_ACCESS,sizeof(privileges),0,AccessCheck(descriptor,C.ordinary,MAXIMUM_ALLOWED,
            &mapping,(PPRIVILEGE_SET)privileges,&privilege_bytes,&access,&allowed)) ||
       (allowed && (access&~(PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE|READ_CONTROL))) ||
       C.issue[0] || C.uncertain)
        return fail("ISSUER_SOURCE_PROCESS_ACCESS",C.last_error);
    *ordinary=allowed?access:0;
    return TRUE;
}

/* The caller has validated the protected parent-code path. Its release code
   must create this role only after independent issuer/birth admission.
   This checks the same actual source instance and process/source protection. */
static BOOL g2_bind_issuer_from_parent(HANDLE parent,DWORD parent_pid,uint64_t parent_created,
        const wchar_t *parent_image,HANDLE original,DWORD issuer_pid,uint64_t issuer_created,
        G2BoundIssuerWitness *result)
{
    G2BoundIssuerWitness candidate={0};
    FILETIME born={0},ended={0},kernel={0},user={0};
    wchar_t expected[PATH_CAP],actual[PATH_CAP],created[32];
    char expected_id[49];
    DWORD width=PATH_CAP,integrity=0;
    uint64_t manifest_pid=0,manifest_created=0,bytes=0;
    HANDLE readable=NULL,token=NULL;
    Pin *source;
    BOOL in_job=TRUE,token_issued=FALSE,token_returned;
    int reference_id,instance;
    if(!result)return fail("ISSUER_SOURCE_WITNESS_MISSING",0);
    ZeroMemory(result,sizeof(*result));
    if(C.issue[0] || C.tail || C.uncertain || !C.self_role_verified || !C.ordinary ||
       !C.mj.s || !C.mj.tokens || !original || !issuer_pid || !issuer_created ||
       issuer_pid==C.self.pid || issuer_pid==parent_pid || issuer_created>parent_created)
        return fail("ISSUER_SOURCE_INSTANCE_OR_REFERENCE",0);
    reference_id=member(&C.mj,0,"source_issuer");
    instance=member(&C.mj,0,"source_issuer_instance");
    if(
       !boolean_member(&C.mj,0,"approved") ||
       !number_member(&C.mj,instance,"pid",&manifest_pid) || manifest_pid!=issuer_pid ||
       !wide_string(&C.mj,member(&C.mj,instance,"created"),created,_countof(created)) ||
       !root_decimal(created,&manifest_created) || manifest_created!=issuer_created ||
       !wide_string(&C.mj,member(&C.mj,reference_id,"path"),expected,PATH_CAP) ||
       _wcsicmp(expected,G2_BOUND_ISSUER_IMAGE) ||
       !number_member(&C.mj,reference_id,"bytes",&bytes) || bytes<4096 || bytes>1048576 ||
       !ascii(&C.mj,member(&C.mj,reference_id,"identity"),expected_id,sizeof(expected_id)) ||
       strlen(expected_id)!=48)
        return fail("ISSUER_SOURCE_INSTANCE_OR_REFERENCE",0);
    if(!g2_issuer_actual_parent(parent,parent_pid,parent_created,parent_image))
        return FALSE;
    candidate.parent_verified=TRUE;
    if((DWORD)CALL(O_PID,sizeof(issuer_pid),0,GetProcessId(original))!=issuer_pid ||
       !CALL(O_TIMES,32,0,GetProcessTimes(original,&born,&ended,&kernel,&user)) ||
       ft64(born)!=issuer_created || ft64(ended) ||
       (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(original,0))!=WAIT_TIMEOUT ||
       !CALL(O_IMAGE,sizeof(actual),0,QueryFullProcessImageNameW(original,0,actual,&width)) ||
       !width || width>=PATH_CAP || _wcsicmp(actual,expected) ||
       C.live>C.handle_cap || 2U>C.handle_cap-C.live)
        return fail("ISSUER_SOURCE_ORIGINAL_INSTANCE",C.last_error);
    readable=hold((HANDLE)(UINT_PTR)CALL(G2_ISSUER_SOURCE_OPEN_PROCESS,0,0,
        OpenProcess(READ_CONTROL|PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,FALSE,issuer_pid)),
        "issuer_source_read_control");
    if(!readable ||
       !CALL(O_TIMES,32,0,GetProcessTimes(readable,&born,&ended,&kernel,&user)) ||
       ft64(born)!=issuer_created || ft64(ended))
        return fail("ISSUER_SOURCE_READ_CONTROL_INSTANCE",C.last_error);
    token_returned=(BOOL)CALL(O_TOKEN_OPEN,0,0,
        (token_issued=TRUE,OpenProcessToken(readable,TOKEN_QUERY,&token)));
    if(token_issued)C.active->object=(uint64_t)(UINT_PTR)token;
    if(!token_issued || !token_returned || !token) {
        if(token_issued && (token || token_returned))C.uncertain=TRUE;
        return fail("ISSUER_SOURCE_TOKEN_RETURN",C.last_error);
    }
    hold(token,"issuer_source_primary_query");
    if(!token_identity(token,TRUE,&integrity) || integrity<SECURITY_MANDATORY_HIGH_RID ||
       !close_held(token) ||
       !CALL(O_JOB_MEMBER,sizeof(in_job),0,IsProcessInJob(readable,NULL,&in_job)) || in_job ||
       !g2_issuer_private_process(readable,&candidate.ordinary_allowed) ||
       !close_held(readable))
        return fail("ISSUER_SOURCE_ROLE_OR_PRIVATE_PROCESS",C.last_error);
    source=reference(&C.mj,reference_id,TRUE,NULL,0);
    if(!source || source->identity.links!=1 ||
       !g2_source_identity_matches(&source->identity,expected_id,bytes) ||
       !same_file_end(source->handle,&source->identity) ||
       (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(original,0))!=WAIT_TIMEOUT ||
       !CALL(O_TIMES,32,0,GetProcessTimes(original,&born,&ended,&kernel,&user)) ||
       ft64(born)!=issuer_created || ft64(ended))
        return fail("ISSUER_SOURCE_FILE_OR_FINAL_INSTANCE",C.last_error);
    candidate.pid=issuer_pid;
    candidate.created=issuer_created;
    candidate.integrity=integrity;
    candidate.no_job=TRUE;
    identity_text(source->identity.id,candidate.identity);
    strcpy_s(candidate.sha256,sizeof(candidate.sha256),source->sha);
    candidate.verified=TRUE;
    *result=candidate;
    return TRUE;
}

static const char *g2_issuer_source_op_name(unsigned op)
{
    static const char *const names[]={"IsValidSecurityDescriptor_issuer","GetSecurityDescriptorLength_issuer",
        "IsWellKnownSid_admin_issuer","IsWellKnownSid_system_issuer",
        "NtQueryInformationProcess_actual_parent","OpenProcess_issuer_read_control"};
    return op>=(unsigned)G2_ISSUER_SOURCE_VALID_SD &&
        op<(unsigned)G2_ISSUER_SOURCE_VALID_SD+G2_ISSUER_SOURCE_OP_COUNT?
        names[op-(unsigned)G2_ISSUER_SOURCE_VALID_SD]:NULL;
}

static void g2_issuer_source_json(const G2BoundIssuerWitness *witness)
{
    appendf("{\"verified\":%s,\"parent_verified\":%s,\"pid\":%lu,\"created\":\"%llu\","
        "\"integrity\":%lu,\"ordinary_process_allowed\":%lu,\"no_job\":%s,"
        "\"file_id\":\"%s\",\"sha256\":\"%s\",\"api_names\":[",
        witness->verified?"true":"false",witness->parent_verified?"true":"false",
        witness->pid,(unsigned long long)witness->created,witness->integrity,witness->ordinary_allowed,
        witness->no_job?"true":"false",witness->identity,witness->sha256);
    for(unsigned i=0;i<G2_ISSUER_SOURCE_OP_COUNT;++i){
        unsigned op=(unsigned)G2_ISSUER_SOURCE_VALID_SD+i;
        appendf("%s[%u,\"%s\"]",i?",":"",op,g2_issuer_source_op_name(op));
    }
    appendf("]}");
}
#endif
