# 跨服务凭据更新的顺序与来源核验
## 基于 OpenBao 与 Gitea 的配对记录和恢复对照

摘要　用户接手中断的凭据更新任务时，需要判断凭据库何时写入了新版本，以及仓库中的引用究竟指向哪次写入。本文对本机隔离环境中两个真实服务的合成业务记录开展回顾性研究。从 101 条带调用标识的记录中筛得 35 条完整计时写入，构造 7 对调用区间互不重叠的跨服务操作。以客户端调用顺序为参照，直接比较服务时间戳有 3 对顺序相反。将 Git 的秒级时间解释为区间后，3 对顺序相符，4 对无法判定。固定同一份仓库引用，分别检查写入前快照、写入后快照和从旧快照重新写入的状态。后两种状态的版本号与业务内容相同，只有一种与引用记录的写入标识相符。结果说明，时间相容、版本可读和写入归属需要分别核验。本文给出各项结论需要保留的证据及其适用范围。

关键词　凭据管理　跨服务恢复　事件顺序　数据来源　故障分析

Verifying Order and Provenance in Cross-Service Credential Updates

Abstract   When a user takes over an interrupted credential update, the repository may point to a readable version without identifying the write that produced the restored state. We retrospectively examined synthetic operations on local OpenBao and Gitea instances. Among 101 calls with identifiers, 35 writes had complete timing records. Seven cross-service pairs had disjoint client call intervals. Comparing provider timestamps as points reversed three pairs relative to the recorded client order. Treating Git timestamps as one-second intervals resolved three pairs consistently and left four undecided. We then held one Git reference fixed across three recovery states. Restoring a later snapshot and repeating the write after an earlier snapshot yielded equal versions and application values, but only the former matched the recorded write identifier. The results distinguish temporal compatibility, version availability, and attribution to a specific write.

## 1　引言

凭据库出现版本 2，仓库里也写着“使用版本 2”。这两条记录能否证明仓库发布时版本已经存在？如果管理员随后从备份恢复了凭据库，眼前的版本 2 还是仓库当时引用的那次写入吗？这两个问题会影响用户是否应继续发布、保留现状或核查历史。

一次受托更新可分为两个可观察的操作。凭据库先保存新版本，仓库再发布一条无秘密值的引用。两个服务分别记录时间、对象版本和请求结果。一次超时或任务取消后，用户通常先看到这些分散的记录。以它们恢复过程，既要识别时间字段能否比较，也要确定哪些字段在恢复后仍能标识原来的操作。

## 2　研究问题与相关工作

### 2.1　调用顺序与时间精度

Lamport 用事件间的先后关系解释分布式执行中的因果顺序[1]。Spanner 在明确的时钟不确定性界内使用物理时间[2]。分布式跟踪系统也会处理时钟差异，例如 Jaeger 在查询阶段提供跨度时间偏移调整[3]。这些方法的共同启示是，时间比较需要先交代观测点、精度和假设。凭据服务的版本创建时间和 Git 的提交者时间分别描述各自的对象，二者也未必与客户端使用相同的时钟。

本文的第一个问题是，在客户端明确按先后次序调用两个服务的记录中，直接排列服务端时间会得到多少相反的顺序？考虑字段精度后，还有哪些请求可以判定？我们把无法判定列为单独结果，并检验同一时间偏移能否解释多次写入。

### 2.2　恢复后的状态与写入归属

Chandy 和 Lamport 讨论了多进程局部状态如何构成一致的全局快照[4]。数据库中的时间线机制允许恢复后形成新的历史分支，PostgreSQL 的时间点恢复即有此区分[5]。数据来源研究进一步区分实体、生成实体的活动以及责任主体[6]。在凭据更新中，一条引用可以只要求版本内容可用，也可以声明某次特定写入已经完成。两种约定有不同的核验要求。

远程过程调用中的调用标识用于区分请求与重传[7]。RIFL 等系统进一步持久化完成记录以处理重复调用[8]。本文研究的情形中，仓库保存原请求标识，而凭据库可以独自回到此前的状态。第二个问题是，固定仓库引用并改变恢复历史后，版本号、业务内容、创建时间和原请求标识分别能排除哪些错误解释？

