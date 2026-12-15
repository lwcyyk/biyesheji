from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
old=base/'G2_ROOT_BIRTH_PROVIDER_VECTOR_BUILD_V2'
providers=base/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1'
entry=base/'G2_ENTRY_ROOT_S_BINDING_REBUILD_V1'/'entry'
cfg=json.loads((old/'build_v2.json').read_bytes())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


header=(providers/'g2_native_root_birth_v3.h').read_text(encoding='utf8')
header=once(header,'#define G2_ROOT_BIRTH_HANDLES (15U + 2U * G2_FORMAL_PROVIDER_COUNT)',
            '#define G2_ROOT_BIRTH_HANDLES (17U + 2U * G2_FORMAL_PROVIDER_COUNT)')
header=once(header,'const G2RootSourceGrant *source, G2FormalProviders *providers, HANDLE input,',
            'const G2RootSourceGrant *source, const G2RootSourceGrant *parent_source, G2FormalProviders *providers, HANDLE input,')
header=once(header,'    if (birth->job || birth->create_issued || !keeper->prebirth_ready || keeper->root_bound ||',
            '    if (!source || !parent_source || !parent_source->metadata || !parent_source->mapping ||\n'
            '        parent_source->metadata==parent_source->mapping || birth->job || birth->create_issued || !keeper->prebirth_ready || keeper->root_bound ||')
header=once(header,'    if (!g2_root_birth_move_providers(providers, birth->inherited + 15)) return FALSE;\n    if (!g2_root_birth_vector(birth))',
            '    if (!g2_root_birth_move_providers(providers, birth->inherited + 15)) return FALSE;\n'
            '    birth->inherited[15+2*G2_FORMAL_PROVIDER_COUNT]=parent_source->metadata;\n'
            '    birth->inherited[16+2*G2_FORMAL_PROVIDER_COUNT]=parent_source->mapping;\n'
            '    if (!g2_root_birth_vector(birth))')
header=once(header,'for (index = 15; index < _countof(birth->inherited); ++index) {',
            'for (index = 15; index < 15+2*G2_FORMAL_PROVIDER_COUNT; ++index) {')
marker='''    if (CALL(O_ATTRIBUTE_SIZE, sizeof(bytes), 0, InitializeProcThreadAttributeList(NULL, 2, 0, &bytes)) ||'''
append='''    {
        size_t used=wcsnlen(birth->command,_countof(birth->command));
        if(used>=_countof(birth->command)||
           swprintf_s(birth->command+used,_countof(birth->command)-used,L" --parent-source %llu %llu",
            (unsigned long long)(UINT_PTR)parent_source->metadata,
            (unsigned long long)(UINT_PTR)parent_source->mapping)<=0)
            return fail("ROOT_PARENT_SOURCE_COMMAND_WIDTH",0);
    }

'''
header=once(header,marker,append+marker)
fresh(r/'g2_native_root_birth_v3.h',header.encode())
for source in (entry/'g2_native_supervisor_v29.c',entry/'g2_formal_provider_root_v3.h',
               providers/'g2_formal_provider_types_v1.h',providers/'g2_formal_provider_catalog_v1.h'):
    fresh(r/source.name,source.read_bytes())

s=(old/'root_birth_provider_move_component.c').read_text(encoding='utf8')
s=once(s,'#include "g2_native_root_birth_v3.h"',
       '#include "g2_native_root_birth_v3.h"\n#include "g2_parent_source_transfer_candidate_v2.h"')
s=once(s,'G2_ROOT_BIRTH_PROVIDER_VECTOR_BUILD_V2','G2_ENTRY_PARENT_SOURCE_BIRTH_COMPONENT_V1')
s=once(s,'g2_root_birth_provider_vector.exe','birth_fixture.exe')
s=once(s,'if (!fixture_meter() || argc != 49 ||','if (!fixture_meter() || argc != 54 ||')
point='''    input = hold((HANDLE)(UINT_PTR)CALL(F_STD, 0, 0, GetStdHandle(STD_INPUT_HANDLE)), "fixture_input");'''
parent_check='''    {
        G2ParentSourceTransfer parent={0};MODULEINFO info={0};uint64_t meta,section;HMODULE module;
        if(wcscmp(argv[51],L"--parent-source")||!root_decimal(argv[52],&meta)||!root_decimal(argv[53],&section))
            return fail("FIXTURE_PARENT_SOURCE_ARGS",0);
        parent.metadata=(HANDLE)(UINT_PTR)meta;parent.section=(HANDLE)(UINT_PTR)section;
        module=(HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD,0,0,GetModuleHandleW(NULL));
        if(!module||!CALL(O_MEMORY,sizeof(info),0,K32GetModuleInformation((HANDLE)(LONG_PTR)-1,module,&info,sizeof(info)))||
           !info.SizeOfImage||info.SizeOfImage>16777216U||
           !g2_parent_source_accept(&parent,FIXTURE_IMAGE,id,fixture_sha,(uint64_t)identity.bytes,
               info.SizeOfImage,info.SizeOfImage,TRUE,TRUE,FALSE)||!parent.matched||!parent.views_released)
            return fail("FIXTURE_PARENT_SOURCE_BINDING",0);
    }

'''
s=once(s,point,parent_check+point)
s=once(s,'    G2RootSourceGrant source = {0};\n    BOOL alias_rejected',
       '    G2RootSourceGrant source = {0},parent_source = {0};\n    BOOL parent_alias_rejected=FALSE,parent_close_gate_rejected=FALSE;\n    BOOL alias_rejected')
