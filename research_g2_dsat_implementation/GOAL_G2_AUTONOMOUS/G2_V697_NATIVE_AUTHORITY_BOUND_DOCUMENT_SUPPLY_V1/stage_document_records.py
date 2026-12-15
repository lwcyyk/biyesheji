"""Reuse the protected intake and apply it before authority document delivery."""

import ast
from hashlib import sha256
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
INTAKE=BASE/"G2_V644_NATIVE_BOUND_DOCUMENT_INTAKE_V1"/"protected_document_intake.py"
DRIVER=BASE/"G2_V688_NATIVE_WITNESS_SAME_BUILD_V1"/"observer_driver.positive_v688.py"


PROVIDER=r'''

class IndependentDocumentRecords:
    """Expose only already issued protected originals to V647's reference server."""

    def __init__(self, authority_session, directory_reference, offer, witness_for_commit,
                 issuer_birth, entry_birth, observer_birth):
        self.context = authority_session
        self.intake = ProtectedDocumentIntake(authority_session, None, directory_reference)
        self.offer = offer
        self.witness_for_commit = witness_for_commit
        self.issuer_birth = issuer_birth.copy()
        self.entry_birth = entry_birth.copy()
        self.observer_birth = observer_birth.copy()
        self.phase = "manifest"
        self.manifest = None
        self.commit = None
        self.observed = None

    def advance(self, expected, deadline):
        require(self.phase == expected, "AUTHORITY_RECORD_ORDER")
        self.phase = "spent"
        self.intake.require_time(deadline)

    def read_offered(self, leaf, width, deadline):
        offered = self.offer(leaf, deadline)
        require(type(offered) is dict, "AUTHORITY_RECORD_ISSUED_REFERENCE_REQUIRED")
        return self.intake.read_file(offered, leaf, width, deadline)

    def manifest_ref(self, deadline):
        self.advance("manifest", deadline)
        self.intake.pin_directory()
        reference, manifest = self.read_offered("manifest.json", 32768, deadline)
        check_manifest(manifest, self)
        self.manifest = reference
        self.phase = "commit"
        return reference.copy()

    @property
    def directory(self):
        return self.context.directory

    def commit_refs(self, manifest_ref, birth_ref, deadline):
        self.advance("commit", deadline)
        require(manifest_ref == self.manifest and type(birth_ref) is dict, "AUTHORITY_RECORD_MANIFEST_JOIN")
        birth, birth_body = self.intake.read_file(birth_ref, "issuer_birth_receipt.json", 8192, deadline)
        require(birth_body.get("schema") == "g2-independent-issuer-birth/1"
                and birth_body.get("manifest_sha256") == self.manifest["sha256"]
                and same_birth(birth_body, self.issuer_birth, "issuer_pid", "issuer_created")
                and same_birth(birth_body, self.entry_birth, "entry_pid", "entry_created")
                and same_birth(birth_body, self.observer_birth, "observer_pid", "observer_created"),
                "AUTHORITY_RECORD_ORIGINAL_BIRTH_JOIN")
        plan, plan_body = self.read_offered("execution_plan.json", 32768, deadline)
        check_plan(plan_body, self, self.manifest, birth)
        commit, commit_body = self.read_offered("issuer_commit.json", 8192, deadline)
        check_commit(commit_body, self, plan)
        self.commit = commit
        self.phase = "witness"
        return plan.copy(), commit.copy()

    def observed_commit(self, deadline):
        self.advance("witness", deadline)
        witness = self.witness_for_commit(self.commit.copy(), deadline)
        event = witness.observed_commit(deadline)
        require(type(event) is dict and set(event) == {"event", "commit_sha256", "challenge", "entry_resumes"}
                and event["event"] == "COMMIT_OBSERVED" and event["commit_sha256"] == self.commit["sha256"]
                and hex_field(event["challenge"], 64) and type(event["entry_resumes"]) is int
                and event["entry_resumes"] == 0, "AUTHORITY_RECORD_NATIVE_WITNESS_JOIN")
        self.observed = event.copy()
        self.phase = "decision"
        return event.copy()

    def start_decision(self, observed, deadline):
        self.advance("decision", deadline)
        require(observed == self.observed, "AUTHORITY_RECORD_OBSERVATION_MISMATCH")
        decision, body = self.read_offered("independent_start_approval.json", 8192, deadline)
        require(body.get("schema") == "g2-live-issuer-independent-start/1" and body.get("decision") == "APPROVE"
                and body.get("post_commit_challenge") == self.observed["challenge"]
                and body.get("commit_sha256") == self.observed["commit_sha256"]
                and same_birth(body, self.issuer_birth, "issuer_pid", "issuer_created")
                and same_birth(body, self.entry_birth, "entry_pid", "entry_created")
                and same_birth(body, self.observer_birth, "observer_pid", "observer_created"),
                "AUTHORITY_RECORD_INDEPENDENT_DECISION_BOUND")
        return decision.copy(), body.copy()
'''


def exact(path,digest):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError("FORMAL_SOURCE_CHANGED:"+path.name)
    return raw.decode()


def main():
    intake=exact(INTAKE,"80dbfb2ce76c9ffc0d1d7070bde109c2ae287202b68012f339c9f7d569efc090")
    driver=exact(DRIVER,"76171b0d69678dfe98cae0cfad202e874623a2fa77d46c09f090d191290d6d9a")
    decls=ast.parse(intake)
    parts=["from hashlib import sha256\nimport json\nfrom pathlib import Path"]
    names={"require","hex_field","unique_members"}
    parts += [ast.get_source_segment(intake,node) for node in decls.body
              if isinstance(node,ast.FunctionDef) and node.name in names]
    read_class=next(node for node in decls.body if isinstance(node,ast.ClassDef) and node.name=="ProtectedDocumentIntake")
    read_methods={"__init__","require_time","inspect_access","pin_directory","file_reference","read_file"}
    chosen=[(node.name,ast.get_source_segment(intake,node)) for node in read_class.body
            if isinstance(node,ast.FunctionDef) and node.name in read_methods]
    assert {name for name,_ in chosen}==read_methods
    parts+=["class ProtectedDocumentIntake:\n"+"\n\n".join("    "+text for _,text in chosen)]
    functions={"same_reference","same_birth","check_manifest","check_plan","check_commit"}
    found=set()
    for node in ast.parse(driver).body:
        if isinstance(node,ast.FunctionDef) and node.name in functions:
            parts.append(ast.get_source_segment(driver,node))
            found.add(node.name)
        if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="QUALIFICATION_FIELDS" for t in node.targets):
            parts.append(ast.get_source_segment(driver,node))
            found.add("QUALIFICATION_FIELDS")
    assert found==functions|{"QUALIFICATION_FIELDS"}
    output=("\n\n\n".join(parts)+PROVIDER+"\n").encode()
    compile(output,"authority_document_records_v697.py","exec")
    with (HERE/"authority_document_records_v697.py").open("xb") as stream:
        assert stream.write(output)==len(output)
    print(len(output),sha256(output).hexdigest())


if __name__=="__main__":
    main()
