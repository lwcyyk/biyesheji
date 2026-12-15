/* Synthetic issuer: derives process fields from retained query handles.
   Authority booleans remain fixture-only and do not qualify a formal issuer. */
static BOOL fixture_query_process(HANDLE process,Stamp *out,const Pin *source,DWORD required_access)
{
    BYTE basic[56]={0}; ULONG used=0; DWORD granted=0,flags=0,chars=PATH_CAP;
    FILETIME born={0},gone={0},kernel={0},user={0}; wchar_t image[PATH_CAP];
    if(!source||!source->handle||!source->path[0])return FALSE;
    if((LONG)CALL(O_ROOT_OBJECT,sizeof(basic),0,NtQueryObject(process,0,basic,sizeof(basic),&used))!=0 || used!=sizeof(basic))return FALSE;
    memcpy(&granted,basic+4,sizeof(granted));
    if(granted!=required_access ||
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

/* The raw file grant refers to a separately opened reader on the exact
   same file object. Only the form and the original process handles are
   checked here; their protected issuing authority is a separate boundary. */
#define ISSUER_NOTICE_REWIND ((Op)(O_LAST+134))
static BOOL issuer_read_raw_notice(HANDLE reader,const char *expected_id,
                                   G2BirthNotice *notice,char digest[65])
{
    BYTE rights[56]={0},raw[G2_BIRTH_NOTICE_BYTES];
    ULONG used=0;
    DWORD granted=0,flags=0,n=0;
    FILE_ID_INFO file={0},after={0};
    FILE_STANDARD_INFO standard={0};
    LARGE_INTEGER zero={0};
    char id[49];
    if(strlen(expected_id)!=48 || !reader ||
       (LONG)CALL(O_ROOT_OBJECT,sizeof(rights),0,NtQueryObject(reader,0,rights,sizeof(rights),&used))!=0 ||
       used!=sizeof(rights))
        return fail("ISSUER_RAW_NOTICE_HANDLE_RIGHTS",C.last_error);
    memcpy(&granted,rights+4,sizeof(granted));
    if(granted!=FILE_GENERIC_READ ||
       !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(reader,&flags)) ||
       (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE)) ||
       !CALL(O_ID,sizeof(file),0,GetFileInformationByHandleEx(reader,FileIdInfo,&file,sizeof(file))) ||
       !CALL(O_STANDARD,sizeof(standard),0,GetFileInformationByHandleEx(reader,FileStandardInfo,&standard,sizeof(standard))) ||
       standard.Directory || standard.DeletePending || standard.NumberOfLinks!=1 || standard.EndOfFile.QuadPart!=sizeof(raw))
        return fail("ISSUER_RAW_NOTICE_OBJECT_SCOPE",C.last_error);
    identity_text((const BYTE *)&file,id);
    if(strcmp(id,expected_id))return fail("ISSUER_RAW_NOTICE_EXTERNAL_FILE_ID",0);
    if(!CALL(ISSUER_NOTICE_REWIND,0,0,SetFilePointerEx(reader,zero,NULL,FILE_BEGIN)) ||
       !CALL_IO(O_READ,sizeof(raw),0,ReadFile(reader,raw,sizeof(raw),&n,NULL),n) ||
       n!=sizeof(raw) || !g2_notice_decode(raw,n,notice) || memcmp(notice->raw_file_id,&file,sizeof(file)) ||
       !CALL(O_ID,sizeof(after),0,GetFileInformationByHandleEx(reader,FileIdInfo,&after,sizeof(after))) ||
       memcmp(&file,&after,sizeof(file)) ||
       !CALL(O_STANDARD,sizeof(standard),0,GetFileInformationByHandleEx(reader,FileStandardInfo,&standard,sizeof(standard))) ||
       standard.Directory || standard.DeletePending || standard.NumberOfLinks!=1 ||
       standard.EndOfFile.QuadPart!=sizeof(raw) || C.issue[0] || C.uncertain)
        return fail("ISSUER_RAW_NOTICE_CONTENT_OR_OBJECT",C.last_error);
    hash_memory(raw,sizeof(raw),digest);
    return TRUE;
}

static int issuer_reject_known_raw_id(G2IssuerCarrier *receipt,G2IssuerCarrier *ack,
                                      HANDLE root,const Stamp *r,uint64_t body_requests)
{
    FILETIME b={0},e={0},kernel={0},user={0};
    DWORD pid;
    BOOL closed;

    if(strcmp(C.issue,"ISSUER_RAW_NOTICE_EXTERNAL_FILE_ID") || C.uncertain ||
       receipt->write_issued || ack->write_issued || body_requests)
        return issuer_fixture_retain();

    C.tail=TRUE;
    /* Close only our two known unsent writers. EOF is a refusal for ROOT. */
    if(!close_held(ack->writer) || !close_held(receipt->writer))
        return issuer_fixture_retain();
    ack->writer=NULL;
    receipt->writer=NULL;
    if((DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(root,6000))!=WAIT_OBJECT_0 ||
       !(pid=(DWORD)CALL(O_PID,sizeof(pid),0,GetProcessId(root))) || pid!=r->pid ||
       !CALL(O_TIMES,32,0,GetProcessTimes(root,&b,&e,&kernel,&user)) ||
       ft64(b)!=r->created || !ft64(e) || ft64(e)<ft64(b))
        return issuer_fixture_retain();

    /* Preserve the known refusal in this structured receipt. Phase is tail;
       no additional work or issuance can be reached by clearing the meter. */
    C.issue[0]=0;
    if(!fixture_provider_end() || !issuer_all_sources_recheck())
        return issuer_fixture_retain();
    closed=release_all();
    printf("{\"stage\":\"ISSUER_REFUSED_RAW_FILE_ID\",\"issue\":\"ISSUER_RAW_NOTICE_EXTERNAL_FILE_ID\","
           "\"raw_prefix_body_read_requests\":%llu,\"receipt_write_issued\":false,\"ack_write_issued\":false,"
           "\"writers_closed\":true,\"root_original_terminal\":true,\"root_exited\":\"%llu\","
           "\"closed\":%s,\"work_calls\":%llu,\"tail_calls\":%llu,"
           "\"source_read_requests\":%llu,\"formal_starts\":0}\n",
           (unsigned long long)body_requests,(unsigned long long)ft64(e),closed?"true":"false",
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.source_read_requests);
    return fflush(stdout)==0&&closed ? 83:84;
}

static int issuer_fixture(void)
{
    G2IssuerCarrier carrier={0},ack={0}; LARGE_INTEGER nonce={0}; wchar_t name[128], ack_name[128];
    BYTE ack_frame[G2_ROOT_RELEASE_ACK_BYTES]; char ack_sha[65]; G2RootReleaseBinding release={0};
    char line[192],extra,joint[65],manifest[512],body[G2_ISSUER_FRAME_CAP],digest[65],encoded[2*G2_ISSUER_FRAME_CAP+1];
    char raw_id[49],raw_sha[65];
    unsigned long long root_value=0,raw_value=0;
    uint64_t before_raw=0;
    HANDLE root=NULL,supervisor=NULL,raw_notice_reader=NULL;
    Stamp r={0},s={0},self={0};
    G2BirthNotice notice={0};
    const DWORD query_wait=PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE;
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
       sscanf_s(line,"%llu %llu %48s %c",&root_value,&raw_value,raw_id,(unsigned)sizeof(raw_id),&extra,1u)!=3 ||
       !root_value||!raw_value||root_value==raw_value||root_value>UINTPTR_MAX-16||raw_value>UINTPTR_MAX-16)
        return issuer_fixture_retain();
    root=hold((HANDLE)(UINT_PTR)root_value,"fixture_original_ROOT_query_duplicate");
    raw_notice_reader=hold((HANDLE)(UINT_PTR)raw_value,"fixture_ROOT_raw_notice_readonly");
    if(!root||!raw_notice_reader||C.uncertain||
       !fixture_query_process(root,&r,&issuer_root_guard,query_wait|PROCESS_DUP_HANDLE)||
       !proof_set(joint,manifest))return issuer_fixture_retain();
    before_raw=C.source_read_requests;
    if(!issuer_read_raw_notice(raw_notice_reader,raw_id,&notice,raw_sha)) {
        if(!strcmp(C.issue,"ISSUER_RAW_NOTICE_EXTERNAL_FILE_ID"))
            return issuer_reject_known_raw_id(&carrier,&ack,root,&r,C.source_read_requests-before_raw);
        return issuer_fixture_retain();
    }
    if(notice.root_pid!=r.pid||notice.root_created!=r.created||strcmp(notice.manifest_sha,C.manifest_sha))
        return issuer_fixture_retain();
    if(!CALL(O_DUPLICATE_HANDLE,0,0,DuplicateHandle(root,(HANDLE)(UINT_PTR)notice.root_local_child_handle,
         GetCurrentProcess(),&supervisor,query_wait,FALSE,0))||
       !hold(supervisor,"fixture_original_S_query_from_ROOT")||
       !fixture_query_process(supervisor,&s,&issuer_s_guard,query_wait)||
       s.pid!=notice.child_pid||s.created!=notice.child_created||
       !stamp(GetCurrentProcess(),&self)||self.exited||
       self.pid==r.pid||self.pid==s.pid||r.pid==s.pid||self.created>r.created||r.created>s.created||
       !issuer_all_sources_recheck())return issuer_fixture_retain();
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
           "\"S_query_derived_by_issuer_from_ROOT\":true,\"raw_notice_sha256\":\"%s\",\"raw_notice_file_id\":\"%s\","
           "\"ack_bytes\":172,\"ack_sha256\":\"%s\",\"ack_writer_closed\":true}\n",
           length,digest,encoded,issuer_s_id,issuer_s_guard.sha,raw_sha,raw_id,ack_sha);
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
