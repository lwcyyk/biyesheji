/* Native protected-entry admission. Version 3 binds the plan and manifest
   to the same control directories, joint proof, and raw lane limits. */
#define wmain embedded_native_supervisor_main
#include "g2_native_supervisor_v29.c"
#undef wmain
#include "g2_root_source_grant_v1.h"

/* Root25 authenticates this canonical protected publication name. */
#define G2_ENTRY_IMAGE CODE_PATH L"\\g2_native_entry_authority_v1.exe"
#define G2_ROOT_IMAGE CODE_PATH L"\\g2_native_outer_entry_v25.exe"
#define G2_ROOT_BYTES 251392ULL
#define G2_ROOT_SHA "33b0abbf1c861b2df45a5e162587e97e497184d1fe5a49e0e3e5ac647ff506ae"
#define G2_ATTEMPT_PREFIX RESEARCH_PATH L"\\G2_NATIVE_FORMAL_ATTEMPT_"
#define G2_PLAN_FRAME_CAP 4096U
#define G2_ENTRY_ROOT_STREAM_CAP 8192U
#define G2_ENTRY_RAW_LANES 6U
#define G2_JOINT_PROOF_INDEX 0U
#define G2_PLAN_PREFIX "G2NATIVE1\n"
#define G2_ENTRY_INPUT ((Op)(O_LAST + 50))
#define G2_ENTRY_STD_HANDLE ((Op)(O_LAST + 51))
#define G2_ENTRY_FILE_TYPE ((Op)(O_LAST + 52))
#define G2_ENTRY_UTF8 ((Op)(O_LAST + 53))

typedef struct {
    wchar_t path[PATH_CAP];
    char identity[49], sha[65];
    uint64_t bytes;
} EntryFile;

typedef struct {
    wchar_t root_dir[PATH_CAP], input_dir[PATH_CAP];
    char root_dir_id[49], input_dir_id[49];
    EntryFile manifest, root, finals[3];
    DWORD raw_caps[G2_ENTRY_RAW_LANES];
} EntryAdmission;

static EntryAdmission admission;
static G2RootSourceGrant prepared_root_source;

static BOOL entry_id(const char *id)
{
    size_t index;
    unsigned int nonzero = 0;
    if (strlen(id) != 48)
        return FALSE;
    for (index = 0; index < 48; ++index) {
        unsigned char c = (unsigned char)id[index];
        if ((c < '0' || c > '9') && (c < 'a' || c > 'f'))
            return FALSE;
        nonzero |= c != '0';
    }
    return nonzero != 0;
}

static BOOL entry_ref(Json *view, int item, EntryFile *file, uint64_t cap)
{
    return wide_string(view, member(view,item,"path"), file->path, PATH_CAP) &&
           safe_path(file->path) &&
           ascii(view, member(view,item,"identity"), file->identity, sizeof(file->identity)) &&
           entry_id(file->identity) &&
           ascii(view, member(view,item,"sha256"), file->sha, sizeof(file->sha)) &&
           valid_digest(file->sha) &&
           number_member(view, item, "bytes", &file->bytes) && file->bytes != 0 && file->bytes <= cap;
}

static BOOL entry_gate_fields(Json *view)
{
    static const char *const required[] = {
        "full_G4","full_B_H","all_R1_R8","remaining_one_attempt","all_owners_priced"
    };
    uint64_t runs, retries;
    int gate = member(view,0,"qualification");
    size_t index;
    if (!jeq(view,member(view,0,"schema"),"g2-qualified-formal-execution-plan/1") ||
        !boolean_member(view,0,"approved") || !boolean_member(view,0,"genuine_Grant_issued") ||
        !number_member(view,0,"runs",&runs) || runs != 1 ||
        !number_member(view,0,"automatic_reruns",&retries) || retries != 0)
        return FALSE;
    for (index=0;index<_countof(required);++index)
        if (!boolean_member(view,gate,required[index]))
            return FALSE;
    return TRUE;
}