### 2.3　智能体中断与人工接管

任务终态的语义取决于协议版本。MCP 2025-11-25 实验性任务规范要求已取消任务保留取消状态，即使底层执行继续。后续 Tasks 扩展文档采用协作式取消，任务仍可能到达其他终态[9-10]。在这两种约定下，使用者都有理由单独查询外部服务的结果。

LIMBO 在模拟服务中考察超时、迟到提交和重复效果[11]。Xu 的研究在受控运行时中比较幂等、操作账本与对账[12]。Li 进一步检验成功重试能否消除先前写入的影响[13]。本文把观察点放到结果核验阶段，比较一次写入和一次发布之间能恢复的顺序，再固定发布端，检查存储端恢复后可以维持的写入归属。这两项分析共用一对原始操作，可以沿同一记录复查两类判断。

## 3　研究材料与方法

### 3.1　数据来源与选取

数据来自 2026 年 11 月 18 日在单机隔离环境中保存的合成业务记录。OpenBao 2.4.4 的 KV v2 引擎保存测试数据，Gitea 1.25.5 的仓库保存非秘密引用，部分场景由 NGINX 1.28.2 控制入站截止。本文用 A 表示一次成功的凭据库版本写入，用 B 表示一次成功的仓库文件提交。KV v2 是引擎类型，文中 v1、v2 则表示同一条目的第一、第二版。

我们在双应用归档目录下递归检查了 506 个 JSON 文件，保留顶层存在 call_id 的 101 条记录，调用标识互异。按表 1 顺序筛选，得到 20 条 A 写入和 15 条 B 提交，含初始建档与后续更新。每条记录保留原文件摘要。样本来自先前为观察提交、截止和恢复而设计的场景，采用事后统一口径整理。

表 1　带调用标识的记录筛选过程

|依次应用的条件|排除|剩余|核对说明|
|---|---|---|---|
|顶层存在调用标识|—|101|标识去重后仍为 101 条|
|保留写请求|37|64|移除 GET|
|响应为 HTTP 200 或 201|14|50|含 4 条无响应记录|
|含目标服务时间字段|12|38|10 条其他创建，2 条正文受限|
|客户端起止时间齐全|3|35|其余 3 条缺结束时间|

### 3.2　计时与配对

客户端窗口从脚本记录的调用起始时刻到结束时刻。A 取成功写入响应中的 data.created_time，B 取 commit.committer.date。前者是版本元数据[14]，后者符合 Git 以整秒记录日期的表示[15]。二者均按 UTC 解析。本文只核对记录先后，未将任一字段解释成物理落盘时刻。

对每个 B 解码文件内容，按 Git 对象格式重算 blob 标识，与响应的文件标识逐项核对[16]。15 条均吻合。其中 8 条指明目标版本。先按业务载荷中的关联标识与目标版本寻找 A，再单独检查 B 是否携带 A 的真实请求标识。这样，先发布未来版本的记录也能进入对照。在同一业务中存在多次同版写入时，这一配对条件只能产生候选，恢复分支单独分析。

8 条引用中，1 条的目标写入被拒，保留为无匹配对照。其余 7 对客户端窗口均互不重叠，分属 6 个业务标识。以前一次调用结束早于后一次调用开始确定参照顺序。另有一对缺失结束时间的关联写入，仅作为敏感性材料。

## 4　局部时间能否校准到调用窗口

### 4.1　时间字段落在何处

对每条写入，先直接检查服务时间是否位于对应客户端起止时刻之间。20 条 A 中有 7 条早于开始，4 条位于窗口内，9 条晚于结束。早于开始的最大距离为 41.696 ms，晚于结束的最大距离为 142.014 ms。15 条 B 中有 13 条早于开始，2 条位于窗口内。若将 B 的时间解释为从该秒起点开始的一个左闭右开的一秒区间，15 条均与各自的调用窗口相交。

这两类统计的含义不同。一个整秒区间可能和多个相邻调用同时相交。因此，区间相交只能说明记录之间没有出现该规则可见的时间冲突，不能据此认领某次操作。

### 4.2　固定偏移与局部校准

