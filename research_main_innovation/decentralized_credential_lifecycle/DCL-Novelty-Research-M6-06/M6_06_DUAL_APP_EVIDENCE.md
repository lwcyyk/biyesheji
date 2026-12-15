# M6-06 双应用提交、拒绝与恢复原件

2026-11-18，Asia/Shanghai。**取得真实双应用的合成业务轨迹。** 同一 lineage m606-rotation-dea600282b6c4cc1a9209b13207ed512 下，OpenBao 写入新测试凭据版本，Gitea 将非秘密引用提交到 Git。关联来自写入请求、网关接收头、OpenBao audit 及 Gitea 请求和内容中的实际 native request ID。请求原件和响应保存时排除了鉴权载体与网关签名值。 [联合结果](lab/evidence/dual-app/RESULT.json) · [网关记录](lab/evidence/dual-app/gateway-lineage.jsonl) · [OpenBao audit](lab/evidence/dual-app/openbao-lineage-audit.jsonl)

## 接口、顺序和持久性

| 事实 | 可复核结果 |
| --- | --- |
| A 的原生提交 | OpenBao 2.4.4 KV v2 POST，pathDataWrite 执行实际存储路径及 CAS。HTTP 200，KV 版本 2，native request ID a16de2de-b0b3-069f-ebba-708a49a75767。审计请求和响应与之匹配。 |
| B 的原生提交 | Gitea 1.25.5 PUT Contents，UpdateFile 调用 ChangeRepoFiles，后者签发 Git commit 并更新分支。HTTP 200，commit b7144eb541b4b082669c90003c8bfac1eb4a08e8。引用包含 A 的真实请求 ID、KV 路径和版本。 |
| 成功的先后 | A 的成功响应到达后，实验脚本构造 B 引用请求并发送。原件 UTC 与 lineage 均可回读。 |
| 重复提交 | A 重放旧 CAS 返回 400，B 重放旧文件 SHA 返回 422。随后读回仍是刚才的两处业务状态。这里证明的是两个业务前置条件阻止第二次修改。 |
| 截止后拒绝 | Shanghai 17:46:55 为本次共享网关入站截止。两次晚到请求各返回 410，网关日志中对应 upstream_status 空／-，均未转发。实际读回显示 OpenBao 仍为版本 2，Gitea 内容 SHA 与分支 commit 不变。 |
| 恢复 | 两个服务实际重启后再读，OpenBao 同一命名卷仍有版本 2，Gitea 的原生 commit 和 blob 仍可认定。M6-06 TLS 轮换后也再次回读。 |

