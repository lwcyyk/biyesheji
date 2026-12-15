# CC02 Runner V3 合并源码申请 V2

**待表决，只授权编写和静态验收。** 唯一拟新增文件为 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_RUNNER_V3.ps1`。本申请合并 V1 的入口范围与后来发现的失败回报缓冲修订。V1 原字节保留。已发布 Probe V3 保持原位置和原版本。G2 调度仍为 active，单次运行尚未准入。

## 实施范围

1. **普通角色启动。** 保留实际选定的同 SID、非提升、存活主令牌及原进程身份核验。ObserverBefore 与 ObserverAfter 可改用 `CreateProcessWithTokenW`，`dwLogonFlags=0`。已观察到提升入口的 `SeImpersonatePrivilege` 启用。Writer 与 Recovery 保持已选无 profile 入口。源码必须保留真实退出、两路实际 EOF、原进程句柄与独立封存。未知效果保留已见前缀并停止。当前申请不授权改用户权利、会话、ACL 或启动任何角色。 [原入口审查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_LAUNCH_ENTRY_DECISION_V1.md) · [实际令牌回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_LAUNCH_TOKEN_READBACK_V1.json)
2. **描述符准入分支。** 在同一新源编写与静态核验独立取证分支。仅在另有批准时，按本机安全口令交互获得合成保管角色实际令牌，在内存中审计三个候选描述符的来源、继承、Owner／Group 与适用权限。此分支本身不启动四阶段、不创建叶和案槽、不改变物理 DACL。内存产物只能登记为候选固定参数。以后实际验证仍须从对应物理对象严格核对。取证没有得到可靠候选值时，停止在冻结单次运行票之前。 [原描述符入场边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_LAUNCH_ENTRY_DECISION_V1.md)
3. **失败回报和原始前缀。** 将同一证据的两个 UTF-16 大表示替换为一个有界 UTF-8 工作区。两条通道增量编码，异常或截止时冻结已提交前缀。若有仍在进行的原生读，保留其独立缓冲、前缀状态及所有权。迟返者不得改已冻结报告。stdout 封存仍取原始字节，原有 stdout、stderr、File ID、ACL 及退出判据保持完整。 [失败反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:860) · [单工作区结构](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:873)

## 保持原读取调用的 stdout 布局

stdout 既要保留原字段给 seal，也要参与 Base64。把原始正文与直接读取安排在同一个 8,193 字节稳定分配，含 8,192 字节前缀和一个超限守卫字节。ReadFile 只借用已提交长度之后的区间，每次仍最多请求 4,096 字节。经核实的返回才推进提交水位。封装只读已提交的前缀。冻结后，未完成的借用只可能触及未提交尾区；其结果不再改变已封装工作区。未确认读不得释放或复用这份分配。保留独立 stderr 16,384 字节暂存。两个通道各最多保留两字节 Base64 残余。两个管道的真正 EOF 仍要分别证实。 [现有读取与 EOF 判据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V2.ps1:478) · [原文 seal](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V2.ps1:749)

| 同窗具名容量合同 | 字节 |
|---|---:|
| 唯一 UTF-8 工作区 | 100,352 |
| stdout 原文与其直接读取合用 | 8,193 |
| stderr 直接读取暂存和两个通道残余 | 16,388 |
| 其它外层同窗具名缓冲的纳入条件 | 4,096 |
| 外层已列条件合计 | **129,029** |
| 探针工具正文与实际已列元数据 | **127,808** |
| 已列合计 | **256,837** |
| 余下未列同窗具名缓冲可用 | **5,307** |

该布局较此前单独保留 stdout 暂存的布局减少 4,095 字节。它没有缩减诊断正文上限，也不增加 stdout 的读取调用。必须证成前缀所有权、元数据限宽、其它具名缓冲和非同窗峰值后，才能确认整个 R3。已列合计与余量是条件计算。 [先前布局和字节上界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:873) · [工具热区实际已列元数据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:899)

## 静态验收与单次执行前置

- 核准实际新增文件差异、语法、无副作用的互操作声明编译及 SHA-256。预发布工具副本保持 43,764 字节与原哈希。禁止触碰保护副本与历史文件。
- 普通角色 API、三个描述符的候选取得及缓冲修订之外的流程不纳入本票。仍只有四阶段、一套请求、现有十个路径。失败保全不增加真实正文来源，单叶发布权和判定维持旧边界。
- 不扩大 4 MiB／1,024 次 R2、512 KiB／128 次收尾，或 256 KiB R3。新的封装按单次写和原冲刷保留显式操作数。实际新源仍逐分支复账；其余 R6/R7 生产端与独立保全费用保留。正常、首失败和终态不明均须验收。 [已有调用账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PUBLICATION_AND_ONE_RUN_REQUEST_V1.md:12)
- 源通过静态验收后，先绑定真正的普通主令牌、启动入口、参数和外层监督。实测准入取证及 `CC02_SYNTHETIC_SLOT_ONE_RUN` 各按自己的范围批准。权源、譬如实际 Commit 后获得的独立启动批准，仍按原阶段。此票不授予登录取证、执行、重复发布、读正式原件或重跑 V3。

回复以下完整摘要只批准本页的单文件源码范围。

~~~text
SHA-256=<本申请完整 SHA-256>
CC02_SYNTHETIC_SLOT_LAUNCH_ENTRY_SOURCE=APPROVE
~~~
