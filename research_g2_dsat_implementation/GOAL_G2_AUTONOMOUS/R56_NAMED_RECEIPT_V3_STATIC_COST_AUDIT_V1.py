"""Read current sources/PE only; separate conditional components from a complete budget."""
import ast,hashlib,json,re,struct
from pathlib import Path
R=Path(__file__).resolve().parent
C=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3'
CONTROL=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'
SNAP=R/'R56_NAMED_RECEIPT_V3_SNAPSHOT_ACCOUNT_CANDIDATE_V1'
D=R/'R56_NAMED_RECEIPT_V3_STATIC_COST_AUDIT_V1';assert not D.exists()
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
build=read(C/'build_actual.json');binary=Path(build['binary']['path']);raw=binary.read_bytes()
assert len(raw)==249904 and sha(raw)==build['binary']['sha256']
rows=read(C/'held_rows.json');assert len(rows)==109
baseline=read(R/'R56_V20_CUSTODY109_LIVE_DIAGNOSTIC_V1'/'actual.json')
old=baseline['guard_final'];assert old['access_fallbacks']==0 and old['access_fallback_requests']==0
receiver=read(C/'controls_actual.json')
assert receiver['normal_four_receivers_native_calls']==396 and receiver['normal_four_receivers_requested_bytes']==27680
snapshot=read(SNAP/'stage_actual.json');snapcontrols=read(SNAP/'controls_actual.json')
assert snapcontrols['state']=='PASS_PURE_FROZEN_PATH_DOMAIN_CONTROLS'
supervisor=(CONTROL/'supervisor.py').read_text();tree=ast.parse(supervisor)
metadata_calls=sum(isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='pinned_metadata' for n in ast.walk(tree))
assert metadata_calls==3
length=len(raw);chunks=(length+65535)//65536
pin_calls=3*3+chunks+1+6
pin_requests=length+1+3*(24+24+8)
assert (pin_calls,pin_requests)==(20,250073)
assert baseline['self_pin_cost']=={'calls':21,'read_requests':290710}
assert 290710-pin_requests==290541-length==40637

# Inspect the actual compiled COFF symbol table; no candidate instruction is executed.
pe=struct.unpack_from('<I',raw,0x3c)[0];assert raw[pe:pe+4]==b'PE\0\0'
machine,nsections,_timestamp,symptr,nsymbols,optlen,_flags=struct.unpack_from('<HHIIIHH',raw,pe+4)
assert machine==0x8664 and symptr and nsymbols
sections=[]
for i in range(nsections):
    p=pe+24+optlen+i*40;name=raw[p:p+8].split(b'\0')[0].decode('ascii')
    virtual,va,stored=struct.unpack_from('<III',raw,p+8)
    sections.append({'index':i+1,'name':name,'virtual_bytes':virtual,'rva':va,'file_bytes':stored})
st=symptr+nsymbols*18;strsize=struct.unpack_from('<I',raw,st)[0];strings=raw[st:st+strsize]
symbols={};i=0
while i<nsymbols:
    p=symptr+i*18;name8=raw[p:p+8]
    if name8[:4]==b'\0'*4:name=strings[struct.unpack_from('<I',name8,4)[0]:].split(b'\0')[0].decode('ascii')
    else:name=name8.split(b'\0')[0].decode('ascii')
    value,sec,_type,storage,aux=struct.unpack_from('<IhHBB',raw,p+8)
    if name in ('role_out','role_err','role_json'):symbols[name]={'offset':value,'section':sec,'storage':storage}
    i+=1+aux
assert set(symbols)=={'role_out','role_err','role_json'}
sizes={'role_out':65536,'role_err':65536,'role_json':180000}
bss=next(s for s in sections if s['name']=='.bss')
intervals=[]
for name,width in sizes.items():
    symbol=symbols[name];assert symbol['section']==bss['index']
    assert symbol['offset']+width<=bss['virtual_bytes']
    intervals.append((symbol['offset'],symbol['offset']+width,name))
intervals.sort();assert all(a[1]<=b[0] for a,b in zip(intervals,intervals[1:]))
assert sum(sizes.values())==311072 and bss['virtual_bytes']==317584
fixed_buffers=[{'name':name,'declared_bytes':sizes[name],**symbols[name]} for name in sizes]
stack_arrays={'main.source_read_buffer':65536,'run_role.command':32768*2,'run_role.image':1024*2,
              'run_role.receipt':8192,'create_named_receipt.name':256*2,
              'create_named_receipt.observed_sd':512,'create_named_receipt.privileges':1024}
assert sum(stack_arrays.values())==143360

