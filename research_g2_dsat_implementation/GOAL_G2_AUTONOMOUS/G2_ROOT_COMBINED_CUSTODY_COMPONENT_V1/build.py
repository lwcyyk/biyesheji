from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_RAW_PREHELD_COMPONENT_V1'
src=(prior/'root_raw_preheld_diagnostic.c').read_text(encoding='utf8')
cfg=json.loads((prior/'build.json').read_bytes())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


line=next(x for x in src.splitlines() if 'length=snprintf(document,sizeof(document),' in x)
line=line.replace('clock,tail,native_tail,handles,write','3000U,130U,900U,64U,200000U')
component=r'''
static BOOL fixture_ascii(const wchar_t *s,char *out,size_t width)
{
 size_t i;if(wcslen(s)!=width)return FALSE;
 for(i=0;i<width;++i){if(s[i]>127)return FALSE;out[i]=(char)s[i];}out[width]=0;return TRUE;
}
static int root_combined_fixture(int argc,wchar_t **argv)
{
 uint64_t n,bytes,extent;uintptr_t standard[3];BOOL ok=FALSE,closed,source_ok=FALSE;
 size_t i,attached=0,closed_count=0;char document[4096],id[49],sha[65];int length;
 if(argc!=69||wcscmp(argv[2],L"combined"))return 2;
 if(!root_decimal(argv[3],&n))return 2;standard[0]=(uintptr_t)n;
 if(!root_decimal(argv[4],&n))return 2;standard[1]=(uintptr_t)n;
 if(!root_decimal(argv[5],&n))return 2;standard[2]=(uintptr_t)n;
 if(!fixture_ascii(argv[65],id,48)||!fixture_ascii(argv[66],sha,64)||
    !root_decimal(argv[67],&bytes)||!root_decimal(argv[68],&extent))return 2;
 if(!g2_chain_open_meter(0,64)||!g2_root_pending_capture_v2(54,(const wchar_t *const *)(argv+6),standard,&root_pending))return 3;
 g2_root_vector_preheld=TRUE;if(!root_arguments(12,argv+6))goto finish;
 DOC_LINE
 if(length<=0||(size_t)length>=sizeof(document)||!parse(&C.mj,document,(size_t)length,C.mt)||!root_configure_guarded())goto finish;
 if(!g2_formal_provider_accept(argv+6+29,&g2_root_providers))goto finish;
 if(!g2_root_parse_pending_raw(25,argv+6,external_root_lanes))goto finish;
 for(i=0;i<4;++i){if(!g2_attach_raw_grant(&external_root_lanes[i],&C.sinks[i%2],argv[60+i],0))goto finish;
  ++attached;ZeroMemory(&C.sinks[i%2],sizeof(C.sinks[i%2]));}
 root_parent_source.metadata=(HANDLE)root_pending.vector.handles[37];
 root_parent_source.section=(HANDLE)root_pending.vector.handles[38];
 /* TRUE flags are synthetic component inputs; they are not formal authority. */
 source_ok=g2_parent_source_accept(&root_parent_source,argv[64],id,sha,bytes,extent,extent,TRUE,TRUE,FALSE);
 ok=source_ok&&root_parent_source.matched&&root_parent_source.views_released&&attached==4;
finish:
 C.tail=TRUE;closed=release_all();
 for(i=0;i<C.held_count;++i)if(C.held[i].closed)++closed_count;
 printf("{\"state\":\"%s\",\"source_ok\":%s,\"attached\":%zu,\"regions\":%lu,"
        "\"slots\":%zu,\"peak_handles\":%zu,\"live\":%zu,\"closed_slots\":%zu,"
        "\"work_calls\":%llu,\"tail_calls\":%llu,\"source_requests\":%llu,"
        "\"metadata_requests\":%llu,\"write_requests\":%llu,\"clocks\":%llu,"
        "\"issue\":\"%s\",\"formal_issuer_qualified\":false,\"formal_starts\":0}\n",
        ok&&closed&&C.live==0?"PASS":"FAIL",source_ok?"true":"false",attached,
        root_parent_source.image_regions,C.held_count,C.peak,C.live,closed_count,
        (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
        (unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),
        (unsigned long long)C.write_requests,(unsigned long long)(C.clocks+C.freq_calls),C.issue);
 return ok&&closed&&C.live==0?0:5;
}
'''.replace('DOC_LINE',line.strip())
src=once(src,'int wmain(int argc,wchar_t**argv){',component+'\nint wmain(int argc,wchar_t**argv){\n if(argc>=2&&!wcscmp(argv[1],L"--combined-component"))return root_combined_fixture(argc,argv);')
fresh(r/'g2_formal_provider_root_v3.h',(prior/'g2_formal_provider_root_v3.h').read_bytes())
source=r/'root_combined_diagnostic.c';fresh(source,src.encode())
exe=r/'root_combined_diagnostic.exe';obj=r/'root_combined_diagnostic.obj'
args=[x.replace(str(prior/'root_raw_preheld_diagnostic.c'),str(source))
        .replace(str(prior/'root_raw_preheld_diagnostic.obj'),str(obj))
        .replace(str(prior/'root_raw_preheld_diagnostic.exe'),str(exe)) for x in cfg['args']]
args.insert(0,'/DG2_PARENT_SOURCE_DIAGNOSTIC=1')
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace'));print(p.stderr.decode(errors='replace'))