s=once(s,'    for (provider_index = 0; provider_index < 2 * G2_FORMAL_PROVIDER_COUNT; ++provider_index) {',
       '    if(!g2_issue_root_source_grant(&pin,&parent_source))goto finish;\n'
       '    for (provider_index = 0; provider_index < 2 * G2_FORMAL_PROVIDER_COUNT; ++provider_index) {')
s=once(s,'!g2_prepare_root_birth(&birth, &keeper, &source, &g2_root_providers, input,',
       '!g2_prepare_root_birth(&birth, &keeper, &source, &parent_source, &g2_root_providers, input,')
point='''    work_at_launch = C.work_calls;'''
extra='''    {
        G2RootBirth alias=birth;alias.inherited[_countof(alias.inherited)-1]=alias.inherited[_countof(alias.inherited)-2];
        parent_alias_rejected=!g2_root_birth_vector(&alias)&&!birth.create_issued&&
                              !strcmp(C.issue,"ROOT_BIRTH_INHERITANCE_ALIAS");
        if(!parent_alias_rejected)goto finish;C.issue[0]=0;
    }
'''
s=once(s,point,extra+point)
oldloop='''    for (provider_index = 15; provider_index < _countof(birth.inherited); ++provider_index)
        if (!close_held(birth.inherited[provider_index])) goto finish;
    if (!g2_resume_verified_root(&birth, &keeper)) goto finish;'''
newloop='''    for (provider_index = 15; provider_index < _countof(birth.inherited)-2; ++provider_index)
        if (!close_held(birth.inherited[provider_index])) goto finish;
    parent_close_gate_rejected=!g2_resume_verified_root(&birth,&keeper)&&!birth.resume_issued&&
                               !strcmp(C.issue,"ROOT_BIRTH_LAUNCH_COPY_STILL_OWNED");
    if(!parent_close_gate_rejected)goto finish;C.issue[0]=0;
    if(!close_held(parent_source.metadata)||!close_held(parent_source.mapping))goto finish;
    if (!g2_resume_verified_root(&birth, &keeper)) goto finish;'''
s=once(s,oldloop,newloop)
s=once(s,'"\\\"alias_rejected\\\":%s,\\\"provider_alias_rejected\\\":%s,',
       '"\\\"parent_alias_rejected\\\":%s,\\\"parent_close_gate_rejected\\\":%s,\\\"alias_rejected\\\":%s,\\\"provider_alias_rejected\\\":%s,')
s=once(s,'           alias_rejected ? "true" : "false", provider_alias_rejected ? "true" : "false",',
       '           parent_alias_rejected ? "true" : "false", parent_close_gate_rejected ? "true" : "false",\n'
       '           alias_rejected ? "true" : "false", provider_alias_rejected ? "true" : "false",')
s=once(s,'if (argc == 49 && !wcscmp(argv[1], L"--observe"))','if (argc == 54 && !wcscmp(argv[1], L"--observe"))')
source=r/'birth_fixture.c';fresh(source,s.encode())
exe=r/'birth_fixture.exe';obj=r/'birth_fixture.obj'
args=[x.replace(str(old/'root_birth_provider_move_component.c'),str(source))
        .replace(str(old/'g2_root_birth_provider_vector.obj'),str(obj))
        .replace(str(old/'g2_root_birth_provider_vector.exe'),str(exe)) for x in cfg['arguments']]
args.insert(0,'/DG2_PARENT_SOURCE_DIAGNOSTIC=1')
args.insert(0,'/I'+str(base/'G2_PARENT_SOURCE_TRANSFER_HELPER_BUILD_V2'))
compiler=Path(cfg['compiler']);env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'header_sha256':hashlib.sha256((r/'g2_native_root_birth_v3.h').read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace'));print(p.stderr.decode(errors='replace'))