static BOOL entry_dirs(Json *view, EntryAdmission *candidate)
{
    int control = member(view,0,"control_directory"), input = member(view,0,"input_directory");
    wchar_t root[PATH_CAP];
    size_t prefix = wcslen(G2_ATTEMPT_PREFIX), index, length;
    if (!wide_string(view,member(view,control,"path"),candidate->root_dir,PATH_CAP) ||
        !wide_string(view,member(view,input,"path"),candidate->input_dir,PATH_CAP) ||
        !ascii(view,member(view,control,"identity"),candidate->root_dir_id,49) ||
        !ascii(view,member(view,input,"identity"),candidate->input_dir_id,49) ||
        !entry_id(candidate->root_dir_id) || !entry_id(candidate->input_dir_id) ||
        !strcmp(candidate->root_dir_id,candidate->input_dir_id) ||
        !safe_path(candidate->root_dir) || !safe_path(candidate->input_dir) ||
        wcsncmp(candidate->input_dir,G2_ATTEMPT_PREFIX,prefix))
        return FALSE;
    length = wcslen(candidate->input_dir);
    if (length <= prefix || length > prefix + 6)
        return FALSE;
    for (index=prefix;index<length;++index)
        if (candidate->input_dir[index]<L'0'||candidate->input_dir[index]>L'9')
            return FALSE;
    return swprintf_s(root,PATH_CAP,L"%s_ROOT",candidate->input_dir)>0 &&
           !wcscmp(root,candidate->root_dir);
}

static BOOL entry_plan_shape(Json *view, EntryAdmission *candidate)
{
    const wchar_t *names[]={L"joint_proof.json",L"runtime_certificate.json",L"capacity_certificate.json"};
    wchar_t path[PATH_CAP], birth[32];
    int owner=member(view,0,"entry_authority"), final=member(view,0,"final_document_bindings"), obj;
    uint64_t pid, born;
    size_t index, prior;

    if (!entry_gate_fields(view) ||
        !number_member(view,owner,"pid",&pid) || pid != C.self.pid ||
        !wide_string(view,member(view,owner,"created"),birth,_countof(birth)) ||
        !root_decimal(birth,&born) || born != C.self.created || !entry_dirs(view,candidate) ||
        !entry_ref(view,member(view,0,"manifest"),&candidate->manifest,32768) ||
        !join(path,candidate->input_dir,L"manifest.json") || wcscmp(path,candidate->manifest.path) ||
        !entry_ref(view,member(view,0,"Root"),&candidate->root,G2_ROOT_BYTES) ||
        wcscmp(candidate->root.path,G2_ROOT_IMAGE) || candidate->root.bytes!=G2_ROOT_BYTES ||
        strcmp(candidate->root.sha,G2_ROOT_SHA) || final<0 || view->tokens[final].type!=JT_ARRAY)
        return FALSE;
    obj=final+1;
    for (index=0;index<_countof(names);++index) {
        if (obj>=view->tokens[final].next ||
            !entry_ref(view,obj,&candidate->finals[index],DOC_CAP-1) ||
            !join(path,candidate->input_dir,names[index]) || wcscmp(path,candidate->finals[index].path) ||
            !strcmp(candidate->finals[index].identity,candidate->manifest.identity))
            return FALSE;
        for (prior=0;prior<index;++prior)
            if (!strcmp(candidate->finals[index].identity,candidate->finals[prior].identity))
                return FALSE;
        obj=view->tokens[obj].next;
    }
    return obj==view->tokens[final].next;
}

static BOOL entry_pin_dir(const wchar_t *path, const char *id)
{
    Identity observed;
    char text[49];
    HANDLE file = open_file(path, FILE_LIST_DIRECTORY | FILE_READ_ATTRIBUTES | READ_CONTROL,
                            FILE_SHARE_READ | FILE_SHARE_WRITE, OPEN_EXISTING, TRUE, FALSE, NULL);
    if (!file || !file_identity(file,path,&observed,TRUE) || !acl_read_only(file,TRUE,NULL))
        return FALSE;
    identity_text(observed.id,text);
    return strcmp(text,id)==0;
}

