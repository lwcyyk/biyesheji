# 下一项行动

**明确授权一名 Ubuntu-24.04 管理执行者完成本次外部监督验收。** 当前探查账号为 `dcl-r6`（UID 999），无法写入 root 管理的 `/run`。本轮任务书将这些操作限定给已获授权的管理方，当前会话缺少对应的管理授权。 [现场权限与目录证据](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-04/evidence/ADMIN_PREFLIGHT.json)

供审批的最小范围如下。

> 授权 Codex 在 Ubuntu-24.04 内仅为 FAST-EXEC-04 使用本次所需的 root 操作，调用现有 systemd、cgroup v2、RLIMIT 和临时工作目录完成 T1–T7 无模型资格验收。仅在实测通过后，在 `/run/dcl-fo-exploratory` 受保护发布本次资格、执行授权证据和单次运行绑定，并通过同一受控管理范围启动和回收非 root worker。模型仍限 FAST-EXEC-03 已批准的 F1 一次及满足继续条件后的 F4 一次。系统写入限本次临时 unit、挂载和资格运行目录，研究证据写入本阶段 `evidence/`。

通过标准沿用冻结入口和原申请。实际负向验证、独立退出证据及原件导出均须完成，才能发布 Provider。 [冻结外部绑定条件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/evidence/FUTURE_EXTERNAL_BINDING_REQUEST.json)
