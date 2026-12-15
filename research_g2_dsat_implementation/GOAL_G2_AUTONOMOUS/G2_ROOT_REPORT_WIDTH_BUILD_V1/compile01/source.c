/* Standard Win32 ROOT baseline: fixed S8, original handles and custody.
 * Reuses the already reviewed fixed source readers and operation meter.
 * No Python/CLR/ShellExecute, credentials, remote target, or retry surface.
 */
#define wmain g2_embedded_S8_entry_not_used_by_ROOT
#include "g2_native_supervisor_v8.c"
#undef wmain

#define ROOT_ASSIGN ((Op)O_LAST)
#define ROOT_CREATE ((Op)(O_LAST+1))
#define ROOT_STOP ((Op)(O_LAST+2))
#define ROOT_RECEIPT_CAP REPORT_CAP
static HANDLE RY;
static BOOL root_created,root_resumed,root_stop,root_safe,root_inspect;
static Identity root_S_source;
static wchar_t root_S_path[PATH_CAP],root_S_control[PATH_CAP];
static char root_S_expected_sha[65],root_own_sha[65];
static BYTE root_Y_submitted[144],root_Y_observed[144],root_Y_account[48];
static DWORD root_Y_total,root_Y_active;

static BOOL root_configure(void){
 uint64_t n,a,b;int lim=member(&C.mj,0,"root_limits"),r1=member(&C.mj,lim,"R1"),r2=member(&C.mj,lim,"R2"),r3=member(&C.mj,lim,"R3"),r6=member(&C.mj,lim,"R6");
 if(!jeq(&C.mj,member(&C.mj,r2,"read_bytes_metric"),"READFILE_INPUT_REQUESTED_BYTES_V1")||!jeq(&C.mj,member(&C.mj,r2,"metadata_cost_dimension"),"R2_API_CALLS_AND_R3_BUFFERS"))return fail("ROOT_EXPLICIT_READ_DIMENSIONS_REQUIRED",0);
 if(!number_member(&C.mj,r2,"work_calls",&a)||!a||!number_member(&C.mj,r2,"tail_calls",&b)||!b||a+b>TRACE_CAP)return fail("ROOT_CALL_VECTOR",0);C.work_cap=(DWORD)a;C.tail_cap=(DWORD)b;
 if(!number_member(&C.mj,r2,"work_native_calls",&a)||!number_member(&C.mj,r2,"tail_native_calls",&b)||!a||!b)return fail("ROOT_NATIVE_VECTOR",0);C.native_work_cap=a;C.native_tail_cap=b;
 if(!number_member(&C.mj,r2,"work_read_bytes",&a)||!number_member(&C.mj,r2,"tail_read_bytes",&b)||a>SOURCE_CAP||b>SOURCE_CAP-a)return fail("ROOT_SOURCE_VECTOR",0);C.work_read_cap=a;C.tail_read_cap=b;C.read_cap=a+b;
 if(!number_member(&C.mj,r1,"clock_reads_per_process",&n)||!n||n>40000)return fail("ROOT_CLOCK_VECTOR",0);C.clock_cap=(DWORD)n;
 if(!number_member(&C.mj,r3,"handles",&n)||!n||n>64)return fail("ROOT_HANDLE_VECTOR",0);C.handle_cap=(DWORD)n;
 if(!number_member(&C.mj,r3,"named_bytes",&n)||n<NATIVE_STORAGE_BYTES+1048576)return fail("ROOT_STORAGE_VECTOR",0);
 if(!number_member(&C.mj,r6,"write_bytes",&n)||n<ROOT_RECEIPT_CAP||n>PAYLOAD_CAP)return fail("ROOT_PAYLOAD_VECTOR",0);C.write_cap=n;
 if(!number_member(&C.mj,0,"root_stdout_cap",&n)||n>8192)return fail("ROOT_STDOUT_VECTOR",0);C.stdout_cap=(DWORD)n;
 if(!number_member(&C.mj,0,"root_stderr_cap",&n)||n>8192)return fail("ROOT_STDERR_VECTOR",0);C.stderr_cap=(DWORD)n;
 if((uint64_t)C.stdout_cap+C.stderr_cap+ROOT_RECEIPT_CAP+1024>C.write_cap)return fail("ROOT_REPORT_AND_RAW_RESERVATION",0);
 if(!wide_string(&C.mj,member(&C.mj,0,"root_control_root"),C.root,PATH_CAP)||!beneath(C.root,RESEARCH_PATH))return fail("ROOT_CONTROL_ARGUMENT",0);
 if(!wide_string(&C.mj,member(&C.mj,0,"control_root"),root_S_control,PATH_CAP)||!beneath(root_S_control,RESEARCH_PATH)||!_wcsicmp(C.root,root_S_control))return fail("ROOT_SEPARATE_CONTROL_ARGUMENT",0);
 if(C.work_calls>C.work_cap||C.source_read_requests>C.read_cap||C.native_work>C.native_work_cap)return fail("ROOT_BOOTSTRAP_VECTOR",0);
 return TRUE;
}