static BOOL entry_pin_ref(const EntryFile *ref, char *body, size_t room)
{
    Pin *pin = pin_file(ref->path,ref->bytes,ref->sha,TRUE,body,room);
    char text[49];
    if (!pin)
        return FALSE;
    identity_text(pin->identity.id,text);
    return pin->identity.links == 1 && strcmp(text, ref->identity) == 0;
}

static BOOL entry_manifest_layout(Json *manifest, EntryAdmission *candidate)
{
    static const char *const lane_keys[] = {
        "root_stdout_cap", "root_stderr_cap", "outer_stdout_cap", "outer_stderr_cap"
    };
    const EntryFile *joint = &candidate->finals[G2_JOINT_PROOF_INDEX];
    wchar_t path[PATH_CAP];
    char digest[65];
    DWORD caps[G2_ENTRY_RAW_LANES] = {G2_ENTRY_ROOT_STREAM_CAP, G2_ENTRY_ROOT_STREAM_CAP};
    uint64_t bytes, runs, retries, reserve = 2 * G2_ENTRY_ROOT_STREAM_CAP;
    int ref = member(manifest, 0, "joint_proof");
    size_t index;

    if (!jeq(manifest, member(manifest, 0, "schema"), "g2-supervised-native-attempt/1") ||
        !boolean_member(manifest, 0, "approved") ||
        !number_member(manifest, 0, "runs", &runs) || runs != 1 ||
        !number_member(manifest, 0, "automatic_reruns", &retries) || retries != 0)
        return fail("NATIVE_ENTRY_MANIFEST_RUN_SCOPE", 0);

    if (!wide_string(manifest, member(manifest, 0, "root_control_root"), path, PATH_CAP) ||
        wcscmp(path, candidate->root_dir) ||
        !wide_string(manifest, member(manifest, 0, "control_root"), path, PATH_CAP) ||
        wcscmp(path, candidate->input_dir))
        return fail("NATIVE_ENTRY_MANIFEST_CONTROL_DIRECTORIES", 0);

    if (!wide_string(manifest, member(manifest, ref, "path"), path, PATH_CAP) ||
        wcscmp(path, joint->path) ||
        !ascii(manifest, member(manifest, ref, "sha256"), digest, sizeof(digest)) ||
        strcmp(digest, joint->sha) ||
        !number_member(manifest, ref, "bytes", &bytes) || bytes != joint->bytes)
        return fail("NATIVE_ENTRY_MANIFEST_JOINT_PROOF", 0);

    for (index = 0; index < _countof(lane_keys); ++index) {
        uint64_t cap = index < 2 ? G2_ENTRY_ROOT_STREAM_CAP : PAYLOAD_CAP;
        if (!number_member(manifest, 0, lane_keys[index], &bytes) || bytes > cap ||
            bytes > PAYLOAD_CAP - reserve)
            return fail("NATIVE_ENTRY_MANIFEST_RAW_CAPS", 0);
        caps[2 + index] = (DWORD)bytes;
        reserve += bytes;
    }

    memcpy(candidate->raw_caps, caps, sizeof(caps));
    return TRUE;
}

