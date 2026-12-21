"""Adapters over published-in-project, frozen models. No new protocol or solver."""
import sys, json, hashlib, secrets, time, os, shutil, tempfile, subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ART=HERE/'联合研究'
DCL=ART/'dcl'
FI=ART/'fi'/'crypto_fi_official_profile_correctness'

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check_assets():
    for rel,expected in read(HERE/'research.sha256.json').items():
        if hash_file(ART/rel)!=expected:
            raise RuntimeError("Research asset integrity mismatch: "+rel)
check_assets()
sys.path.insert(0,str(DCL))
import f1_model as model
from invariants import violations
import f4_dp, f4_reference
sys.path.pop(0)

def d1_replay(has_outstanding):
    """Project one old task and one retained grant onto the unmodified F1 model."""
    p=read(DCL/'f1_input.json')['params']
    p.update(empty=True,allow_business=True,business_tasks=[0,1])
    s=model.initial(p)
    s['_limit']=p['limit']
    path=['Approve:O:0']
    if has_outstanding:
        path+=['Admit:O:0','Release:O:0','ConsumeOriginalRight:O:0']
    path+=['Approve:O:1','Revoke:O:0','Propose:O>C','Prepare:O','Seal:O>C','Transfer:C',
           'Fetch:C:0','Fetch:C:1','Fetch:C:2','Fetch:C:3','ReadyState:C','Activate:C',
           'ReadyUse:C','Takeover:C','Retire:O']
    labels=[]
    for action in path:
        nxt=next((u for op,u in model.successors(s,p) if op==action),None)
        if nxt is None:raise ValueError('交接模型的前置条件未满足。')
        s=nxt
        if violations(s) or s['domain_overflow']:raise ValueError('旧模型的约束检查未通过。')
        labels.append(action)
    b=s['cfg']['C']['biz']
    return dict(source="F1 · one bounded path / commit oracle",events=labels,
                checks='INV1–INV8',owner=b['owner'],retired=s['cfg']['O']['retired'],
                preserved=len(b['obl']),grant_flags=b['grants'],selected_attempts=int(has_outstanding),
                status='MODEL_ONLY',real_pbft=False)

class Meter:
    def __init__(self):self.n=0
    def visit(self):
        self.n+=1
        if self.n>200000:raise ValueError('成本参照超过本地核算上限。')

def d2_cost():
    """Run the original COST1 table, including the separate reference."""
    data=read(DCL/'f4_input.json')
    reference=read(DCL/'f4_historical.json')['reference_optima']
    meter=Meter()
    values=[]
    for h in range(3):
        ref=f4_reference.solve(data,h,meter)
        if not ref['valid'] or ref['optimum']!=reference[str(h)]:raise ValueError('D2 参考结果存在差异。')
        for m in range(21):
            for compact in [False,True]:
                z=f4_dp.decide(data,h,m,meter,compression=compact)
                if not z['valid'] or z['feasible']!=(ref['optimum'] is not None and ref['optimum']<=m):
                    raise ValueError('D2 阈值与参考结果不一致。')
        values.append(ref['optimum'])
    return dict(scope='COST1',thresholds=63,minima=values,same_reference=True,offline=True)

def fi_review():
    check_assets()
    source=read(FI/'UNIFIED_RESULT_SELECTORS.json')
    results=[]
    for key in ['640','976','1344']:
        profile=source['profiles'][key]
        # Read the issued rational bound instead of deriving a verdict from rounded text.
        bound=profile['fixed_A']['full_correct_upper']
        n=int(bound['numerator']);d=int(bound['denominator'])
        if not 0<=n<d:raise ValueError('更新正确性界超出预期范围。')
        results.append(dict(profile=key,bits=profile['parameters']['message_bits'],
           error_exceeds_half=2*n<d,
           error=str(profile['fixed_A']['display']['full_error_percent_lower']).rstrip('%')+'%',
           avg_error=str(profile['uniform_Setup']['display']['full_error_percent_lower']).rstrip('%')+'%'))
    proof=read(ART/'fi_verification.json')
    if proof['certificate_sha256']!=hash_file(FI/'OFFICIAL_PROFILE_CERTIFICATES.json'):
        raise ValueError('组件证书摘要不匹配。')
    # No unapproved primitives are selectable even if evidence is later replaced.
    decision='EXCLUDED' if all(q['error_exceeds_half'] for q in results) else 'REVIEW_REQUIRED'
    return dict(decision=decision,active="Scrypt + AES-256-GCM",data=results,comparisons=proof['check_count'],
        certificate=proof['certificate_sha256'],scope='FI v3.1 · one honest unfiltered update · model only',
        issued=False,source_hiding='CF-1',live_software_verified=False)