/* Metadata only. Provider body hash/custody remains a separate G4 gate. */
static BOOL root_capture_images(void){
 HMODULE modules[16];DWORD needed=0,i;C.image_count=0;
 if(!CALL(O_MODULES,sizeof(modules),0,K32EnumProcessModulesEx((HANDLE)(LONG_PTR)-1,modules,sizeof(modules),&needed,LIST_MODULES_ALL))||needed>sizeof(modules)||needed%sizeof(HMODULE))return fail("ROOT_IMAGE_SET_BOUND_16",C.last_error);
 for(i=0;i<needed/sizeof(HMODULE);i++){
  Pin*image=&C.images[C.image_count];HANDLE file;DWORD n;
  ZeroMemory(image,sizeof(*image));
  n=(DWORD)CALL(O_MODULE_NAME,sizeof(image->path),0,K32GetModuleFileNameExW((HANDLE)(LONG_PTR)-1,modules[i],image->path,PATH_CAP));
  if(!n||n>=PATH_CAP)return fail("ROOT_IMAGE_PATH",C.last_error);
  file=open_file(image->path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,FALSE,FALSE,NULL);
  if(!file||!file_identity(file,image->path,&image->identity,FALSE)||!close_held(file))return FALSE;
  C.image_count++;
 }
 return TRUE;
}