# This guard-only fixed subset assumes the same source descriptors and no AccessCheck fallback.
source_bytes=sum(row['bytes'] for row in rows)
parts=[{'owner':'guard','item':'109 complete source bodies + EOF','requests':source_bytes+109,'basis':'frozen rows; all 109 full reads succeed'},
 {'owner':'guard','item':'first and final file ID/standard/tag','requests':109*56*2,'basis':'three metadata outputs per file per phase'},
 {'owner':'guard','item':'first source security descriptors','requests':old['descriptor_initial_requests'],'basis':'V394 observed descriptor lengths; conditional same lengths'},
 {'owner':'guard','item':'final source security descriptors','requests':old['descriptor_final_requests'],'basis':'V394 observed descriptor lengths; conditional same lengths'},
 {'owner':'guard','item':'source AccessCheck initial privilege capacities','requests':old['access_initial_requests'],'basis':'V394 both phases, no fallback; conditional same path'},
 {'owner':'guard','item':'self-section handle flags and basic object info','requests':60,'basis':'4 + 56 bytes'},
 {'owner':'guard','item':'V3 named setup and issuer birth','requests':6208,'basis':'V3 helper model, includes issuer birth 32'},
 {'owner':'guard','item':'release G marker','requests':1,'basis':'one successful release read'},
 {'owner':'guard','item':'four initial/terminal role identities','requests':4*(32+2048+32+4),'basis':'GetProcessTimes twice, image 1024 WCHAR, exit DWORD'},
 {'owner':'supervisor','item':'guard code pin complete read + three metadata phases','requests':pin_requests,'basis':'current binary exact length, four chunks + EOF and 9 metadata calls'},
 {'owner':'supervisor','item':'109 source copy first/final metadata','requests':109*56*2,'basis':'metadata requests only; 872 metered copy/query/close charges'},
 {'owner':'receivers','item':'four metadata-only receiver native requests','requests':27680,'basis':'same V3 receiver path model, imports and wrapper close excluded'},
 {'owner':'supervisor','item':'candidate two bounded snapshots','requests':2120,'basis':'current static successor only; original frozen controller remains unchanged'}]
