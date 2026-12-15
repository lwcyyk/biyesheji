"""Build or recheck a scoped, source-bound thesis evidence cut."""

from hashlib import sha256
import json
import os
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ANCHORS = {
    "prior_thesis": ("G2_V424_THESIS_EVIDENCE_ACCEPTANCE_V1.json", "b567c4cba924ecfc85c94d02e079bbf27f602ac0ab18dea1d930eeb2bb17ee80"),
    "four": ("CC02_FOUR_PHASE_ATTEMPT10_R1_R8_FINAL_ACCEPTANCE_V1.json", "08054f50005e472ae2c993aa8120e9a84cae7d9c8ea1e5bb760b1a9a81d817d1"),
    "two": ("CC02_FORMAL_ACTUAL_TWO_CASE_FINAL_ACCEPTANCE_V2.json", "566b3f5fb8174cfd835f7d03b4c527e63ac190283b26a8d6bd0dfe21abc6ebcc"),
    "v3": ("R56_V3_EMPIRICAL_ACCEPTANCE_V1.json", "545a79b2c7546915276468d737441eb12873dda6443c0cc5f2e33e4bacfd216d"),
    "keeper": ("G2_V417_KEEPER_PREFLIGHT_V1/outside_host_preflight.actual.json", "345f8397ed534206278805bce7cf327fbc68734a406584d1de5b704b8c4af223"),
    "epoch": ("G2_V423_OUTER_TERMINAL_EPOCH_ACCEPTANCE_V1.json", "fac25b97db8fc2545f2edd71e69bac2996fa3032ccce520cdaf0bf53adf338c0"),
    "r56": ("G2_V947_R56_V941_CURRENT_SERIAL_LEASE_CHAIN_V1/independent_acceptance.actual.json", "46025c05add62713e3ccdb83cdc6147cbe6bebee681528f342d1a3712f89f020"),
    "r56_short": ("G2_V1000_R56_V941_LIVE_PARTIAL_RELEASE_CUSTODY_V1/fixture.actual.json", "277f814852ec39f608c3f195b76c6d4c2875ef686a14d3efdca0a05db3a6533f"),
    "r56_R2": ("G2_V1002_R56_CURRENT_V941_FORMAL_TOPOLOGY_R2_REBIND_V1/R56_current_conditional_topology.actual.json", "ce345ad68f6614a2d8a4d3ea25046106d149d6f5dd89cce52c79ee3e3fcdf1b7"),
    "r47_models": ("G2_V977_R47_R957_CURRENT_NORMAL_AND_SHORT_WRITE_MODEL_V1/paired_model_readback.actual.json", "e7285d9029a97502303944d5eb6a057c4bb281708414c6f5e32786842eac7670"),
    "r47_cutoff": ("G2_V997_R47_R997_FAILURE_FRAME_LIVE_CUTOFF_CONTROL_V1/failure_frame_live_cutoff.actual.json", "f01a1bfba7a118a11437a8b31d0fd8e22520bf7b4bfad6021462f23fb2225b80"),
    "R3": ("G2_V987_NATIVE_V971_R3_NATIVE_NAMED_STORAGE_V1/compiled_named_storage.actual.json", "f4bd2f1d4665e69f9aa82503265a83af5e8ec5bc420bf2390417554ea2f259ec"),
    "R5": ("G2_V991_NATIVE_Y_SAME_ORIGINAL_R5_TRANSITION_CONTROL_V1/native_Y_same_original.actual.json", "82a9f8d84d1022ce46748350b55e56d98df560120c9b6a14ddb0e498d8bda6e9"),
    "BH": ("G2_V969_NATIVE_JOINT_BH_OWNER_RESERVATION_V1/owner_retention_controls.actual.json", "1e04dc7f96e97ef6d2b12061b941e9e983ed11e9fbb8549f8dc0453a15d4da06"),
    "ledger": ("G2_V1003_PARTIAL_LEDGER_V1.json", "fb41e37f50f94a134ddd8452d1843a3c679808e43a71f6357dce5360663180b0"),
}


def load(relative, digest):
    path = ROOT / relative
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest, path
    return json.loads(raw), {"path": relative, "bytes": len(raw), "sha256": digest}


