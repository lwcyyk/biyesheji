"""Rebind the diagnostic source keeper to V20 and expose held source handles."""
import ast
import base64
import ctypes
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zlib

ROOT=Path(__file__).resolve().parent
OLD=ROOT/"R56_NATIVE_GUARD_V19_ELEVATED_109_CANDIDATE_V1"
NEW=ROOT/"R56_NATIVE_GUARD_V20_CUSTODY109_CANDIDATE_V1"
OUTPUT=ROOT/"R56_W_V20_CUSTODY109_T02_T12_V1"
assert not NEW.exists() and not OUTPUT.exists()
locked=json.loads((ROOT/"R56_ELEVATED_109_GUARD_LIVE_LEDGER_V1.json").read_bytes())
for name in ("guard_fixture.c","role_spawn.h","source_plan.h","receipt_plan.h","held_rows.json","child_payload.py.txt","w_batch_payload.py.txt","commands.h","stage_actual.json"):
    path=OLD/name
    expected=next(x for x in locked["items"] if x["path"].casefold()==str(path).casefold())
    raw=path.read_bytes();assert len(raw)==expected["bytes"] and hashlib.sha256(raw).hexdigest()==expected["sha256"]
old_stage=json.loads((OLD/"stage_actual.json").read_bytes())
rows=json.loads((OLD/"held_rows.json").read_bytes())
readback_path=ROOT/"R56_DIRECT_V20_INDEPENDENT_READBACK_V1"/"actual.json"
readback=json.loads(readback_path.read_bytes());assert readback["state"]=="PASS"
objects={Path(x["path"]).name:x for x in readback["objects"] if not x["facts"]["directory"]}
assert len(rows)==109 and len(objects)==16
changed=0
for row in rows:
    if "G2_R56_DIRECT_SOURCE_V19" in row["path"]:
        item=objects[Path(row["path"]).name]
        row.update(path=item["path"],identity=item["facts"]["identity"],bytes=item["facts"]["bytes"],
                   sha256=item["sha256"],owner=item["protection"]["owner"],
                   protected=True,ordinary_mask=item["protection"]["ordinary_maximum"],category="PROTECTED_V20_SOURCE")
        changed+=1
assert changed==16


def once(text,before,after):
    assert text.count(before)==1,(before[:100],text.count(before))
    return text.replace(before,after,1)


def bytes_c(text):
    return "{"+",".join("0x"+text[i:i+2] for i in range(0,len(text),2))+"}"


old_plan=(OLD/"source_plan.h").read_text(encoding="utf-8")
owners=re.search(r'EXPECTED_OWNER_KIND\[\] = \{([^}]*)\};',old_plan)
assert owners
source_plan='/* V20 fixed diagnostic sources, including independently pinned apphelp. */\nstatic const source_row SOURCES[] = {\n'
for row in rows:
    source_plan+=' {L%s, %dULL, 0x%sULL, %s, %s},\n'%(json.dumps(row["path"],ensure_ascii=True),row["bytes"],row["identity"][:16],bytes_c(row["identity"][16:]),bytes_c(row["sha256"]))
source_plan+='};\nstatic const unsigned SOURCE_COUNT = sizeof(SOURCES)/sizeof(SOURCES[0]);\n'
source_plan+='static const unsigned char EXPECTED_OWNER_KIND[] = {'+owners[1]+'};\n'
plan_sha=hashlib.sha256(source_plan.encode()).hexdigest()
receipt_plan=(OLD/"receipt_plan.h").read_text(encoding="utf-8")
receipt_plan=once(receipt_plan,old_stage["source_plan_sha256"],plan_sha)
guard=(OLD/"guard_fixture.c").read_text(encoding="utf-8")
needle='    printf("]}\\n");\n    if (fflush(stdout) != 0) { stage = "READY_OUTPUT"; ok = 0; goto cleanup; }'
replacement='''    printf("],\\\"source_handles\\\":[");
    for (i = 0; i < SOURCE_COUNT; ++i) printf("%s%llu", i ? "," : "", (unsigned long long)(uintptr_t)held[i]);
    printf("]}\\n");
    if (fflush(stdout) != 0) { stage = "READY_OUTPUT"; ok = 0; goto cleanup; }'''
