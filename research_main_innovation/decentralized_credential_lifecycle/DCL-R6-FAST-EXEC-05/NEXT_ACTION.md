# 下一项行动

**修订临时 unit 的挂载命名空间配置，并在新受控范围验收一次无模型 T1。** 首个阻断是冻结的 `ALL_OTHER_MOUNTS_READONLY_REQUIRED`。现有 systemd 配置下，工作 tmpfs 之外仍有 21 条 `rw` 挂载记录，实例以 21 退出。修复范围仅涉及一次性 unit 的私有挂载配置。应覆盖继承的系统挂载及 unit 自身产生的子挂载，在保留冻结输入、`/proc`、cgroup 读取和双流绑定的条件下，用 worker 自身 `mountinfo` 验证唯一可写挂载确为专用 tmpfs，并保全真实退出、清理与双流证据。 [首个失败原件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/evidence/T1_ACTUAL_EXECUTION.json) · [冻结检查](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:197)

所需独立授权限于上述临时挂载配置及一次新的无模型 T1 验收。FAST-EXEC-05 的一次性验收已依首失败规则结束。该修复无需再次申请同一 F1/F4 模型范围，任何实际模型启动仍须先完成全部资格。