对 A 的每条写入，分别用调用开始、结束时刻减去版本创建时间，得到能把该时间移进调用窗口的偏移区间。若用同一个偏移校准全部记录，20 个区间没有公共交集。枚举各区间左端点，任一固定值同时满足的记录最多为 6 条。左端点足以检查最大重叠数，因为只有新进入一个区间时覆盖数才可能增加。

图 1　同一业务内两个版本的时间偏移区间。横轴为使服务时间落进客户端窗口所需的平移量，单位为毫秒。每行对应一个业务，括号内为写入记录号。
在其中 7 组同一业务的连续版本中，6 组两段区间相交。若只用 v1 区间中点校准 v2，仅有 4 组落入窗口，未经校准为 0 组。W090 与 W092 的两段区间相隔 34.427 ms，任何单一平移都无法同时满足两条记录。该组所在目录另有断言失败记录，排除后其余 6 组全有交集，中点预测仍只有 4 组命中。事后找到相容偏移和预先选准偏移是两个不同问题。

## 5　跨服务时间排序的反例

### 5.1　两种相反的调用顺序可以产生同向时间差

表 2 列出全部 7 对操作。6 对先写 A 再发布 B，每个 B 文件都包含相应 A 返回的写入标识。反向对照先把目标版本号写入 B，再调用 A。在二者之间，读取目标版本返回 HTTP 404，随后的写入成功。该对照中，仓库引用一度无法解析，最终版本却可以读到。

表 2　跨服务调用顺序与服务时间之差

|编号|A、B 记录号|先调用|间隔 / ms|B−A / ms|按秒区间|
|---|---|---|---|---|---|
|P1|003、004|A|1.247|−129.400|未定|
|P2|042、044|A|295.613|+68.180|A 在前|
|P3|043、046|A|0.952|−578.455|未定|
|P4|058、059|A|731.157|−96.070|未定|
|P5|084、082|B|6.480|−378.489|未定|
|P6|092、094|A|116809.726|+116851.060|A 在前|
|P7|099、100|A|796.266|+99.979|A 在前|
记录号省略前缀 W。间隔从先调用的结束算到后调用的开始。时间差取 B 的整秒起点减 A 的版本创建时间。P2、P3 来自同一业务。
直接使用时间差的正负判断顺序，4 对与参照相符，3 对相反。最重要的对照是 P3 与 P5。P3 的仓库内容包含刚收到的 A 写入标识，客户端在 A 完成后 0.952 ms 才开始 B，但 B 的时间字段却比 A 早 578.455 ms。P5 确实先执行 B，时间字段也显示 B 较早，差值为 378.489 ms。

同一方向的差值对应相反的调用顺序，且 P3 的负差值绝对值更大。若规定超过某个提前量就判定 B 在前，那么任何能正确识别 P5 的单一阈值都会把 P3 也判成 B 在前。单纯为全部差值加减同一个偏移同样无法把这两对同时排对。

### 5.2　保留时间精度的代价

将 B 视为一秒区间。A 早于区间起点才记为 A 在前，晚于或等于区间终点才记为 B 在前，其余保留未定。该规则给出 3 对相符、0 对相反和 4 对未定。唯一的反向对照也落入未定。若再允许两服务的相对时间差向两侧各变化 100 ms，仅 P6 仍有明确方向。100 ms 用于敏感性分析，现场没有测得可担保的时钟误差上界。

P6 涉及中断后继续，调用间隔约 117 s。排除该对后，区间比较剩 2 对相符、4 对未定。只看 v2 也得到相同计数，但排除的是 P2。两种分析分别报告，避免把相同分母误当作相同样本。

## 6　固定仓库引用后的三种恢复状态

### 6.1　将版本可读性和写入归属分开

选取 P3 的仓库提交，固定分支提交标识和引用文件字节。该引用声明同一业务的 v2 来自请求 9d16e25a… 。我们把两次快照恢复和一次恢复后重写的记录与这份文件逐一对照。快照索引 130 取自 v1 后，131 取自原 v2 后。这里的索引只在这段 OpenBao 历史中定位快照。