guard_fixed=sum(p['requests'] for p in parts if p['owner']=='guard')
partial=sum(p['requests'] for p in parts)
assert guard_fixed==24757625 and partial==25049706
unallocated=33554432-partial;assert unallocated==8504726
prefix_paths={
 'supervisor.receiver_payload':C/'receiver_payload.py.txt','supervisor.held_rows':C/'held_rows.json',
 'supervisor.snapshot_source':R/'R56_ISSUER_PROTECTED_DEPS_IMPORT_FIXTURE_V1'/'supervisor_v2.py.txt',
 'supervisor.protected_interpreter':Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')}
prefix_contents=[{'item':k,'path':str(p),'content_bytes':p.stat().st_size,
                  'native_requested_bytes':'UNKNOWN: read_bytes/open implementation not consolidated'} for k,p in prefix_paths.items()]
gaps=[
 'Guard stdout/stderr drain requests, PeekNamedPipe polls, short reads and failure prefixes',
 'Source descriptor size changes and AccessCheck fallback requests',
 'Ordinary launcher/supervisor reads, polling, structured records, readback and capture/close/flush/fsync',
 'Four receiver ABI source verification uses read_bytes; content size 4*34304 alone is not a native request bound',
 'Interpreter/extension imports and initialization sources; source continuity before first instruction',
 'Private GetCurrentProcess calls: 109 in source acquisition are absent from custody.native_calls; metric reconciliation required',
 'Full guard security/crypto/memory/control APIs versus fs_calls tariff; one consistent call unit remains required',
 'Formal H/L/W source verification and actual R56 workload; current metadata-only receiver model cannot cover them',
 'Full R3/R5 lifetimes including C arrays, Python objects, process streams, copies, code/ABI loads and pipe buffers',
 'Full R6/R7 failure records, partial writes and record amplification; full R8 unknown-state custody/timeout account']
state=read(R/'GOAL_STATE.json')
r3=next(x for x in state['resource_authorizations'] if x['resource_id']=='R3')
assert r3['approved_limit'] is None
record={'schema':'r56-named-v3-static-cost-audit/1','state':'PARTIAL_CONDITIONAL_NO_ADMISSION',
 'current_binary':build['binary'],'candidate_snapshot_source':read(SNAP/'stage_actual.json')['items'][0],
 'guard_fixed_requests_under_conditions':guard_fixed,'listed_request_parts':parts,
 'listed_requests_under_conditions':partial,'unallocated_against_32MiB_before_gaps':unallocated,
 'unallocated_is_spendable_budget':False,'complete_request_upper_bound':'UNKNOWN','actual_overrun':'UNKNOWN',
 'condition':'frozen 109 rows; descriptor sizes and AccessCheck pattern match V394; successful known phases; no implicit/import/drain/failure costs included',
 'guard_self_pin':{'calls':pin_calls,'requests':pin_requests,'metadata_phases':metadata_calls},
 'source_custody_meter':{'charges':872,'requests':12208,'unmetered_GetCurrentProcess_calls':109,'complete_native_call_count':'UNKNOWN'},
 'snapshot':{'old_normal_actual_calls':6,'new_normal_actual_calls':6,'old_normal_unmetered_requests':131144,
             'new_normal_request_charge':2120,'reduction_against_corrected_old_baseline':129024,
             'old_meter_charge':0,'budget_credit_against_old_zero_charge':0,'new_accounting_liability':2120},
 'PE_bss':bss,'three_mutable_buffer_symbols':fixed_buffers,'three_mutable_buffer_bytes':311072,
 'additional_listed_nested_C_arrays':stack_arrays,'listed_nested_C_array_bytes':143360,
 'reservation_sum_only_bss_plus_listed_arrays':bss['virtual_bytes']+sum(stack_arrays.values()),
 'reservation_sum_is_measured_RSS':False,'R3_approved_limit':None,'R3_fit_or_overrun':'UNKNOWN',
 'known_prefix_content_bytes_only':prefix_contents,'remaining_gaps':gaps,
 'formal_source_read_credit':0,'formal_native_starts':0,'formal_quota_remaining':1,
 'V3_metadata_control_starts':0,'experimental_or_receiver_starts_this_script':0,'runtime_scope_clarification':'PENDING'}
D.mkdir()
with (D/'actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
report='''# V3 同构建静态费用：条件分项与未覆盖责任

本轮仅解析现有源码、账本和 PE/COFF，实验/接收角色启动为 0。运行范围澄清仍待答复。

| 项目 | 已核计算 | 能支持的结论 | 尚缺范围 |
|---|---:|---|---|
| 当前守卫自身同柄固定 | 20 次已命名收费，250073 请求字节 | 当前 249904 字节映像，三轮元数据，四块读取加 EOF | 创建/导入/实际解释器及外围费用 |
| 109 来源副本 | 872 次已命名收费，12208 字节 | 复制、首末元数据、关闭的既有段模型 | 段内另有 109 次 GetCurrentProcess，计量单位须统一 |
| 原监督者双快照 | 实际接口调用 6 次；未计请求 131144 字节 | 32768 WCHAR 路径缓冲导致的实际参数容量 | 旧零收费不能当成零费用 |
| 新双快照候选 | 接口仍 6 次；新增收费 2120 字节 | 当前冻结守卫路径域内，512 WCHAR 与三项计费 | 新候选未启用；全账户仍须补齐 |
| 双快照容量变化 | 比校正后旧参数包络减少 129024 字节 | 同责任、同阶段的参数容量减少 | 对旧零账的预算抵扣为 0，新账应增加 2120 |
| 守卫固定读取部分 | 条件 24757625 字节 | 109 源、双元数据/SD、身份、具名设置等列明部分 | 输出排空、短读、回退、失败及隐式费用 |
| 列明各主体请求合计 | 条件 25049706 字节 | 含新快照、复制和元数据接收端 | 全部遗漏责任尚未覆盖 |
| 距 32 MiB 未分配差值 | 条件 8504726 字节 | 仅列明部分的算术差值 | 可支配余量、正式适配与实际超额均 UNKNOWN |
| PE 中三块输出缓冲 | 311072 字节 | 实际 COFF 符号不重叠，位于 `.bss` | Python、堆、栈、进程流、管道和代码加载 |
| PE `.bss` | 317584 字节虚拟段 | 编译映像的固定虚拟布局 | 实测 RSS/Commit 与完整并存峰值 |

守卫固定分项使用 V394 的描述符容量与无 AccessCheck 回退路径，属于条件账。
元数据接收器没有执行正式 H/L/W 全读取及 R56 工作负载，这些费用仍在原目标内。
四次 ABI 正文的已知内容长度也不能替代 read_bytes 对应的原生请求上界。

另列调用链上的 C 数组 143360 字节；与 `.bss` 相加为 460944 字节的保守列示之和。
该和既不是整机并存峰值，也不是实测 RSS。Native R3 的 approved_limit 仍为 null，
CC02 其他实验曾用的 256/384 KiB 数值未转作这里的资格依据。

固定缓冲快照候选通过纯内存边界对照，当前冻结映像路径少于 512 个 UTF-16 单元；
更长路径在新候选中安全返回查询错误，旧泛化 helper 和原冻结入口保持原字节。
原始宽缓冲的未计费用先补账，避免将同一项作为节省重复抵扣。

结论：本轮补齐了可定位分项及真实计量缺口，联合 R1–R8 继续 UNKNOWN。
正式读取抵扣 0；正式 Native 启动 0、剩余 1；R56 14/20 和原 28/54 仍 NOT_RUN。
'''
with (D/'report.md').open('x',encoding='utf-8') as f:f.write(report)
print(json.dumps({'state':record['state'],'listed_requests':partial,'conditional_unallocated':unallocated,
 'bss_virtual_bytes':bss['virtual_bytes'],'three_buffers':311072,'formal_admission':False,'target_starts':0}))
