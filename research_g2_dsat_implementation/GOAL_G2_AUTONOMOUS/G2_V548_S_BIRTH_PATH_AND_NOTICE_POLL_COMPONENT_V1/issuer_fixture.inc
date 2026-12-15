/* Synthetic issuer: derives process fields from retained query handles.
   Authority booleans remain fixture-only and do not qualify a formal issuer. */
static BOOL fixture_query_process(HANDLE process,Stamp *out,const Pin *source)
{
    BYTE basic[56]={0}; ULONG used=0; DWORD granted=0,flags=0,chars=PATH_CAP;
    FILETIME born={0},gone={0},kernel={0},user={0}; wchar_t image[PATH_CAP];
    if(!source||!source->handle||!source->path[0])return FALSE;
    if((LONG)CALL(O_ROOT_OBJECT,sizeof(basic),0,NtQueryObject(process,0,basic,sizeof(basic),&used))!=0 || used!=sizeof(basic))return FALSE;
    memcpy(&granted,basic+4,sizeof(granted));
    if(granted!=(PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE) ||
       !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(process,&flags)) ||
       (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE)) ||
       !(out->pid=(DWORD)CALL(O_PID,sizeof(out->pid),0,GetProcessId(process))) ||
       !CALL(O_TIMES,32,0,GetProcessTimes(process,&born,&gone,&kernel,&user)) || !ft64(born) || ft64(gone) ||
       (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0))!=WAIT_TIMEOUT)return FALSE;
    out->created=ft64(born);out->exited=0;
    if(!CALL(O_IMAGE,sizeof(image),0,QueryFullProcessImageNameW(process,0,image,&chars))||
       !chars||chars>=_countof(image)||_wcsicmp(image,source->path)||
       !same_file_end(source->handle,&source->identity))return FALSE;
    return !C.issue[0]&&!C.uncertain;
}

static int issuer_fixture_retain(void)
{
    puts("{\"stage\":\"ORIGINAL_HANDLES_RETAINED_UNKNOWN\",\"formal_starts\":0}");
    fflush(stdout);Sleep(INFINITE);return 90;
}

static Pin issuer_image_guard,issuer_root_guard,issuer_entry_guard,issuer_s_guard;
static Pin issuer_provider_guards[G2_FORMAL_PROVIDER_COUNT];
static size_t issuer_provider_count;
static char issuer_entry_id[49],issuer_s_id[49],issuer_provider_digest[65];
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