guard=once(guard,needle,replacement)
old_loader_sha="f797e895a723d857ee439088b6e1f6ed5297edb022598e3f502425ec26b8d1ce"
new_loader_sha=objects["direct_loader.py"]["sha256"]
old_validator_sha="ec784b65e1f2e947ace1c1396836404629bfa680ab9b5e156c2b5328c426a17c"
new_validator_sha=objects["targeted_validator.py"]["sha256"]
payloads=[]
for name in ("child_payload.py.txt","w_batch_payload.py.txt"):
    worker=name.startswith("w_")
    text=(OLD/name).read_text(encoding="utf-8")
    text=text.replace("G2_R56_DIRECT_SOURCE_V19","G2_R56_DIRECT_SOURCE_V20")
    assert old_loader_sha in text
    text=text.replace(old_loader_sha,new_loader_sha).replace(old_stage["source_plan_sha256"],plan_sha)
    if worker:
        assert old_validator_sha in text
        text=text.replace(old_validator_sha,new_validator_sha)
        text=once(text,str(ROOT/"R56_W_V19_ELEVATED_109_T02_T12_V1").replace("\\","\\\\"),str(OUTPUT).replace("\\","\\\\"))
    tree=ast.parse(text)
    node=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="manifest" for t in n.targets))
    manifest=json.loads(ast.literal_eval(node.value.args[0]))
    manifest["sections"]=[{"path":r["path"],"identity":r["identity"],"handle":0} for r in rows[:20 if worker else 18]]
    manifest["source_paths"]=[r["path"] for r in rows]
    lines=text.splitlines(keepends=True);assert node.lineno==node.end_lineno
    lines[node.lineno-1]="manifest = json.loads("+repr(json.dumps(manifest,ensure_ascii=True,separators=(",",":")))+")\n"
    text="".join(lines);ast.parse(text);payloads.append(text)

old_commands=(OLD/"commands.h").read_text(encoding="utf-8")
literals=re.findall(r'^\s*L("(?:[^"\\]|\\.)*")\s*,?\s*$',old_commands,re.M);assert len(literals)==4
shell,kernel=ctypes.WinDLL("shell32"),ctypes.WinDLL("kernel32")
shell.CommandLineToArgvW.argtypes=[ctypes.c_wchar_p,ctypes.POINTER(ctypes.c_int)]
shell.CommandLineToArgvW.restype=ctypes.POINTER(ctypes.c_wchar_p)
kernel.LocalFree.argtypes=[ctypes.c_void_p]
commands=[]
for literal,role in zip(literals,("ROOT","H","L","W")):
    n=ctypes.c_int();pointer=shell.CommandLineToArgvW(ast.literal_eval(literal),ctypes.byref(n));assert pointer
    args=[pointer[i] for i in range(n.value)];kernel.LocalFree(pointer);assert args[-1]==role
    if role=="W":
        packed=base64.b85encode(zlib.compress(payloads[1].encode(),9)).decode("ascii")
        assert zlib.decompress(base64.b85decode(packed)).decode()==payloads[1]
        payload="exec(__import__('zlib').decompress(__import__('base64').b85decode("+repr(packed)+")).decode('utf-8'))"
    else:payload=payloads[0]
    args[args.index("-c")+1]=payload;command=subprocess.list2cmdline(args)
    assert len(command)+(20 if role=="W" else 18)*21<32000
    commands.append(command)
commands_header='/* V20 source custody diagnostic, default formal gates remain closed. */\nstatic const WCHAR *ROLE_NAMES[4] = {L"ROOT",L"H",L"L",L"W"};\nstatic const WCHAR *ROLE_COMMANDS[4] = {\n'
commands_header+=",\n".join("    L"+json.dumps(c,ensure_ascii=False).replace("?",r"\077") for c in commands)+"\n};\n"
NEW.mkdir();OUTPUT.mkdir()
for name,raw in (("guard_fixture.c",guard.encode()),("source_plan.h",source_plan.encode()),("receipt_plan.h",receipt_plan.encode()),
                 ("role_spawn.h",(OLD/"role_spawn.h").read_bytes()),("held_rows.json",(json.dumps(rows,indent=2,ensure_ascii=True)+"\n").encode()),
                 ("child_payload.py.txt",payloads[0].encode()),("w_batch_payload.py.txt",payloads[1].encode()),("commands.h",commands_header.encode())):
    with (NEW/name).open("xb") as stream:stream.write(raw)
record={"schema":"r56-v20-custody109-guard-stage/1","state":"STAGED_NOT_BUILT","source_count":109,"rebound_source_files":16,
        "source_plan_sha256":plan_sha,"records_sha256":old_stage["records_sha256"],"receipt_records":16,
        "source_handle_values_exported_at_ready":109,"ready_record_max_numeric_bytes":20*21+109*21+160,
        "formal_authority":False,"formal_native_starts":0,"prior_unknown_retried":False,
        "source_sha256":{path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in NEW.iterdir()}}
with (NEW/"stage_actual.json").open("x",encoding="utf-8") as stream:json.dump(record,stream,indent=2);stream.write("\n")
print(json.dumps({"state":record["state"],"sources":109,"rebound":16,"ready_bound":record["ready_record_max_numeric_bytes"]}))
