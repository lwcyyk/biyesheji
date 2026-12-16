"""Run the same SMT-LIB proof queries on two independent generic solvers."""
import sys,subprocess,json,hashlib,re,collections,os
from pathlib import Path
P=Path(__file__).resolve().parent
D=P.parent/'.runtime'
sys.path.insert(0,str(D))
import cvc5 as cv,z3
assert __debug__
def run(file):
    b=file.read_bytes();s=b.decode('utf8').replace('\r\n','\n')
    checks=re.findall(r'^; CHECK (\S+) (sat|unsat)$',s,re.M)
    assert len(set(n for n,v in checks))==s.count('(check-sat)')==len(checks)
    ctx=z3.Context()
    stream=z3.Z3_eval_smtlib2_string(ctx.ref(),s)
    z=[v.strip()for v in stream.splitlines() if v.strip()]
    tm=cv.TermManager();sl=cv.Solver(tm);sl.setOption('incremental','true')
    parser=cv.InputParser(sl);parser.setStringInput(cv.InputLanguage.SMT_LIB_2_6,s,file.name)
    c=[]
    while not parser.done():
        cmd=parser.nextCommand()
        if cmd.isNull():break
        val=cmd.invoke(sl,parser.getSymbolManager()).strip()
        if cmd.getCommandName()=='check-sat':c.append(val)
        elif val:raise ValueError(val)
    assert len(z)==len(c)==len(checks),(z[:3],len(z),len(c))
    rows=[dict(name=n,expected=expected,z3=a,cvc5=b,matched=(a==b==expected))for ((n,expected),a,b) in zip(checks,z,c)]
    return dict(source_hash=hashlib.sha256(b).hexdigest(),checks=rows)
if __name__=='__main__':
    out={'z3':z3.get_version_string(),'cvc5':cv.Solver(cv.TermManager()).getVersion().decode(),'specs':{}}
    for f in sorted(P.glob('*.smt2')):
        r=run(f);out['specs'][f.name]=r
        print(f.name,collections.Counter(x['expected']for x in r['checks']),[x for x in r['checks']if not x['matched']])
    (P/'results.json').write_text(json.dumps(out,indent=2),encoding='utf8')
    assert all(x['matched'] for r in out['specs'].values() for x in r['checks'])

