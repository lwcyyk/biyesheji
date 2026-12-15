from pathlib import Path
import hashlib
import json
import os
import subprocess

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROOT = BASE / 'G2_ENTRY_ROOT_S_BINDING_REBUILD_V1' / 'root' / 'root_v30_candidate.c'
OLD_FIXTURE = BASE / 'G2_ROOT25_REPORT_WIDTH_COMPONENT_V1.c'
BUILD = BASE / 'G2_ROOT25_REPORT_WIDTH_BUILD_V1' / 'build.json'
PROVIDER = BASE / 'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1'


def fresh(path, data):
    with path.open('xb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def replace_once(text, before, after):
    assert text.count(before) == 1, (before, text.count(before))
    return text.replace(before, after, 1)


def sha(data):
    return hashlib.sha256(data).hexdigest()


source = ROOT.read_text(encoding='utf-8')
assert sha(ROOT.read_bytes()) == 'ca74ded29033f3ef4084402fca12393c8dcf9dd5916837a8ca72fbe116a1c8d8'
source = replace_once(source, '#define ROOT_RECEIPT_CAP 107520U', '''#define ROOT_RECEIPT_CAP 107520U
/* Diagnostic report adapter only; this fixture does not adopt parent grants. */
_Static_assert(O_LAST + 110 > ROOT_STOP && O_LAST + 115 <= UINT16_MAX,
               "parent-operation-index-out-of-range");
static unsigned parent_report_op(size_t index) {
    return index <= ROOT_STOP ? (unsigned)index : (unsigned)(O_LAST + 109 + index - ROOT_STOP);
}''')
source = replace_once(source, '    if(op==ROOT_STOP)return "TerminateProcess";', '''    if(op==ROOT_STOP)return "TerminateProcess";
    if(op>=O_LAST+110 && op<=O_LAST+115) {
        static const char *const parent_names[]={"ParentSection","ParentImageView","ParentDataView",
            "ParentQuery","ParentBackingCheck","ParentUnmap"};
        return parent_names[op-(O_LAST+110)];
    }''')
source = replace_once(source, 'for(i=1;i<=ROOT_STOP;i++){ZeroMemory(sums,sizeof(sums));',
                      'for(i=1;i<=ROOT_STOP+6;i++){unsigned report_op=parent_report_op(i);ZeroMemory(sums,sizeof(sums));')
source = replace_once(source, 'if(t->op==i){sums[phase][0]++;', 'if(t->op==report_op){sums[phase][0]++;')
source = replace_once(source, 'string_json(root_api((unsigned)i));', 'string_json(root_api(report_op));')
candidate = HERE / 'root_report_diagnostic.c'
fresh(candidate, source.encode())

fixture = OLD_FIXTURE.read_text(encoding='utf-8')
fixture = replace_once(fixture, '#include "g2_native_outer_entry_v25.c"', '#include "root_report_diagnostic.c"')
fixture = replace_once(fixture, 'slots = 2 * (uint64_t)ROOT_STOP;', 'slots = 2 * (uint64_t)(ROOT_STOP + 6);')
fixture = replace_once(fixture, 'op <= ROOT_STOP; ++op', 'op <= ROOT_STOP + 6; ++op')
fixture = replace_once(fixture, 'const char *api = root_api(op);', 'const char *api = root_api(parent_report_op(op));')
fixture = replace_once(fixture, '(unsigned)ROOT_STOP,', '(unsigned)(ROOT_STOP + 6),')
needle = 'int main(void)\n{'
probe = '''static BOOL check_parent_rows(void)
{
    static const char *const names[]={"ParentSection","ParentImageView","ParentDataView",
        "ParentQuery","ParentBackingCheck","ParentUnmap"};
    unsigned i;
    char expected[180];
    ZeroMemory(&C,sizeof(C));
    C.trace_count=6;
    for(i=0;i<6;i++) {
        C.trace[i].op=(uint16_t)(O_LAST+110+i);
        C.trace[i].stage=2;
        C.trace[i].returned=i==4?0:1;
        if(i==3) C.trace[i].read=48;
    }
    root_report(0);
    if(C.report_overflow) return FALSE;
    for(i=0;i<6;i++) {
        if(sprintf_s(expected,sizeof(expected),
           "{\\\"api\\\":\\\"%s\\\",\\\"work\\\":[1,%u,0,0,%u],\\\"tail\\\":[0,0,0,0,0]}",
           names[i],i==3?48:0,i==4?1:0)<0 || !strstr(C.report,expected)) return FALSE;
    }
    if(sprintf_s(expected,sizeof(expected),"[%u,0,2,\\\"0\\\",0,",(unsigned)(O_LAST+114))<0 ||
       !strstr(C.report,expected)) return FALSE;
    puts("{\\\"parent_rows\\\":\\\"PASS\\\",\\\"parent_operations\\\":6,\\\"ntstatus_zero_shaped\\\":true}");
    return TRUE;
}

int main(void)
{'''
fixture = replace_once(fixture, needle, probe)
fixture = replace_once(fixture, 'return check_report_width(3, TRUE) ? 0 : 2;',
                       'return check_report_width(3, TRUE) && check_parent_rows() ? 0 : 2;')
fixture_path = HERE / 'report_fixture.c'
fresh(fixture_path, fixture.encode())

old = json.loads(BUILD.read_text(encoding='utf-8'))
compiler = Path(old['compiler'])
exe, obj = HERE / 'report_fixture.exe', HERE / 'report_fixture.obj'
args = old['arguments']
args = [a.replace(str(OLD_FIXTURE), str(fixture_path))
        .replace(str(BASE / 'G2_ROOT25_REPORT_WIDTH_BUILD_V1' / 'g2_root25_report_width_component.obj'), str(obj))
        .replace(str(BASE / 'G2_ROOT25_REPORT_WIDTH_BUILD_V1' / 'g2_root25_report_width_component.exe'), str(exe))
        for a in args]
args.insert(args.index('/I' + str(Path('D:/毕业设计/auth-lifecycle/native'))), '/I' + str(PROVIDER))
env = os.environ.copy()
env['PATH'] = str(compiler.parent) + os.pathsep + env['PATH']
p = subprocess.run([str(compiler)] + args, cwd=HERE, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
fresh(HERE / 'compiler.stdout.raw', p.stdout)
fresh(HERE / 'compiler.stderr.raw', p.stderr)
result = {'compiler_exit': p.returncode, 'args': args,
          'root_source_sha256': sha(ROOT.read_bytes()), 'diagnostic_sha256': sha(candidate.read_bytes()),
          'fixture_sha256': sha(fixture_path.read_bytes()), 'formal_Native_starts': 0}
if p.returncode == 0:
    result['exe_sha256'] = sha(exe.read_bytes())
    t = subprocess.run([str(exe)], cwd=HERE, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    fresh(HERE / 'stdout.raw', t.stdout)
    fresh(HERE / 'stderr.raw', t.stderr)
    result.update({'component_exit': t.returncode, 'stdout_sha256': sha(t.stdout), 'stderr_sha256': sha(t.stderr),
                   'rows': [json.loads(line) for line in t.stdout.splitlines()]})
fresh(HERE / 'result.json', (json.dumps(result, indent=2) + '\n').encode())
print(json.dumps(result))
