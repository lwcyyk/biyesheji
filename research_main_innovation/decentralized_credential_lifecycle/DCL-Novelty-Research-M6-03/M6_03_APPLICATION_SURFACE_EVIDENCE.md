# M6-03 双应用提交面证据

2026-11-18，Asia/Shanghai。**找到两个真实运行过的原生认证服务，符合本阶段完整应用提交要求的配对为 0。** Casdoor 与 Keycloak 均有历史发行、撤销及迟到刷新拒绝记录。缺少同一业务 lineage 的应用事务终态、截止时点和持久证据。本报告 A/B 指两个待核认证面，M6 原角色 A/B 沿用历史原义。 [历史部署](../../../auth-lifecycle/docs/experiments/AUDIT.md) · [双平台原件回读](../DCL-Novelty-Research/evidence/DUAL_PROVIDER_SURVEY_READBACK.json)

## 继承和审计范围

项目保持 GOAL_PARTIAL_VERIFIED。原候选 COVERED_BY_G，严格分离实例 0，实施门关闭。按实际文件布局，从研究根目录读取 SEPARATION_EVIDENCE.md 和 FINAL_RESEARCH_VERDICT.md，从 DCL-Novelty-Research 读取当前状态和 M6 证据。未更改历史文件。 [当前状态](../DCL-Novelty-Research/GOAL_STATUS.md) · [分离证据](../SEPARATION_EVIDENCE.md) · [历史裁决](../FINAL_RESEARCH_VERDICT.md)

逐项复算 M6-02 历史 EVIDENCE_INDEX 的 97 份原件与 RUNTIME_MANIFEST 的 817 份运行资产，均匹配。两份锁覆盖目录 959 个文件中的 914 个。其余 45 个文件在普通索引或运行资产锁之外，包含保护配置、资产或评分材料。对相关公开证书和评分状态另行核查，未将这两份锁的完整性声明外推到未覆盖文件。定向检查既有原生隔离、对账、历史双平台调查及实际部署索引。项目 RP 夹具与外部论文中的实际业务实验各按原作用域。 [历史目录索引](../../../mainline_native_isolation_v1/EVIDENCE_INDEX.json) · [M6-02 运行资产](../../../mainline_native_isolation_v1/batch01/M6-02/RUNTIME_MANIFEST.json) · [M6 同请求回读](../DCL-Novelty-Research/evidence/M6_EFFECT_AND_COST_READBACK.json)

## A　Casdoor

| 字段 | 核验结果 |
| --- | --- |
| application_id | Casdoor AS。M6 使用专用组织与非共享应用，实际下游业务应用身份 UNKNOWN。 |
| application_version | 历史运行 4.25.0。参考源码 commit 528a0213f01caf70b9f41009cbf7b2f67bdd67ec。可复现源到二进制映射仍待证。 |
| repository | D:/毕业设计/research_main_innovation/ci01_contract_audit/sources/casdoor-v4.25.0，审计用源码锁单列。 |
| submit_endpoint | 原生令牌入口 /api/login/oauth/refresh_token，另有统一 token 入口的 refresh grant。应用效果入口 UNKNOWN。 |
| commit_function | 源码 RefreshToken 走 AddToken(newToken) 路径，定位 562、738 行。应用效果原子提交及事务终态 UNKNOWN。 |
| request_id | M6-02 成功原件 rid=A1，attempt_3c4f68af28f54a5bdf164aeb38797aa2，原生响应事件序号 45。survey04 的迟到 AS 刷新是另一运行中的 request_id=3。 |
| transaction_id | Provider 持久事务 ID UNKNOWN。本地权威版号 11 和原生事件序号 45 分属不同观察点。 |
| deadline | M6-02 commit_version=11 是本地授权撤回界。survey04 以第 2 号撤销响应（事件 9）为释放迟到意图的边界。原生应用截止和源端时钟 UNKNOWN。 |
| accepted_record | M6-02 原生响应序号 45 为 HTTP 200。收据、离线来源匹配与事件绑定同 rid、attempt 和请求摘要，属于令牌创建。 |
| late_rejection_record | M6-02 A_after_ack 是控制器本地资格判定 REJECTED，原因 APPROVAL_INACTIVE_OR_OPERATION_DENIED，外层 HTTP 200。survey04 迟到 AS 刷新返回 HTTP 400 / invalid_grant。与序号 45 无同一应用事务关联。 |
| persistence_evidence | 本地权威逻辑提交、原生 AS 记录观察及请求结果保全。跨域写和物理持久化 UNKNOWN。 |
| source_sha256 | object/token_oauth_util.go：72d6bc4353aff5c0004729c7ae758f7fe731dd22961bbba9fc1ee5a94cfc4dc5。路由和其他冻结项见源码锁。 |