图 2　固定仓库引用下的三种恢复状态。相同颜色表示同一条写入来源。标识仅列前八位，实际比对使用完整标识。
第一项对照恢复快照 130。凭据库的版本索引只含 v1，仓库仍指向 v2。两份备份各自通过文件校验，组合后仍缺少所需版本。恢复快照 131 后，版本索引包含 v2，读回业务值与原写入一致。原始审计中的请求和响应均带有引用所记的写入标识。

第二项对照从索引 130 的副本出发，使用相同路径、相同版本前置条件和相同业务载荷重新写入。两次写入均返回 HTTP 200 和 v2。重写的请求标识为 9618e8b1…，与固定引用中的原标识不同。该对照保留了原 Git 文件的历史含义。恢复后的 v2 可以满足内容要求，但不能把原文件当作此次重写的回执。

### 6.2　时间戳是否已经足够

一个更强的解释是，只要保留原版本创建时间，就能发现这次重写。记录支持这一解释。原版本的创建时间为 12:54:44.578454525，重写后为 13:08:09.074068620，均为当日 UTC。两者相隔 804.496 s。保留原时间并逐项比较，足以分开这两个样本。这个实例没有证明写入标识是唯一能区分它们的字段。

关键在于核验目标。创建时间不同可以提示记录有别，原文件明确写入的却是请求标识。要检查这一声明，仍需对照真实写入记录。恢复后的读取请求也有自己的标识，直接拿它替代历史写入标识，会把正确恢复的状态一并排除。

## 7　从实验发现到接管决策

### 7.1　同一条引用可以回答不同的问题

对值相同的新写入，使用方也许只关心测试配置能否解析。对审计方，问题可能是一次特定的受托操作是否已经产生了被发布的版本。若将两者合并为一个“已完成”字段，既可能接受错误的历史归属，也可能拒绝本来满足内容要求的恢复结果。

表 3　不同核验问题需要的证据与可保留的结论

|核验问题|本研究使用的证据|证据边界|
|---|---|---|
|哪次调用在前|客户端窗口、程序顺序、正向引用中的请求标识|可说明调用先后。独立物理提交时刻仍未知|
|引用是否可解析|仓库目标版本、恢复端版本索引及实际读回|可确认目标存在。单凭版本无法识别重写|
|是否对应原写入|原生写入回执、固定引用及恢复分支记录|可核对指定写入。历史审计单独存在时仍需查当前分支|
|是否允许继续|当前任务授权、操作者和目标状态|设计要求。本次数据没有测试人工批准与接管行为|

把这一区别用于用户接管，系统可以先显示“版本可读”，再列出该版本与原发布记录的关系。若只缺历史归属证据，用户应能看到缺少哪一份回执，而不必据此再次写入。即使确认了原操作，继续发布也应重新检查当前批准与目标版本。是否已被下游应用实际采用、旧凭据是否已失效，还需使用方和凭据提供方各自的证据。

### 7.2　替代解释与有效性威胁

时间误差可能来自宿主与服务时钟、字段记录位置、时间量化或采集环境。现有记录没有独立的统一授时测量。研究参照是同一脚本记录的非重叠调用窗口。即使顺序明确，也无法由此测量介质持久化时刻。反向对照采用未来版本声明，正向样本则携带真实写入标识。仅靠识别模板也能在本组区分方向，因此这组数据不能评价通用排序器的准确率。

归档含 6 份历史失败记录。我们保留其中可独立核查的成功操作，未把整次运行标作全部通过。剔除同目录存在断言失败记录的写入后，A 仍有 14/17、B 仍有 10/12 的时间点位于调用窗口外。恢复重写引用的是有响应与读回的分支，先前未成功的准备记录另存。两个快照未包含独立审计文件。若外部审计与历史回执一起丢失，仅凭现存快照可支持的判断需相应收缩。

样本取自单机、固定版本、合成任务，包含初始化操作和刻意构造的延迟，且同一业务内存在重复观测。本文没有把原始调用当作独立随机试验。结论适用于观测可区分性，不能外推现实事故率、智能体决策能力或用户接管效率。

## 8　结论

在 OpenBao 和 Gitea 的配对记录中，一条显示仓库时间更早的记录，既可能来自先发布未来版本，也可能来自先写入再引用。把秒级时间保留为区间，消除了这组记录中的反向判断，同时使 7 对中的 4 对保留未定。对固定引用的恢复比较进一步表明，目标版本从缺失变为可读，既可能源于恢复原快照，也可能源于一次新的同值写入。两条路径对“版本是否存在”给出相同答案，对“是否为原写入”给出不同答案。

