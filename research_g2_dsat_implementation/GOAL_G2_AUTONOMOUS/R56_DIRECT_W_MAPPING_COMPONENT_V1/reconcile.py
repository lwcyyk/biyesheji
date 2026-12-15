"""Seal the W-only component evidence and append one goal event."""
import datetime
import hashlib
import json
import os
from pathlib import Path

root = Path(__file__).resolve().parent.parent
here = Path(__file__).resolve().parent
record_raw = (here / "actual.json").read_bytes()
record = json.loads(record_raw)
parent = record["parent"]
w = parent["children"]["W"]
final = w["final"]
assert record["state"] == parent["state"] == "PASS_SCOPED_COMPONENT"
assert w["exit"] == 0 and w["communicate_completed"] and not w["stderr_bytes"]
assert len(w["mapped_rows"]) == 17 and all(r["same_ntstatus"] == 0 and r["section_access"] == 4 and r["section_closed"] for r in w["mapped_rows"])
assert final["mapping"]["negative_ntstatus"] == 0xC00000D4
assert final["probe"]["driver_guard_hits"] == 1 and final["probe"]["driver_main_called"] is False
assert not final["ctypes_loaded"] and parent["live_after"] == parent["retained"] == parent["file_pending"] == 0
pieces = {"keeper_sdk_requested_bytes": parent["counter"]["read_bytes"],
          "child_source_requested_bytes": final["explicit_source_read_requested"],
          "child_image_query_buffer_bytes": final["image_observation"]["explicit_buffer_requests"],
          "child_mapping_query_buffer_bytes": 17 * 60,
          "child_stdin_high_level_cap": 32769}
subtotal = sum(pieces.values())
price = {"schema": "r56-w-mapping-partial-price/1", "state": "PARTIAL_REQUEST_ACCOUNT",
         "actual_sha256": hashlib.sha256(record_raw).hexdigest(), "pieces": pieces,
         "subtotal": subtotal, "remaining_before_other_costs": 33554432 - subtotal,
         "keeper_sdk_calls": parent["counter"]["calls"], "child_source_calls": final["explicit_source_calls"],
         "child_mapping_calls": final["mapping"]["explicit_native_calls"],
         "child_stdin_actual_bytes": final["mapping"]["stdin_bytes"],
         "excluded": "process initialization, buffered-pipe native requests, stdout/stderr, other source reads, full W work, failure cleanup and other roles",
         "whole_formal_budget": "UNKNOWN", "formal_native_starts": 0}

def create(path, data):
    with path.open("xb") as fp:
        fp.write(data)
        fp.flush()
        os.fsync(fp.fileno())

