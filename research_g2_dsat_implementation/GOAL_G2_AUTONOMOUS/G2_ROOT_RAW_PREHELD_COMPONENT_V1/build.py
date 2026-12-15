from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_PROVIDER_PREHELD_COMPONENT_V1'
src=(prior/'root_provider_preheld_diagnostic.c').read_text(encoding='utf8')
cfg=json.loads((prior/'build.json').read_bytes())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


wrapper=r'''
static BOOL g2_root_parse_pending_raw(int argc,wchar_t **argv,G2RawGrant rows[4])
{
 size_t i;
 if(!g2_parse_raw_grants(argc,argv,12,rows,4))return FALSE;
 if(!g2_root_vector_preheld||!root_pending.verified){C.uncertain=TRUE;return fail("ROOT_RAW_PENDING_UNQUALIFIED",0);}
 for(i=0;i<4;++i)if((UINT_PTR)rows[i].writer!=root_pending.vector.handles[5+2*i]||
                       (UINT_PTR)rows[i].metadata!=root_pending.vector.handles[6+2*i]){
    C.uncertain=TRUE;return fail("ROOT_RAW_PENDING_BINDING",0);
 }
 return TRUE;
}
'''
src=once(src,'static BOOL root_attach_external_lanes(void)',wrapper+'\nstatic BOOL root_attach_external_lanes(void)')
src=once(src,'!g2_parse_raw_grants(25,argv,12,external_root_lanes,4)',
         '!g2_root_parse_pending_raw(25,argv,external_root_lanes)')
component=r'''
static int root_raw_pending_fixture(int argc,wchar_t **argv)
{
 uint64_t n;uintptr_t standard[3];BOOL ok,closed;size_t i,attached=0,closed_count=0;
 wchar_t *swap;const wchar_t *mode;
 if(argc!=64)return 2;mode=argv[2];
 if(!root_decimal(argv[3],&n))return 2;standard[0]=(uintptr_t)n;
 if(!root_decimal(argv[4],&n))return 2;standard[1]=(uintptr_t)n;
 if(!root_decimal(argv[5],&n))return 2;standard[2]=(uintptr_t)n;
 if(!g2_chain_open_meter(0,64)||!g2_root_pending_capture_v2(54,(const wchar_t *const *)(argv+6),standard,&root_pending))return 3;
 g2_root_vector_preheld=TRUE;if(!root_arguments(12,argv+6))return 4;
 if(!wcscmp(mode,L"wrong_binding")){swap=argv[6+13];argv[6+13]=argv[6+16];argv[6+16]=swap;}
 ok=g2_root_parse_pending_raw(25,argv+6,external_root_lanes);
 for(i=0;ok&&i<4;++i){ok=g2_attach_raw_grant(&external_root_lanes[i],&C.sinks[i%2],argv[60+i],0);
  if(ok){++attached;ZeroMemory(&C.sinks[i%2],sizeof(C.sinks[i%2]));}}
 C.tail=TRUE;closed=release_all();
 for(i=0;i<C.held_count;++i)if(C.held[i].closed)++closed_count;
 printf("{\"state\":\"%s\",\"accepted\":%s,\"attached\":%zu,\"slots\":%zu,"
        "\"live\":%zu,\"closed_return\":%s,\"closed_slots\":%zu,\"uncertain\":%s,"
        "\"work_calls\":%llu,\"tail_calls\":%llu,\"source_requests\":%llu,\"write_requests\":%llu,"
        "\"issue\":\"%s\",\"formal_starts\":0}\n",
        ((!wcscmp(mode,L"good")&&ok&&attached==4)||
         (!wcscmp(mode,L"wrong_access")&&!ok&&!strcmp(C.issue,"ROOT_HANDLE_NOT_QUERY_ONLY"))||
         (!wcscmp(mode,L"wrong_id")&&!ok&&!strcmp(C.issue,"EXTERNAL_RAW_GRANT_PHYSICAL_OBJECT"))||
         (!wcscmp(mode,L"wrong_binding")&&!ok&&!strcmp(C.issue,"ROOT_RAW_PENDING_BINDING")&&C.uncertain))
        &&C.live==0&&closed_count==39?"PASS":"FAIL",
        ok?"true":"false",attached,C.held_count,C.live,closed?"true":"false",closed_count,
        C.uncertain?"true":"false",(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
        (unsigned long long)C.source_read_requests,(unsigned long long)C.write_requests,C.issue);
 return ((!wcscmp(mode,L"good")&&ok&&attached==4)||
         (!wcscmp(mode,L"wrong_access")&&!ok&&!strcmp(C.issue,"ROOT_HANDLE_NOT_QUERY_ONLY"))||
         (!wcscmp(mode,L"wrong_id")&&!ok&&!strcmp(C.issue,"EXTERNAL_RAW_GRANT_PHYSICAL_OBJECT"))||
         (!wcscmp(mode,L"wrong_binding")&&!ok&&!strcmp(C.issue,"ROOT_RAW_PENDING_BINDING")&&C.uncertain))
        &&C.live==0&&closed_count==39?0:5;
}
'''
src=once(src,'int wmain(int argc,wchar_t**argv){',component+'\nint wmain(int argc,wchar_t**argv){\n if(argc>=2&&!wcscmp(argv[1],L"--raw-pending-component"))return root_raw_pending_fixture(argc,argv);')
fresh(r/'g2_formal_provider_root_v3.h',(prior/'g2_formal_provider_root_v3.h').read_bytes())
source=r/'root_raw_preheld_diagnostic.c';fresh(source,src.encode())
exe=r/'root_raw_preheld_diagnostic.exe';obj=r/'root_raw_preheld_diagnostic.obj'
args=[x.replace(str(prior/'root_provider_preheld_diagnostic.c'),str(source))
        .replace(str(prior/'root_provider_preheld_diagnostic.obj'),str(obj))
        .replace(str(prior/'root_provider_preheld_diagnostic.exe'),str(exe)) for x in cfg['args']]
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace'));print(p.stderr.decode(errors='replace'))