据此，接管记录应分别保存可比较的调用区间、引用的业务版本，以及能够追溯到具体写入的依据。下一步可在独立时钟校验下增加先后方向均衡的样本，并让正反两组共用相同的引用格式，以分离字段精度与发布模板的影响。

### 数据与复核说明

补充材料提供分层记录表、来源文件摘要、配对与恢复对照、离线统计脚本。业务标识和请求标识以摘要关联，未纳入凭据内容。通过随文数据可以复算本文的计数与时间差。重新检查原始响应和业务值还需受控归档。C01 至 C12 的早期案例索引仅用于发现问题，本文依据完整目录重新取样。

## 参考文献

[1] [Lamport L. Time, Clocks, and the Ordering of Events in a Distributed System. Communications of the ACM, 1978, 21(7), 558–565.](https://doi.org/10.1145/359545.359563)

[2] [Corbett J C, Dean J, Epstein M, et al. Spanner: Google’s Globally Distributed Database. ACM Transactions on Computer Systems, 2013, 31(3), 1–22.](https://doi.org/10.1145/2491245)

[3] [Jaeger Authors. Deployment, § Clock Skew Adjustment. Jaeger 1.76 Documentation.](https://www.jaegertracing.io/docs/1.76/deployment/#clock-skew-adjustment)

[4] [Chandy K M, Lamport L. Distributed Snapshots: Determining Global States of Distributed Systems. ACM Transactions on Computer Systems, 1985, 3(1), 63–75.](https://doi.org/10.1145/214451.214456)

[5] [PostgreSQL Global Development Group. Continuous Archiving and Point-in-Time Recovery, § Timelines. PostgreSQL Documentation.](https://www.postgresql.org/docs/current/continuous-archiving.html)

[6] [Moreau L, Missier P, eds. PROV-DM: The PROV Data Model. W3C Recommendation, 2013-04-30.](https://www.w3.org/TR/prov-dm/)

[7] [Birrell A D, Nelson B J. Implementing Remote Procedure Calls. ACM Transactions on Computer Systems, 1984, 2(1), 39–59.](https://doi.org/10.1145/2080.357392)

[8] [Lee C, Park S J, Kejriwal A, Matsushita S, Ousterhout J. Implementing Linearizability at Large Scale and Low Latency. Proceedings of the 25th Symposium on Operating Systems Principles, 2015, 71–86.](https://doi.org/10.1145/2815400.2815416)

[9] [Model Context Protocol. Tasks, § Cancellation. Specification 2025-11-25, experimental.](https://modelcontextprotocol.io/specification/2025-11-25/basic/utilities/tasks)

[10] [Model Context Protocol. Tasks Extension, § Handle tasks/cancel. Extension Overview.](https://modelcontextprotocol.io/extensions/tasks/overview)

[11] [Li J. Where Does Exactly-Once Live? Model, Harness, and Tool-Contract Effects on Duplicate Side Effects in LLM Agents. arXiv:2609.29095v1, 2026.](https://arxiv.org/abs/2609.29095v1)

[12] [Xu S. Idempotency Is Not Recovery: A Fault-Injection Study of Language-Model Agent Tool Actions. arXiv:2611.23353v2, 2026.](https://arxiv.org/abs/2611.23353v2)

[13] [Li J. Checking Retry Transparency in Agent Tools. arXiv:2611.23307v1, 2026.](https://arxiv.org/abs/2611.23307v1)

[14] [OpenBao. K/V Version 2 API, § Read Secret Version, § Create/Update Secret. Source documentation, v2.4.4.](https://github.com/openbao/openbao/blob/v2.4.4/website/content/api-docs/secret/kv/kv-v2.mdx)

[15] [Git Project. Git Commit Manual, § Date Formats. Git Documentation.](https://git-scm.com/docs/git-commit#_date_formats)

[16] [Chacon S, Straub B. Pro Git. 2nd ed. Apress, 2014, § 10.2 Git Objects.](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects)