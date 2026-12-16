"""Read a frozen strategy only. The worker receives an anonymous plan key and answer bits only."""
import json,sys
from pathlib import Path
assert __debug__
def path(row,call):
    node=row['policy']
    if node is None:
        assert row['status']=='IMPOSSIBLE'
        return 'NO_DISPATCH'
    for step in range(5):
        if node['kind']=='done':return 'DONE'
        act=node['action']
        if act in ('probe:a','probe:b'):
            y='y' if call('probe',act[-1]) else 'n'
        elif act in row['menu']:
            for label in row['menu'][act]:
                assert call('grant',label) is True
            y='ok'
        else:
            assert act=='stop:revoke:cut'
            assert call('cut','z') is True
            y='ok'
        node=node['children'][y]
    raise ValueError('depth')
def send(op,id):
    print(json.dumps([op,id]),flush=True)
    bit=json.loads(sys.stdin.readline())
    assert type(bit)==bool
    return bit
if __name__=='__main__':
    plans=json.loads((Path(__file__).resolve().parent/'strategies.json').read_bytes())
    for line in sys.stdin:
        result=path(plans[json.loads(line)],send)
        print(json.dumps([result,'-']),flush=True)