[OpenBao v2.4.4 写入源码](https://raw.githubusercontent.com/openbao/openbao/v2.4.4/builtin/logical/kv/path_data.go) · [Gitea v1.25.5 Controller](https://raw.githubusercontent.com/go-gitea/gitea/v1.25.5/routers/api/v1/repo/file.go#L495) · [Gitea 实际 Git 提交流程](https://raw.githubusercontent.com/go-gitea/gitea/v1.25.5/services/repository/files/update.go#L259)

OpenBao 的 KV 数据／版本元数据在源码可用事务接口时组合写。其 request ID 是应用与审计关联身份。Gitea 的 Git commit ID 和分支引用给出目标仓库事务边界，SQLite 活动与该 Git 提交还须单独计量。服务重启读回验证这两个真实持久存储在本地故障情形保留业务结果。没有从它们推断物理盘屏障、区域级复制或数据库内部全部事务 ID。

## 单侧截止和故障

额外轨迹 m606-mixed-ccabbb5f0c8541f9847a9b635536c3ca 中，A 已创建版本 1。B 的首次申请在截止后到达，网关 410，原生 B 无收到迹象，两边状态读回确认 A 版本仍在、B 引用未变。这条轨迹本身证实网关截止不能提供双应用全有或全无。

实际分别停止单个实验服务。A 停止后 B 查询成功，B 停止后 A 原生元数据读取成功。初次对已停止 A 的访问出现客户端 TimeoutError，单列为运输失败，不列为截止拒绝。两服务分别恢复。 [混合截止及单侧测试](lab/evidence/dual-app/additional-cases/RESULT.json)

## 原生计数对照

另一个正式原件窗口 m606-count-c6bb4405947b4dbbb45f0236c35eb9dc 中，A 的 Raft committed/applied index 均由 73 增至 74，B 的实际分支在采集窗口新增 1 个 Git commit。采集记录含 A 实际 native request ID 与 B 的内容、前后分支哈希。**业务观测口径为两个独立目标状态变更，1 个 Raft index 步和 1 个 Git commit。** 这是实际计数的组成部分。审计或 SQLite 的未归因事务、独立协调开销和物理写没有用这两个计数补出。 [原生计数原件](lab/evidence/dual-app/native-count-control/RESULT.json)

截止的实际执行点是 NGINX 入站，仍缺能取消截止前已放行的原生写或按 Provider 原生截止终态化的合同。没有将 410 解释为应用本身的提交拒绝。 [最终范围](M6_06_FINAL_SEPARATION_DECISION.md)


---

## 补充取证｜反向顺序负例及独立存储读回

两次反向试验使用各自的合成 KV 路径和 Gitea 私有仓库，保持原联合轨迹和计量轨迹的引用。B 首先保存指向 A 的预计版本 2 的引用，此时读取 A 版本 2 返回 404。两条 B 请求都省略了尚未生成的 A 原生请求 ID，属于较弱合同下的可复查负例。

| 试验 | 实际观察 |
| --- | --- |
| B 先提交，A 随后按时提交 | B commit `01d219f9bee6ceacb34cc4a9a0379609eddcd44e` 已可读时，A v2 返回 404。随后 A 返回 200 并发布 v2，获得请求 ID `232392df-cdbe-b341-9c3a-d31bd5f1fdf1`。B 在此前曾暴露悬空引用。 |
| B 先提交，A 首次请求迟到 | B commit `d01eb5b3088319b907313c522f0e7a2cd8608800` 保留。A 端收到网关 410，access log 的 upstream status 为空。最终 A 仍是 v1，对 v2 查询为 404。首轮导出把空 upstream status 误作断言失败，随后只读核验原 access log 和分支，确认未转发。 |

[反向顺序原件](lab/evidence/dual-app/reverse-order-controls/m606-bfirst-13d22602dd1f4347/RESULT.json) · [反向晚到原件](lab/evidence/dual-app/reverse-order-controls/m606-bfirst-101678ae60c04555/RESULT.json) · [导出断言原件](lab/evidence/dual-app/reverse-order-controls/m606-bfirst-101678ae60c04555/FAILURE.json)

计量轨迹 `m606-count-c6bb4405947b4dbbb45f0236c35eb9dc` 中，OpenBao 原审计文件的请求及响应均含 `442a07e0-32f9-65e4-5312-22c6e6f6c79e`，Gitea 持久仓库中 `165b5ab131bbeff6bbe092ad69770f377df58fb9` 的 blob 逐字节等于原请求内容，亦含同一 ID。重建 Gitea 容器后，`sqlite3 -readonly` 在原卷中读到与该 Git 提交绑定的一个分支行和一个活动行。行数无法辨认 SQLite 事务边界。可核验组成量仍为 Raft +1 与 Git +1，完整 `CROSS_DOMAIN_DURABLE_COMMIT_COUNT=UNKNOWN`。 [OpenBao 和 Git 关联原件](lab/evidence/dual-app/native-count-control/AUDIT_BINDING.json) · [Gitea SQLite 只读结果](lab/evidence/dual-app/native-count-control/10-gitea-sqlite-readback.json) · [Gitea post-receive 源码](https://github.com/go-gitea/gitea/blob/v1.25.5/routers/private/hook_post_receive.go) · [异步 PushUpdates 源码](https://github.com/go-gitea/gitea/blob/v1.25.5/services/repository/push.go)


---

## 补充实测｜截止前入站可在截止后完成原生写入

两个试验分别在独立合成路径上进行。目标应用已暂停时发送仍有效的请求。网关时钟确认超过同次截止后才恢复应用。比较同一入口同期内首次晚到的有效负载，并通过网关和原生存储核验结果。秒级 UTC 截止使用 NGINX 同一时钟域。OpenBao 的审计时间和 Gitea 提交者时间记录在原件中。

| 应用 | 已入站请求 | 同一截止后的新请求 |
| --- | --- | --- |
| OpenBao | 截止 `1794999117`。暂停到 `1794999118` 后恢复，原生审计请求和响应均发生在 `10:51:58Z`，上游返回 200，读回新 KV v1。 | 网关 410，无 upstream status，最终版本仍为 1。 |
| Gitea | 截止 `1794999259`。暂停到 `1794999261` 后恢复，上游返回 201，分支 commit `f74695dba4729be022fda5152f8343b47fe9abc7` 的提交者时间是 `1794999261`，对应内容已读回。 | 网关 410，无 upstream status，分支和内容仍为首次提交。 |

[OpenBao 原件](lab/evidence/dual-app/admission-cutoff/m606-admitted-2caa66901fe344d1/RESULT.json) · [Gitea 原件](lab/evidence/dual-app/admission-cutoff/m606-admitted-gitea-edb146c4d3eb4520/RESULT.json) · [NGINX 1.28.2 源码复核](lab/evidence/dual-app/admission-cutoff/NGINX_SOURCE_READBACK.json)

两条真实轨迹均反驳“现有准入截止会阻止此前已入站工作在截止后提交”。首次晚到拒绝与无副作用仍获得原件支持。两条试验使用不同 lineage，未把它们并称为一条双应用原子事务，也未计入原双应用计量窗口。


---

## 补充计量｜同一业务提交后的两笔 SQLite 事务

新增两条 A→B 合成轮换。两条路径均确认 OpenBao 的 Raft committed 和 applied 索引各推进 1，Gitea 目标 Git 分支各新增 1 个 commit。Git blob 中的 OpenBao 请求 ID 与 A 原始响应、审计请求和响应一致。第一条在 B 写入前因全库计数出现未归因变化而停止，随后复查 A 已持久化和 B 尚无首次写入，以新入站截止继续 B。第二条从 A 到 B 使用同一截止，独立复测计量。 [恢复轨迹](lab/evidence/dual-app/transaction-accounting/m606-txcounter-8f7b25eb40fd42fc/RESULT.json) · [同截止复测](lab/evidence/dual-app/transaction-accounting/m606-txcounter-cda876ca9373477e/RESULT.json)

| 窗口 | OpenBao Raft committed/applied | 目标 Git 分支 | Gitea SQLite 文件 change counter |
| --- | --- | --- | --- |
| 恢复轨迹 | 99→100 / 99→100 | 1 个 commit | B 窗口 571→575，增量 4 |
| 同截止复测 | 104→105 / 104→105 | 1 个 commit | B 窗口 587→592，增量 5 |

SQLite 样本在单个只读事务持有共享读锁期间读取已选业务行和文件头。实测为 DELETE 回滚日志模式，offset 24 和 offset 92 一致。同镜像内独立 SQLite CLI 校准观察到同一事务内两条 UPDATE 为 +1、回滚为 +0、两次自动提交为 +2。校准采用 SQLite 3.49.2 CLI，服务样本文件头的最近写入库版本为 3.50.4。 [校准原件](lab/evidence/dual-app/transaction-accounting/m606-txcounter-8f7b25eb40fd42fc/00-calibration-result.json) · [SQLite 文件格式](https://www.sqlite.org/fileformat2.html#file_change_counter)

第一条的 counter=572 快照已读到目标 commit `75c9bde1868b966a4a38306d482001e7b71fbd89` 的 branch 行，对应 action 行尚为空。随后 counter=575 时，同一目标的 action 行已可见。结合 Gitea v1.25.5 源码，接收钩子的 `SyncBranchesToDB` 事务先返回，再排队执行 push 活动，独立队列上下文中的 `NotifyWatchers` 通过另一 `db.WithTx` 写入。这证明同一 Git commit 至少引起两个独立、可归因的 SQLite 写事务。两条轨迹在发送 B 前均另外观察到全库 change counter +1，目标 branch、活动和仓库投影未变。全库 delta 的逐事务归因和物理落盘仍待证。完整跨域指标继续 `UNKNOWN`。 [中间快照](lab/evidence/dual-app/transaction-accounting/m606-txcounter-8f7b25eb40fd42fc/13-post-write-sqlite-0.json) · [后续快照](lab/evidence/dual-app/transaction-accounting/m606-txcounter-8f7b25eb40fd42fc/13-post-write-sqlite-2.json) · [源码与边界](lab/evidence/dual-app/transaction-accounting/GITEA_SQLITE_BOUNDARIES.json)


---

## 补充计量｜原生 SQL 与队列日志逐项归因

本次采用 Gitea 自带 `gitea manager logging log-sql` 临时打开 XORM SQL 日志。相同容器和数据卷完成实验，随后用 `--off` 恢复。初次验收窗口在 HTTP 响应结束即截断，遗漏了延迟输出的 router 记录。补读同一时间段两秒内的原件后，找到目标读请求的实际 router 行，SQL 条数为 0。原始含合成参数的日志保存在实验私有目录，交付的是 SQL 语句形状、时间、仓库 ID 和原件行哈希。 [恢复验收](lab/evidence/dual-app/native-sql-trace/m606-txcounter-7c6a5d83bc3746e9/TRACE_TOGGLE_RESULT.json)

同一截止下，OpenBao 请求 `7936a6c1-4ef5-029f-c6e3-d57ce7b824c7` 与仓库 8 的 Git commit `65158f35ba7e5e09d5f960a873afdf806c63c6bb` 绑定。仓库写窗口内，SQLite 全库 change counter 由 603 变为 608，前置对照增量为 0。下列五笔分别有 SQL 形状、仓库关联及读回支持。

| SQLite 写入 | 记录边界 |
| --- | --- |
| 分支表推进至目标 commit | 显式 BEGIN / COMMIT |
| 仓库大小更新 | 单语句自动提交 |
| 目标 commit 活动记录 | 显式 BEGIN / COMMIT |
| 仓库更新时间更新 | 单语句自动提交 |
| 仓库索引 checkpoint 绑定目标 Git SHA | 显式 BEGIN / COMMIT |

该窗口还记录一次清理目标仓库 license 行的 DELETE。新建夹具全段只出现该仓库的两次清理，读回无 license 行，未观察到该 DELETE 对数据的改变。五笔可归因 SQLite 写与文件头 +5 一致。只对本次观测窗口计量，已识别的 Raft、Git 和 SQLite 小计为 `1+1+5=7`。 [SQL 顺序](lab/evidence/dual-app/native-sql-trace/m606-txcounter-7c6a5d83bc3746e9/SQL_EVENT_READBACK.json) · [索引读回](lab/evidence/dual-app/native-sql-trace/m606-txcounter-7c6a5d83bc3746e9/SQLITE_PERSISTED_INDEXER_READBACK.json)

Gitea 持久卷上的公用 LevelDB 队列 WAL 连续读取两次内容相同。用与应用相同版本的 GoLevelDB journal／batch 库作严格校验读取，共通过 141 条记录。目标 SHA 出现在 `push_update` 队列键的入队记录，批次序号 233。相同键随后在批次 240 删除。两笔独立于 SQLite 计数。当前原件证实日志中存在关联批次，同步落盘保证、其他异步队列和索引写入的完备归因仍待证。 [队列原件](lab/evidence/dual-app/native-sql-trace/m606-txcounter-7c6a5d83bc3746e9/QUEUE_WAL_REPLAY.json) · [计量绑定](lab/evidence/dual-app/native-sql-trace/m606-txcounter-7c6a5d83bc3746e9/ATTRIBUTION_RESULT.json)


---

## 补充计量｜三个 Gitea 队列的完整观察段

对同一份已取证 LevelDB WAL 使用同版本库做严格校验，复核 141 条记录。Git commit `65158f35ba7e5e09d5f960a873afdf806c63c6bb` 的 push 队列 payload 及仓库 8 的两个唯一队列键分别定位了三个生命周期。队列元素、头尾指针和唯一集合记录均按上游 `binary.PutVarint` 编码回读。

| 队列 | 序号与计量 |
| --- | --- |
| `push_update` | 位置 14，操作 232、233、238、240。包含尾指针、目标 SHA 入队、头指针及同键删除。 |
| `repo_license_updater` | 位置 13，操作 234、235、236、237、239、241。唯一键与数据 payload 均对应 `{"RepoID":8}`。 |
| `repo_stats_update` | 位置 14，操作 242 至 247。唯一键及 payload 均对应仓库 8，SQLite 索引 checkpoint 已读回同一 Git SHA。 |

这三个生命周期共 **16 个键操作，15 个 journal 批次**。批次 238 同时含 push 队列头指针写及许可证队列数据键删除，对应操作序号 238 和 239。批次按 WAL 的实际起始序号去重。同一 lineage 的 Raft、Git、SQLite 小计仍为 7。 [WAL 样本](lab/evidence/dual-app/native-sql-trace/m606-txcounter-7c6a5d83bc3746e9/QUEUE_THREE_LIFECYCLES.json) · [队列归因](lab/evidence/dual-app/native-sql-trace/m606-txcounter-7c6a5d83bc3746e9/QUEUE_ATTRIBUTION_BOUND.json)

从上游取得 `levelqueue` 固定提交的完整模块文件，计算的 Go 模块 `h1` 与 Gitea v1.25.5 的 `go.sum` 一致。已确认这些队列的指针、数据键和去重键写入均向 GoLevelDB 传入 `nil` 写选项。GoLevelDB v1.0.0 的对应路径在默认异步模式下刷新 journal，只有启用 `Sync` 才在该写入路径调用 `journalWriter.Sync()`。批次 238 中两个已识别操作均走这些异步路径。因此，写入返回成功只给出该实现的默认异步写语义。最终是否已同步到物理介质未实测。 [版本与同步源码](lab/evidence/dual-app/native-sql-trace/m606-txcounter-7c6a5d83bc3746e9/QUEUE_SYNC_SOURCE_READBACK.json)


---

## 补充实测｜回执正文缺失时的原生恢复

在两应用共用同一入站截止的真实轮换中，客户端使用 curl 8.22.0 的 `--max-filesize 1` 有意截断成功回执。OpenBao 和 Gitea 都返回 HTTP 200，客户端分别收到 0 和 1 字节正文，curl 均退出 63。两次请求以预先选定的 client call ID 和同一业务 lineage 关联。此场景允许客户端知道响应状态，但两份原生 JSON 回执均无法从该响应恢复。 [客户端原件与回读结果](lab/evidence/dual-app/receipt-payload-recovery/m606-receipts-0a8b3f4ee5df404a/RESULT.json)

OpenBao 版本读回确认为 v2，GET 原生请求 ID 为 `80637f1a-e5e5-8ea6-ea1f-5fcdb535462f`。按原 client call ID 匹配两条 native audit 记录，恢复真正写入 ID `267fabf1-0271-7b50-be9b-92b79605ac3d`。Gitea 的原生 Git ref 和 blob 恢复提交 `2f14ac39608577327057743fe57ec3a1d296d7d3`，blob 关联该写入 ID 和版本。旧 CAS 与旧 SHA 重试分别返回 400、422，最终 v2 与 Git ref 保持第一次写入所得状态。普通 KV GET 只能证明可见状态并提供其自身请求 ID，精确 A 回执恢复依赖授权原生审计路径。 [A 审计原件](lab/evidence/dual-app/receipt-payload-recovery/m606-receipts-0a8b3f4ee5df404a/08-openbao-write-audit-by-client-call.jsonl) · [B 原生 blob](lab/evidence/dual-app/receipt-payload-recovery/m606-receipts-0a8b3f4ee5df404a/12-gitea-recovered-blob.json)


---

## 补充实测｜完全无 HTTP 回复时的两类最终状态

对两个真实应用分别执行有提交和无效果两条轨迹。四次均完成上传并从本机 curl 得到同一客户端可见投影 `(28, 0, 0, 0)`，依次表示客户端退出码、HTTP 状态、已接收响应头字节数及正文长度。相应应用在超时时均仍暂停。 [四项客户端观测及原生回读](lab/evidence/dual-app/closed-reply/run-440fdce53c/CROSS_CHECK.json)

- **随后提交。** 实验代理保留待处理的上游交互，恢复应用后两次原生上游均返回 200。OpenBao v2 的请求和响应审计记录均在客户端超时后产生。按同一 client call ID 恢复原写入 ID `e7aad0ce-5bb2-8805-5e92-22bcb49c05d6`。Gitea 最终由 Git 原生引用恢复提交 `11ce07983467ca446cca703c74d747d7cbe90c73`，其 blob 字节精确包含该 A 写入 ID 和版本。 [双应用正例](lab/evidence/dual-app/closed-reply/run-440fdce53c/m606-closed-positive-fef2c7141597/RESULT.json)
- **未产生目标效果。** 对照中先停止实验代理，再恢复相应应用。OpenBao 只读回原 v1，按原 client call ID 查无对应写记录。Gitea 的 branch ref 与目标文件内容仍为初值。两次客户端都未见任何 HTTP 回复。 [OpenBao 对照](lab/evidence/dual-app/closed-reply/run-440fdce53c/m606-closed-negative-a-869e2f9451b2/RESULT.json) · [Gitea 对照](lab/evidence/dual-app/closed-reply/run-440fdce53c/m606-closed-negative-b-99904cd06378/RESULT.json)

这两类实测区分超时后的最终结果。超时瞬间已持久化与未持久化的对照尚未在本次实验中构造。


---

## 补充计量｜逻辑提交与存储同步

本轮使用固定版本源码、主机当前只读配置、Git 同二进制校准和 SQLite 同驱动校准核验同步语义。原业务写入原件中保存的是对应的逻辑事务或原生引用变化。

| 存储路径 | 核验出的边界 |
| --- | --- |
| OpenBao Raft／bbolt | 配置与原生读回为单成员，`raft.db` 日志及 `vault.db` 状态机是不同写入路径。固定依赖默认进入 bbolt `fdatasync`，`NoFreelistSync` 与数据同步开关分开。每个原业务样本的两处系统调用次数未作追踪。 |
| OpenBao 文件审计 | 固定文件后端的逐记录路径进行文件追加写，返回成功前没有逐记录同步承诺。授权读回仍可在已观察的服务恢复场景核验原请求身份。 |
| Gitea Git | 实验目标仓库为 files ref 后端，未查到显式 ref 同步覆盖。Gitea 容器中的实际 Git 2.49.1 做临时仓库 `update-ref` 和 `receive-pack` 对照。两项默认 Trace2 无同步计数，启用 `core.fsync=reference` 的对照各记录一次 `hardware-flush` 计数。 |
| Gitea SQLite | 当前 DB 文件是 DELETE 日志模式。Gitea 的连接构造无同步覆盖。与其 `go.sum` 匹配的 go-sqlite3 v1.14.32 驱动使用相同默认连接参数在临时库测得 `synchronous=NORMAL`，显式 FULL 对照测得 2。单独的只读 SQLite 3.49.2 CLI 返回 2，这个数值属于它自己的新连接。 |
| Gitea LevelDB 队列 | 前轮已归因 15 个 WAL 批次。固定依赖采用默认异步写，逐笔同步落盘未观察。 |

[同步证据总表](lab/evidence/dual-app/storage-durability-audit/RESULT.json) · [锁定源码](lab/evidence/dual-app/storage-durability-audit/DURABILITY_SOURCE_LOCK.json) · [Git 进程校准](lab/evidence/dual-app/storage-durability-audit/GIT_RECEIVE_PACK_TRACE2.json) · [SQLite 驱动校准](lab/evidence/dual-app/storage-durability-audit/SQLITE_DRIVER_CALIBRATION.json)

上述结果能区分提供者源码保证、探针进程与业务进程。Git `hardware-flush` 是 Trace2 的进程计数，SQLite 校准读取的是独立测试连接，宿主物理设备确认仍无原件。已归因 7 个 Raft／Git／SQLite 原生写入边界和 15 个 LevelDB 批次继续按各自口径保留。


---

## 补充实测｜从原生备份在隔离环境重建业务状态

针对已提交的同一合成业务 lineage `m606-txcounter-7c6a5d83bc3746e9`，分别生成原生备份。OpenBao 返回 Raft 索引 129、term 9 的快照。对归档的 `meta.json`、`state.bin` 作原件哈希核验后，用原生快照命令恢复到新的试验卷。恢复节点读回与原应用一致的 KV v2 值及版本元数据。 [快照校验](lab/evidence/dual-app/native-restore-drill/BAO_SNAPSHOT_SOURCE.json) · [OpenBao 恢复读回](lab/evidence/dual-app/native-restore-drill/fresh-target-after-clone-cli-fix/BAO_DETACHED_READBACK.json)

Gitea 原生 Git bundle 在独立本机目录恢复为 bare 仓库。SQLite online backup 副本通过 `PRAGMA integrity_check`，并读回 branch、索引 checkpoint 和活动记录。Git ref、SQLite branch 和索引 checkpoint 均绑定 `65158f35ba7e5e09d5f960a873afdf806c63c6bb`。base64 请求内容、Git blob 与原生关联信息相符。 [Git 和 SQLite 恢复读回](lab/evidence/dual-app/native-restore-drill/GITEA_DETACHED_READBACK.json)

OpenBao 快照归档只有状态、元数据和校验成员。原文件审计记录处于快照之外。Gitea 恢复出的 blob 保留原 A 写入 ID，A 恢复后的 GET 有新的原生 ID。历史 A 写入 ID 的独立验证由原来的请求及响应审计记录完成。两个备份按各自接口取得，恢复结果只核验该已完成业务的重建，独立介质故障和跨提供者原子快照未验收。 [完整交叉核验](lab/evidence/dual-app/native-restore-drill/RESTORE_CROSS_CHECK.json)


---

## 补充实测｜分别有效的备份可组合出悬空引用

使用新合成 lineage `m606-checkpoint-a9c19721924149ef`。OpenBao 在 v1 后取得 Raft 索引 130 的快照，接着真实提交 v2，获得写入 ID `9d16e25a-2304-48ad-b44b-f6b4ea2769a2`。Gitea 随后实际提交包含该 ID 和 v2 的引用，Git commit 为 `065dea66b681bc9723903e2d6e4815ed4906b4c9`。写入后取得 OpenBao 索引 131 的快照，以及该 Gitea 提交的原生 Git bundle 和 SQLite 在线备份。 [实际提交和快照证据](lab/evidence/dual-app/mixed-checkpoint/RESULT.json) · [原 A 写入审计](lab/evidence/dual-app/mixed-checkpoint/A_ORIGINAL_V2_AUDIT.jsonl)

| 恢复组合 | 真实原生读回 |
| --- | --- |
| A 索引 130 与指定 B 备份 | OpenBao 恢复仅含版本 1，Gitea 恢复的同一 blob 引用版本 2，该依赖无法解析。 |
| A 索引 131 与同一 B 备份 | OpenBao 恢复版本 1 和 2，v2 值与原提交一致，同一 Git blob 的目标可解析。 |

两个 A 快照的成员校验均通过。两组使用完全相同的 B 存档字节，其 Git blob、SQLite branch、索引 checkpoint 及活动行均与原件吻合。A 原写入 ID 来自已核验的历史 native audit，恢复 GET 产生新的请求 ID。 [验证组合与校验](lab/evidence/dual-app/mixed-checkpoint/CAUSAL_CHECKPOINT_WITNESS.json) · [旧 A 版本索引](lab/evidence/dual-app/mixed-checkpoint/restored-A-old/A_RESTORED_VERSION_INDEX.json) · [新 A 版本索引](lab/evidence/dual-app/mixed-checkpoint/restored-A-new/A_RESTORED_VERSION_INDEX.json)


---

## 补充实测｜重放相同写入会产生新的原生回执

对已取证的 lineage `m606-checkpoint-a9c19721924149ef`，从写前索引 130 的同一份快照恢复新节点。在预先确认的 v1 状态，发送与原 A 写入一致的 POST 路径、CAS 前置条件和业务 payload。原生响应均为 HTTP 200、v2。读回证实两次的 lineage、业务值和版本相同。创建时间和原生回执不同。

| 实际操作 | OpenBao 写入请求 ID |
| --- | --- |
| 原业务写入 | `9d16e25a-2304-48ad-b44b-f6b4ea2769a2` |
| 隔离恢复后的相同业务写入 | `9618e8b1-098d-684a-0a8c-a0463f916a07` |

原 Gitea commit `065dea66b681bc9723903e2d6e4815ed4906b4c9` 的真实 Git blob 复核仍指向第一条 ID。恢复后重放得到相同 KV 值和版本，也不能把旧 B 的声明归因给第二条写入。 [两条真实回执](lab/evidence/dual-app/native-receipt-fork/internal-https-complete/RESULT.json) · [固定 B 读回及源码](lab/evidence/dual-app/native-receipt-fork/NATIVE_RECEIPT_SOURCE_AND_WITNESS.json)
