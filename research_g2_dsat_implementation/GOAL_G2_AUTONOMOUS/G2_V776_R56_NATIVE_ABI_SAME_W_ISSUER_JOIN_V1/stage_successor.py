"""Freeze the V770 direct-parent reader into a new, closed R56 source set."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
OLD = "G2_R56_DIRECT_SOURCE_V753"
NEW = "G2_R56_DIRECT_SOURCE_V776"


def need(condition, issue):
    if not condition:
        raise RuntimeError(issue)


def digest(raw):
    return sha256(raw).hexdigest()


def exact(path, checksum, cap):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(cap+1)
    need(len(raw)<=cap and digest(raw)==checksum, "V776_INPUT_CHANGED:"+path.name)
    return raw


def specs(raw):
    tree = ast.parse(raw)
    assignment = next(node for node in tree.body if isinstance(node,ast.Assign)
                      and any(isinstance(target,ast.Name) and target.id=="_SPECS" for target in node.targets))
    return ast.literal_eval(assignment.value)


def rebind(files, old):
    guard_root = ROOT / "G2_V775_R56_FIXED_ABI_DIRECT_PARENT_V1"
    files["dual_origin_grant.py"] = exact(
        guard_root / "dual_origin_grant.py","f15ba89a113ef928f8c4fbc4478b7b8b6ec05cb872297f77f43cadc64365b82a",7415)
    files["g2_platform_abi.cp312-win_amd64.pyd"] = exact(
        guard_root / "build/g2_platform_abi.cp312-win_amd64.pyd",
        "6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079",34816)
    expected = digest(old["targeted_validator.py"]).encode("ascii")
    previously = files["trusted_h.py"]
    need(previously.count(expected)==1,"V776_VALIDATOR_LINK")
    files["trusted_h.py"]=previously.replace(expected,digest(files["targeted_validator.py"]).encode("ascii"),1)
    text=files["direct_loader.py"].decode("utf-8")
    table={key:(leaf,len(files[leaf]),digest(files[leaf])) for key,(leaf,_,_) in specs(text).items()}
    text,count=re.subn(r"^_SPECS = .+$","_SPECS = "+repr(table),text,flags=re.M)
    need(count==1 and "_QUALIFIED_LOADER_READY = False" in text and specs(text)==table,
         "V776_FIXED_LOADER_MAP")
    files["direct_loader.py"]=text.encode("utf-8")
    changed={leaf for leaf,payload in files.items() if old[leaf]!=payload}
    for leaf,payload in files.items():
        if leaf.endswith(".py"):
            compile(payload,str(CODE/NEW/leaf),"exec",dont_inherit=True)
            need(OLD.encode("ascii") not in payload, "V776_STALE_PROTECTED_ROOT:"+leaf)
            for prior in changed:
                need(digest(old[prior]).encode("ascii") not in payload, "V776_STALE_EXACT_DIGEST:"+leaf)
    return table


def main():
    destination=HERE/"STAGED"
    manifest=HERE/"candidate_source_set.json"
    need(not destination.exists() and not manifest.exists() and not (CODE/NEW).exists(),
         "V776_TARGET_ALREADY_PRESENT")
    release=ROOT/"G2_V754_R56_V753_PROTECTED_PUBLICATION_HANDOFF_V1/independent_readback.actual.json"
    release_raw=exact(release,"df969606117e32440eb687562d620e41970ea859adf12c4edda5ddecf3f01d24",65536)
    bound=json.loads(release_raw)
    need(bound["state"]=="PASS_SCOPED_ORDINARY_PHYSICAL_READBACK" and bound["formal_R56_starts"]==0,
         "V776_V753_PHYSICAL_SCOPE")
    records=bound["objects"]["files"]
    need(len(records)==22 and len({row["identity"] for row in records})==22,"V776_FROZEN_BUILD_WIDTH")
    originals={}
    for row in records:
        path=Path(row["path"])
        need(path.parent==CODE/OLD and row["protected"] is True and row["EOF"] is True
             and row["ordinary_maximum"]==1179817,"V776_V753_READBACK_RECORD")
        body=exact(path,row["sha256"],row["bytes"])
        need(len(body)==row["bytes"],"V776_FROZEN_LENGTH")
        originals[path.name]=body
    files={leaf:(raw.replace(OLD.encode("ascii"),NEW.encode("ascii")) if leaf.endswith(".py") else raw)
           for leaf, raw in originals.items()}
    table=rebind(files,originals)
    destination.mkdir()
    staged=[]
    for leaf,body in sorted(files.items()):
        path=destination/leaf
        with path.open("xb") as stream:
            need(stream.write(body)==len(body),"V776_STAGE_SHORT_WRITE")
        staged.append({"path":str(path),"future_path":str(CODE/NEW/leaf),"bytes":len(body),
                       "sha256":digest(body),"ancestor_sha256":digest(originals[leaf])})
    with manifest.open("x",encoding="utf-8",newline="\n") as stream:
        json.dump({"state":"V776_CURRENT_DIRECT_PARENT_STAGED_ONLY","files":staged,
                   "V754_independent_release":{"path":str(release),"bytes":len(release_raw),"sha256":digest(release_raw)},
                   "fixed_loader_rows":len(table),"formal_loader_enabled":False,
                   "formal_R56_starts":0,"protected_writes":0},stream,ensure_ascii=False,indent=2)
        stream.write("\n")
    print(json.dumps({"objects":len(staged),"bytes":sum(row["bytes"] for row in staged)}))


if __name__ == "__main__":
    main()
