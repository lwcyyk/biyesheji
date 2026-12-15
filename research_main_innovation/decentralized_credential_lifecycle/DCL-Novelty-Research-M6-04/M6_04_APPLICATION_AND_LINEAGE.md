# M6-04 应用与请求关联证据

2026-11-18，Asia/Shanghai。**三个候选已查完，满足业务提交证据门的应用为 0。** 本轮只检查 HomeworkFlow、Temporal resource_pool 和 Temporal ticket_triage。Casdoor 和 Keycloak 沿用 M6-03 的认证服务证据，未作为业务应用计入。未复扫 M6-03 的 97 份原件或 817 份运行资产。 [M6-03 应用边界](../DCL-Novelty-Research-M6-03/M6_03_APPLICATION_SURFACE_EVIDENCE.md)

## 来源范围与三个候选

本地 Git 工作区 HEAD 为 3cea5e4844449c27a6081230bac7aab2e29c987c，已通过 GitHub 只读连接核对其 origin lwcyyk/biyesheji 的仓库身份。对工作区部署清单、源索引和历史输出做定向筛选。两个 Temporal 对象来自本地已固定的官方样例，HomeworkFlow 来自 GitHub 可读的公开源。未连接邮箱、服务端、数据库或业务接口，也未读取实际邮件、凭据或私密日志。 [工作区远端](https://github.com/lwcyyk/biyesheji) · [本地样例来源与拓扑](../../authorization_topology_check/SYSTEM_AND_AUTHORITY_MAP.md)

| 候选 | 已定位的版本、入口与持久边界 | 证据缺口 |
| --- | --- | --- |
| HomeworkFlow-QQMail-AI | Git commit 1ffbe2828e20b5d02649151b029ba7b37b642879。邮件处理由 AssignmentWorkflow 接收 email_uid 进入，保存附件并调用 DatabaseOperations.create_submission。模型可保存 message_id。事务写入位于本地 SQLite。 | 目标部署身份、artifact digest 和运行版本绑定 UNKNOWN。未取得真实请求 ID、成功事务和截止后拒绝原件，无项目 DCL 关联。 |
| Temporal resource_pool | 官方源码归档 commit c46e6156694e93a12d6e666cec1691fd02a067a7。可定位 Acquire Signal、分配／释放 Workflow 以及 use_resource Activity。默认通过一个 Temporal 服务留存工作流历史。实际运行版本 UNKNOWN。 | Activity 使用本地日志和等待，其外部资源事务与截止未定义。既有状态记录为 NO_RUN_PERFORMED。没有业务成功、截止后拒绝或跨域持久记录。 |
| Temporal ticket_triage | 与 resource_pool 同一归档 commit。可定位审批 Update、分支和草稿 Activity。默认与 resource_pool 一样使用单 Temporal 权威；Langfuse Compose 负责观测。实际运行版本和部署摘要 UNKNOWN。 | 工作流生成草稿，已审示例无发信或其他目标业务提交。拒绝审批语义无法充任权威 deadline 后拒绝。既有状态为 NO_RUN_PERFORMED。 |

[HomeworkFlow 固定源码](https://github.com/ymj68520/HomeworkFlow-QQMail-AI/tree/1ffbe2828e20b5d02649151b029ba7b37b642879) · [两个样例的实际入口](../../authorization_topology_check/EXECUTABLE_CONTRACT.md) · [样例既有运行状态](../../authorization_topology_check/raw/RUN_STATUS.json)

## 最接近业务提交的 HomeworkFlow

固定源的常规处理先保存附件，再调用同步 create_submission，以处理端 datetime.now() 提交 submission_time。同步路径按 Assignment.deadline 得到 is_late，再创建或更新记录并提交；另查的异步路径也把 is_late 写入记录后执行 commit。因此，**该固定入库路径的逾期标记不能用作截止后拒绝证据**。该结论限所查源码分支，无运行轨迹，也没有据此概括所有可能配置。使用 message_id 或 email_uid 的代码存在，未找到任一实际值在 DCL 委托、两个应用和最终证据之间的绑定。 [普通入口与本地文件](https://github.com/ymj68520/HomeworkFlow-QQMail-AI/blob/1ffbe2828e20b5d02649151b029ba7b37b642879/core/workflow.py#L331) · [同步入库](https://github.com/ymj68520/HomeworkFlow-QQMail-AI/blob/1ffbe2828e20b5d02649151b029ba7b37b642879/database/operations.py#L172) · [异步入库](https://github.com/ymj68520/HomeworkFlow-QQMail-AI/blob/1ffbe2828e20b5d02649151b029ba7b37b642879/database/async_operations.py#L172)

两个 Temporal 示例的输入、worker 和逻辑历史可区分。既有拓扑只给同一个默认工作流服务及各示例工作方式，未给切换至彼此独立部署后的实际信任、业务持久责任或运行结果。HomeworkFlow 代码有自己的本地存储边界，但未取得它与任何另一真实应用、独立管理员和同一业务 lineage 的部署证据。 [样例权威与存储拓扑](../../authorization_topology_check/SYSTEM_AND_AUTHORITY_MAP.md)

## 请求关联断点与持久性

用户请求 → Agent 委托 → A 业务提交 → B 业务提交或拒绝 → 持久结果 → 最终证据。当前在**委托至目标应用 A 的首个原生提交**处缺跨系统原件绑定，后续各段也缺可核验的配对。LINEAGE_AB、parent_request_id、correlation_id、trace_id、transaction_id、lineage_id、provider_id、commit_id、deadline、response_id 均无本阶段合格关联值。没有基于时间戳或名称补边。机器可读关联表放在证据清单的 M6_04_CROSS_DOMAIN_LINEAGE.json 项内，以满足四份文件的交付限制。 [证据清单及关联图](M6_04_EVIDENCE_MANIFEST.json)

| 级别 | 本轮资格 |
| --- | --- |
| L0 本地逻辑接受 | 无三候选针对共同真实业务请求的历史记录可登记。原 M6 本地权威记录继续原口径。 |
| L1 应用事务完成 | HomeworkFlow 可定位源码提交函数，缺实际提交原件。两个样例没有运行历史。 |
| L2 数据库持久事务提交 | 缺关联的事务完成记录和所承诺持久性证据。SQLite 模型或 WAL 配置不能填补。 |
| L3 跨域持久写 | UNKNOWN。没有两处独立域的业务提交原件。 |
| L4 独立物理持久化证据 | UNKNOWN。本轮没有物理写测量。 |

HTTP 拒绝、Workflow 完成或应用类库返回值需要关联到实际提交域，才能判定有无业务副作用。没有将局部拒绝视为零写入。M6-02 的令牌创建条件性关闭、B 中断时 UNKNOWN 和恢复后继续，以及两条轨迹的 24／31 次本地逻辑提交全部维持原范围。 [M6 回读](../DCL-Novelty-Research/evidence/M6_EFFECT_AND_COST_READBACK.json) · [最终裁决及所需材料](M6_04_FINAL_SEPARATION_DECISION.md)

## 固定上游源码摘要

| 已核文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [core/workflow.py](https://github.com/ymj68520/HomeworkFlow-QQMail-AI/blob/1ffbe2828e20b5d02649151b029ba7b37b642879/core/workflow.py) | 37235 | a14eef2736bf1172bd39f8cb30c01c7f80c4c11d375db34459e6b91de3a70e10 |
| [database/operations.py](https://github.com/ymj68520/HomeworkFlow-QQMail-AI/blob/1ffbe2828e20b5d02649151b029ba7b37b642879/database/operations.py) | 46875 | 3b4316bb343acf454cf344cd0f6c6b792e95aa62da67889d7adba635b3eed1f6 |
| [database/async_operations.py](https://github.com/ymj68520/HomeworkFlow-QQMail-AI/blob/1ffbe2828e20b5d02649151b029ba7b37b642879/database/async_operations.py) | 34756 | 062461184d1d1e43fd7a2b452c932414a922e4cc939cf1ba09a82b73babcc4c8 |
| [database/models.py](https://github.com/ymj68520/HomeworkFlow-QQMail-AI/blob/1ffbe2828e20b5d02649151b029ba7b37b642879/database/models.py) | 12549 | 3e9cbdd48f4659269fa46be73d12da11bb4c9c31f05219169b0f457ea510f347 |
