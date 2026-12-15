"""Build a source-pinned evidence addendum for the unchanged G2 objective."""
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
REF32 = 32 * 1024 * 1024


def need(value, label):
    if not value:
        raise ValueError(label)


def read_bound(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as handle:
        body = handle.read(reference['bytes'] + 1)
    need(len(body) == reference['bytes'] and sha256(body).hexdigest() == reference['sha256'],
         f'ACCEPTANCE_SOURCE_CHANGED:{path.name}')
    return body


def frozen(name, size, digest):
    return {'path': str(BASE / name), 'bytes': size, 'sha256': digest}


def data(reference):
    return json.loads(read_bound(reference))


def create(path, raw):
    with path.open('xb') as handle:
        handle.write(raw)


def link(reference, label):
    return f'[{label}](<{reference["path"].replace(chr(92), "/")}>)'


def main():
    references = {
        'predecessor_thesis': frozen('G2_THESIS_ENGINEERING_EVIDENCE_V3.md', 6440, 'b3358645d16f2756c8c241df7a59434a473188a0c937a3ca1b853d4ee594382b'),
        'requirement_predecessor': frozen('G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V9.json', 30046, '33baa3417fd005da8289b5156b267b223396ca9f99375293a210953889a79dc1'),
        'current_footprint': frozen('G2_V597_COLD_SOURCE_FOOTPRINT_V1/source_footprint.actual.json', 57790, '4dae2b0c3d62f078b46153489c4f8f2fdfe8913cb0676f6efc1003d55d0db945'),
        'route_comparison': frozen('G2_V597_COLD_SOURCE_FOOTPRINT_V1/source_route_comparison.actual.json', 2020, '32275d7712812ba693d056d2bd65e6fb596d1e85e913661916ca1a74a9a1b170'),
        'R47_preQPC': frozen('G2_V585_R47_PRE_QPC_READ_AUDIT_V1/read_floor.actual.json', 5994, '8caede7bffb34110435efb07a2f2de1e55665767d33e448a7f5b15f3e3892652'),
        'R56_W_archive': frozen('G2_V586_R56_W_EVIDENCE_COST_JOIN_V1/archive_cost_join.actual.json', 7215, '4c9f15eb1e08b41f402a7bbe76d24a4164125ac6733796c5a7cf89380b3b194d'),
        'late_failure': frozen('G2_V596_P14_BH_FRONTIER_CONTROL_V1/frontier_and_copies.actual.json', 8534, '3b2f62b88d88c5e70a841ec48cf6f3817788c78904787d27a86f215499b71497'),
        'retained_instance': frozen('G2_V588_V577_CONSOLE_CUSTODY_READBACK_V1/manager_counter_sample.actual.json', 1921, '7f49b514ce7f15af9a23816d2ef68b8d5342dd7d801b3f6d475e7410b539a103'),
    }
    read_bound(references['predecessor_thesis'])
    baseline = data(references['requirement_predecessor'])
    requirements = {row['id']: row for row in baseline['requirements']}
    references['CC02_synthetic'] = requirements['CC02_SYNTHETIC_FOUR_PHASE']['evidence'][0]
    references['CC02_real'] = requirements['CC02_FORMAL_TWO_CASE_RECOVERY']['evidence'][0]
    synthetic = data(references['CC02_synthetic'])
    real = data(references['CC02_real'])
    footprint = data(references['current_footprint'])
    route = data(references['route_comparison'])
    r47 = data(references['R47_preQPC'])
    r56 = data(references['R56_W_archive'])
    frontier = data(references['late_failure'])
    custody = data(references['retained_instance'])
    need(synthetic['result'] == 'PASS' and synthetic['R1']['realOrderedPhases'] == 4 and
         synthetic['R1']['allExitZero'] and synthetic['scope'] == 'PROCESS_RECREATION_ONLY', 'CC02_SYNTHETIC_SCOPE')
    need(real['state'] == 'PASS' and len(real['checks']) == 156 and all(item['state'] == 'PASS' for item in real['checks']) and
         [row['case'] for row in real['formal_cases']] == ['CASE_A', 'CASE_B'] and
         all(row['state'] == 'PASS' for row in real['formal_cases']) and not real['public_results_used_as_formal'],
         'CC02_TWO_FROZEN_CASES')

    pe = [row for row in footprint['selected_sources'] if 'named_PE_mapping' in row['observed_by']]
    need(len(pe) == len({row['identity'] for row in pe}) == 31, 'PE_COLD_IDENTITY_SET')
    pe_requests = sum(row['bytes'] + 1 for row in pe)
    native_open_route = next(row for row in route['routes'] if row['route'] == 'audit_open_and_named_PE')
    merged = native_open_route['issuer_union']['body_plus_EOF_requested']
    crypto = next(row for row in pe if Path(row['path']).name == 'libcrypto-3.dll')
    crypto_removed_projection = merged - (crypto['bytes'] + 1)
    need((pe_requests, merged, crypto_removed_projection) == (37908663, 41899848, 36670423),
         'NATIVE_READ_ATTRIBUTION_CASES')
    cold_new = {'current_named_PE_files': len(pe), 'PE_only_full_file_and_EOF_requests': pe_requests,
                'PE_only_gap_against_reference': pe_requests-REF32, 'merged_open_PE_and_issuer_requests': merged,
                'conditional_merged_requests_without_only_libcrypto_body_and_EOF': crypto_removed_projection,
                'conditional_gap_without_only_libcrypto': crypto_removed_projection-REF32,
                'scope': 'counterfactual fixed full-file route from observed ordinary startup; no DLL removed and no read credit'}

    r47_rows = r47['V543_152_catalogue_static_price']
    r56_rows = r56['conditional_unchanged_R2_reference_comparison']
    r56_subject = r56['same_W_archive']
    need(r47_rows['requested_bytes_minimum'] == 47539164 and r47['formal_28_54_runs'] == 0,
         'R47_CONDITIONAL_NOT_FORMAL')
    need(r56_subject['variants'] == 20 and r56_subject['injections'] == 37 and r56_subject['callbacks'] == 66 and
         r56_rows['partial_plus_inventory_calls'] == 10504 and r56['formal_R56'] == 'NOT_RUN',
         'R56_COMPONENT_NOT_FORMAL')
    need(frontier['whole_B_H'] == 'OPEN' and frontier['formal_R7_approved'] is None and
         custody['state'] == 'ORIGINAL_INSTANCE_LIVE_AFTER_COUNTER_SAMPLE', 'NATIVE_REMAINING_CONDITIONS')

    current = [{**row, 'original_scope_retained': True} for row in baseline['requirements']]
    support = {
        'CC02_SYNTHETIC_FOUR_PHASE': ['CC02_synthetic'], 'CC02_FORMAL_TWO_CASE_RECOVERY': ['CC02_real'],
        'CC01_DOMAIN_AND_PATCH': ['late_failure'], 'SOURCE_CONTINUITY_AND_RECOVERY': ['current_footprint', 'retained_instance'],
        'FORMAL_ISSUER_RECEIPT': ['retained_instance'], 'QUALIFIED_ENTRY_AND_CONTINUOUS_RSS': ['retained_instance'],
        'COMPLETE_R1_R8': ['route_comparison', 'late_failure', 'R47_preQPC', 'R56_W_archive'],
        'ACTUAL_NATIVE_JOB_QUALIFICATION': ['requirement_predecessor'],
        'R56_ONE_SUITE_14_TEMPLATES_20_VARIANTS': ['R56_W_archive'],
        'ORIGINAL_28_TESTS_54_VARIANTS': ['R47_preQPC'],
        'THESIS_LEVEL_REPRODUCIBLE_COMPLETE_EVIDENCE': ['predecessor_thesis', 'route_comparison', 'late_failure']}
    need(set(support) == set(requirements), 'ORIGINAL_REQUIREMENT_SET')
    for row in current:
        row['V598_selected_support'] = {key: references[key] for key in support[row['id']]}
    still_open = [row['id'] for row in current if row['current_status'] == 'INCOMPLETE']
    need(len(current) == 11 and len(still_open) == 9, 'FULL_OBJECTIVE_REMAINS_UNMET')

    report = {'schema': 'g2-v598-current-acceptance-and-claims-index/1',
              'state': 'SOURCE_PINNED_SCOPED_CLAIMS_COMPLETE_G2_INCOMPLETE', 'objective': baseline['objective'],
              'source_evidence': references, 'requirements': current, 'open_requirement_ids': still_open,
              'cold_named_images_only_comparison': cold_new,
              'complete_formal_roles_or_approval_inferred_from_components': False,
              'formal_native_starts': 0, 'formal_native_remaining': 1, 'formal_R56': 'NOT_RUN', 'formal_28_54': 'NOT_RUN',
              'formal_approved_resources': {f'R{i}': None for i in range(1, 9)}, 'full_goal_complete': False,
              'results_claim_support': 'two CC02 completion scopes supported; counterexamples scoped; final G2 completion unsupported',
              'new_experimental_starts': 0, 'V3_remaining': 0, 'Keeper_remaining': 0,
              'site_dependencies': ['V591 exact protected publication original, witness and independent readback',
                                    'V577 original console readback and retained disposition evidence']}
    create(HERE / 'current_acceptance_and_claims.json', (json.dumps(report, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))

    text = f'''# G2 工程证据补记（V598）

本补记承接 V3 工程验证正文和原 G2 验收范围。两项 CC02 结果可用于各自限定的论述。完整 G2 仍有九项验收未闭合，正式 Native 的唯一运行额度尚未消费。{link(references['predecessor_thesis'], '前一证据版本')}

CC02 合成实验的第十次尝试中，ObserverBefore、Writer、Recovery 与 ObserverAfter 按顺序实际执行，四个角色均退出 0。原进程终态、回证和 R1–R8 均在该次冻结范围内验收。结论适用于进程重建，Windows 重启和断电耐久性仍需各自证据。{link(references['CC02_synthetic'], '四阶段原验收')}

CASE_A 与 CASE_B 的冻结范围是 Policy。两次独立恢复已验收，156 是同一验收记录中的检查项数，实验单位仍是两案。该结果可支持对于两个具名拒绝场景的恢复结论。Approval、承载准备与正式 Native 的范围各自独立。{link(references['CC02_real'], '两案原验收')}

R56 已取得同一个普通 W 的 14 模板、20 变体、37 注入和 66 回调组件回证。现有 77 件产物的清单及回读已关联到 W 的原始双流和原过程。本项没有完整 ROOT/H/L/W 的现场派发。原 28 项／54 变体的 R47 对照在一个 201 字节文件上复现了旧准入漏计 EOF 的情况，22 件系统对象的旧计数也已对上。上述对照分别支持同一 W 的组件行为和前置读账纠正。两套正式回归均待运行。{link(references['R56_W_archive'], 'R56 同一 W 回证')} · {link(references['R47_preQPC'], 'R47 读账对照')}

当前 Native 的普通冷启动观察记录了 31 个映像路径。若逐件完整读取其清单中的物理正文并各请求一次 EOF，单是这批映像就需 **{pe_requests:,} 字节**，较 32 MiB 参考多 **{pe_requests-REF32:,} 字节**。把审计打开的文件、命名映像和发行者清单按 File ID 归并后，条件请求为 **{merged:,} 字节**。即使只从这个账面条件中去掉 `libcrypto-3.dll` 的正文及 EOF，仍需 **{crypto_removed_projection:,} 字节**。三项数值均为固定全读路线的请求下界，冷启动没有逐个重新读取映像并证明其中已消费的代码，也未建立未来选择子集的来源权源。{link(references['current_footprint'], '冷启动原始观测')} · {link(references['route_comparison'], '来源计费比较')}

P 的晚回执失败对照把写入和读入数据替换为内存流，保留冻结的错误处理路径，用原版本 CPython 实际渲染异常组。预设预算下，37,186 和 37,187 字节的相邻前缀分别使 P 产物刚好容纳和超出 3 字节。同一个 4,096 字节被拒块在非帧路径渲染为三份十六进制文本，在帧路径为两份。该结果约束具名失败前缀的证据开销。发生频率、全域最大值、真实失败是否与其他保留对象同窗，均需同构建正式取证。{link(references['late_failure'], '相邻边界与拒绝分支实测')}

V577 的原管理进程经 PID、创建 FILETIME 和映像匹配，重开的只读查询句柄在采样前后都报告存活。该次观测可引用工作集和 Pagefile 峰值，无法补出原控制台持有的终态、两个 EOF 或完整进程树 R5。原尝试保持 UNKNOWN，V591 发布回证仍待原控制台。{link(references['retained_instance'], 'V577 只读采样')}

正式 Native 启动 0 次，剩余 1 次。正式资源八项仍无实际批准值。归档索引按原 11 项要求列出证据、适用范围及缺失项。
'''
    create(HERE / 'G2_V598_ENGINEERING_CLAIMS_ADDENDUM.md', text.encode('utf-8'))
    print(json.dumps({'state': report['state'], 'requirements': len(current), 'open': len(still_open),
                      'named_PE_read_floor': pe_requests, 'gap_if_only_crypto_removed': crypto_removed_projection-REF32,
                      'formal_native_starts': 0}))


if __name__ == '__main__':
    main()
