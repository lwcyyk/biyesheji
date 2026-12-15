"""Stage and build a pinned issuer with a separately metered Commit witness."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V654=BASE/"G2_V654_NATIVE_POSITIVE_CLOCK_SAME_BUILD_V1"
ORIGINAL=V654/"CANDIDATE"
CANDIDATE=HERE/"CANDIDATE"
OLD_ISSUER=ORIGINAL/"issuer"/"live_issuer.c"
HEADER=HERE/"g2_issuer_metered_commit_witness_v684.h"
ROLE_NAME="g2_native_source_issuer_v684.exe"
SOURCE_SHA="f6def7c492ad29cf78f55f888f36261b635a593104bdb87ac8d02ce3a0294e54"


def ref(path,data=None):
    data=path.read_bytes() if data is None else data
    return {"path":str(path),"bytes":len(data),"sha256":sha256(data).hexdigest()}


def read(path):
    return json.loads(path.read_bytes())


def change(source,before,after):
    if source.count(before)!=1:
        raise ValueError("PINNED_ISSUER_REWRITE:"+before.splitlines()[0])
    return source.replace(before,after,1)


def stage_issuer(source):
    source=change(source,"static Pin *issuer_contract_pin;", "static Pin *issuer_contract_pin;\n"
                  "static HANDLE witness_authority_original;\nstatic BOOL issuer_accept_witness_contract(Json *contract);")
    source=change(source,"    return issuer_accept_clock_window(&contract,work_ms,end_ms,tail_ms);",
                  "    return issuer_accept_clock_window(&contract,work_ms,end_ms,tail_ms) &&\n"
                  "           issuer_accept_witness_contract(&contract);")
    source=change(source,"/* Exactly one bounded LF-terminated JSON message per state.",
                  '#include "g2_issuer_metered_commit_witness_v684.h"\n\n'
                  "/* Exactly one bounded LF-terminated JSON message per state.")
    source=change(source,'    committed=TRUE;\n    printf(', '    committed=TRUE;\n'
                  '    if (!issuer_emit_metered_commit_witness(commit_pin->sha, post_commit_hex))\n'
                  '        return FALSE;\n    printf(')
    source=change(source,"uint64_t value=0,pid=0,born=0;", "uint64_t value=0,pid=0,born=0,witness_authority_value=0;")
    source=change(source,'if(argc!=8 || wcscmp(argv[1],L"--control-protected-source-issuer")',
                  'if(argc!=9 || wcscmp(argv[1],L"--control-protected-source-issuer")')
    source=change(source,"       !root_decimal(argv[5],&value) || !value || !safe_path(argv[6]) ||",
                  "       !root_decimal(argv[5],&value) || !value || !safe_path(argv[6]) ||\n"
                  "       !root_decimal(argv[8],&witness_authority_value) ||\n"
                  "       !witness_authority_value || witness_authority_value==value ||")
    source=change(source,'observer_original=hold((HANDLE)(UINT_PTR)value,"issuer_inherited_observer_query_wait");',
                  'observer_original=hold((HANDLE)(UINT_PTR)value,"issuer_inherited_observer_query_wait");\n'
                  '    witness_authority_original=hold((HANDLE)(UINT_PTR)witness_authority_value,\n'
                  '                                    "issuer_witness_authority_original_query_wait");\n'
                  '    commit_witness.authority=witness_authority_original;')
    source=change(source,"sizeof(post_commit_hex)+sizeof(joint_digest));",
                  "sizeof(post_commit_hex)+sizeof(joint_digest)+sizeof(commit_witness));")
    source=change(source,"(sizeof(entry_live)+sizeof(root_live)+sizeof(live_streams)),",
                  "(sizeof(entry_live)+sizeof(root_live)+sizeof(live_streams)+sizeof(commit_witness)),")
    source=change(source,
        r'       "\"committed\":%s,\"post_commit_start_approved\":%s,\"sources_final\":%s,\"closed\":%s,"',
        r'       "\"committed\":%s,\"post_commit_start_approved\":%s,\"sources_final\":%s,\"closed\":%s,"'+"\n"+
        r'       "\"commit_witness_write_issued\":%s,\"commit_witness_write_returned\":%s,\"commit_witness_written\":%lu,"')
    source=change(source,
        '       committed?"true":"false",approved?"true":"false",source_final?"true":"false",closed?"true":"false",',
        '       committed?"true":"false",approved?"true":"false",source_final?"true":"false",closed?"true":"false",\n'
        '       commit_witness.write_issued?"true":"false",commit_witness.write_returned?"true":"false",commit_witness.written,')
    return source


def save(path,body):
    with path.open("xb") as out:
        if out.write(body)!=len(body):
            raise OSError("CANDIDATE_SHORT_WRITE:"+path.name)


def main():
    build=read(V654/"build_chain.actual.json")
    old=build["builds"]["issuer"]
    assert old["source"]["sha256"]==SOURCE_SHA and old["source"]==ref(OLD_ISSUER)
    candidates={}
    for item in build["isolated_sources"]:
        row=item["candidate"]
        path=Path(row["path"])
        relative=path.relative_to(ORIGINAL)
        if path.suffix not in (".c",".h",".inc") or (len(relative.parts)>1 and relative.parts[0]!="issuer"):
            continue
        data=path.read_bytes()
        assert ref(path,data)==row
        candidates[relative]=data
    issuer_path=Path("issuer/live_issuer.c")
    source_path=Path("issuer/source_preparation.c")
    candidates[issuer_path]=stage_issuer(candidates[issuer_path].decode()).encode()
    candidates[source_path]=change(candidates[source_path].decode(),"g2_native_source_issuer_v654.exe",ROLE_NAME).encode()
    candidates[Path("issuer")/HEADER.name]=HEADER.read_bytes()
    if CANDIDATE.exists():
        raise ValueError("CANDIDATE_SLOT_ALREADY_EXISTS")
    (CANDIDATE/"issuer").mkdir(parents=True,exist_ok=False)
    for relative,body in candidates.items():
        save(CANDIDATE/relative,body)
    binary=CANDIDATE/"issuer"/ROLE_NAME
    args=[]
    for arg in old["args"]:
        if arg==str(OLD_ISSUER):
            args.append(str(CANDIDATE/issuer_path))
        elif arg.startswith("/Fo"):
            args.append("/Fo"+str(CANDIDATE/"issuer"/"issuer.obj"))
        elif arg.startswith("/OUT:"):
            args.append("/OUT:"+str(binary))
        else:
            args.append(arg)
    assert str(CANDIDATE/issuer_path) in args and "/W4" in args and "/WX" in args
    proc=subprocess.run(args,cwd=CANDIDATE/"issuer",stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=40)
    save(HERE/"compiler.stdout.raw",proc.stdout)
    save(HERE/"compiler.stderr.raw",proc.stderr)
    output={"schema":"g2-v684-issuer-metered-witness-build/1",
            "state":"COMPILED_POST_COMMIT_METERED_WITNESS_CANDIDATE" if proc.returncode==0 else "BUILD_REFUSED",
            "exit":proc.returncode,"args":args,"V654_issuer_build":ref(ORIGINAL/"issuer"/"build.actual.json"),
            "V654_issuer_source":old["source"],
            "predecessor_emitter":ref(BASE/"G2_V682_NATIVE_COMMIT_WITNESS_EMITTER_V1"/"g2_commit_witness_emitter_v1.h"),
            "source_files":[ref(CANDIDATE/relative,body) for relative,body in candidates.items()],
            "binary":ref(binary) if proc.returncode==0 else None,
            "protected_publications":0,"formal_native_starts":0,"formal_native_remaining":1}
    save(HERE/"issuer_build.actual.json",(json.dumps(output,ensure_ascii=False,indent=2)+"\n").encode())
    if proc.returncode!=0:
        print(proc.stdout.decode(errors="replace"))
        print(proc.stderr.decode(errors="replace"))
    print(json.dumps({"state":output["state"],"exit":proc.returncode,"formal_native_remaining":1}))
    return proc.returncode


if __name__=="__main__":
    raise SystemExit(main())
