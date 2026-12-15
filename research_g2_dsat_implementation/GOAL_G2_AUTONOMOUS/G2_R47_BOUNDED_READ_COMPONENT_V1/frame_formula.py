from pathlib import Path
import ast,base64,hashlib,json,types
p=Path(r"D:\毕业设计\auth-lifecycle\scripts\run_dsat_poison28_supervisor_r51_bounded_read.py");m=ast.parse(p.read_bytes());canonical=next(n for n in m.body if isinstance(n,ast.FunctionDef) and n.name=="canonical");cls=next(n for n in m.body if isinstance(n,ast.ClassDef) and n.name=="OutputController");drain=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=="drain");frame=next(n for n in ast.walk(drain) if isinstance(n,ast.FunctionDef) and n.name=="frame_size");env={"json":json};exec(compile(ast.Module(body=[canonical,frame],type_ignores=[]),str(p),"exec"),env)
sizes=[1,2,3,4,9,10,99,100,999,1000,4095,4096,65535,65536];results=[]
for name in ("stdout","stderr"):
 for seq in (0,8,9,98,99,999):
  env["name"]=name;env["self"]=types.SimpleNamespace(sequence=seq,head="f"*64)
  for n in sizes:
   raw=bytes((i%251 for i in range(n)));event={"schema":"r45-supervisor-witness/1","seq":seq+1,"previous_sha256":"f"*64,"stage":"CHILD_"+name.upper(),"value":{"raw_bytes":n,"base64":base64.b64encode(raw).decode("ascii")}};digest=hashlib.sha256(env["canonical"](event)).hexdigest();actual=len(env["canonical"]({**event,"sha256":digest}))+1;bound=env["frame_size"](n);assert actual==bound;results.append({"stream":name,"seq":seq+1,"raw_bytes":n,"encoded_bytes":actual})
print(json.dumps({"state":"PASS_FRAME_WIDTH_SAMPLES","rows":results,"target_module_imported":False,"formal_starts":0},separators=(",",":")))
