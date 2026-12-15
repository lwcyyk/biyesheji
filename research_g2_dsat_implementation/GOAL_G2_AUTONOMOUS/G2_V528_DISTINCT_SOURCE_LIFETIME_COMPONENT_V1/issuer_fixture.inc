/* Synthetic issuer: derives process fields from retained query handles.
   Authority booleans remain fixture-only and do not qualify a formal issuer. */
static BOOL fixture_query_process(HANDLE process,Stamp *out,BOOL check_image)
{
    BYTE basic[56]={0}; ULONG used=0; DWORD granted=0,flags=0,chars=PATH_CAP;
    FILETIME born={0},gone={0},kernel={0},user={0}; wchar_t image[PATH_CAP],self[PATH_CAP];
    if((LONG)CALL(O_ROOT_OBJECT,sizeof(basic),0,NtQueryObject(process,0,basic,sizeof(basic),&used))!=0 || used!=sizeof(basic))return FALSE;
    memcpy(&granted,basic+4,sizeof(granted));
    if(granted!=(PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE) ||
       !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(process,&flags)) ||
       (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE)) ||
       !(out->pid=(DWORD)CALL(O_PID,sizeof(out->pid),0,GetProcessId(process))) ||
       !CALL(O_TIMES,32,0,GetProcessTimes(process,&born,&gone,&kernel,&user)) || !ft64(born) || ft64(gone) ||
       (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0))!=WAIT_TIMEOUT)return FALSE;
    out->created=ft64(born);out->exited=0;
    if(check_image){
        DWORD self_chars=fixture_role_path(L"root.exe",self)?(DWORD)wcslen(self):0;
        if(!self_chars||self_chars>=_countof(self)||
           !CALL(O_IMAGE,sizeof(image),0,QueryFullProcessImageNameW(process,0,image,&chars))||
           chars>=_countof(image)||_wcsicmp(image,self))return FALSE;
    }
    return !C.issue[0]&&!C.uncertain;
}

static int issuer_fixture_retain(void)
{
    puts("{\"stage\":\"ORIGINAL_HANDLES_RETAINED_UNKNOWN\",\"formal_starts\":0}");
    fflush(stdout);Sleep(INFINITE);return 90;
}

static Pin issuer_image_guard,issuer_root_guard;
static BOOL issuer_guard_self(void)
{
    DWORD chars; HANDLE section; HMODULE module; LONG status=-1;
    Pin *pin=&issuer_image_guard;
    chars=(DWORD)CALL(O_SELF_IMAGE,sizeof(pin->path),0,GetModuleFileNameW(NULL,pin->path,PATH_CAP));
    if(!chars||chars>=PATH_CAP)return fail("ISSUER_IMAGE_PATH",C.last_error);
    pin->handle=open_file(pin->path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!pin->handle||!file_identity(pin->handle,pin->path,&pin->identity,FALSE)||pin->identity.links!=1||
       !hash_handle(pin->handle,&pin->identity,pin->sha,NULL,0))return fail("ISSUER_IMAGE_GUARD",C.last_error);
    section=g2_source_map_grant(pin->handle);
    module=(HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD,0,0,GetModuleHandleW(NULL));
    if(!section||!module||!CALL(O_INHERIT,0,0,SetHandleInformation(section,HANDLE_FLAG_INHERIT,0))||
       !g2_map_same_backing(module,section,&status)||status!=0||!close_held(section))
        return fail("ISSUER_IMAGE_BACKING",(DWORD)status);
    identity_text(pin->identity.id,actual_self_id);strcpy_s(actual_self_sha,sizeof(actual_self_sha),pin->sha);
    if(!fixture_role_path(L"root.exe",issuer_root_guard.path))return FALSE;
    issuer_root_guard.handle=open_file(issuer_root_guard.path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!issuer_root_guard.handle||!file_identity(issuer_root_guard.handle,issuer_root_guard.path,&issuer_root_guard.identity,FALSE)||
       issuer_root_guard.identity.links!=1||!hash_handle(issuer_root_guard.handle,&issuer_root_guard.identity,issuer_root_guard.sha,NULL,0))
       return fail("ISSUER_ROOT_SOURCE_GUARD",C.last_error);
    identity_text(issuer_root_guard.identity.id,actual_root_id);strcpy_s(actual_root_sha,sizeof(actual_root_sha),issuer_root_guard.sha);
    return TRUE;
}

