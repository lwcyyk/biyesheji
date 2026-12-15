#include <float.h>
#include "supervisor_v35_candidate.c"
static void fill_sha(char*s){memset(s,'f',64);s[64]=0;}
static void fill_path(wchar_t*s,int broad){unsigned i,n=broad?511:197;s[0]=L'D';s[1]=L':';s[2]=L'\\';for(i=3;i<n;i++)s[i]=L'A';if(broad)for(i=0;i<n;i++)s[i]=0xffff;s[n]=0;}
static void fill_pin(Pin*p,int broad){fill_path(p->path,broad);memset(p->identity.id,255,24);p->identity.bytes=-1;fill_sha(p->sha);}
static void fill_all(void){unsigned i;ZeroMemory(&C,sizeof(C));ZeroMemory(&RB,sizeof(RB));ZeroMemory(namespace_pins,sizeof(namespace_pins));
 memset(C.issue,255,159);C.issue[159]=0;C.issue_error=UINT32_MAX;fill_sha(C.self_sha);fill_sha(C.manifest_sha);
 C.child.pid=C.child.exit=C.self.pid=UINT32_MAX;C.child.created=C.child.exited=C.self.created=UINT64_MAX;fill_path(C.child.image,0);fill_path(C.self.image,0);
 C.integrity_rid=C.ordinary_elevation=C.peer_integrity_rid=C.peer_process_error=C.peer_thread_error=UINT32_MAX;C.peak_working=C.peak_commit=C.self_peak_working=C.self_peak_commit=(SIZE_T)UINT64_MAX;
 C.guardian_total=C.guardian_active=C.self_type=C.self_elevation=C.self_integrity=C.child_type=C.child_elevation=UINT32_MAX;
 for(i=0;i<2;i++){Sink*q=&C.sinks[i];fill_path(q->path,0);memset(q->final_id.id,255,24);q->final_id.bytes=-1;fill_sha(q->sha);q->cap=q->ordinary_mask=UINT32_MAX;}
 C.process_label_bytes=C.thread_label_bytes=256;memset(C.process_label,255,256);memset(C.thread_label,255,256);C.original_thread_id=UINT32_MAX;
 for(i=0;i<4;i++)C.peer_process_errors[i]=UINT32_MAX;for(i=0;i<3;i++)C.peer_thread_errors[i]=UINT32_MAX;
 C.linked_type=C.linked_level=C.comparison_type=C.comparison_level=C.comparison_integrity=UINT32_MAX;
 C.native_work=C.native_tail=C.status_calls=C.freq_calls=C.work_calls=C.tail_calls=C.read_requests=C.work_read=C.tail_read=C.write_requests=C.returned_writes=C.raw_reservation=C.clocks=UINT64_MAX;
 C.source_read_requests=C.source_work_read=C.source_tail_read=33554432;C.live=C.peak=160;C.create_sd=(PSECURITY_DESCRIPTOR)(ULONG_PTR)1;
 C.frequency.QuadPart=-1;C.start_qpc=C.last_qpc=UINT64_MAX;C.epoch=-DBL_MAX;
 RB.parent=RB.job=(HANDLE)(ULONG_PTR)UINT64_MAX;RB.expected_pid=RB.root_integrity=RB.parent_access=RB.job_access=UINT32_MAX;RB.expected_created=RB.original.created=UINT64_MAX;fill_path(RB.original.image,0);memset(RB.source.id,255,24);fill_sha(RB.expected_sha);
 RB.self_ws.minimum=RB.self_ws.maximum=RB.P_ws.minimum=RB.P_ws.maximum=(SIZE_T)UINT64_MAX;RB.self_ws.flags=RB.P_ws.flags=UINT32_MAX;
 source_inspect=custody_safe=custody_reserved=creation_result_known=creation_returned=FALSE;creation_error=data_lease_count=UINT32_MAX;policy_tick_ms=policy_tick_qpc_before=policy_tick_qpc_after=UINT64_MAX;policy_monotonic_epoch=-DBL_MAX;policy_clock_captured=FALSE;C.pi.hProcess=C.pi.hThread=(HANDLE)(ULONG_PTR)UINT64_MAX;C.pi.dwProcessId=C.pi.dwThreadId=UINT32_MAX;
 namespace_count=7;for(i=0;i<7;i++){fill_path(namespace_pins[i].path,0);memset(namespace_pins[i].id.id,255,24);namespace_pins[i].ordinary_mask=UINT32_MAX;}
 C.pin_count=33;C.image_count=96;for(i=0;i<33;i++)fill_pin(&C.pins[i],0);for(i=0;i<96;i++)fill_pin(&C.images[i],0);for(i=0;i<8;i++)fill_pin(&C.artifacts[i],0);
}
static void fill_trace(Trace*t,unsigned kind){ZeroMemory(t,sizeof(*t));t->stage=2;t->tail=1;t->returned=t->before=t->after=UINT64_MAX;t->error=UINT32_MAX;
 if(kind==1){t->op=O_READ;t->read=131072;t->transferred=UINT32_MAX;t->object=UINT64_MAX;}
 else if(kind==2){t->op=O_WRITE;t->write=8192;t->transferred=UINT32_MAX;t->object=UINT64_MAX;}
 else if(kind==3){t->op=O_CLOSE;t->object=UINT64_MAX;}
 else if(kind==4){t->op=O_LAST-1;t->read=t->write=t->transferred=UINT32_MAX;t->object=UINT64_MAX;}
 else{t->op=O_LAST-1;t->read=8192;}
}
static const wchar_t *profile_pins[]={L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\manifest.json",L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v17.exe",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python.exe",L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_job_zip_control_v11.py",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\joint_proof.json",L"C:\\Windows\\SYSTEM32\\ntdll.dll",L"C:\\Windows\\System32\\KERNEL32.DLL",L"C:\\Windows\\System32\\KERNELBASE.dll",L"C:\\Windows\\System32\\ucrtbase.dll",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\VCRUNTIME140.dll",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python312.dll",L"C:\\Windows\\System32\\WS2_32.dll",L"C:\\Windows\\System32\\RPCRT4.dll",L"C:\\Windows\\System32\\ADVAPI32.dll",L"C:\\Windows\\System32\\msvcrt.dll",L"C:\\Windows\\System32\\sechost.dll",L"C:\\Windows\\SYSTEM32\\VERSION.dll",L"C:\\Windows\\SYSTEM32\\bcrypt.dll",L"C:\\Windows\\System32\\bcryptprimitives.dll",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python3.dll",L"C:\\Windows\\SYSTEM32\\apphelp.dll",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\stdlib.zip",L"D:\\G2-CC02-FormalHostCode-V1\\g2_platform_abi_935353e17715ad15_rx.cp312-win_amd64.pyd",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python312._pth",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\DLLs\\_queue.pyd",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\2026-11-18_r61\\R61_CC01_DECISION_RECORD.json",L"C:\\Users\\a1887\\.codex\\attachments\\2ef5dfc9-9c38-4ebf-8dab-cc4d78d7f0eb\\\u5df2\u7c98\u8d34\u7684\u6587\u672c.txt",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\runtime_certificate.json",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\capacity_certificate.json",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\authorization_record.json",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\policy_template.json"};
static const wchar_t *profile_namespaces[]={L"D:\\",L"D:\\G2-CC02-FormalHostCode-V1",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\DLLs",L"C:\\",L"C:\\Windows",L"C:\\Windows\\System32"};
static const wchar_t *profile_images[]={L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v17.exe",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python.exe",L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_outer_entry_v13.exe"};


static int evaluate(const char *name,unsigned choice,BOOL deferred){
 unsigned i;fill_all();C.pin_count=31;C.image_count=21;namespace_count=7;
 for(i=0;i<31;i++){wcscpy_s(C.pins[i].path,PATH_CAP,profile_pins[i]);g2_s_reused_pins[i]=TRUE;}
 for(i=0;i<7;i++)wcscpy_s(namespace_pins[i].path,PATH_CAP,profile_namespaces[i]);
 wcscpy_s(C.self.image,PATH_CAP,profile_images[0]);wcscpy_s(C.child.image,PATH_CAP,profile_images[1]);wcscpy_s(RB.original.image,PATH_CAP,profile_images[2]);
 if(choice==0)fill_path(C.self.image,1);else if(choice==1)fill_path(C.child.image,1);else fill_path(RB.original.image,1);
 fill_path(C.images[20].path,1);C.trace_count=1536;
 for(i=0;i<1536;i++)fill_trace(&C.trace[i],i<282?1:i<292?2:3);
 C.formal=TRUE;deferred_receipt=deferred;
 for(i=0;i<2;i++){external_p_snapshots[i].writer_terminal=TRUE;external_p_snapshots[i].file.links=UINT32_MAX;external_p_snapshots[i].file.attributes=UINT32_MAX;fill_sha(external_p_snapshots[i].attempt);}
 C.guardian_io_captured=FALSE;C.guardian_io_latest_ok=FALSE;C.guardian_io_trace_index=UINT32_MAX;
 C.guardian_io.ReadOperationCount=C.guardian_io.WriteOperationCount=C.guardian_io.OtherOperationCount=UINT64_MAX;
 C.guardian_io.ReadTransferCount=C.guardian_io.WriteTransferCount=C.guardian_io.OtherTransferCount=UINT64_MAX;
 report(FALSE,deferred?262143:4194303);if(C.report_overflow)return 2;
 printf("{\"name\":\"%s\",\"typed_bytes\":%llu,\"choice\":%u,\"deferred\":%s,\"pins\":31,\"images\":21,\"traces\":1536,\"status_slack\":64,\"candidate_upper\":%llu}\n",name,(unsigned long long)C.report_used,choice,deferred?"true":"false",(unsigned long long)(C.report_used+64));return 0;
}
_Static_assert(sizeof(DWORD)==4&&sizeof(void*)==8&&sizeof(wchar_t)==2,"WIDTH_ABI");
int main(void){unsigned i;
 for(i=0;i<3;i++)if(evaluate("S35_profile_producer",i,FALSE)||evaluate("S35_profile_deferred",i,TRUE))return 2;return 0;}