static BOOL issuer_aux_sources(void)
{
    Pin *roles[2]={&issuer_entry_guard,&issuer_s_guard};
    const wchar_t *names[2]={L"entry.exe",L"s.exe"};
    BYTE vector[G2_FORMAL_PROVIDER_COUNT*(48+64)];size_t offset=0;
    for(size_t i=0;i<2;++i){
        Pin *pin=roles[i];
        if(!fixture_role_path(names[i],pin->path))return FALSE;
        pin->handle=open_file(pin->path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
        if(!pin->handle||!file_identity(pin->handle,pin->path,&pin->identity,FALSE)||pin->identity.links!=1||
           !hash_handle(pin->handle,&pin->identity,pin->sha,NULL,0))return fail("ISSUER_ROLE_SOURCE",C.last_error);
    }
    identity_text(issuer_entry_guard.identity.id,issuer_entry_id);
    identity_text(issuer_s_guard.identity.id,issuer_s_id);
    for(size_t i=0;i<G2_FORMAL_PROVIDER_COUNT;++i){
        char id[49];Pin *pin=&issuer_provider_guards[i];
        if(!g2_source_lease_acquire(pin,g2_formal_providers[i].path,g2_formal_providers[i].id,
              g2_formal_providers[i].bytes,g2_formal_providers[i].sha256))return FALSE;
        ++issuer_provider_count;identity_text(pin->identity.id,id);
        memcpy(vector+offset,id,48);offset+=48;memcpy(vector+offset,pin->sha,64);offset+=64;
    }
    hash_memory(vector,offset,issuer_provider_digest);return issuer_provider_count==G2_FORMAL_PROVIDER_COUNT;
}

static BOOL issuer_all_sources_recheck(void)
{
    Pin *roles[4]={&issuer_image_guard,&issuer_root_guard,&issuer_entry_guard,&issuer_s_guard};
    if(issuer_provider_count!=G2_FORMAL_PROVIDER_COUNT)return FALSE;
    for(size_t i=0;i<4;++i)if(!same_file_end(roles[i]->handle,&roles[i]->identity))return FALSE;
    for(size_t i=0;i<G2_FORMAL_PROVIDER_COUNT;++i)
        if(!same_file_end(issuer_provider_guards[i].handle,&issuer_provider_guards[i].identity))return FALSE;
    return TRUE;
}

static int issuer_fixture(void)
{
    G2IssuerCarrier carrier={0},ack={0}; LARGE_INTEGER nonce={0}; wchar_t name[128], ack_name[128];
    BYTE ack_frame[G2_ROOT_RELEASE_ACK_BYTES]; char ack_sha[65]; G2RootReleaseBinding release={0};
    char line[160],extra,joint[65],manifest[512],body[G2_ISSUER_FRAME_CAP],digest[65],encoded[2*G2_ISSUER_FRAME_CAP+1];
    unsigned long long root_value=0,s_value=0; HANDLE root=NULL,supervisor=NULL; Stamp r={0},s={0},self={0};
    BOOL closed; int length;
    ZeroMemory(&C,sizeof(C)); C.handle_cap=96; C.work_cap=1200; C.tail_cap=500;
    C.native_work_cap=8000; C.native_tail_cap=4000; C.clock_cap=6000;
    C.read_cap=C.work_read_cap=C.tail_read_cap=33554432; C.write_cap=8192; C.deadline=1e100;
    if(!QueryPerformanceFrequency(&C.frequency)||!QueryPerformanceCounter(&nonce)||
       !ConvertStringSecurityDescriptorToSecurityDescriptorW(
          L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")",1,&C.create_sd,NULL)||
       swprintf_s(name,_countof(name),L"\\\\.\\pipe\\g2-issuer-%lu-%llu",GetCurrentProcessId(),
                  (unsigned long long)nonce.QuadPart)<=0 ||
       swprintf_s(ack_name,_countof(ack_name),L"\\\\.\\pipe\\g2-issuer-ack-%lu-%llu",GetCurrentProcessId(),
                  (unsigned long long)nonce.QuadPart)<=0)return 2;
    if(!issuer_guard_self()||!issuer_aux_sources()||!fixture_provider_begin_local(issuer_provider_guards)||!g2_issuer_carrier_prepare(&carrier,name,C.create_sd)||
       !g2_issuer_carrier_prepare(&ack,ack_name,C.create_sd))return issuer_fixture_retain();
    printf("{\"stage\":\"ISSUER_READY\",\"pid\":%lu,\"reader_handle\":\"%llu\",\"ack_reader_handle\":\"%llu\","
           "\"writer_private\":true,\"self_backing_verified\":true,\"self_file_id\":\"%s\",\"self_sha256\":\"%s\","
           "\"entry_file_id\":\"%s\",\"entry_sha256\":\"%s\",\"s_file_id\":\"%s\",\"s_sha256\":\"%s\","
           "\"provider_count\":%llu,\"provider_digest\":\"%s\",\"provider_initial_mask\":%lu,"
           "\"formal_issuer_qualified\":false,\"provider_handles\":[",GetCurrentProcessId(),
           (unsigned long long)(UINT_PTR)carrier.reader,(unsigned long long)(UINT_PTR)ack.reader,actual_self_id,actual_self_sha,issuer_entry_id,issuer_entry_guard.sha,
           issuer_s_id,issuer_s_guard.sha,(unsigned long long)issuer_provider_count,issuer_provider_digest,fixture_providers.initial_mask);
    for(size_t i=0;i<2*G2_FORMAL_PROVIDER_COUNT;++i)
        printf("%s\"%llu\"",i?",":"",(unsigned long long)(UINT_PTR)fixture_providers.set.handles[i]);
    printf("]}\n");
    if(fflush(stdout)||getchar()!='C'||!fgets(line,sizeof(line),stdin) ||
       sscanf_s(line,"%llu %llu %c",&root_value,&s_value,&extra,1u)!=2 ||
       !root_value||!s_value||root_value==s_value||root_value>UINTPTR_MAX-16||s_value>UINTPTR_MAX-16)
        return issuer_fixture_retain();
    root=hold((HANDLE)(UINT_PTR)root_value,"fixture_original_ROOT_query");
    supervisor=hold((HANDLE)(UINT_PTR)s_value,"fixture_original_S_query");
    if(!root||!supervisor||C.uncertain||!fixture_query_process(root,&r,&issuer_root_guard)||
       !fixture_query_process(supervisor,&s,&issuer_s_guard)||!stamp(GetCurrentProcess(),&self)||self.exited||
       self.pid==r.pid||self.pid==s.pid||r.pid==s.pid||self.created>r.created||r.created>s.created||
       !issuer_all_sources_recheck()||!proof_set(joint,manifest))return issuer_fixture_retain();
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
    release.issuer=(G2AckProcessRef){self.pid,self.created};
    release.root=(G2AckProcessRef){r.pid,r.created};
    release.supervisor=(G2AckProcessRef){s.pid,s.created};
    strcpy_s(release.manifest_sha,sizeof(release.manifest_sha),C.manifest_sha);
    strcpy_s(release.receipt_sha,sizeof(release.receipt_sha),digest);
    if(!g2_ack_encode(&release,ack_frame)||!close_held(ack.reader))return issuer_fixture_retain();
    ack.reader=NULL;
    hash_memory(ack_frame,sizeof(ack_frame),ack_sha);
    if(!g2_issuer_carrier_send_once(&ack,ack_frame,sizeof(ack_frame)))return issuer_fixture_retain();
    printf("{\"stage\":\"ISSUER_SENT\",\"bytes\":%d,\"sha256\":\"%s\",\"receipt_hex\":\"%s\","
           "\"writer_closed\":true,\"process_fields_from_handles\":true,\"file_fields_from_root_guard\":true,\"guard_held\":true,"
           "\"test_only_authority_claims\":true,\"formal_issuer_qualified\":false,"
           "\"S_live_path_matches_guard\":true,\"S_guard_file_id\":\"%s\",\"S_guard_sha256\":\"%s\","
           "\"ack_bytes\":172,\"ack_sha256\":\"%s\",\"ack_writer_closed\":true}\n",
           length,digest,encoded,issuer_s_id,issuer_s_guard.sha,ack_sha);
    if(fflush(stdout)||getchar()!='F')return issuer_fixture_retain();
    C.tail=TRUE;if(!fixture_provider_end()||!issuer_all_sources_recheck())return issuer_fixture_retain();
    closed=release_all();
    printf("{\"stage\":\"ISSUER_FINAL\",\"guard_rechecked\":true,\"closed\":%s,\"work_calls\":%llu,\"tail_calls\":%llu,"
           "\"native_work\":%llu,\"native_tail\":%llu,\"source_read_requests\":%llu,"
           "\"metadata_requests\":%llu,\"provider_count\":%llu,\"provider_final_mask\":%lu,\"extra_source_static_bytes\":%llu,\"formal_starts\":0}\n",closed?"true":"false",
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
           (unsigned long long)C.native_work,(unsigned long long)C.native_tail,
           (unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),
           (unsigned long long)issuer_provider_count,fixture_providers.final_mask,(unsigned long long)(sizeof(issuer_image_guard)+sizeof(issuer_root_guard)+
           sizeof(issuer_entry_guard)+sizeof(issuer_s_guard)+sizeof(issuer_provider_guards)+sizeof(issuer_provider_count)+
           sizeof(issuer_entry_id)+sizeof(issuer_s_id)+sizeof(issuer_provider_digest)));
    return closed?0:4;
}