def write_or_check(path, data, write):
    if write:
        with path.open("xb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
    else:
        assert path.read_bytes() == data, path


def collect():
    observed, refs = {}, {}
    for name, (path, digest) in ANCHORS.items():
        observed[name], refs[name] = load(path, digest)
    four, two, v3, keeper = (observed[name] for name in ("four", "two", "v3", "keeper"))
    assert four["result"] == "PASS" and four["scope"] == "PROCESS_RECREATION_ONLY"
    phases = ["ObserverBefore", "Writer", "Recovery", "ObserverAfter"]
    assert list(four["phaseStatuses"]) == phases and all(value == "PASS" for value in four["phaseStatuses"].values())
    assert four["actualAttempt"] == 10 and four["allRequirementsPassed"] and four["fourPhaseObjectiveComplete"]
    assert two["state"] == "PASS" and two["goal_complete"]
    assert len(two["checks"]) == 156 and all(item["state"] == "PASS" for item in two["checks"])
    assert [(item["case"], item["state"]) for item in two["formal_cases"]] == [("CASE_A","PASS"),("CASE_B","PASS")]
    assert v3["keeper_sources_first_final_closed"] == 109 and v3["all_originals_terminal"] and v3["all_streams_EOF"] and v3["original_handles_released"]
    assert keeper["state"] == "PASS_OUTSIDE_SOURCE_PREFLIGHT_ONLY" and keeper["keeper"]["protected_chain_count"] == 3
    assert keeper["keeper"]["provider_count"] == 11 and keeper["keeper"]["entry_starts"] == 0 and not keeper["formal_issuer_qualified"]

    verdicts = {key:item["verdict"] for key,item in observed["epoch"]["actual"].items()}
    assert list(verdicts.values()) == ["TIMELY_LOCAL_COMPLETION_OBSERVED","LATE_TERMINAL_PROVED","UNKNOWN"]
    r56, short = observed["r56"], observed["r56_short"]
    assert [r56["template_count"], r56["variant_count"], r56["fault_arms"], r56["callbacks"]] == [14,20,37,66]
    assert r56["current_originals_held"] == 106 and r56["serial_image_leases_closed"] == 17
    assert r56["T01_consumed_python_sources"] == 4 and r56["T01_same_backing_extensions"] == 2
    assert r56["issuer_final_release_same_attempt"] and not r56["formal_acceptance"]
    assert all(part["stdout_EOF"] and part["stderr_EOF"] and part["original_closed"] for part in r56["original_roles"].values())
    assert short["issuer_window"]["lease_costs"]["final_wire_bytes"] == 11 and short["receiver_report"]["state"] == "UNKNOWN_NO_RETRY"
    assert observed["r56_R2"]["conditional_selected_range_requests"] == [33675714,33675718]
    assert observed["r56_R2"]["actual_formal_overrun"] == "UNKNOWN"

    models, cutoff = observed["r47_models"], observed["r47_cutoff"]
    assert models["state"] == "BOTH_CURRENT_ORDINARY_MODEL_ARCHIVES_VERIFIED"
    for trial in models["trials"].values():
        assert trial["bounded_model_results"] == {"cases": 28,"variants": 54,"T20_phases": 8} and trial["dual_eof"]
    assert models["trials"]["first_failure"]["uncertainty_retained"]
    assert cutoff["archive_tail"]["state"] == "UNKNOWN_NO_RETRY"
    assert cutoff["archive_tail"]["same_original_failure_frame_bytes"] == 628 and cutoff["supervisor_scope"] == "WORKSPACE_SOURCE_ONLY"
    assert cutoff["supervisor_dual_EOF"] and all(cutoff["child_dual_EOF"].values())

    named, memory, bh = (observed[name] for name in ("R3","R5","BH"))
    assert named["conditional_all_four_native_owners_same_window"]["minimum_selected_reservation_bytes"] == 9023857
    assert not named["conditional_all_four_native_owners_same_window"]["actual_joint_window_known"]
    assert memory["working_set_winerror"] == 1314 and memory["original_closed"] and memory["job_stayed_empty"]
    assert bh["conditional_current_build_account"]["fixture_document_widths"]["remaining_bytes"] == -87324
    assert bh["actual_formal_overrun"] == "UNKNOWN"

    accepted = observed["ledger"]["acceptance"]
    acceptance, acceptance_ref = load(str(Path(accepted["path"]).relative_to(ROOT)), accepted["sha256"])
    refs["scope"] = acceptance_ref
    assert observed["ledger"]["state"] == "COMMITTED" and acceptance["revision"] == "V1003"
    assert not acceptance["goal_complete"] and not acceptance["formal_dispatch_allowed"]
    assert [acceptance["formal_native_starts"],acceptance["formal_native_remaining"]] == [0,1]
    assert acceptance["formal_R56"] == acceptance["formal_28_54"] == "NOT_RUN"
    assert acceptance["formal_approved_resources"] == {f"R{i}":None for i in range(1,9)}
    return observed, refs, acceptance


def material(values, refs, acceptance):
    def link(name, label):
        return f"[{label}](../{refs[name]['path']})"

    short = values["r56_short"]
    cutoff = values["r47_cutoff"]
    cases = [
        {"name":"CC02 合成四阶段","scope":"原进程重建","state":"PASS_FROZEN_SCOPE","sources":["four"]},
        {"name":"CC02 冻结 Policy 两案","scope":"CASE_A 与 CASE_B","state":"PASS_FROZEN_SCOPE","sources":["two"]},
        {"name":"V3 与 Keeper","scope":"各自来源诊断","state":"PASS_SCOPED_ONLY","sources":["v3","keeper"]},
        {"name":"正式发行者和 Native 进程链","scope":"现行正式准入","state":"INCOMPLETE","sources":["R3","R5","BH","scope"]},
        {"name":"正式 R56 14／20","scope":"同一 W 正式整案","state":"NOT_RUN","sources":["r56","r56_short","r56_R2","scope"]},
        {"name":"正式 R47 28／54","scope":"原 Driver 正式整案","state":"NOT_RUN","sources":["r47_models","r47_cutoff","scope"]},
        {"name":"联合 R1–R8","scope":"各正式链正常与首败","state":"INCOMPLETE","sources":["R3","R5","BH","r56_R2","scope"]},
    ]
    index = {"schema":"g2-v1004-thesis-evidence-cut/1","state":"SCOPED_DRAFT_FORMAL_G2_OPEN","cut":"V1003","sources":refs,
             "scope_rows":cases,"formal_native_starts":acceptance["formal_native_starts"],
             "formal_native_remaining":acceptance["formal_native_remaining"],
             "formal_R56":acceptance["formal_R56"],"formal_R47":acceptance["formal_28_54"],
             "formal_approved_resources":acceptance["formal_approved_resources"],"whole_goal_complete":False,
             "new_experiment_starts":0}
    report = f"""# G2 工程验证的论文证据草稿

本稿固定在 V1003 证据截面。评估对象为已冻结的 Windows 合成场景，观察量包括原进程身份和终态、两路原文及各自 EOF、物理文件身份、读取请求及写入留存。统计单位以各条回证中的独立尝试为准。复核脚本检查源摘要并重算本稿事实，运行复核不启动试验。 {link("prior_thesis","V3 证据章节")} · {link("scope","V1003 验收状态")}

## 已验收的冻结场景

CC02 合成尝试 10 的 ObserverBefore、Writer、Recovery、ObserverAfter 按冻结顺序通过，R1–R8 验收均通过。结论覆盖该输入的进程重建及对应证据完整性。系统重启和断电条件下的持久性尚未建立。 {link("four","四阶段验收")}

CC02 的 CASE_A 与 CASE_B 均通过 Policy 两案恢复验收，共 156 项检查。独立尝试数为两案。适用范围是该 Policy 边界和该次 Windows 来源、进程与回证约束。 {link("two","两案验收")}

V3 诊断终态确认了 109 项来源首末关闭。Keeper 预检核对了 11 项来源提供者和 3 个保护映像，Entry 启动 0 次。两组结果用于各自的来源和原件保管范围，当前正式发行者资格仍待实测。 {link("v3","V3 原始回证")} · {link("keeper","Keeper 原始预检")}

## 当前路径的普通实测

| 场景 | 实测结果 | 适用范围和待证项 |
|---|---|---|
| R56 正向 | 同一 W 完成 14 组、20 变体、37 次故障注入和 66 次回调。确认 106 项来源和 17 项租约，T01 核对 4 份 Python 正文与 2 个实载扩展。 | V947 普通夹具的四原进程终态、双流及来源保管。正式外层、发行者和完整资源账仍待。 {link("r56","正向原始回证")} |
| R56 首败 | 17 项租约回收后，仅接收计划 12 字节中的 11 字节，最终放行保持 `UNKNOWN_NO_RETRY`。 | V1000 普通对照，两原进程终态和双流已封存。该次没有执行正式 W。 {link("r56_short","短放行回证")} |
| R47 正向与短写 | 当前 R957 的两个普通模型各有 28 案、54 变体及 T20 八相封存，监督器分别退出 0 和 1。 | 两次普通模型，首次短写的未确认前缀按原次保留。正式 Driver 与外层资格待验。 {link("r47_models","模型成对回证")} |
| R47 工作截止 | 工作区 R997 在约 {cutoff["elapsed_to_terminate_call_seconds"]:.6f} 秒处置自有 Job，失败帧 {cutoff["archive_tail"]["same_original_failure_frame_bytes"]} 字节，同次尾标记的独立读柄在 {cutoff["archive_tail"]["marker_read_close_seconds"]:.6f} 秒关闭。 | 归档结果为 `UNKNOWN_NO_RETRY`，工作区来源已核验。保护发布及正式 R8 尚待。 {link("r47_cutoff","截止回证")} |

## 条件推导与反例

三个固定终态对照在相同的退出码和双流原文字节投影下，分别得到按时完成、确证超时和无法判定。对照表明，单靠该投影无法区分三个场景；原进程上的同域时钟及 EOF、回读和关闭观测提供了区分依据。该结论限于这组输入与观察模型。 {link("epoch","原进程时序对照")}

R56 沿用既定共享读取与角色拓扑，当前来源替换后的选定 R2 条件量为 33,675,714–33,675,718 字节。与历史 32 MiB 对照相比，预算证明缺口为 121,282–121,286 字节。正式实际超限仍为 `UNKNOWN`。 {link("r56_R2","条件账")} 

V971 的 S、ROOT、Entry 和 issuer 同窗时，编译求值得到的具名数据与栈预留下界为 9,023,857 字节。实际并存、复制句柄峰值以及 Python 外层仍待实测。另一个空 Job 对照在当前普通令牌下尝试增加工作集设置，实际返回 Win32 1314，原提交限制保持。该结果只覆盖该普通令牌。 {link("R3","编译存储值")} · {link("R5","空 Job 原件回证")}

两个局部 R7 计费器各自通过时，普通对照在同一目录留存了 16,384 字节，比夹具上限多 1 字节。联合预留候选在创建前拒绝该配置。正式同次 B–H 仍需完整发布者与归档角色的额度和实测。 {link("BH","联合预留反例")}

## 当前验收边界

Native 正式启动 0 次，余 1 次。R56 正式 14／20 与原 R47 正式 28／54 均未运行，R1–R8 正式批准值为空。正式结果用于估计总体故障、时延或较大规模行为前，还需要各自的完整同次回证和相应实验设计。 {link("scope","冻结截面账本所指的验收记录")}
"""
    return index, report


mode = sys.argv[1:]
assert mode in (["--freeze"], [])
data, references, acceptance = collect()
index, report = material(data, references, acceptance)
write_or_check(HERE / "thesis_evidence_index.actual.json",
               (json.dumps(index,ensure_ascii=False,indent=2)+"\n").encode("utf-8"), bool(mode))
write_or_check(HERE / "G2_THESIS_ENGINEERING_EVIDENCE_V4.md", report.encode("utf-8"), bool(mode))
print(json.dumps({"state":index["state"],"roots_verified":len(references),"cut":index["cut"],
                  "experiments_started":0,"formal_complete":False}))