static BOOL root_sources_and_proofs(void){
 wchar_t path[PATH_CAP];char digest[65];uint64_t bytes;Pin*self;HANDLE h;int ref_index;size_t i;
 static const char*const required[]={"ROOT_bootstrap_origin_qualified","ROOT_runtime_memory_contract_qualified","ROOT_full_normal_failure_costs_qualified","ROOT_checked_deadline_and_unknown_custody_qualified","ROOT_single_raw_objects_qualified","ROOT_scope_and_actor_counts_approved"};
 ref_index=member(&C.mj,0,"root_entry");
 if(!wide_string(&C.mj,member(&C.mj,ref_index,"path"),path,PATH_CAP)||_wcsicmp(path,C.self_path)||!beneath(path,CODE_PATH))return fail("ROOT_EXACT_SELF_REFERENCE",0);
 self=reference(&C.mj,ref_index,TRUE,NULL,0);if(!self)return fail("ROOT_SELF_SOURCE_PIN",0);strcpy_s(root_own_sha,65,self->sha);
 ref_index=member(&C.mj,0,"supervisor");
 if(!wide_string(&C.mj,member(&C.mj,ref_index,"path"),root_S_path,PATH_CAP)||_wcsicmp(root_S_path,L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v8.exe")||!number_member(&C.mj,ref_index,"bytes",&bytes)||bytes!=254464||!ascii(&C.mj,member(&C.mj,ref_index,"sha256"),root_S_expected_sha,65)||strcmp(root_S_expected_sha,"59ba098b4abd02f64a31c3b0604b17d8a192305336767b2067e3f3e7be14c17f"))return fail("ROOT_FIXED_S8_REFERENCE",0);
 h=open_file(root_S_path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);if(!h)return FALSE;
 if(!file_identity(h,root_S_path,&root_S_source,FALSE)||(uint64_t)root_S_source.bytes!=bytes||!acl_read_only(h,TRUE,NULL))return fail("ROOT_S_SOURCE_ID_AUTHORITY",0);
 {char observed[49],expected[49];identity_text(root_S_source.id,observed);if(!ascii(&C.mj,member(&C.mj,0,"supervisor_immutable_file_id"),expected,49)||strcmp(observed,expected))return fail("ROOT_S_PUBLISHER_ID_BINDING",0);}
 /* S performs its complete body hash before P. ROOT independently binds the
    prior protected publisher's immutable physical object, not a free OS code
    item or a claimed fresh ROOT hash. This handle remains held until cleanup. */
 if(!doc(&C.mj,member(&C.mj,0,"root_runtime_and_resource_proof")))return FALSE;
 if(!ascii(&C.dj,member(&C.dj,0,"root_source_sha256"),digest,65)||strcmp(digest,root_own_sha))return fail("ROOT_PROOF_SOURCE_BINDING",0);
 for(i=0;i<sizeof(required)/sizeof(required[0]);i++)if(!boolean_member(&C.dj,0,required[i]))return fail(required[i],0);
 if(!number_member(&C.dj,0,"whole_experiment_jobs",&bytes)||bytes!=5||!number_member(&C.dj,0,"whole_experiment_processes",&bytes)||bytes!=6)return fail("ROOT_WHOLE_SCOPE_VECTOR",0);
 if(!boolean_member(&C.dj,0,"STRICT_120S_COMPLETION_PROVED")&&!jeq(&C.dj,member(&C.dj,0,"R8_semantics"),"R57_CHECKED_ADMISSION_AND_RETAINED_UNKNOWN"))return fail("ROOT_EXACT_R8_MODEL_REQUIRED",0);
 if(!boolean_member(&C.mj,0,"approved"))return fail("ROOT_RUNTIME_AUTHORIZATION_PENDING",0);
 return TRUE;
}

static BOOL root_memory_job(void){
 HANDLE token=NULL;TOKEN_PRIVILEGES enabled,previous;DWORD length=0,returned=0;BOOL changed=FALSE,ok=FALSE;JOBOBJECT_EXTENDED_LIMIT_INFORMATION info,actual;
 ZeroMemory(&enabled,sizeof(enabled));ZeroMemory(&previous,sizeof(previous));
 RY=hold((HANDLE)(ULONG_PTR)CALL(O_JOB_CREATE,0,0,CreateJobObjectW(NULL,NULL)),"ROOT_lifetime_memory_Y");if(!RY)return fail("ROOT_Y_CREATE",C.last_error);
 if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken((HANDLE)(LONG_PTR)-1,TOKEN_QUERY|TOKEN_ADJUST_PRIVILEGES,&token)))goto end;hold(token,"ROOT_own_quota_token");
 enabled.PrivilegeCount=1;enabled.Privileges[0].Attributes=SE_PRIVILEGE_ENABLED;
 if(!CALL(O_LOOKUP,sizeof(LUID),0,LookupPrivilegeValueW(NULL,SE_INC_BASE_PRIORITY_NAME,&enabled.Privileges[0].Luid))||!CALL(O_PRIVILEGE,sizeof(previous),0,AdjustTokenPrivileges(token,FALSE,&enabled,sizeof(previous),&previous,&length))||C.last_error)goto end;changed=TRUE;
 ZeroMemory(&info,sizeof(info));ZeroMemory(&actual,sizeof(actual));
 info.BasicLimitInformation.LimitFlags=JOB_OBJECT_LIMIT_ACTIVE_PROCESS|JOB_OBJECT_LIMIT_PROCESS_MEMORY|JOB_OBJECT_LIMIT_JOB_MEMORY|JOB_OBJECT_LIMIT_WORKINGSET;
 info.BasicLimitInformation.ActiveProcessLimit=6;info.BasicLimitInformation.MinimumWorkingSetSize=204800;info.BasicLimitInformation.MaximumWorkingSetSize=67108864;
 info.ProcessMemoryLimit=134217728;info.JobMemoryLimit=805306368;memcpy(root_Y_submitted,&info,sizeof(info));
 if(!CALL(O_JOB_SET,0,0,SetInformationJobObject(RY,JobObjectExtendedLimitInformation,&info,sizeof(info)))||!CALL(O_JOB_QUERY,sizeof(actual),0,QueryInformationJobObject(RY,JobObjectExtendedLimitInformation,&actual,sizeof(actual),&returned)))goto end;
 if(returned!=sizeof(actual)||actual.BasicLimitInformation.LimitFlags!=info.BasicLimitInformation.LimitFlags||actual.BasicLimitInformation.ActiveProcessLimit!=6||actual.ProcessMemoryLimit!=info.ProcessMemoryLimit||actual.JobMemoryLimit!=info.JobMemoryLimit||actual.BasicLimitInformation.MaximumWorkingSetSize!=info.BasicLimitInformation.MaximumWorkingSetSize)goto end;
 memcpy(root_Y_observed,&actual,sizeof(actual));
 if(!CALL(ROOT_ASSIGN,0,0,AssignProcessToJobObject(RY,(HANDLE)(LONG_PTR)-1)))goto end;
 ok=TRUE;
end:
 if(changed){BOOL tail=C.tail;C.tail=TRUE;if(!CALL(O_PRIVILEGE,0,0,AdjustTokenPrivileges(token,FALSE,&previous,0,NULL,NULL))||C.last_error)ok=FALSE;C.tail=tail;}
 if(token&&!close_held(token))ok=FALSE;
 return ok?TRUE:fail("ROOT_Y_LIMITS_ASSIGNMENT_OR_RESTORE",C.last_error);
}

static BOOL root_S_identity(BOOL final){
 FILETIME born={0},gone={0},kernel={0},user={0};DWORD count=PATH_CAP,id=(DWORD)CALL(O_PID,4,0,GetProcessId(C.process));
 if(!id||!CALL(O_TIMES,32,0,GetProcessTimes(C.process,&born,&gone,&kernel,&user)))return fail("ROOT_ORIGINAL_S_IDENTITY",C.last_error);
 if(final){if(id!=C.child.pid||ft64(born)!=C.child.created||!ft64(gone))return fail("ROOT_ORIGINAL_S_TERMINAL_ID",0);C.child.exited=ft64(gone);C.child.terminal=TRUE;}
 else{C.child.pid=id;C.child.created=ft64(born);if(!CALL(O_IMAGE,sizeof(C.child.image),0,QueryFullProcessImageNameW(C.process,0,C.child.image,&count))||count>=PATH_CAP||_wcsicmp(C.child.image,root_S_path))return fail("ROOT_ORIGINAL_S_IMAGE",C.last_error);}
 return TRUE;
}

static BOOL root_wait(DWORD ms){
 DWORD result=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(C.process,ms));
 if(result==WAIT_TIMEOUT)return FALSE;
 if(result!=WAIT_OBJECT_0)return fail("ROOT_ORIGINAL_WAIT_UNKNOWN",C.last_error);
 if(!CALL(O_EXIT,4,0,GetExitCodeProcess(C.process,&C.child.exit))||C.child.exit==STILL_ACTIVE)return fail("ROOT_EXIT_QUERY_UNKNOWN",C.last_error);
 if(!root_S_identity(TRUE))return FALSE;
 {PROCESS_MEMORY_COUNTERS_EX m;ZeroMemory(&m,sizeof(m));m.cb=sizeof(m);if(!CALL(O_MEMORY,sizeof(m),0,K32GetProcessMemoryInfo(C.process,(PROCESS_MEMORY_COUNTERS*)&m,sizeof(m))))return fail("ROOT_S_LIFECYCLE_MEMORY",C.last_error);C.peak_working=m.PeakWorkingSetSize;C.peak_commit=m.PeakPagefileUsage;}
 return TRUE;
}

static BOOL root_Y_snapshot(void){
 JOBOBJECT_BASIC_ACCOUNTING_INFORMATION a={0};DWORD returned=0;
 if(!CALL(O_JOB_QUERY,sizeof(a),0,QueryInformationJobObject(RY,JobObjectBasicAccountingInformation,&a,sizeof(a),&returned))||returned!=sizeof(a))return fail("ROOT_Y_ACCOUNT",C.last_error);
 memcpy(root_Y_account,&a,sizeof(a));root_Y_total=a.TotalProcesses;root_Y_active=a.ActiveProcesses;
 return TRUE;
}

