from pathlib import Path
import ast,ctypes,json,os,sys
p=Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\R56_ROOT_MANIFEST_BOOTSTRAP_CANDIDATE_V1\root_provider.py");tree=ast.parse(p.read_bytes());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('need','read_manifest_bootstrap')];assert len(nodes)==2
env={'ctypes':ctypes,'os':os,'sys':sys};exec(compile(ast.Module(body=nodes,type_ignores=[]),str(p),'exec'),env);counter={'calls':0,'read_bytes':0};events=[];digest=None;observation=None;error=None;cleanup=False
try:digest,observation=env['read_manifest_bootstrap'](counter,events)
except BaseException as e:error=str(e)
finally:
 if not sys.stdin.closed:sys.stdin.close();cleanup=True
print(json.dumps({'digest':digest,'observation':observation,'error':error,'counter':counter,'events':events,'separate_stdin_cleanup':cleanup,'formal_starts':0},separators=(',',':')))