static int issuer_fixture(void)
{
    G2IssuerCarrier carrier={0}; LARGE_INTEGER nonce={0}; wchar_t name[128];
    char line[160],extra,joint[65],manifest[512],body[G2_ISSUER_FRAME_CAP],digest[65],encoded[2*G2_ISSUER_FRAME_CAP+1];
    unsigned long long root_value=0,s_value=0; HANDLE root=NULL,supervisor=NULL; Stamp r={0},s={0},self={0};
    BOOL closed; int length;
    ZeroMemory(&C,sizeof(C)); C.handle_cap=64; C.work_cap=500; C.tail_cap=300;
    C.native_work_cap=4000; C.native_tail_cap=2400; C.clock_cap=3000;
    C.read_cap=C.work_read_cap=C.tail_read_cap=2097152; C.write_cap=8192; C.deadline=1e100;
    if(!QueryPerformanceFrequency(&C.frequency)||!QueryPerformanceCounter(&nonce)||
       !ConvertStringSecurityDescriptorToSecurityDescriptorW(
          L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")",1,&C.create_sd,NULL)||
       swprintf_s(name,_countof(name),L"\\\\.\\pipe\\g2-issuer-%lu-%llu",GetCurrentProcessId(),
                  (unsigned long long)nonce.QuadPart)<=0)return 2;
    if(!issuer_guard_self()||!g2_issuer_carrier_prepare(&carrier,name,C.create_sd))return issuer_fixture_retain();
    printf("{\"stage\":\"ISSUER_READY\",\"pid\":%lu,\"reader_handle\":\"%llu\","
           "\"writer_private\":true,\"self_backing_verified\":true,\"self_file_id\":\"%s\",\"self_sha256\":\"%s\",\"formal_issuer_qualified\":false}\n",GetCurrentProcessId(),
           (unsigned long long)(UINT_PTR)carrier.reader,actual_self_id,actual_self_sha);
    if(fflush(stdout)||getchar()!='C'||!fgets(line,sizeof(line),stdin) ||
       sscanf_s(line,"%llu %llu %c",&root_value,&s_value,&extra,1u)!=2 ||
       !root_value||!s_value||root_value==s_value||root_value>UINTPTR_MAX-16||s_value>UINTPTR_MAX-16)
        return issuer_fixture_retain();
    root=hold((HANDLE)(UINT_PTR)root_value,"fixture_original_ROOT_query");
    supervisor=hold((HANDLE)(UINT_PTR)s_value,"fixture_original_S_query");
    if(!root||!supervisor||C.uncertain||!fixture_query_process(root,&r,TRUE)||
       !fixture_query_process(supervisor,&s,FALSE)||!stamp(GetCurrentProcess(),&self)||self.exited||
       self.pid==r.pid||self.pid==s.pid||r.pid==s.pid||self.created>r.created||r.created>s.created||
       !same_file_end(issuer_image_guard.handle,&issuer_image_guard.identity)||
       !same_file_end(issuer_root_guard.handle,&issuer_root_guard.identity)||!proof_set(joint,manifest))return issuer_fixture_retain();
    length=snprintf(body,sizeof(body),
       "{\"schema\":\"g2-independent-root-custody/1\",\"scope\":\"%s\","
       "\"independent_issuer_and_root_custody_confirmed\":true,"
       "\"original_provider_guards_held_through_S_binding\":true,\"original_process_handles_observed\":true,"
       "\"root_pid\":%lu,\"root_created\":\"%llu\",\"supervisor_pid\":%lu,\"supervisor_created\":\"%llu\","
       "\"observer_pid\":%lu,\"observer_created\":\"%llu\",\"root_file_id\":\"%s\","
       "\"root_sha256\":\"%s\",\"manifest_sha256\":\"%s\",\"joint_proof_sha256\":\"%s\"}",
       SCENARIO,r.pid,(unsigned long long)r.created,s.pid,(unsigned long long)s.created,
       self.pid,(unsigned long long)self.created,actual_root_id,actual_root_sha,C.manifest_sha,joint);
    if(length<=0||(size_t)length>=sizeof(body))return issuer_fixture_retain();
    hash_memory(body,(size_t)length,digest);hex((const BYTE *)body,(size_t)length,encoded);
    if(!close_held(carrier.reader))return issuer_fixture_retain();carrier.reader=NULL;
    if(!g2_issuer_carrier_send_once(&carrier,(const BYTE *)body,(DWORD)length))return issuer_fixture_retain();
    printf("{\"stage\":\"ISSUER_SENT\",\"bytes\":%d,\"sha256\":\"%s\",\"receipt_hex\":\"%s\","
           "\"writer_closed\":true,\"process_fields_from_handles\":true,\"file_fields_from_root_guard\":true,\"guard_held\":true,"
           "\"test_only_authority_claims\":true,\"formal_issuer_qualified\":false}\n",length,digest,encoded);
    if(fflush(stdout)||getchar()!='F')return issuer_fixture_retain();
    C.tail=TRUE;if(!same_file_end(issuer_image_guard.handle,&issuer_image_guard.identity)||
       !same_file_end(issuer_root_guard.handle,&issuer_root_guard.identity))return issuer_fixture_retain();
    closed=release_all();
    printf("{\"stage\":\"ISSUER_FINAL\",\"guard_rechecked\":true,\"closed\":%s,\"work_calls\":%llu,\"tail_calls\":%llu,"
           "\"native_work\":%llu,\"native_tail\":%llu,\"formal_starts\":0}\n",closed?"true":"false",
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
           (unsigned long long)C.native_work,(unsigned long long)C.native_tail);
    return closed?0:4;
}
