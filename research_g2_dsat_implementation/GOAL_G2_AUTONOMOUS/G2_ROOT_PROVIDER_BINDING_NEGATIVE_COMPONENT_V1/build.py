from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_PROVIDER_PREHELD_COMPONENT_V1'
src=(prior/'root_provider_preheld_diagnostic.c').read_text(encoding='utf8')
cfg=json.loads((prior/'build.json').read_bytes())
start=src.index('static int root_provider_pending_fixture(');end=src.index('int wmain(',start)
fixture=r'''
static int root_provider_pending_fixture(int argc,wchar_t **argv)
{
 uint64_t n;uintptr_t standard[3];BOOL ok,closed;size_t i,claimed=0,closed_count=0;wchar_t *swap;
 if(argc!=60||wcscmp(argv[2],L"wrong_binding"))return 2;
 if(!root_decimal(argv[3],&n))return 2;standard[0]=(uintptr_t)n;
 if(!root_decimal(argv[4],&n))return 2;standard[1]=(uintptr_t)n;
 if(!root_decimal(argv[5],&n))return 2;standard[2]=(uintptr_t)n;
 if(!g2_chain_open_meter(0,64)||!g2_root_pending_capture_v2(54,(const wchar_t *const *)(argv+6),standard,&root_pending))return 3;
 g2_root_vector_preheld=TRUE;if(!root_arguments(12,argv+6))return 4;
 /* Preserve distinct actual handles; change their group positions after capture. */
 swap=argv[6+29];argv[6+29]=argv[6+31];argv[6+31]=swap;
 ok=g2_formal_provider_accept(argv+6+29,&g2_root_providers);
 for(i=0;i<C.held_count;++i)if(C.held[i].kind&&!strcmp(C.held[i].kind,"formal_provider_grant"))++claimed;
 C.tail=TRUE;closed=release_all();
 for(i=0;i<C.held_count;++i)if(C.held[i].closed)++closed_count;
 printf("{\"state\":\"%s\",\"accepted\":%s,\"claimed\":%zu,\"slots\":%zu,"
        "\"live\":%zu,\"closed_return\":%s,\"closed_slots\":%zu,\"uncertain\":%s,"
        "\"issue\":\"%s\",\"formal_starts\":0}\n",
        !ok&&!closed&&C.uncertain&&!claimed&&C.live==0&&closed_count==39&&
        !strcmp(C.issue,"FORMAL_PROVIDER_PENDING_BINDING")?"PASS":"FAIL",
        ok?"true":"false",claimed,C.held_count,C.live,closed?"true":"false",closed_count,
        C.uncertain?"true":"false",C.issue);
 return !ok&&!closed&&C.uncertain&&!claimed&&C.live==0&&closed_count==39&&
        !strcmp(C.issue,"FORMAL_PROVIDER_PENDING_BINDING")?0:5;
}
'''
src=src[:start]+fixture+'\n'+src[end:]
# Copy the exact accepted candidate header to preserve include resolution.
def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
fresh(r/'g2_formal_provider_root_v3.h',(prior/'g2_formal_provider_root_v3.h').read_bytes())
source=r/'root_provider_binding_negative.c';fresh(source,src.encode())
exe=r/'root_provider_binding_negative.exe';obj=r/'root_provider_binding_negative.obj'
args=[x.replace(str(prior/'root_provider_preheld_diagnostic.c'),str(source))
        .replace(str(prior/'root_provider_preheld_diagnostic.obj'),str(obj))
        .replace(str(prior/'root_provider_preheld_diagnostic.exe'),str(exe)) for x in cfg['args']]
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'header_sha256':hashlib.sha256((r/'g2_formal_provider_root_v3.h').read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace'));print(p.stderr.decode(errors='replace'))