[冻结源码锁](../DCL-R6-Closure-Separation/evidence/NATIVE_SOURCE_LOCK.json) · [原生事件](../../../mainline_native_isolation_v1/batch01/M6-02/trusted/provider/native_events.jsonl) · [离线匹配](../../../mainline_native_isolation_v1/OFFLINE_SOURCE_MATCH.json) · [M6 原始输出](../../../mainline_native_isolation_v1/batch01/M6-02/trusted/runner/outcome.json) · [Casdoor 迟到原始链](../../../auth-lifecycle/results/experiments/survey04/survey-casdoor-late_request-0.jsonl)

## B　Keycloak

| 字段 | 核验结果 |
| --- | --- |
| application_id | Keycloak AS，历史回环 realm l1-research。真正独立业务效果面 UNKNOWN。 |
| application_version | 26.8.1，历史配置与发行包锁可回读，且本轮取到官方同标签的源文件字节。未重建历史二进制。 |
| repository | 官方 github.com/keycloak/keycloak。项目适配存在于 D:/毕业设计/auth-lifecycle，归档适配与上游源分开。 |
| submit_endpoint | 历史发现文档为 /realms/l1-research/protocol/openid-connect/token，撤销用同 realm 的 /revoke。应用效果提交入口 UNKNOWN。 |
| commit_function | 固定标签 TokenEndpoint.processGrantRequest 和 RefreshTokenGrantType.process 中的刷新提供者调用可定位。应用效果提交函数和数据库事务回执 UNKNOWN。 |
| request_id | survey-keycloak-late_request-0 的第 1 号为发行记录对应的局部调用，第 2 号为撤销，第 3 号为迟到刷新。第 1 与第 3 号属于同运行的旧材料流程，分别为发行与刷新。 |
| transaction_id | 原生单位观察存在，Provider 持久事务 ID UNKNOWN。 |
| deadline | 夹具以撤销响应（事件 9）为释放晚到意图的相对边界。正式应用截止时间与权威源 UNKNOWN。 |
| accepted_record | 事件 3 对第 1 号返回 HTTP 200，事件 4 绑定 credential_created 和该请求，事件 5 记录原生单位。无应用事务终态。 |
| late_rejection_record | 事件 13 对第 3 号返回 HTTP 400 / invalid_grant，未得新 AT。缺将前后原件归入同一应用效果的关联字段。 |
| persistence_evidence | 历史 H2 部署及原生会话观察，缺 Provider 事务终态、跨域写与设备持久化原件。 |
| source_sha256 | TokenEndpoint.java 为 23c8c74cbaeee855b77ae71c855a0e577b61c14e2c0c0a3ba97f66d0b8103ef7。RefreshTokenGrantType.java 为 1457bff97450aa345773aeaa46374e6bbffc462a21589f49f4606ba12e2723e3。 |