static BOOL entry_bind_manifest(void)
{
    EntryFile root, issuer;
    Identity identity;
    HANDLE source, mapping;
    HMODULE loaded;
    wchar_t created[32];
    char id[49];
    uint64_t pid, born;
    LONG status = 0;
    int bound, root_ref;
    if (!parse(&C.mj,C.manifest,(size_t)admission.manifest.bytes,C.mt))
        return fail("NATIVE_ENTRY_MANIFEST_BINDING",0);
    if (!entry_manifest_layout(&C.mj, &admission))
        return FALSE;
    root_ref=member(&C.mj,0,"root_entry");
    if (!wide_string(&C.mj,member(&C.mj,root_ref,"path"),root.path,PATH_CAP) ||
        !ascii(&C.mj,member(&C.mj,root_ref,"sha256"),root.sha,sizeof(root.sha)) ||
        !ascii(&C.mj,member(&C.mj,0,"root_immutable_file_id"),root.identity,sizeof(root.identity)) ||
        !number_member(&C.mj,root_ref,"bytes",&root.bytes) ||
        wcscmp(root.path,admission.root.path) || root.bytes!=admission.root.bytes ||
        strcmp(root.sha,admission.root.sha) || strcmp(root.identity,admission.root.identity) ||
        !entry_ref(&C.mj,member(&C.mj,0,"native_entry"),&issuer,1048576) ||
        wcscmp(issuer.path,G2_ENTRY_IMAGE))
        return fail("NATIVE_ENTRY_MANIFEST_BINDING",0);
    bound=member(&C.mj,0,"entry_authority");
    if (!number_member(&C.mj,bound,"pid",&pid)||pid!=C.self.pid||
        !wide_string(&C.mj,member(&C.mj,bound,"created"),created,_countof(created))||
        !root_decimal(created,&born)||born!=C.self.created)
        return fail("NATIVE_ENTRY_MANIFEST_ORIGINAL_INSTANCE",0);
    source=open_file(issuer.path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if (!source||!file_identity(source,issuer.path,&identity,FALSE)||!acl_read_only(source,TRUE,NULL)||
        identity.bytes<0||(uint64_t)identity.bytes!=issuer.bytes)
        return fail("NATIVE_ENTRY_SELF_PHYSICAL",C.last_error);
    identity_text(identity.id,id);
    if (strcmp(id,issuer.identity))
        return fail("NATIVE_ENTRY_SELF_FILE_ID",0);
    mapping=g2_source_map_grant(source);
    loaded=(HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD,0,0,GetModuleHandleW(NULL));
    if (!mapping||!loaded||!g2_map_same_backing(loaded,mapping,&status)||status!=0||
        !close_held(mapping))
        return fail("NATIVE_ENTRY_MAPPED_SELF_OBJECT",(DWORD)status);
    /* The protected source handle stays pinned. Root independently reads its
       complete body against the manifest digest in the launch protocol. */
    return TRUE;
}

static BOOL entry_frame(const char *frame, size_t length, wchar_t path[PATH_CAP], char digest[65])
{
    size_t prefix = sizeof(G2_PLAN_PREFIX)-1, i, path_width;
    int units;
    if (length<=prefix+66 || length>G2_PLAN_FRAME_CAP ||
        memcmp(frame,G2_PLAN_PREFIX,prefix) || frame[prefix+64]!='\n' || frame[length-1]!='\n')
        return FALSE;
    memcpy(digest,frame+prefix,64);
    digest[64]=0;
    if (!valid_digest(digest))
        return FALSE;
    path_width=length-prefix-66;
    for (i=0;i<path_width;++i)
        if ((unsigned char)frame[prefix+65+i]<32)
            return FALSE;
    units = (int)CALL(G2_ENTRY_UTF8,PATH_CAP*sizeof(wchar_t),0,
                      MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,frame+prefix+65,
                                          (int)path_width,path,PATH_CAP-1));
    if (!units)
        return FALSE;
    path[units]=0;
    return beneath(path,RESEARCH_PATH);
}

static BOOL entry_receive_plan(wchar_t path[PATH_CAP], char digest[65])
{
    HANDLE input;
    char frame[G2_PLAN_FRAME_CAP];
    DWORD read = 0;
    input=(HANDLE)(ULONG_PTR)CALL(G2_ENTRY_STD_HANDLE,0,0,GetStdHandle(STD_INPUT_HANDLE));
    if (!input||input==INVALID_HANDLE_VALUE||
        (DWORD)CALL(G2_ENTRY_FILE_TYPE,0,0,GetFileType(input))!=FILE_TYPE_PIPE||
        !CALL_IO(G2_ENTRY_INPUT,sizeof(frame),0,ReadFile(input,frame,sizeof(frame),&read,NULL),read))
        return fail("NATIVE_ADMISSION_PIPE_READ",C.last_error);
    return entry_frame(frame,read,path,digest) ? TRUE : fail("NATIVE_ADMISSION_FRAME",0);
}