static BOOL root_start_S(const wchar_t*manifest,const char*sha){
 wchar_t command[4096],raw_path[PATH_CAP];STARTUPINFOEXW si;SIZE_T bytes=0;HANDLE inherited[3];BOOL member=FALSE;HANDLE token=NULL;DWORD integrity=0;
 if(!join(raw_path,C.root,L"ROOT_S_STDOUT.raw")||!sink_create(&C.sinks[0],raw_path,C.stdout_cap)||!join(raw_path,C.root,L"ROOT_S_STDERR.raw")||!sink_create(&C.sinks[1],raw_path,C.stderr_cap))return FALSE;
 {SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};if(!CALL(O_PIPE,0,0,CreatePipe(&C.stdin_read,&C.stdin_write,&sa,4096)))return fail("ROOT_STDIN_CREATE",C.last_error);hold(C.stdin_read,"ROOT_S_stdin_read");hold(C.stdin_write,"ROOT_stdin_write");if(!CALL(O_INHERIT,0,0,SetHandleInformation(C.stdin_write,HANDLE_FLAG_INHERIT,0)))return FALSE;}
 if(CALL(O_ATTRIBUTE_SIZE,sizeof(bytes),0,InitializeProcThreadAttributeList(NULL,1,0,&bytes))||C.last_error!=ERROR_INSUFFICIENT_BUFFER||!bytes||bytes>sizeof(attribute_storage))return fail("ROOT_ATTRIBUTE_BOUND",C.last_error);
 if(!CALL(O_ATTRIBUTE_INIT,0,0,InitializeProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage,1,0,&bytes)))return FALSE;C.attributes_initialized=TRUE;
 inherited[0]=C.stdin_read;inherited[1]=C.sinks[0].writer;inherited[2]=C.sinks[1].writer;
 if(!CALL(O_ATTRIBUTE_UPDATE,0,0,UpdateProcThreadAttribute((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage,0,PROC_THREAD_ATTRIBUTE_HANDLE_LIST,inherited,sizeof(inherited),NULL,NULL)))return FALSE;
 ZeroMemory(&si,sizeof(si));si.StartupInfo.cb=sizeof(si);si.StartupInfo.dwFlags=STARTF_USESTDHANDLES;si.StartupInfo.hStdInput=inherited[0];si.StartupInfo.hStdOutput=inherited[1];si.StartupInfo.hStdError=inherited[2];si.lpAttributeList=(LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
 if(swprintf_s(command,4096,L"\"%s\" --run \"%s\" %S",root_S_path,manifest,sha)<0)return fail("ROOT_COMMAND_BOUND",0);
 {BOOL created;wchar_t env[]=L"SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0";created=(BOOL)CALL(ROOT_CREATE,0,0,(root_created=TRUE,CreateProcessW(root_S_path,command,NULL,NULL,TRUE,CREATE_SUSPENDED|DETACHED_PROCESS|EXTENDED_STARTUPINFO_PRESENT|CREATE_UNICODE_ENVIRONMENT,env,PROJECT_PATH,&si.StartupInfo,&C.pi)));
  /* Preserve every non-null returned slot before inspecting the BOOL. */
  if(C.pi.hProcess)C.process=hold(C.pi.hProcess,"ROOT_original_S");if(C.pi.hThread)C.thread=hold(C.pi.hThread,"ROOT_original_S_thread");
  if(!created){C.uncertain=TRUE;return fail("ROOT_CREATE_S_OWNERSHIP_UNKNOWN",C.last_error);}}
 if(!root_S_identity(FALSE)||!CALL(O_JOB_MEMBER,4,0,IsProcessInJob(C.process,RY,&member))||!member)return fail("ROOT_Y_S_BIRTH_MEMBERSHIP",0);
 if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken(C.process,TOKEN_QUERY,&token)))return FALSE;hold(token,"ROOT_S_primary_query");
 if(!token_identity(token,TRUE,&integrity)||integrity<SECURITY_MANDATORY_HIGH_RID||!close_held(token))return fail("ROOT_ACTUAL_S_ROLE",0);
 if(!close_held(C.stdin_read)||!close_held(C.stdin_write)||!close_held(C.sinks[0].writer)||!close_held(C.sinks[1].writer))return FALSE;
 C.stdin_read=C.stdin_write=NULL;C.sinks[0].writer=C.sinks[1].writer=NULL;
 if(CALL(O_RESUME,0,0,ResumeThread(C.thread))!=1)return fail("ROOT_RESUME_S_UNKNOWN",C.last_error);root_resumed=TRUE;
 if(!close_held(C.thread))return FALSE;C.thread=NULL;return TRUE;
}

