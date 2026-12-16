"""Mechanical renaming for finite trace cross-checks of ledger.smt2; no application imports."""
from pathlib import Path
import re,sys
P=Path(__file__).resolve().parent
source=(P/'ledger.smt2').read_text(encoding='utf8')
start=source.index('(declare-const p Word)')
defs=source[start:source.index('; CHECK base ')]
head=source[:start]
fixed={'header','output','pad','maliciousA'}
mut='skipOrigin skipHead skipOpen skipSecond skipEqual skipTag skipFreshRelease skipFreshAdmission discardPending earlyPad repeatRelease rollback'.split()
fixed.update(mut)
decls=re.findall(r'\(declare-const (\w+) (?:\(_ BitVec 128\)|\w+)\)',defs)
for s in decls:
    if s in fixed:
        line=re.search(r'\(declare-const '+s+r' (?:\(_ BitVec 128\)|\w+)\)',defs)[0]
        defs=defs.replace(line,'')
        head+=line+'\n'
symbols=(set(decls)|set(re.findall(r'\(define-fun (\w+) ',defs)))-fixed
def rename(text,i):
    return re.sub(r'\b[A-Za-z]\w*\b',lambda m:m[0]+'_'+str(i) if m[0] in symbols else m[0],text)
fields=dict(p='after',stale='stale2',cancelled='cancelled2',src='newSource',exact='newInput',matched='newPair',fee='fee2',got='(or got delivery)',used='(or used admit)',pending='pending2',accounted='closed2',badRelease='(or badRelease (and release stale))',badAdmission='(or badAdmission (and admit stale))')
def assertion(q):return '(assert '+q+')\n'
line=[head]
for i in range(12):
    line.extend([rename(defs,i),assertion(rename('assumptions',i))])
    for k,v in fields.items():
        old=rename(v,i-1) if i else ('#x00' if k in ['p','fee'] else 'false')
        line.append(assertion(f'(= {k}_{i} {old})'))
def check(name,status,prop,mode=None):
    setting=rename('normal',0) if not mode else '(and '+' '.join(k if k==mode else '(not '+k+')'for k in mut)+')'
    line.append(f'; CHECK {name} {status}\n(push 1)\n'+assertion(setting)+assertion(prop)+'(check-sat)\n(pop 1)\n')
def prefix(evs):
    return ' '.join(f'(= e_{i} #x{k:02x})'for i,k in enumerate(evs))
success=prefix(range(1,9))
check('real_reachable','sat',f'(and {success} (not missing_2) used_8 next_7)')
check('signed_absence_reachable','sat',f'(and {success} missing_2 authenticatedAttempt_2 used_8 pending_8)')
check('no_unbound_accept','unsat','(and used_11 (not (and src_11 exact_11 matched_11 (= fee_11 #x01) got_11)))')
check('no_bad_invariant','unsat','(not (and '+' '.join('next_'+str(i)for i in range(12))+'))')
check('freeze_before_release','unsat','(and '+prefix([1,2,3,4,5,10,6,7,8])+' got_11)')
check('freeze_after_charge','sat','(and '+prefix([1,2,3,4,5,6,10,7,8])+' got_9 (not used_9) pending_9 (= fee_9 #x01))')
check('cancel_at_compute','sat','(and '+prefix([1,2,3,4,9,5,6,7,8])+' exact_9 pending_9 (not got_9) cancelled_9)')
check('settled_after_cancel','sat','(and '+prefix([1,2,9,11])+' cancelled_4 accounted_4 (not pending_4))')
check('lost_delivery_restart','sat','(and '+prefix([1,2,3,4,5,6,9,12,6])+' (= fee_9 #x01) pending_9 (not got_9))')
check('active_wrong_input','unsat',f'(and {success} (not sameA_3) used_8)')
check('mixed_context','unsat',f'(and {success} (distinct logged_2 header) used_8)')
check('delivery_decision_order','unsat','(and used_11 (not (or '+' '.join('release_'+str(i) for i in range(11))+')))')
for mode in mut:
    check('reachable_'+mode,'sat','(not (and '+' '.join('next_'+str(i)for i in range(12))+'))',mode)
out=''.join(line)
file=P/'traces.smt2'
if file.exists():assert file.read_text(encoding='utf8')==out
else:file.write_text(out,encoding='utf8',newline='\n')