static BOOL entry_read_protected_plan(const wchar_t *path,const char *digest)
{
    HANDLE file;
    Identity id;
    Json view;
    char sha[65];
    size_t index;
    file=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if (!file||!file_identity(file,path,&id,FALSE)||id.links!=1||id.bytes<=0||id.bytes>32768||
        !acl_read_only(file,TRUE,NULL)||!hash_handle(file,&id,sha,C.report,sizeof(C.report))||
        strcmp(sha,digest)||!parse(&view,C.report,(size_t)id.bytes,C.dt)||
        !entry_plan_shape(&view,&admission))
        return fail("NATIVE_ENTRY_PLAN_NOT_ADMITTED",C.last_error);
    if (!entry_pin_dir(admission.root_dir,admission.root_dir_id)||
        !entry_pin_dir(admission.input_dir,admission.input_dir_id)||
        !entry_pin_ref(&admission.manifest,C.manifest,sizeof(C.manifest))||
        !entry_bind_manifest()||!entry_pin_ref(&admission.root,NULL,0))
        return fail("NATIVE_ENTRY_BOUND_FILES",C.last_error);
    if(!C.pin_count||!g2_issue_root_source_grant(&C.pins[C.pin_count-1],&prepared_root_source))
        return fail("NATIVE_ENTRY_ROOT_FORWARD_PREPARE",C.last_error);
    for(index=0;index<_countof(admission.finals);++index)
        if(!entry_pin_ref(&admission.finals[index],NULL,0))
            return fail("NATIVE_ENTRY_FINAL_DOCUMENT",C.last_error);
    return TRUE;
}

static void fixture_ref(const wchar_t *path,const char *id,const char *sha,uint64_t bytes)
{
    appendf("{\"path\":");
    wide_json(path);
    appendf(",\"identity\":\"%s\",\"sha256\":\"%s\",\"bytes\":%llu}",id,sha,(unsigned long long)bytes);
}

static BOOL fixture_plan(DWORD fault)
{
    wchar_t file[PATH_CAP];
    const wchar_t *names[]={L"joint_proof.json",L"runtime_certificate.json",L"capacity_certificate.json"};
    char id[49];
    Json view;
    size_t index;
    EntryAdmission decoded = {0};
    const wchar_t *input=G2_ATTEMPT_PREFIX L"8";
    C.report_used=0;C.report_overflow=FALSE;
    appendf("{\"schema\":\"g2-qualified-formal-execution-plan/1\",\"approved\":true,"
      "\"genuine_Grant_issued\":true,\"runs\":%u,\"automatic_reruns\":0,"
      "\"qualification\":{\"full_G4\":%s,\"full_B_H\":true,\"all_R1_R8\":true,"
      "\"remaining_one_attempt\":true,\"all_owners_priced\":true},"
      "\"entry_authority\":{\"pid\":%u,\"created\":\"%u\"},\"control_directory\":{\"path\":",
      fault==1?2u:1u,fault==2?"false":"true",fault==3?71u:70u,fault==4?81u:80u);
    wide_json(G2_ATTEMPT_PREFIX L"8_ROOT");
    appendf(",\"identity\":\"111111111111111111111111111111111111111111111111\"},"
            "\"input_directory\":{\"path\":");
    wide_json(input);
    appendf(",\"identity\":\"222222222222222222222222222222222222222222222222\"},\"manifest\":");
    if(!join(file,input,L"manifest.json"))return FALSE;
    fixture_ref(file,"333333333333333333333333333333333333333333333333",G2_ROOT_SHA,2450);
    appendf(",\"Root\":");
    fixture_ref(G2_ROOT_IMAGE,"444444444444444444444444444444444444444444444444",
                fault==5?"ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff":G2_ROOT_SHA,
                G2_ROOT_BYTES);
    appendf(",\"final_document_bindings\":[");
    for(index=0;index<_countof(names);++index){
        if(!join(file,input,(fault==6&&index==0)?L"extra.json":names[index]))return FALSE;
        memset(id,(fault==7&&index==0)?'3':(int)('5'+index),48);id[48]=0;
        if(index)appendf(",");
        fixture_ref(file,id,G2_ROOT_SHA,1024);
    }
    appendf("]}");
    return !C.report_overflow&&parse(&view,C.report,C.report_used,C.dt)&&entry_plan_shape(&view,&decoded);
}