def verify_fi_sources():
    view=fi_review()
    inputs=read(FI/'evidence/INPUT_SNAPSHOT.json')+read(FI/'evidence/SOURCE_PAGES.json')
    if not all(Path(z['path']).is_file() for z in inputs):
        raise ValueError('原始论文资料未随包分发，保留既有证书核对记录。')
    with tempfile.TemporaryDirectory(prefix='lc-fi-') as tmp:
        test=Path(tmp)/'f'
        shutil.copytree(ART/'fi',test)
        script=test/FI.name/'evidence/verify_profile_certificates.py'
        proc=subprocess.run([sys.executable,'-B','-I',str(script)],cwd=tmp,capture_output=True,timeout=110,
                             creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        if proc.returncode!=0:raise ValueError('原始资料核对失败，请检查来源。')
        out=read(script.parent/'CERTIFICATE_CHECK.json')
        if (out['status']!='PASS' or out['check_count']!=view['comparisons'] or
            out['certificate_sha256']!=view['certificate'] or out['script_sha256']!=hash_file(script)):
            raise ValueError('组件证书结果无法复现。')
        return {'status':'PASS','count':out['check_count'],'sources':len(inputs),'sha256':view['certificate']}

def diagnostic(owner_digest,profile,negative=False):
    """Only a digest goes to the synthetic PSCD record-owner process."""
    if profile not in ['P0','P1','P2']:raise ValueError('请选择披露档位。')
    check_assets()
    if os.name!='nt' or not shutil.which('wsl.exe'):
        return {'status':'BACKEND_UNAVAILABLE','profile':profile}
    payload=json.dumps(dict(profile=profile,negative=bool(negative),digest=owner_digest)).encode('ascii')
    try:
        proc=subprocess.run(['wsl.exe','-d','Ubuntu-24.04','-u','nobody','--exec','python3','-I','-B',
           '联合研究/pscd_local.py'],input=payload,cwd=HERE,capture_output=True,
           creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=380)
        if proc.returncode:return dict(status='BACKEND_UNAVAILABLE',profile=profile)
        reply=json.loads(proc.stdout.decode('utf-8-sig'))
        if reply.get('status')!='COMMITTED':
            return dict(status=reply.get('status','ABORT'),profile=profile)
        if (reply.get('profile')!=profile or reply.get('negative')!=bool(negative) or
           reply.get('public_status_hidden')!=(profile=='P0') or reply.get('parties')!=2 or
           reply.get('successful_parties')!=2 or reply.get('fields')!={'P0':17,'P1':16,'P2':8}[profile]):
            return dict(status='INVALID_RECEIPT',profile=profile)
        return reply
    except (OSError,ValueError,subprocess.TimeoutExpired):return dict(status='ABORT',profile=profile)

def d2_item(allowance,independent):
    # A two-action, successful B path costs one authorized use per step.
    # The outstanding A ledger is checked separately and is never cleared here.
    data=read(DCL/'item_path.json')
    data['states']['saved']['actions']['publish']['enabled']=bool(independent)
    meter=Meter()
    full=f4_dp.decide(data,2,allowance,meter)
    compact=f4_dp.decide(data,2,allowance,meter,compression=True)
    ref=f4_reference.solve(data,2,meter)
    ok=ref['optimum'] is not None and ref['optimum']<=allowance
    if not (full['valid'] and compact['valid'] and ref['valid'] and ok==full['feasible']==compact['feasible']):
        raise ValueError('乙剩余额度的配置器与独立参考判断不一致。')
    return dict(scope='B_publish_read_success_only',feasible=ok,minimum=ref['optimum'],remaining=allowance,
        steps=['publish','consume'],overhead_excluded=True,A_closure=False,reference_checked=True)