[历史环境锁](../../../auth-lifecycle/experiments/l1/environment.lock.json) · [发行包锁](../../../auth-lifecycle/experiments/l1/distributions.json) · [Keycloak 迟到原始链](../../../auth-lifecycle/results/experiments/survey04/survey-keycloak-late_request-0.jsonl) · [固定上游入口](https://github.com/keycloak/keycloak/blob/26.8.1/services/src/main/java/org/keycloak/protocol/oidc/endpoints/TokenEndpoint.java) · [固定上游刷新 grant](https://github.com/keycloak/keycloak/blob/26.8.1/services/src/main/java/org/keycloak/protocol/oidc/grants/RefreshTokenGrantType.java)

## 原始顺序与独立性

| 同运行原件 | 收到撤销响应 | 收到迟到拒绝 | 顺序资格 |
| --- | --- | --- | --- |
| Keycloak 重复 0 | 2026-11-02T08:12:49.814164Z | 2026-11-02T08:12:49.829048Z | 采集端 UTC，原始哈希链事件 9 → 13。 |
| Casdoor 重复 0 | 2026-11-02T08:13:01.772872Z | 2026-11-02T08:13:01.780933Z | 采集端 UTC，原始哈希链事件 9 → 13。 |

日志保留原始请求关联、HTTP 和错误类型，未记录签名 Provider 提交时刻。材料指纹支持给定运行的来源复核，用采集端时间不能证明内部提前提交、先前在途效果终态或跨域时钟。两个产品、issuer、请求入口和数据库实现各异，但同一回环主机、可信运行／管理环境、夹具、采集时钟及验证代码共享。独立业务应用、管理故障域和应用验证根目前均无证据支持。 [调查作用域](../../../auth-lifecycle/docs/experiments/CAPABILITIES.md) · [部署与角色](../../../auth-lifecycle/docs/experiments/AUDIT.md)

M6-01、M6-02 各记录本地权威逻辑提交 24、31；两条共 84 次原生 HTTP 和 7 次独立 AS 数据库读。跨域持久写、物理写、fsync 未测量。M6-02 条件性令牌创建关闭保持，B 在权威不可达时 UNKNOWN，恢复后继续。 [费用](../../../mainline_native_isolation_v1/COST_AND_RESULTS.json) · [条件性关闭](../../../mainline_native_isolation_v1/batch01/M6-02/trusted/runner/closure_receipt.json)

## 本轮主要原件 SHA-256

| 原件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [M6 原件索引](../../../mainline_native_isolation_v1/EVIDENCE_INDEX.json) | 464482 | d7ae93c0e5c47a151a5c3c86cfafd01e4a5e61a458cede461d8d637efa5f4c1e |
| [M6 运行资产锁](../../../mainline_native_isolation_v1/batch01/M6-02/RUNTIME_MANIFEST.json) | 149579 | fe3897db9a6e1ba163d0ca315a0bee6dfa517aa9af6f6c87cf8e78e4546acd15 |
| [M6 原始关闭收据](../../../mainline_native_isolation_v1/batch01/M6-02/trusted/runner/closure_receipt.json) | 6660 | 0ce1d501c721aa437b68b76abd24d2e03b1bece627a1da264ec2c49b4a6c09e2 |
| [M6 原始运行结果](../../../mainline_native_isolation_v1/batch01/M6-02/trusted/runner/outcome.json) | 28264 | 319625f5557c23450054e11d4ab748293b405426a7a62c3499fd10dc92030f5d |
| [M6 费用原件](../../../mainline_native_isolation_v1/COST_AND_RESULTS.json) | 9846 | 56881e75d3617a5c341a835b4c67cf866428950d59109a354400ca0ccfa4cfea |
| [历史双平台观察](../../../auth-lifecycle/results/experiments/survey04/observations.json) | 34736 | 6b153482e987fc99baef38f3a8f82ddcf800553471b5432f9336cbbec2a0f21d |
| [Keycloak 迟到记录](../../../auth-lifecycle/results/experiments/survey04/survey-keycloak-late_request-0.jsonl) | 8030 | d74e92ae5222bbad6e9f373cd393481257f30393ef690213c3f3b22166f665e9 |
| [Casdoor 迟到记录](../../../auth-lifecycle/results/experiments/survey04/survey-casdoor-late_request-0.jsonl) | 8015 | 356c31bef5966343fd74899274dd2e02fe19a063b924c70cc52d09d74b32c2f3 |
| [L1 环境锁](../../../auth-lifecycle/experiments/l1/environment.lock.json) | 8579 | 5b266deb5f13cf079946f25ebb0339df7f0ca7383bb186506e8b6abfcc92bdcc |