static BOOL fixture_manifest(DWORD fault)
{
    static const DWORD expected[] = {8192, 8192, 0, 8192, 0, 409600};
    static const char *const expected_issues[] = {
        "", "NATIVE_ENTRY_MANIFEST_CONTROL_DIRECTORIES", "NATIVE_ENTRY_MANIFEST_CONTROL_DIRECTORIES",
        "NATIVE_ENTRY_MANIFEST_JOINT_PROOF", "NATIVE_ENTRY_MANIFEST_JOINT_PROOF",
        "NATIVE_ENTRY_MANIFEST_JOINT_PROOF", "NATIVE_ENTRY_MANIFEST_RAW_CAPS",
        "NATIVE_ENTRY_MANIFEST_RAW_CAPS", "NATIVE_ENTRY_MANIFEST_RUN_SCOPE",
        "NATIVE_ENTRY_MANIFEST_RUN_SCOPE"
    };
    EntryAdmission candidate = {0};
    EntryFile *joint = &candidate.finals[G2_JOINT_PROOF_INDEX];
    Json view;
    const char id[] = "555555555555555555555555555555555555555555555555";
    const char alternate_sha[] = "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff";
    size_t index;
    BOOL valid;

    wcscpy_s(candidate.root_dir, PATH_CAP, G2_ATTEMPT_PREFIX L"8_ROOT");
    wcscpy_s(candidate.input_dir, PATH_CAP, G2_ATTEMPT_PREFIX L"8");
    if (!join(joint->path, candidate.input_dir, L"joint_proof.json"))
        return FALSE;
    strcpy_s(joint->sha, sizeof(joint->sha), G2_ROOT_SHA);
    joint->bytes = 1024;

    C.report_used = 0;
    C.report_overflow = FALSE;
    C.issue[0] = 0;
    appendf("{\"schema\":\"g2-supervised-native-attempt/1\",\"approved\":true,"
            "\"runs\":%u,\"automatic_reruns\":%u,\"root_control_root\":",
            fault == 8 ? 2U : 1U, fault == 9 ? 1U : 0U);
    wide_json(fault == 1 ? candidate.input_dir : candidate.root_dir);
    appendf(",\"control_root\":");
    wide_json(fault == 2 ? candidate.root_dir : candidate.input_dir);
    appendf(",\"joint_proof\":");
    fixture_ref(fault == 3 ? G2_ATTEMPT_PREFIX L"9\\joint_proof.json" : joint->path,
                id, fault == 4 ? alternate_sha : joint->sha, fault == 5 ? 1025 : joint->bytes);
    if (fault == 10)
        appendf(",\"joint_proof\":null");
    appendf(",\"root_stdout_cap\":%u,\"root_stderr_cap\":8192,"
            "\"outer_stdout_cap\":0,\"outer_stderr_cap\":%u}",
            fault == 6 ? 8193U : 0U, fault == 7 ? (unsigned)PAYLOAD_CAP : 409600U);

    if (C.report_overflow)
        return FALSE;
    if (fault == _countof(expected_issues))
        return !parse(&view, C.report, C.report_used, C.dt);
    if (!parse(&view, C.report, C.report_used, C.dt))
        return FALSE;
    valid = entry_manifest_layout(&view, &candidate);
    if (!fault)
        return valid && memcmp(candidate.raw_caps, expected, sizeof(expected)) == 0;

    for (index = 0; index < _countof(candidate.raw_caps); ++index)
        if (candidate.raw_caps[index])
            return FALSE;
    return !valid && strcmp(C.issue, expected_issues[fault]) == 0;
}