static const char*root_api(unsigned op){return op==O_LAST?"AssignProcessToJobObject":op==O_LAST+1?"CreateProcessW":op==O_LAST+2?"TerminateProcess":op<O_LAST?op_names[op]:"UNKNOWN";}
static void root_report(size_t predicted){
 size_t i,j;char id[49],a[289],b[289],account[97];uint64_t sums[2][6];
 C.report_used=0;C.report_overflow=FALSE;
 appendf("{\"schema\":\"g2-native-outer-original-S-receipt/1\",\"state\":\"%s\",\"issue\":",root_inspect?"INSPECT_ONLY_NO_START":root_safe&&!C.issue[0]&&!C.uncertain?"ROOT_EXPECTATIONS_COLLECTED_PENDING_EXTERNAL_ACCEPTANCE":"INCOMPLETE");string_json(C.issue);
 appendf(",\"last_error\":%lu,\"root_source_sha256\":\"%s\",\"manifest_sha256\":\"%s\",\"ROOT\":{\"pid\":%lu,\"created\":\"%llu\",\"image\":",C.issue_error,root_own_sha,C.manifest_sha,C.self.pid,(unsigned long long)C.self.created);wide_json(C.self.image);
 appendf(",\"primary_type\":%lu,\"elevation\":%lu,\"integrity\":%lu},\"S\":{\"create_issued\":%s,\"resumed\":%s,\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"terminal\":%s,\"original_handle\":%s,\"peak_working\":%llu,\"peak_commit\":%llu,\"image\":",C.self_type,C.self_elevation,C.self_integrity,root_created?"true":"false",root_resumed?"true":"false",C.child.pid,(unsigned long long)C.child.created,(unsigned long long)C.child.exited,C.child.exit,C.child.terminal?"true":"false",C.process?"true":"false",(unsigned long long)C.peak_working,(unsigned long long)C.peak_commit);wide_json(C.child.image);
 appendf("},\"ROOT_lifecycle_memory\":{\"peak_working\":%llu,\"peak_commit\":%llu},\"ROOT_loaded_images_metadata_only\":[",(unsigned long long)C.self_peak_working,(unsigned long long)C.self_peak_commit);
 for(i=0;i<C.image_count;i++){Pin*p=&C.images[i];identity_text(p->identity.id,id);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"bytes\":%llu,\"identity\":\"%s\",\"body_hashed_by_this_census\":false}",(unsigned long long)p->identity.bytes,id);}
 appendf("]");
 identity_text(root_S_source.id,id);appendf(",\"S_immutable_publication\":{\"identity\":\"%s\",\"expected_sha256\":\"%s\",\"ROOT_body_hash_repeated\":false,\"S_body_hash_before_P_required\":true},",id,root_S_expected_sha);
 hex(root_Y_submitted,144,a);hex(root_Y_observed,144,b);hex(root_Y_account,48,account);
 appendf("\"Y\":{\"submitted_hex\":\"%s\",\"observed_hex\":\"%s\",\"accounting_hex\":\"%s\",\"total\":%lu,\"active\":%lu,\"KillOnClose\":false},\"raw_S_streams\":[",a,b,account,root_Y_total,root_Y_active);
 for(i=0;i<2;i++){Sink*s=&C.sinks[i];if(i)appendf(",");identity_text(s->final_id.id,id);appendf("{\"path\":");wide_json(s->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\",\"finalized\":%s,\"eof\":%s}",id,(unsigned long long)s->final_id.bytes,s->sha,s->finalized?"true":"false",s->eof?"true":"false");}
 appendf("],\"API_phase_counts\":[");
 for(i=1;i<=O_LAST+2;i++){ZeroMemory(sums,sizeof(sums));for(j=0;j<C.trace_count;j++){Trace*t=&C.trace[j];unsigned phase=t->tail?1:0;if(t->op==i){sums[phase][0]++;sums[phase][1]+=t->read;sums[phase][2]+=t->write;if(t->stage!=2)sums[phase][3]++;if(!t->returned||t->error)sums[phase][4]++;}}
  if(i>1)appendf(",");appendf("{\"api\":");string_json(root_api((unsigned)i));appendf(",\"work\":[%llu,%llu,%llu,%llu,%llu],\"tail\":[%llu,%llu,%llu,%llu,%llu]}",(unsigned long long)sums[0][0],(unsigned long long)sums[0][1],(unsigned long long)sums[0][2],(unsigned long long)sums[0][3],(unsigned long long)sums[0][4],(unsigned long long)sums[1][0],(unsigned long long)sums[1][1],(unsigned long long)sums[1][2],(unsigned long long)sums[1][3],(unsigned long long)sums[1][4]);}
 appendf("],\"non_success_shaped_return_rows\":[");{BOOL first=TRUE;for(i=0;i<C.trace_count;i++){Trace*t=&C.trace[i];if(t->stage!=2||!t->returned||t->error){if(!first)appendf(",");first=FALSE;appendf("[%u,%u,%u,\"%llu\",%lu,\"%llu\",\"%llu\",\"%llu\"]",t->op,t->tail,t->stage,(unsigned long long)t->returned,t->error,(unsigned long long)t->before,(unsigned long long)t->after,(unsigned long long)t->object);}}}
 appendf("],\"handle_ledger\":[");for(i=0;i<C.held_count;i++){Held*h=&C.held[i];if(i)appendf(",");appendf("{\"value\":\"%llu\",\"kind\":",(unsigned long long)(ULONG_PTR)h->value);string_json(h->kind);appendf(",\"close_issued\":%s,\"closed\":%s}",h->issued?"true":"false",h->closed?"true":"false");}
 appendf("],\"root_report_finalization_tariff\":{\"own_report_bytes\":%llu,\"post_snapshot_selected_calls\":%llu,\"post_snapshot_source_file_requests\":%llu,\"post_snapshot_metadata_buffer_requests\":2224,\"post_snapshot_write_requests\":%llu,\"known_final_handles_if_original_ROOT_exit0\":0,\"basis\":\"SOURCE_SUCCESS_SUFFIX_REQUIRES_INDEPENDENT_ORIGINAL_ROOT_EXIT0\"},\"before_root_report\":{",(unsigned long long)predicted,(unsigned long long)(16+(predicted+8191)/8192+(predicted+HASH_CHUNK-1)/HASH_CHUNK+C.live+(C.create_sd?1:0)),(unsigned long long)(predicted+1),(unsigned long long)predicted);
