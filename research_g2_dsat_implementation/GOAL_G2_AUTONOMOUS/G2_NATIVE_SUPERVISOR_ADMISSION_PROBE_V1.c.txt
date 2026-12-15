/* Reuse the exact preserved port's prebinding functions only. No child/Job. */
#define wmain preserved_g2_original_entry_not_invoked
#include "D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_SUPERVISOR_BUILD_V1/compile08/source.c"
#undef wmain

int wmain(void){BOOL preflight=FALSE,persisted=FALSE,closed=FALSE;unsigned stage=0,loop;size_t predicted=0;wchar_t own[PATH_CAP];
 const wchar_t*input=L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_SUPERVISOR_COMPONENT_MANIFEST_V1.json";
 const char*input_sha="c017497cc6e7b3ed1428b573ac899e696e5f3d0f52836b04a8d42e5425d51e4f";
 const wchar_t*output=L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_SUPERVISOR_ADMISSION_PROBE_ACTUAL_V1.json";
 ZeroMemory(&C,sizeof(C));if(!QueryPerformanceFrequency(&C.frequency))return 2;C.work_cap=1200;C.tail_cap=336;C.read_cap=SOURCE_CAP;C.work_read_cap=SOURCE_CAP;C.tail_read_cap=SOURCE_CAP;C.write_cap=PAYLOAD_CAP;C.deadline=1e100;C.epoch=now();C.deadline=C.epoch+120;
 GetModuleFileNameW(NULL,own,PATH_CAP);
 stage=1;if(!prepare_authority())goto finish;
 stage=2;if(!create_descriptor())goto finish;
 stage=3;if(!load_manifest(input,input_sha))goto finish;
 stage=4;if(!configure())goto finish;
 /* Validate the declared C1 and Python objects without claiming that this
    diagnostic process executes C1 or invoking common_sources' self equality. */
 stage=5;if(!reference(&C.mj,member(&C.mj,0,"supervisor"),TRUE,NULL,0))goto finish;
 stage=6;if(!reference(&C.mj,member(&C.mj,0,"python"),TRUE,NULL,0))goto finish;
 preflight=TRUE;
finish:
 C.tail=TRUE;
 for(loop=0;loop<8;loop++){
  report(TRUE,predicted);if(C.report_used<2)return 2;C.report_used-=2;
  appendf(",\"admission_probe\":{\"stage\":%u,\"state\":\"%s\",\"executing_image\":",stage,preflight?"SCOPED_PREBIND_PASSED":"PREBIND_FAILED");wide_json(own);
  appendf(",\"declared_C1_execution_attested\":false,\"root_prepare_calls\":0,\"job_creates\":0,\"child_creates\":0,\"original_entry_invocations\":0}}\n");
  if(C.report_used==predicted)break;predicted=C.report_used;
 }
 if(loop==8||C.report_overflow)return 2;
 persisted=publish(output,(BYTE*)C.report,C.report_used);
 closed=release_all();
 /* Exit0 means the diagnostic record and closure succeeded. The record's
    PREBIND_FAILED state stays distinct from diagnostic-process success. */
 return persisted&&closed?0:2;
}