static int entry_selftest(void)
{
    const char frame[]=G2_PLAN_PREFIX G2_ROOT_SHA "\n"
        "D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\fixture.json\n";
    char digest[65], broken[sizeof(frame)];
    wchar_t path[PATH_CAP];
    DWORD index;
    C.self.pid=70;C.self.created=80;
    if(!fixture_plan(0))return 2;
    for(index=1;index<=7;++index)if(fixture_plan(index))return 2;
    if(!entry_frame(frame,sizeof(frame)-1,path,digest)||strcmp(digest,G2_ROOT_SHA)||
       wcscmp(path,RESEARCH_PATH L"\\fixture.json")||
       entry_frame(frame,sizeof(frame)-2,path,digest))
        return 2;
    memcpy(broken,frame,sizeof(frame));
    broken[sizeof(G2_PLAN_PREFIX)-1]='A';
    if(entry_frame(broken,sizeof(frame)-1,path,digest))return 2;
    memcpy(broken,frame,sizeof(frame));
    broken[sizeof(G2_PLAN_PREFIX)-1+65]=0;
    if(entry_frame(broken,sizeof(frame)-1,path,digest))return 2;
    for (index = 0; index <= 10; ++index)
        if (!fixture_manifest(index)) {
            fprintf(stderr, "manifest fixture %lu failed\n", index);
            return 2;
        }
    printf("{\"selftest\":\"PASS\",\"approved_fixture_shapes\":1,\"rejected_fixture_shapes\":7,"
           "\"valid_frames\":1,\"rejected_frames\":3,\"matched_manifest_layouts\":1,"
           "\"rejected_manifest_layouts\":10,\"body_reads\":0,\"formal_starts\":0}\n");
    return 0;
}

int wmain(int argc,wchar_t **argv)
{
    BOOL member=TRUE,ok=FALSE;
    wchar_t path[PATH_CAP];
    char digest[65];
    if(argc!=2||!g2_chain_open_meter(SOURCE_CAP,HANDLE_CAP))
        return 2;
    if(!wcscmp(argv[1],L"--admission-selftest"))return entry_selftest();
    if(wcscmp(argv[1],L"--await-protected-plan"))return 2;
    if(!CALL(O_SELF_IMAGE,sizeof(C.self_path),0,GetModuleFileNameW(NULL,C.self_path,PATH_CAP))||
       _wcsicmp(C.self_path,G2_ENTRY_IMAGE)||!prepare_authority()||
       !CALL(O_JOB_MEMBER,4,0,IsProcessInJob((HANDLE)(LONG_PTR)-1,NULL,&member))||member)
        goto finish;
    printf("{\"state\":\"NATIVE_ENTRY_AWAITING_PROTECTED_PLAN\",\"pid\":%lu,"
           "\"created\":\"%llu\",\"formal_starts\":0}\n",C.self.pid,
           (unsigned long long)C.self.created);
    if(fflush(stdout)!=0||!entry_receive_plan(path,digest))
        goto finish;
    ok=entry_read_protected_plan(path,digest);
finish:
    if(!release_all())
        ok=FALSE;
    if (ok)
        printf("{\"state\":\"PROTECTED_NATIVE_ADMISSION_PREFLIGHT_COMPLETE\","
               "\"formal_starts\":0,\"live_handles\":%zu,\"raw_caps\":[%lu,%lu,%lu,%lu,%lu,%lu]}\n",
               C.live, admission.raw_caps[0], admission.raw_caps[1], admission.raw_caps[2],
               admission.raw_caps[3], admission.raw_caps[4], admission.raw_caps[5]);
    else
        printf("{\"state\":\"NATIVE_ADMISSION_REJECTED\",\"formal_starts\":0,\"live_handles\":%zu}\n", C.live);
    return ok?0:2;
}