appendf("\"work_calls\":%llu,\"tail_calls\":%llu,\"native_work\":%llu,\"native_tail\":%llu,\"clock_reads\":%llu,\"source_file_requests\":%llu,\"metadata_buffer_requests\":%llu,\"accepted_writes\":%llu,\"live_handles\":%llu,\"peak_handles\":%llu,\"native_context_bytes\":%llu},\"custody\":\"%s\",\"R8_semantics\":\"R57_CHECKED_ADMISSION_AND_RETAINED_UNKNOWN\",\"STRICT_120S_COMPLETION_PROVED\":false,\"S_evidence_body_verification\":\"SEPARATE_OFFLINE_VERIFIER_AFTER_ORIGINAL_S_TERMINAL\",\"formal_P_create_count_claimed_by_ROOT\":0,\"whole_goal_complete\":false}\n",(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.native_work,(unsigned long long)C.native_tail,(unsigned long long)(C.clocks+C.freq_calls),(unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.returned_writes,(unsigned long long)C.live,(unsigned long long)C.peak,(unsigned long long)NATIVE_STORAGE_BYTES,root_created&&!root_safe?"ORIGINAL_HANDLES_RETAINED_IF_NOT_TERMINAL":"TERMINAL_OR_NO_CHILD");
}

int root_entry_never_executed(int argc,wchar_t**argv){
 BOOL ok=FALSE,ready=FALSE,persisted=FALSE;wchar_t receipt[PATH_CAP];char digest[65];size_t i;
 ZeroMemory(&C,sizeof(C));C.native_work_cap=7500;C.native_tail_cap=2500;C.clock_cap=8192;C.handle_cap=64;C.work_cap=1200;C.tail_cap=336;C.read_cap=C.work_read_cap=C.tail_read_cap=SOURCE_CAP;C.write_cap=PAYLOAD_CAP;C.deadline=1e100;
 if(argc!=4||(wcscmp(argv[1],L"--inspect")&&wcscmp(argv[1],L"--observe")))return 2;root_inspect=!wcscmp(argv[1],L"--inspect");
 if(wcslen(argv[3])!=64)return 2;for(i=0;i<64;i++){if(argv[3][i]>127)return 2;digest[i]=(char)argv[3][i];}digest[64]=0;
 if(!native_take(1))return 2;C.freq_calls=1;if(!QueryPerformanceFrequency(&C.frequency)||C.frequency.QuadPart<=0)return 2;C.epoch=now();C.start_qpc=C.last_qpc;C.deadline=C.epoch+120;
 if(!CALL(O_SELF_IMAGE,sizeof(C.self_path),0,GetModuleFileNameW(NULL,C.self_path,PATH_CAP))||!prepare_authority()||!create_descriptor()||!load_manifest(argv[2],digest)||!root_configure()||!root_prepare(FALSE))goto finish;
 if(!root_capture_images())goto finish;
 ready=root_sources_and_proofs();if(root_inspect||!ready)goto finish;
 {wchar_t claim[PATH_CAP];const char*body="{\"state\":\"ROOT_CONSUMED_BEFORE_S_CREATE\",\"runs\":1,\"automatic_reruns\":0}\n";if(!join(claim,C.root,L"ROOT_consumed.json")||!publish(claim,(const BYTE*)body,strlen(body)))goto finish;}
 if(!root_memory_job()||!root_start_S(argv[2],digest))goto finish;
 while(!C.child.terminal&&now()<C.epoch+90){if(root_wait(1000))break;if(C.issue[0])goto finish;}
 ok=C.child.terminal&&C.child.exit==0;
finish:
 C.tail=TRUE;
 if(root_created&&C.process&&!C.child.terminal&&!root_stop){root_stop=TRUE;if(!CALL(ROOT_STOP,0,0,TerminateProcess(C.process,1128476724)))C.uncertain=TRUE;}
 if(root_created&&C.process&&!C.child.terminal)root_wait((DWORD)((C.deadline-now())>5?5000:0));
 if(RY&&root_created){unsigned poll;for(poll=0;poll<20&&now()<C.deadline;poll++){if(!root_Y_snapshot())break;if(root_Y_active==1)break;CALL(O_SLEEP,0,0,(Sleep(25),1));}root_safe=(C.child.terminal||(!C.process&&root_Y_total==1))&&root_Y_active==1;if(ok&&root_Y_total!=6){ok=FALSE;fail("ROOT_WHOLE_CREATED_SCOPE",0);}}
 else root_safe=!root_created;
 if(C.attributes_initialized){CALL(O_ATTRIBUTE_DELETE,0,0,(DeleteProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage),1));C.attributes_initialized=FALSE;}
 for(i=0;i<2;i++)if(C.sinks[i].guard){if(!root_safe||!sink_finalize(&C.sinks[i],TRUE))C.uncertain=TRUE;}
 {PROCESS_MEMORY_COUNTERS_EX m;ZeroMemory(&m,sizeof(m));m.cb=sizeof(m);if(CALL(O_MEMORY,sizeof(m),0,K32GetProcessMemoryInfo((HANDLE)(LONG_PTR)-1,(PROCESS_MEMORY_COUNTERS*)&m,sizeof(m)))){C.self_peak_working=m.PeakWorkingSetSize;C.self_peak_commit=m.PeakPagefileUsage;}}
 {size_t predicted=0;unsigned iteration;for(iteration=0;iteration<8;iteration++){root_report(predicted);if(C.report_used==predicted)break;predicted=C.report_used;}if(iteration==8)fail("ROOT_REPORT_FIXED_POINT",0);}
 if(C.report_used>ROOT_RECEIPT_CAP)fail("ROOT_RECEIPT_COMPLETE_WIDTH_UNPROVED",0);
 if(!C.report_overflow&&C.report_used<=ROOT_RECEIPT_CAP){if(C.root_ready&&join(receipt,C.root,L"ROOT_RECEIPT.json"))persisted=publish(receipt,(BYTE*)C.report,C.report_used);else if(safe_path(argv[2])&&beneath(argv[2],RESEARCH_PATH)&&swprintf_s(receipt,PATH_CAP,L"%s.root.readiness.json",argv[2])>0)publish(receipt,(BYTE*)C.report,C.report_used);}
 if(root_created&&!root_safe){
  /* One already-issued custody wait preserves the original object; it has no
     asserted wall-clock completion bound. UNKNOWN receipt remains unchanged. */
  /* This is explicitly additional, unbounded failure custody, not a reopened
     120-second checked budget or a successful R8 result. Activation requires
     the separate custody proof; aggregate/strict completion stay unqualified. */
  if(C.process)WaitForSingleObject(C.process,INFINITE);
  return 2;
 }
 if(!release_all())ok=FALSE;
 return ready&&persisted&&(ok||root_inspect)&&!C.issue[0]&&!C.uncertain?0:2;
}

