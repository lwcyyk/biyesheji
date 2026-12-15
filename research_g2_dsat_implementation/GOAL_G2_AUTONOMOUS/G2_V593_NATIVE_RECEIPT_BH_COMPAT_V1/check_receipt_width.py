"""Verify the current compiled receipt bounds and price their B–H reservation."""
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V590 = BASE / 'G2_V590_NATIVE_P14_REBIND_BUILD_V1'
ENTRY_FALLBACK = BASE / 'G2_ENTRY_PROVIDER_MOVE_ROOT_REBIND_CANDIDATE_V1'
NATIVE = BASE.parent.parent / 'auth-lifecycle' / 'native'


def need(condition, label):
    if not condition:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def checked(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as handle:
        read = handle.read(reference['bytes'] + 1)
    need(ref(path, read) == reference, f'CHANGED_REFERENCE:{path.name}')
    return read


def fixed(path, size, digest):
    return {'path': str(path), 'bytes': size, 'sha256': digest}


def between(text, first, last):
    begin = text.index(first)
    return text[begin:text.index(last, begin)]


def new_bytes(path, raw):
    with path.open('xb') as out:
        out.write(raw)


def header_cap(text, name):
    pattern = rf'^#define\s+{name}\s+(\d+)[UuLl]*\s*$'
    matches = re.findall(pattern, text, re.MULTILINE)
    need(len(matches) == 1, f'HEADER_CAP:{name}')
    return int(matches[0])


def build_fixture(entry_build, root_cap, report_cap, length_predicate, capture_functions):
    harness = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef int BOOL;
typedef unsigned long DWORD;
typedef struct { int links; int64_t bytes; } Identity;
typedef struct { const char *name; const char *body; size_t length; } G2ReceiptField;
#define TRUE 1
#define FALSE 0
#define ROOT_CAP @ROOT@
#define REPORT_CAP @REPORT@
static int hx(unsigned char c) {
    if(c>='0' && c<='9') return c-'0';
    if(c>='a' && c<='f') return c-'a'+10;
    if(c>='A' && c<='F') return c-'A'+10;
    return -1;
}
'''.replace('@ROOT@', str(root_cap)).replace('@REPORT@', str(report_cap))
    harness += length_predicate + capture_functions + r'''
static int run_case(const char *name, size_t bytes, int links, DWORD cap, BOOL malformed, BOOL expected) {
    static const char begin[]="{\"trace_guard\":{\"limit\":704},\"ROOT_image_capture_failure\":null,"
                              "\"native_backing_returns\":{\"rows\":[]},\"fixture_padding\":\"";
    static const char end[]="\"}\n";
    Identity id={links,(int64_t)bytes};
    G2ReceiptField fields[]={{"trace_guard",NULL,0},{"ROOT_image_capture_failure",NULL,0},
                              {"native_backing_returns",NULL,0}};
    BOOL length_ok=g2_keeper_receipt_length_valid(&id,cap);
    BOOL parsed=FALSE;
    if(length_ok){
        size_t front=sizeof(begin)-1, back=sizeof(end)-1;
        char *body;
        if(bytes<front+back) return 1;
        body=malloc(bytes);
        if(!body) return 1;
        memcpy(body,begin,front);
        memset(body+front,'x',bytes-front-back);
        memcpy(body+bytes-back,end,back);
        if(malformed) body[bytes-2]=']';
        parsed=g2_receipt_capture(body,bytes,fields,sizeof(fields)/sizeof(fields[0]));
        if(parsed && (!fields[0].length || fields[1].length!=4 || !fields[2].length)) parsed=FALSE;
        free(body);
    }
    printf("{\"case\":\"%s\",\"width\":%zu,\"length_ok\":%d,\"envelope_ok\":%d}\n",
           name,bytes,length_ok,parsed);
    return parsed!=expected;
}
int main(void) {
    int failures=0;
    failures+=run_case("old_width_plus_one",107521,1,ROOT_CAP,FALSE,TRUE);
    failures+=run_case("current_root_source_upper",128513,1,ROOT_CAP,FALSE,TRUE);
    failures+=run_case("root_cap_exact",ROOT_CAP,1,ROOT_CAP,FALSE,TRUE);
    failures+=run_case("root_cap_plus_one",ROOT_CAP+1,1,ROOT_CAP,FALSE,FALSE);
    failures+=run_case("root_width_two_links",128513,2,ROOT_CAP,FALSE,FALSE);
    failures+=run_case("root_malformed_at_valid_width",128513,1,ROOT_CAP,TRUE,FALSE);
    failures+=run_case("S_cap_exact",REPORT_CAP-1,1,REPORT_CAP-1,FALSE,TRUE);
    failures+=run_case("S_cap_plus_one",REPORT_CAP,1,REPORT_CAP-1,FALSE,FALSE);
    return failures ? 1 : 0;
}
'''
    source = HERE / 'receipt_width_fixture.c'
    binary = HERE / 'receipt_width_fixture.exe'
    obj = HERE / 'receipt_width_fixture.obj'
    new_bytes(source, harness.encode('ascii'))
    old_args = entry_build['args']
    includes = [arg for arg in old_args if arg.startswith('/IC:\\Program Files')]
    libs = [arg for arg in old_args if arg.startswith('/LIBPATH:')]
    compile_cmd = [old_args[0], '/nologo', '/TC', '/std:c11', '/MT', '/W4', '/WX', *includes,
                   '/Fo' + str(obj), str(source), '/link', '/OUT:' + str(binary), *libs]
    compiled = subprocess.run(compile_cmd, cwd=HERE, capture_output=True, timeout=20, check=False)
    new_bytes(HERE / 'fixture.compiler.stdout.raw', compiled.stdout)
    new_bytes(HERE / 'fixture.compiler.stderr.raw', compiled.stderr)
    need(compiled.returncode == 0, 'RECEIPT_FIXTURE_BUILD')
    run = subprocess.run([str(binary)], cwd=HERE, capture_output=True, timeout=10, check=False)
    new_bytes(HERE / 'fixture.stdout.raw', run.stdout)
    new_bytes(HERE / 'fixture.stderr.raw', run.stderr)
    need(run.returncode == 0 and not run.stderr, 'RECEIPT_FIXTURE_EXIT')
    return [json.loads(line) for line in run.stdout.splitlines()], ref(binary, binary.read_bytes())


def main():
    build_ref = fixed(V590 / 'build_chain.actual.json', 42858,
                      'efd32f5aee20c4d07d4e5b12e553ad37e0b7ea6456d5795e8e3acc0245aed121')
    builds = json.loads(checked(build_ref))['builds']
    entry_deps = checked(builds['Entry']['stdout']).decode('utf-8', errors='strict').casefold()
    root_deps = checked(builds['ROOT']['stdout']).decode('utf-8', errors='strict').casefold()
    keeper_ref = fixed(ENTRY_FALLBACK / 'g2_native_keeper_claimed_receipts_v1.h', 3404,
                       'ea8a350e618854613bcfbe2280b32db0ce97dabd7403924c8cedd29262801e0c')
    root_width_ref = fixed(V590 / 'CANDIDATE/ROOT/g2_root_receipt_budget_v1.h', 115,
                           '1eb34dcc84b857b5972817a2fbdefd118562bb8157a37bad778166a9803cc8d0')
    receiver_width = ENTRY_FALLBACK / 'g2_root_receipt_budget_v1.h'
    root_width = checked(root_width_ref)
    ensure = (str(receiver_width).casefold() in entry_deps and keeper_ref['path'].casefold() in entry_deps and
              root_width_ref['path'].casefold() in root_deps and receiver_width.read_bytes() == root_width)
    need(ensure, 'ACTUAL_COMPILER_DEPENDENCY_OR_SHARED_WIDTH_CHANGED')
    legacy = NATIVE / 'g2_native_keeper_claimed_receipts_v1.h'
    need(str(legacy).casefold() not in entry_deps and '107520u' in legacy.read_text(encoding='utf-8'),
         'LEGACY_KEEPER_MUST_NOT_BE_THE_COMPILED_INCLUDE')
    keeper = checked(keeper_ref).decode('utf-8')
    need('index == 0 ? G2_ROOT_RECEIPT_CAP : REPORT_CAP - 1' in keeper, 'ACTUAL_KEEPER_CAP_RULE')
    root_cap = header_cap(root_width.decode('ascii'), 'G2_ROOT_RECEIPT_CAP')
    parser_ref = fixed(NATIVE / 'g2_native_keeper_receipts_v1.h', 14298,
                       '9f90070f50b0fbda1b4e5d339a519857af702d82216f2617f826b854f2227c30')
    need(parser_ref['path'].casefold() in entry_deps, 'ACTUAL_RECEIPT_ENVELOPE_INCLUDE')
    parser = checked(parser_ref).decode('utf-8')
    wide_parser = between(parser, 'static const char *g2_receipt_space', 'static BOOL g2_receipt_text')
    length_fn = between(keeper, 'static BOOL g2_keeper_receipt_length_valid', '/* Successful reports')
    core = V590 / 'CANDIDATE/Entry/g2_native_supervisor_v29.c'
    need(str(core).casefold() in entry_deps, 'ACTUAL_ENTRY_CORE_INCLUDE')
    core_text = core.read_text(encoding='utf-8')
    report_cap = header_cap(core_text, 'REPORT_CAP')
    doc_cap = header_cap(core_text, 'DOC_CAP')
    need(root_cap == 131072 and report_cap == 262144 and doc_cap == 65536, 'COMPILED_BUFFER_BOUNDARIES')
    fixture, fixture_ref = build_fixture(builds['Entry'], root_cap, report_cap, length_fn, wide_parser)

    root_proof_ref = fixed(BASE / 'G2_V578_ROOT_RECEIPT_SERIALIZER_PROOF_V1/bound.actual.json', 2994,
                           'c3a7f30242ca55b497c0d9271e95a4bacfa60276d6994a5b5579b3f23be7f3a4')
    root_width_case = json.loads(checked(root_proof_ref))
    root_upper = root_width_case['current_body_upper']
    root_c = V590 / 'CANDIDATE/ROOT/root_candidate.c'
    p = BASE / 'G2_V572_ROOT_S_ISSUER_BINDING_V1/ROOT/root_candidate.c'
    need(p.read_bytes().replace(b'g2_native_entry_authority_v572.exe', b'g2_native_entry_authority_v590.exe') ==
         root_c.read_bytes(), 'ROOT_PRODUCTION_FORMATTER_NO_SOURCE_BODY_DELTA')
    s_c = V590 / 'CANDIDATE/S/supervisor_candidate.c'
    need(header_cap(s_c.read_text(encoding='utf-8'), 'REPORT_CAP') == report_cap, 'S_PRODUCER_RECEIVER_CAP')

    decision = BASE.parent / '2026-11-18_r61' / 'R61_CC01_DECISION_RECORD.json'
    decision_ref = fixed(decision, 8792, '073acf19fef7ea98ae655cb0ff191597bdeddb13fce8c3bafda92b22eefe9824')
    r61 = json.loads(checked(decision_ref))
    need(r61['CC01_PRINCIPLE_OR_CONTRACT_APPROVED'] is True, 'R61_CONTRACT_DECISION')
    approved_profile = json.loads(r61['review_object']['CC01_verbatim'])['profile']
    a = approved_profile['proposed_A_package_envelope']
    bh = approved_profile['other_Producer_reserve_proposal']
    need(a == 655360 and bh == 1441792 and a + bh == 2097152, 'R61_A_AND_BH_PACKAGE')
    s_body_upper = report_cap - 1
    claims = []
    for size in (root_upper, s_body_upper):
        claim = {'schema': 'g2-deferred-receipt-readback/1', 'manifest_sha256': '0'*64, 'file_id': '0'*48,
                 'bytes': size, 'body_sha256': '0'*64}
        claims.append(len((json.dumps(claim, separators=(',', ':')) + '\n').encode('ascii')))
    expense = root_upper + s_body_upper + sum(claims)
    need(claims == [286, 286] and expense == 391228, 'RECEIPT_NAMED_R7_RESERVATION')
    report = {'schema': 'g2-v593-BH-compiled-receipt-width/1',
              'state': 'COMPILED_ROOT_KEEPER_WIDTH_COMPATIBILITY_AND_PARTIAL_BH_RESERVATION',
              'evidence': {'V590_build': build_ref, 'V578_root_width': root_proof_ref, 'R61_decision': decision_ref,
                           'actual_Entry_keeper_include': keeper_ref, 'ROOT_width': root_width_ref,
                           'Entry_width': ref(receiver_width, root_width), 'actual_envelope_parser_include': parser_ref},
              'root_producer_and_receiver_cap': root_cap, 'root_static_body_upper': root_upper,
              'root_width_margin': root_cap - root_upper, 'S_producer_and_receiver_body_upper': s_body_upper,
              'small_field_parser_byte_cap_exclusive': doc_cap, 'whole_receipt_scan_cap_exclusive': report_cap,
              'fixture': fixture_ref, 'actual_ordinary_size_fixture_starts': 1, 'fixture_cases': fixture,
              'reservation': {'A_package': a, 'B_H_original_reservation_target': bh, 'root_body': root_upper,
                              'S_body': s_body_upper, 'success_sidecars': claims,
                              'root_and_S_receipt_retained_upper': expense, 'unallocated_after_these_only': bh - expense,
                              'scope': 'two named successful receipt bodies and sidecars; not a bound on all B–H producers'},
              'inactive_legacy_receiver_limit': 107520, 'actual_legacy_receiver_compiled': False,
              'full_B_H': 'OPEN', 'formal_approved_R7': None, 'bound_claims_signed': 0,
              'formal_native_starts': 0, 'formal_native_remaining': 1, 'protected_writes': 0,
              'scope': 'source-bound length and full-body field scanner only; no issuer, receipt authenticity, or collected source-role execution'}
    new_bytes(HERE / 'receipt_width_and_BH.actual.json', (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))
    print(json.dumps({'state': report['state'], 'fixture_cases': len(fixture), 'named_receipt_R7': expense,
                      'B_H_room_after_these_only': bh-expense, 'formal_native_starts': 0}))


if __name__ == '__main__':
    main()
