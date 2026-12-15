from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_COMBINED_CUSTODY_COMPONENT_V1'
src=(prior/'root_combined_diagnostic.c').read_text(encoding='utf8')
cfg=json.loads((prior/'build.json').read_bytes())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


src='#include <io.h>\n#include <fcntl.h>\n'+src
start=src.index('static int root_combined_fixture(');end=src.index('\nint wmain(',start)
body=src[start:end]
body=once(body,' size_t i,attached=0,closed_count=0;char document[4096],id[49],sha[65];int length;',
          ' size_t i,attached=0,closed_count=0,predicted=0,snapshot_bytes=0;unsigned iteration;BOOL report_ok=FALSE;char document[4096],id[49],sha[65];int length;')
body=once(body,' C.tail=TRUE;closed=release_all();', ''' C.tail=TRUE;
 for(iteration=0;iteration<8;++iteration){root_report(predicted);if(C.report_used==predicted)break;predicted=C.report_used;}
 report_ok=iteration<8&&!C.report_overflow&&C.report_used<=ROOT_RECEIPT_CAP;
 snapshot_bytes=C.report_used;
 closed=release_all();
 if(_setmode(_fileno(stdout),_O_BINARY)==-1)return 6;''')
body=once(body,' return ok&&closed&&C.live==0?0:5;',
          ' if(!report_ok||fwrite(C.report,1,snapshot_bytes,stdout)!=snapshot_bytes||fflush(stdout))return 6;\n return ok&&closed&&C.live==0?0:5;')
src=src[:start]+body+src[end:]
fresh(r/'g2_formal_provider_root_v3.h',(prior/'g2_formal_provider_root_v3.h').read_bytes())
source=r/'root_combined_report_diagnostic.c';fresh(source,src.encode())
exe=r/'root_combined_report_diagnostic.exe';obj=r/'root_combined_report_diagnostic.obj'
args=[x.replace(str(prior/'root_combined_diagnostic.c'),str(source))
        .replace(str(prior/'root_combined_diagnostic.obj'),str(obj))
        .replace(str(prior/'root_combined_diagnostic.exe'),str(exe)) for x in cfg['args']]
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace'));print(p.stderr.decode(errors='replace'))
