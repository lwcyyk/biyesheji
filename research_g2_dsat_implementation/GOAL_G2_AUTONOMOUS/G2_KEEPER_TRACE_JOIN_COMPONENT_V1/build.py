from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
old=base/'G2_NATIVE_KEEPER_RECEIPT_COMPONENT_V1.c'
candidate=base/'G2_ROOT_KEEPER_RECEIPT_CONTRACT_CANDIDATE_V1'
cfg=json.loads((candidate/'builds.json').read_bytes())['entry'][0]


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


s=old.read_text(encoding='utf8')
s=once(s,'''#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v26.c"
#undef wmain
#include "g2_native_keeper_receipts_v1.h"''','#include "entry_contract_candidate.c"')
oldblock='''    if (fault == 7) {
        appendf("],\\\"ignored\\\":[0,]}");
    } else {
        appendf("],\\\"ignored\\\":\\\"");'''
newblock=r'''    appendf("]");
    if(root){
        appendf(",\"trace_guard\":{\"limit\":704,\"backing_limit\":18,\"backing_count\":2,"
                "\"refused\":%s,\"first_op\":0,\"phase\":0,\"reason\":0,\"count\":0,\"overflow\":false},"
                "\"ROOT_image_capture_failure\":%s,\"native_backing_returns\":{\"source_op\":68,\"parent_op\":179,"
                "\"rows\":[[68,0,2,\"0\",0,\"1\",\"2\",\"0\",0],[179,0,%u,\"0\",0,\"3\",\"4\",\"0\",%u]]}",
                fault==11?"true":"false",fault==12?"{}":"null",fault==15?1U:2U,fault==13?3221225684U:0U);
        if(fault==14)appendf(",\"trace_guard\":{}");
    }
    if (fault == 7) {
        appendf(",\"ignored\":[0,]}");
    } else {
        appendf(",\"ignored\":\"");'''
newblock=newblock.replace('\\\\\\"','\\"')
s=once(s,oldblock,newblock)
s=once(s,'''        if (!make_wire(root, 0) ||
            !g2_keeper_parse_role_receipt''','''        if (!make_wire(root, 0) ||
            (root && !g2_validate_root_trace_receipt(C.report,C.report_used)) ||
            !g2_keeper_parse_role_receipt''')
s=once(s,'for (fault = 1; fault <= 10; ++fault)', 'for (fault = 1; fault <= (role==0?15U:10U); ++fault)')
s=once(s,'''            if (!make_wire(role == 0, fault) ||
                g2_keeper_parse_role_receipt(&holder, role == 0, expected_image,
                                             C.report, C.report_used, result))
                return FALSE;''', '''            if (!make_wire(role == 0, fault))return FALSE;
            if (role==0) {
                if(g2_validate_root_trace_receipt(C.report,C.report_used) &&
                   g2_keeper_parse_role_receipt(&holder,TRUE,expected_image,C.report,C.report_used,result))return FALSE;
            } else if(g2_keeper_parse_role_receipt(&holder,FALSE,expected_image,C.report,C.report_used,result))return FALSE;''')
s=once(s,'int wmain(int argc, wchar_t **argv)\n{','int main(void)\n{')
s=once(s,'    (void)argv;\n    if (argc != 1 || !g2_chain_open_meter(0, 12))','    if (!g2_chain_open_meter(0, 12))')
source=r/'keeper_trace_join_fixture.c';fresh(source,s.encode())
exe=r/'keeper_trace_join_fixture.exe';obj=r/'keeper_trace_join_fixture.obj'
args=[x.replace(str(candidate/'entry_contract_candidate.c'),str(source))
        .replace(str(candidate/'diagnostic.obj'),str(obj)).replace(str(candidate/'diagnostic.exe'),str(exe)) for x in cfg['args']]
args.insert(0,'/I'+str(candidate));args.append('/ENTRY:mainCRTStartup')
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace')[-1000:]);print(p.stderr.decode(errors='replace'))
