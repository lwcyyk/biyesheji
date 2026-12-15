from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_CONFIG_TRANSACTION_COMPONENT_V1'
old_header=base/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1'/'g2_formal_provider_root_v3.h'
cfg=json.loads((prior/'build.json').read_bytes())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


h=old_header.read_text(encoding='utf8')
h=once(h,'    if (!args || !set) { C.uncertain = TRUE; return fail("FORMAL_PROVIDER_ARGUMENTS", 0); }',
       '    if (!args || !set) { C.uncertain = TRUE; return fail("FORMAL_PROVIDER_ARGUMENTS", 0); }\n'
       '    _Static_assert(G2_FORMAL_PROVIDER_COUNT==11,"fixed pending provider layout");')
h=once(h,'        incoming[i] = (HANDLE)(UINT_PTR)value;',
       '        incoming[i] = (HANDLE)(UINT_PTR)value;\n'
       '        if (g2_root_vector_preheld && (!root_pending.verified ||\n'
       '            (UINT_PTR)incoming[i]!=root_pending.vector.handles[15+i])) {\n'
       '            C.uncertain=TRUE;return fail("FORMAL_PROVIDER_PENDING_BINDING",0);\n'
       '        }')
h=once(h,'''            if (!C.held[j].closed && C.held[j].value == incoming[i]) {
                C.uncertain = TRUE; return fail("FORMAL_PROVIDER_HANDLE_ALIAS", 0);
            }''', '''            if (!C.held[j].closed && C.held[j].value == incoming[i] &&
                !(g2_root_vector_preheld && C.held[j].kind &&
                  !strcmp(C.held[j].kind,"root_inherited_pending"))) {
                C.uncertain = TRUE; return fail("FORMAL_PROVIDER_HANDLE_ALIAS", 0);
            }''')
h=once(h,'if (C.live > C.handle_cap || _countof(incoming) > C.handle_cap - C.live)',
       'if (C.live > C.handle_cap || (!g2_root_vector_preheld && _countof(incoming) > C.handle_cap - C.live))')
fresh(r/'g2_formal_provider_root_v3.h',h.encode())

src=(prior/'root_config_diagnostic.c').read_text(encoding='utf8')
component=r'''
static int root_provider_pending_fixture(int argc,wchar_t **argv)
{
 uint64_t n;uintptr_t standard[3];BOOL ok,closed;size_t i,claimed=0;
 const wchar_t *mode;
 if(argc!=60)return 2;mode=argv[2];
 if(!root_decimal(argv[3],&n))return 2;standard[0]=(uintptr_t)n;
 if(!root_decimal(argv[4],&n))return 2;standard[1]=(uintptr_t)n;
 if(!root_decimal(argv[5],&n))return 2;standard[2]=(uintptr_t)n;
 if(!g2_chain_open_meter(0,64)||!g2_root_pending_capture_v2(54,(const wchar_t *const *)(argv+6),standard,&root_pending))return 3;
 g2_root_vector_preheld=TRUE;
 if(!root_arguments(12,argv+6))return 4;
 ok=g2_formal_provider_accept(argv+6+29,&g2_root_providers);
 for(i=0;i<C.held_count;++i)if(C.held[i].kind&&!strcmp(C.held[i].kind,"formal_provider_grant"))++claimed;
 if(C.live!=39||C.held_count!=39||claimed!=22)ok=FALSE;
 C.tail=TRUE;closed=release_all();
 printf("{\"state\":\"%s\",\"accepted\":%s,\"claimed\":%zu,\"slots\":%zu,"
        "\"live\":%zu,\"closed\":%s,\"work_calls\":%llu,\"tail_calls\":%llu,"
        "\"source_requests\":%llu,\"metadata_requests\":%llu,\"issue\":\"%s\",\"formal_starts\":0}\n",
        ((!wcscmp(mode,L"good")&&ok)||(wcscmp(mode,L"good")&&!ok))&&closed&&C.live==0?"PASS":"FAIL",
        ok?"true":"false",claimed,C.held_count,C.live,closed?"true":"false",
        (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
        (unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),C.issue);
 return ((!wcscmp(mode,L"good")&&ok)||(wcscmp(mode,L"good")&&!ok))&&closed&&C.live==0?0:5;
}
'''
src=once(src,'int wmain(int argc,wchar_t**argv){',component+'\nint wmain(int argc,wchar_t**argv){\n if(argc>=2&&!wcscmp(argv[1],L"--provider-pending-component"))return root_provider_pending_fixture(argc,argv);')
source=r/'root_provider_preheld_diagnostic.c';fresh(source,src.encode())
exe=r/'root_provider_preheld_diagnostic.exe';obj=r/'root_provider_preheld_diagnostic.obj'
args=[x.replace(str(prior/'root_config_diagnostic.c'),str(source))
        .replace(str(prior/'root_config_diagnostic.obj'),str(obj))
        .replace(str(prior/'root_config_diagnostic.exe'),str(exe)) for x in cfg['args']]
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'header_sha256':hashlib.sha256((r/'g2_formal_provider_root_v3.h').read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace'));print(p.stderr.decode(errors='replace'))
