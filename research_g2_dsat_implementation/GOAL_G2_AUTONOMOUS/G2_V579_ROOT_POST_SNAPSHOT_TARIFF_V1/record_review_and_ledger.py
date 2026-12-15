"""Append scoped V579 evidence while preserving predecessor ledger bytes."""
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent

def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

def create(path, body):
    with path.open("xb") as out:
        out.write(body)
        out.flush()
        os.fsync(out.fileno())

def write_json(path, value):
    create(path, encoded(value))

def ref(path):
    body = path.read_bytes()
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}

def main():
    predecessor = json.loads((BASE / "G2_V578_PARTIAL_LEDGER_V1.json").read_bytes())
    assert predecessor["state"] == "COMMITTED"
    originals = {name: (BASE / name).read_bytes() for name in predecessor["new_sha256"]}
    for name, body in originals.items():
        assert sha256(body).hexdigest() == predecessor["new_sha256"][name], name
    tariff_path = HERE / "tariff.source.actual.v2.json"
    tariff = json.loads(tariff_path.read_bytes())
    assert tariff["finite_failure_costs"]["deferred"]["native_entries_upper"] == 644
    assert tariff["candidate_process_starts"] == 0
    review = {
        "schema": "g2-v579-root-post-snapshot-source-review/1",
        "reviewer": "/root/g2_current_root_receipt_bound_audit",
        "scope_verdict": "ACCEPT_SOURCE_FINITE_PUBLICATION_CLEANUP_ARGUMENT_WITH_LISTED_CORRECTIONS",
        "review_independence": "same-family", "acceptance_status": "provisional",
        "runtime_model_and_effort_independently_attested": False,
        "reviewer_executed_or_modified_candidates": False,
        "audited_source_hashes": {k: v["sha256"] for k, v in tariff["sources"].items()},
        "transferred_final_feedback": ref(HERE / "review.final.md"),
        "corrections_applied_to_derivation": [
            "finite sequence proof includes successful primary API plus failed final QPC",
            "one temporary file slot implies successful publication L<=63",
            "close admission before issued may add native2/clock2/trace1 without I/O",
            "receipt file counts are success1/2 and failed-create ranges0-1/0-2",
            "ordinary-only UNKNOWN Sleep replaces cleanup; lifetime remains UNKNOWN"],
        "reviewed_scope": "source formulas and finite failure argument; executor arithmetic checker is separately classified",
        "executor_checker_independently_reviewed": False,
        "full_R7_R8": "OPEN", "formal_native_starts": 0, "formal_native_remaining": 1,
    }
    review_path = HERE / "integrity.tariff.review.json"
    write_json(review_path, review)
    trace = BASE / ".aris/traces/experiment-audit/2026-12-04_run06"
    trace.mkdir(exist_ok=False)
    create(trace / "review.final.md", (HERE / "review.final.md").read_bytes())
    write_json(trace / "route.json", {
        "skill": "experiment-audit", "review_task": review["reviewer"],
        "route": "followup to existing fresh native reviewer; project configuration absent; canonical helper unavailable",
        "requested_model": "gpt-6-astra", "requested_reasoning": "ultra",
        "runtime_identity_independently_attested": False, "review_independence": "same-family",
        "acceptance_status": "provisional", "typed_result": ref(review_path),
        "trace_note": "Technical final response transcribed; native agent thread retains the original message. Source hashes and corrected proof retained. No candidate execution.",
    })
    witness = Path(r"D:\G2-CC02-FormalHostCode-V1\g2_private_observer_entry_v577.exit.json")
    site_paths = [BASE / "G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1/publisher.outer.intent.json",
                  BASE / "G2_NATIVE_FORMAL_ATTEMPT_577/management.result.json", witness]
    site = {str(path): path.exists() for path in site_paths}
    acceptance = {
        "schema": "g2-partial-acceptance/1", "revision": "V579", "predecessor": "V578",
        "state": "CURRENT_ROOT_FINITE_POST_SNAPSHOT_TARIFF_CLOSED_SOURCE_SCOPE_SITE_CANDIDATE_PENDING",
        "scheduler_state_observed": "active", "goal_complete": False,
        "formal_native_starts": 0, "formal_native_remaining": 1,
        "formal_R56": "NOT_RUN", "formal_28_54": "NOT_RUN", "V3_remaining": 0, "Keeper_remaining": 0,
        "formal_approved_resources": {f"R{i}": None for i in range(1, 9)},
        "source_tariff": ref(tariff_path), "source_proof": ref(HERE / "DERIVATION_V2.md"),
        "executor_arithmetic_checker": ref(HERE / "check_tariff_v2.py"),
        "independent_source_review": ref(review_path),
        "selected_scope": {"ordinary_outer_selected_envelope": 98, "deferred_outer_selected_envelope": 108,
                           "finite_failure_costs": tariff["finite_failure_costs"],
                           "candidate_source_or_cap_changes": 0, "candidate_process_starts": 0},
        "full_R7_R8": "OPEN_UNKNOWN", "complete_R1_R8": "OPEN",
        "site_action_status": site,
        "site_action": "V577 single console action already requested; no original process inferred from absent or intent-only evidence",
        "review_assurance": "same-family/provisional",
        "historical_UNKNOWN_and_used_quotas": "PRESERVED",
    }
    acceptance_path = BASE / "G2_V579_PARTIAL_ACCEPTANCE_V1.json"
    write_json(acceptance_path, acceptance)
    old_audit_path = BASE / "G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V7.json"
    audit = json.loads(old_audit_path.read_bytes())
    audit["schema"] = "g2-full-objective-acceptance-audit/8"
    audit["previous_audit"] = ref(old_audit_path)
    audit["current_V579"] = ref(acceptance_path)
    for row in audit["requirements"]:
        if row["id"] == "COMPLETE_R1_R8":
            row["current_facts"]["R7"]["current_finite_post_snapshot_tariff"] = {
                "evidence": ref(tariff_path), "body_formatter": "CLOSED_SOURCE_ONLY_128513",
                "ordinary_outer_envelope": 98, "deferred_outer_envelope": 108,
                "close_admission_retry_priced": True, "all_owner_pre_snapshot_and_lifetime": "OPEN"}
        if row["id"] == "ACTUAL_NATIVE_JOB_QUALIFICATION":
            facts = row["current_facts"]
            for role in ("ISSUER", "ENTRY"):
                facts["current_code_candidates"][role]["source_scope"] = "V575 actual protected publication accepted; full qualified production execution still pending"
    audit_path = BASE / "G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V8.json"
    write_json(audit_path, audit)
    create(BASE / "G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V8.md", (
        "# 原目标验收状态 V579\n\n"
        "沿用 V7 的完整需求清单和已实测范围。CC02 合成四阶段与正式两案通过范围复用。\n\n"
        "本轮新增当前 ROOT 快照后有限发布／清理的源码计费：普通／deferred 算术外包络98／108，"
        "覆盖关闭准入失败重试的额外 native2、clock2、trace1。正文静态界128513继续复用。"
        "独立审阅为 same-family/provisional；静态算术记录与真实角色回证分别登记。\n\n"
        "V577现场动作已请求，实际回证尚待；完整G4/B–H、所有角色R1–R8、正式资源八项数值、"
        "Native及两套正式回归仍待。UNKNOWN保管时长保持UNKNOWN。\n\n"
        "正式Native启动0／剩余1；R56正式14/20及原28/54均NOT_RUN；V3／Keeper余额0。"
        "Goal服务active，完整目标保持INCOMPLETE。逐项证据与限制见同名JSON。\n"
    ).encode("utf-8"))
    entry = {"result": ref(acceptance_path), "state": acceptance["state"], "scheduler_state": "active",
             "goal_complete": False, "formal_native_starts": 0, "formal_native_remaining": 1,
             "formal_R56": "NOT_RUN", "original_28_54_formal": "NOT_RUN",
             "current_full_objective_audit": ref(audit_path)}
    key = "g2_v579_current_root_post_snapshot_source_tariff"
    goal = json.loads(originals["GOAL_STATE.json"])
    lock = json.loads(originals["SOURCE_LOCK.json"])
    assert key not in goal and key not in lock
    goal[key] = deepcopy(entry)
    lock[key] = deepcopy(entry)
    goal["scheduler_state"] = "active"
    goal["phase_reason"] = (
        "V579：V575五件保护发布已通过范围复用；V578当前ROOT正文静态界128513。"
        "本轮闭合有限发布/清理计费，普通98/deferred108外包络覆盖关闭准入失败的额外native2/clock2/trace1。"
        "V577现场候选回证待；全角色联合资源与UNKNOWN生命周期开放。Goal服务active，Native0/余1，两正式回归待。")
    log = originals["EXECUTION_LOG.md"] + (
        "\n\n### V579 — 当前ROOT快照后有限发布／清理计费\n\n"
        "三份源码SHA复核一致，原稿保留，V2推导覆盖末次QPC失败后主调用成功并继续执行、"
        "关闭准入先耗时钟后失败及清理再试、成功发布需临时空槽。成功L<=63给出selected97/107，"
        "trace98/108、native584/644、clock293/323；保守98/108及6倍/3倍外包络仍足够。"
        "Source请求普通128514／deferred生产者287，独立keeper正文128514另计，零读折扣；"
        "metadata2224/3360、write128513/128799。失败文件新增0-1/0-2。"
        "UNKNOWN子树仅普通分支以Sleep替代release_all，持续时间继续UNKNOWN。"
        "源码审阅同系列暂定，执行者算术checker真实返回PASS，属静态计算，角色运行0。"
        "完整R7/R8与全角色R1–R8、正式八项资源值仍待；V577现场动作已请求，原始回证待。"
        "Goal服务active；Native0/余1，正式R56和原28/54待，V3/Keeper余0，旧UNKNOWN保持。"
        "验收G2_V579_PARTIAL_ACCEPTANCE_V1.json。\n"
    ).encode("utf-8")
    bodies = {"GOAL_STATE.json": encoded(goal), "SOURCE_LOCK.json": encoded(lock), "EXECUTION_LOG.md": log}
    snapshots = {}
    stages = {}
    for name, body in originals.items():
        path = BASE / ("V579_PRE_" + name)
        create(path, body)
        snapshots[name] = ref(path)
        stage = BASE / (name + ".v579.stage")
        create(stage, bodies[name])
        stages[name] = stage
    intent = {"revision": "V579", "predecessor": "V578", "acceptance": ref(acceptance_path),
              "previous_sha256": predecessor["new_sha256"], "snapshots": snapshots,
              "new_sha256": {name: sha256(body).hexdigest() for name, body in bodies.items()},
              "state": "STAGED"}
    write_json(BASE / "G2_V579_PARTIAL_LEDGER_INTENT_V1.json", intent)
    for name, body in originals.items():
        assert (BASE / name).read_bytes() == body, name
    for name, stage in stages.items():
        os.replace(stage, BASE / name)
    for name, digest in intent["new_sha256"].items():
        assert ref(BASE / name)["sha256"] == digest, name
    intent["state"] = "COMMITTED"
    write_json(BASE / "G2_V579_PARTIAL_LEDGER_V1.json", intent)
    print(json.dumps({"state": "COMMITTED", "revision": "V579", "formal_native_starts": 0,
                      "formal_native_remaining": 1, "site_evidence_present": site}))

if __name__ == "__main__":
    main()