def ref(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

create(here / "price_actual.json", (json.dumps(price, ensure_ascii=False, indent=2) + "\n").encode())
report_path = root / "R56_DIRECT_W_IMAGE_MAPPING_COMPONENT_ACTUAL_V1.md"
report = f'''# R56 W 导入探针与映像后备对象对照

普通账户保管方在同一次局部实验中持有 17 个文件和只读节；W 子进程使用重绑定 V2 L/W 候选、导入限制与冻结 Driver 原字节，完成导入语句和管道组件探针。实际加载的 17 个映像各完成一次同物比较，状态均为 0；错配对照为 `0xc00000d4`。节访问掩码为 4，子进程退出 0，双流收集完成，stdout {w["stdout_bytes"]} 字节、stderr {w["stderr_bytes"]} 字节；保管方记录的存活跟踪柄为 0。导入限制命中一次，未加载 ctypes，Driver main 未执行。

这是有范围的普通账户局部对照，候选 ABI 和 Python 源码仍位于普通研究目录；同物检查发生在模块初始化后，未证明初始化之前的全部来源可信，也未排除保管前已有的可写映射。W 完整工作、提升角色、四角色同一次完整资源预算与正式派发均未验收。记录中的 `communicate` 完成说明本次收集终结，不替代正式协议所需的独立 EOF 证明。

[局部请求账](R56_DIRECT_W_MAPPING_COMPONENT_V1/price_actual.json)包含保管 SDK 请求、子进程来源请求、映像与节查询缓冲及 stdin 高层上界，小计 {subtotal} 字节，距离 32 MiB 余 {33554432-subtotal} 字节。它不包含进程初始化、缓冲管道原生请求、输出、其他来源、完整 W 工作、失败收尾和其他角色；不可直接作为正式上界。保管 SDK 计数 {parent["counter"]["calls"]}，跟踪柄峰值 {parent["peak_handles"]}。

回证：[汇总](R56_DIRECT_W_MAPPING_COMPONENT_V1/actual.json)；[W stdout](R56_DIRECT_W_MAPPING_COMPONENT_V1/W.stdout.raw)；[W stderr](R56_DIRECT_W_MAPPING_COMPONENT_V1/W.stderr.raw)；[保管方 stdout](R56_DIRECT_W_MAPPING_COMPONENT_V1/parent.stdout.raw)。原 88 项封存失败继续 UNKNOWN，未重跑；正式 Native 启动 0 次、剩余 1 次，G2 继续 active。该接线复用标准 Windows 映像节与已有模块导入限制，未声称新研究机制。
'''
create(report_path, report.encode("utf-8"))

expected = {"GOAL_STATE.json": "5f4a2c5845666ace347ad5c129a5065fb201ec068b0d3bebb98282305df3fc10",
            "SOURCE_LOCK.json": "6bee792b2cea6057877ee7c3c274ab636cef73fceae81ae4915fb996522fb4f4",
            "EXECUTION_LOG.md": "996fee4b3fb338ddfd2050fbaf35f94a153df487e5c55d5d9ad4d376cead3ebf"}
old = {name: (root / name).read_bytes() for name in expected}
for name, data in old.items():
    assert hashlib.sha256(data).hexdigest() == expected[name], "ledger changed: " + name
items = [ref(here / name) for name in ("derive.py", "child_loader.py", "parent.py", "component.py", "actual.json", "price_actual.json", "parent.stdout.raw", "parent.stderr.raw", "W.stdout.raw", "W.stderr.raw")]
key = "r56_direct_w_image_mapping_component_actual_v1"
event = {"schema": "r56-direct-w-image-mapping-component/1", "at": datetime.datetime.now().astimezone().isoformat(),
         "scheduler_status_observed": "active", "state": "PARTIAL_WITH_UNKNOWN_88", "attempt88": "UNKNOWN_NO_RETRY",
         "report": ref(report_path), "items": items, "w_mapping_count": 17, "driver_main_called": False,
         "full_formal_R1_R8_proved": False, "formal_Native_starts": 0, "formal_Native_quota_remaining": 1,
         "whole_goal_completed": False}

def insert(raw, value):
    assert key not in json.loads(raw.decode("utf-8-sig"))
    end = raw.rfind(b"}")
    assert end >= 0 and not raw[end+1:].strip()
    out = raw[:end].rstrip() + b",\n  " + json.dumps(key).encode() + b": " + json.dumps(value, ensure_ascii=False, indent=2).encode() + b"\n" + raw[end:]
    json.loads(out.decode("utf-8-sig"))
    return out

new = {"GOAL_STATE.json": insert(old["GOAL_STATE.json"], event),
       "SOURCE_LOCK.json": insert(old["SOURCE_LOCK.json"], {"event": event, "items": items}),
       "EXECUTION_LOG.md": old["EXECUTION_LOG.md"] + b"\r\n\r\n## V299 - W guarded import image backing component\r\n\r\nOne ordinary keeper and a W import-only probe completed 17 same-backing checks and one mismatch control; V2 L/W binding and the Driver import guard were exercised without ctypes. ABI and source protection, initialization chain, full W work and joint budgets remain open. The earlier 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_W_IMAGE_MAPPING_COMPONENT_ACTUAL_V1.md.\r\n"}
for name, data in old.items():
    create(root / (name + ".PRE_V299.snapshot"), data)
for name, data in new.items():
    assert hashlib.sha256((root / name).read_bytes()).hexdigest() == expected[name]
    temp = root / (name + ".V299.new")
    create(temp, data)
    os.replace(temp, root / name)
receipt = {"state": "COMPLETE", "event": key, "old_sha256": expected,
           "new_sha256": {name: hashlib.sha256(data).hexdigest() for name, data in new.items()},
           "formal_Native_starts": 0, "quota_remaining": 1, "report": ref(report_path)}
create(here / "ledger_receipt.json", (json.dumps(receipt, ensure_ascii=False, indent=2) + "\n").encode())
print(json.dumps({"state": receipt["state"], "subtotal": subtotal, "remaining": 33554432-subtotal}, ensure_ascii=True))