/* Only the production JSON formatter is executed in this fixture. */
static void memory_case(unsigned rows,unsigned images){
 size_t i,j;unsigned iteration;size_t predicted=0;
 ZeroMemory(&C,sizeof(C));root_inspect=TRUE;root_created=FALSE;
 C.work_calls=rows>600?600:rows;C.tail_calls=rows-C.work_calls;
 C.native_work=5000;C.native_tail=3000;C.clocks=8191;C.freq_calls=1;
 C.trace_count=rows;C.held_count=64;C.live=64;C.peak=64;
 C.source_read_requests=786432;C.read_requests=9999999;C.returned_writes=294912;
 C.self.pid=0xffffffff;C.self.created=UINT64_MAX;
 C.self_peak_working=SIZE_MAX;C.self_peak_commit=SIZE_MAX;
 C.child.pid=0xffffffff;C.child.created=UINT64_MAX;C.child.exited=UINT64_MAX;
 C.child.exit=0xffffffff;C.peak_working=SIZE_MAX;C.peak_commit=SIZE_MAX;
 C.self_type=C.self_elevation=C.self_integrity=0xffffffff;
 memset(C.issue,1,sizeof(C.issue)-1);memset(root_own_sha,'f',64);memset(C.manifest_sha,'f',64);memset(root_S_expected_sha,'f',64);
 memset(root_S_source.id,0xff,24);memset(root_Y_submitted,0xff,144);memset(root_Y_observed,0xff,144);memset(root_Y_account,0xff,48);
 root_Y_total=root_Y_active=0xffffffff;
 for(j=0;j<PATH_CAP-1;j++){C.self.image[j]=0xffff;C.child.image[j]=0xffff;}
 for(i=0;i<rows;i++){
  Trace*t=&C.trace[i];t->op=ROOT_STOP;t->tail=i>=600;t->stage=2;t->error=0xffffffff;
  t->returned=t->before=t->after=t->object=UINT64_MAX;t->read=t->write=0xffffffff;
 }
 for(i=0;i<64;i++){C.held[i].value=(HANDLE)(ULONG_PTR)UINT64_MAX;C.held[i].kind="ordinary_access_and_peer_token";}
 C.image_count=images;
 for(i=0;i<images;i++){for(j=0;j<PATH_CAP-1;j++)C.images[i].path[j]=0xffff;C.images[i].identity.bytes=INT64_MAX;memset(C.images[i].identity.id,0xff,24);}
 for(iteration=0;iteration<8;iteration++){root_report(predicted);if(C.report_used==predicted)break;predicted=C.report_used;}
 if(C.report_overflow||iteration==8){fputs("FORMATTER_MEMORY_CASE_FAILED\n",stderr);exit(2);}
 fputs(C.report,stdout);
}
int wmain(void){memory_case(0,0);memory_case(1000,16);memory_case(1536,0);return 0;}
