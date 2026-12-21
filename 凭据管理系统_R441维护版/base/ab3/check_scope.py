"""Regression for the existing control-only scope checker. Uses the archived counterexample."""
import json,hashlib,copy
from pathlib import Path
import bootstrap
from independent import Checker,exact
from auth_lifecycle.a.compiler import compile_model
from auth_lifecycle.schema import prepare
ROOT=Path(__file__).resolve().parent
def check():
    data=json.loads((ROOT/'scope_fixture.json').read_text(encoding='utf8'))
    b=compile_model(data['source_input']).bundle
    state=prepare(b['l0'])[1]
    c=data['relabeled_certificate']
    test=Checker(b)
    def require(x,msg):
        if not x: raise RuntimeError(msg)
    require(test.check_certificate(c,state)[0]=='INVALID','scope regression')
    require(test.replay(c['policy'],state,scope='joint')[0]=='VALID','legitimate joint policy rejected')
    require(exact(b,scope='control')['status']=='IMPOSSIBLE_IN_MODEL','incorrect reference')
    require(exact(b,scope='joint')['value']==2,'joint cost mismatch')
    def change(a):
        z=copy.deepcopy(c)
        first=next(iter(z['policy']['children'].values()))
        z['policy']['action']=first['action']
        first['action']=a
        return test.check_certificate(z,state)
    require(change('probe:observe')==('INVALID','action outside certificate scope'),'nested probe')
    require(change('not-in-model')[0]=='INVALID','unknown action')
    require(test.check_certificate(dict(c,scope='joint'),state)[0]=='INVALID','wrong scope')
    return dict(status='PASS',checks=7,historical=data['actual_checker_verdict'],current=test.check_certificate(c,state)[0],
         reason=test.check_certificate(c,state)[1],joint_allowed=True,control_reference='IMPOSSIBLE_IN_MODEL',joint_Q=2,
         original_sha256=data['code_sha256'],corrected_sha256=hashlib.sha256((ROOT/'independent.py').read_bytes()).hexdigest())
if __name__=='__main__':print(json.dumps(check(),ensure_ascii=False,indent=2))
