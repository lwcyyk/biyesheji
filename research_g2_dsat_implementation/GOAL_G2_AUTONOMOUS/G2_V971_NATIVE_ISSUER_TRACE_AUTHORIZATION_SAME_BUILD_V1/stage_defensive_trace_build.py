"""Build the defensive issuer trace gate and its coherently bound role set."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE = ROOT / "G2_V890_NATIVE_ISSUER_BOUNDARY_SAME_BUILD_V1"
PRIOR_SHA = "813ac7176cd91771c06caa228b44aaace9ee531935b6a84a8ca000ba52eb03f7"


def verify(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"V971_PIN_CHANGED: {path}")
    return raw


def replace(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError(f"V971_SOURCE_LOCATOR: {old!r}")
    return raw.replace(old, new, 1)


def reference(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def create(path, raw):
    with path.open("xb") as output:
        output.write(raw)


def main():
    prior_path = BASE / "native_same_build.actual.json"
    prior = json.loads(verify(prior_path, PRIOR_SHA))
    writer = prior["builds"]["issuer"]["source"]
    original = verify(Path(writer["path"]), writer["sha256"])
    declaration = b"""static BOOL issuer_trace_export_allowed(BOOL handles_closed, BOOL trace_authorized,
                                        HANDLE directory_original, PSECURITY_DESCRIPTOR private_descriptor)
{
    return handles_closed && trace_authorized && directory_original && private_descriptor;
}

"""
    candidate = replace(original, b"int wmain(int argc,wchar_t **argv)", declaration + b"int wmain(int argc,wchar_t **argv)")
    candidate = replace(candidate, b"    Json view;G2BirthNotice notice={0};",
                         b"    BOOL trace_authorized=FALSE;\n    Json view;G2BirthNotice notice={0};")
    candidate = replace(candidate,
        b"""       !CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(
           G2_ISSUER_PRIVATE_PIPES,1,&C.create_sd,NULL)) || !issuer_prepare_carriers())goto finish;""",
        b"""       !CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(
           G2_ISSUER_PRIVATE_PIPES,1,&C.create_sd,NULL)))goto finish;
    trace_authorized=TRUE;
    if(!issuer_prepare_carriers())goto finish;""")
    candidate = replace(candidate, b"    if(closed && input_directory[0]) {",
                         b"    if(issuer_trace_export_allowed(closed,trace_authorized,control_directory_guard,C.create_sd)) {")
    candidate = replace(candidate, b"(control_directory_guard && !trace_exported)", b"(trace_authorized && !trace_exported)")
    source_path = HERE / "live_issuer.trace_gate_candidate.c"
    create(source_path, candidate)
    source_ref = reference(source_path, candidate)

    helper_path = ROOT / "G2_V590_NATIVE_P14_REBIND_BUILD_V1" / "build_chain.py"
    helper_raw = verify(helper_path, "14700854539b863aa7b890cc101cafe1df826c3b3ca060c7761c9edc61848f0d")
    helper = {"__name__": "_v971_v590", "__file__": str(helper_path)}
    exec(compile(helper_raw, str(helper_path), "exec"), helper)
    test_source = HERE / "CONTROL" / "trace_gate_control.c"
    test_source.parent.mkdir()
    test_body = b"""#include <stdio.h>
typedef int BOOL;
typedef void *HANDLE;
typedef void *PSECURITY_DESCRIPTOR;

""" + declaration + br"""int main(void)
{
    int allowed=0, dummy=0;
    for(int flags=0; flags<16; ++flags) {
        BOOL result=issuer_trace_export_allowed((flags&1)!=0,(flags&2)!=0,
            (flags&4)? &dummy : NULL,(flags&8)? &dummy : NULL);
        if ((result!=0)!=(flags==15)) return 2;
        allowed += result!=0;
    }
    printf("{\"cases\":16,\"allowed\":%d,\"filesystem_operations\":0}\n",allowed);
    return allowed==1 ? 0 : 3;
}
"""
    create(test_source, test_body)
    helper.update(NEW_NAMES={"control": "trace_gate_control.exe"},
                  SOURCE_DIRS={"control": Path(writer["path"]).parent},
                  BUILD_FILES={"control": "build.actual.json"})
    unit = helper["build"]("control", test_source)
    done = subprocess.run([unit["binary"]["path"]], cwd=test_source.parent, capture_output=True, timeout=15, check=False)
    create(test_source.parent / "control.stdout.raw", done.stdout)
    create(test_source.parent / "control.stderr.raw", done.stderr)
    if done.returncode or done.stderr or json.loads(done.stdout) != {"cases": 16, "allowed": 1, "filesystem_operations": 0}:
        raise ValueError("V971_TRACE_GATE_CONTROL")

    recipe = BASE / "build_same_native_revision.py"
    builder = verify(recipe, "abb45092cad860a323cf4f816de000996a3b6a11281144d432f64d19f2cfcfd4")
    builder = replace(builder, b'V688 = ROOT / "G2_V688_NATIVE_WITNESS_SAME_BUILD_V1"',
                      b'V688 = ROOT / "G2_V890_NATIVE_ISSUER_BOUNDARY_SAME_BUILD_V1"')
    builder = replace(builder, b'V688 / "build_chain.actual.json"', b'V688 / "native_same_build.actual.json"')
    builder = replace(builder, b"c4e7c26189e72a5194b293efb9d6d67b88a05d1b6f1133a3bd964cc2faa3b036", PRIOR_SHA.encode())
    first = builder.index(b"    bounds_path")
    last = builder.index(b"    helper_path", first)
    bound_inputs = b"    bounds = {'candidate': " + repr(source_ref).encode("utf-8") + b"}\n    issuer_source = pinned(bounds['candidate'])\n\n"
    builder = builder[:first] + bound_inputs + builder[last:]
    builder = replace(builder, b'name.replace("v688", "v890")', b'name.replace("v890", "v971")')
    builder = replace(builder, b'previous["isolated_sources"]', b'previous["staged_sources"]')
    builder = replace(builder, b'previous["compiled_paths_and_digest_pins"]', b'previous["compiled_role_path_and_digest_pins"]')
    builder = replace(builder, b'"V866_local_candidate": bounds["candidate"]', b'"trace_gate_source": bounds["candidate"]')
    builder = replace(builder, b"g2-v890-native-issuer-boundary-coherent-build/1", b"g2-v971-native-issuer-trace-auth-coherent-build/1")
    build_script = HERE / "build_trace_gate_same_revision.py"
    create(build_script, builder)
    build = {"__name__": "_v971_pinned_same_build", "__file__": str(build_script)}
    exec(compile(builder, str(build_script), "exec"), build)
    build["main"]()
    result = {
        "schema": "g2-v971-trace-gate-control/1", "state": "TRACE_EXPORT_AUTHORIZATION_CANDIDATE_AND_FOUR_ROLE_BUILD_PASS",
        "source_before": writer, "source_after": source_ref, "control_build": unit,
        "control": json.loads(done.stdout), "same_build": reference(HERE / "native_same_build.actual.json",
                                                                   (HERE / "native_same_build.actual.json").read_bytes()),
        "protected_publications": 0, "native_role_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
        "formal_dispatch_allowed": False,
    }
    create(HERE / "trace_gate_controls.actual.json", (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode())
    print(result["state"])


if __name__ == "__main__":
    main()
