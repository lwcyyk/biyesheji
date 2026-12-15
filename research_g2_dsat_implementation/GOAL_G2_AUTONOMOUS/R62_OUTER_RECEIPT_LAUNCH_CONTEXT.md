# R62 外层回执的启动引用与时钟费用

**旧 G4 的 878 字节 PLAN 是可复核的字段样例，当前未签发的启动证据只能由实际权源物化。** 上一轮十对象外层回执支出后只余 96 字节。在确切同一、已授权且原本就需签发的未来 PLAN 内绑定目标时钟和外侧 QPC 的采样，按具名宽度增加 **82 字节**，留 **14**。单独为同样四项时钟字段制作第二份 CBOR 正文及分离签名则为 **97 字节**，已超这个具名余量。以下复核这一引用实际已有的字段、缺少的授权顺序和相应精确费用。 [上一轮 1,067 字节终态预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_TERMINAL_RECEIPT_HEADROOM.md)

## 旧 PLAN 实际给了哪些字段

从 `OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json` 中的历史复现文本只提取构造 `header`、`short_header`、`staged[0]` 和 `canonical` 的纯 AST。沿原 `ensure_ascii`、紧凑分隔和结尾 LF，实得 **878** 字节。外层包含 `event`、`ordinal`、`body`、`prior_segment_sha256`、`receipt_auth_reference`；正文包含 `schema`、`attempt`、`run_id`、`launch_plan_sha256`、`origin_certificate_sha256`、`input_approval_sha256`、`source_catalogue_sha256`、`finished_scope`、`digest_rule`。原例用 `f` 填满各摘要长度，只提供宽度与依赖示例。当前没有实际批准的 signer、外层执行源、当次 QPC／GetTickCount64 读数或对应文件对象。 [旧 PLAN 实际构造与权源说明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json)

未来真实引用需要同时绑定经授权的独立外层职责、本案固定构建和原批准、同一时间域、实际生效的初始事件。P 的 File ID、文件内容状态和实际退出必须在物理对象产生后另取得，之后才由外层终态回执登记。把已经真实签过的 PLAN body 改为另一组字段会改变原摘要，历史证据原字节保持。下面的尺寸变动均针对一个**未来新签发的、已明确批准含这些字段的 PLAN**，在原来已计一次 JSON 加一份签名的位置上增加正文。 [原 R57 承担实际源、纪元、对象和末态的责任](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_ROOT_TRUST_AND_QUALIFICATION.json)

## 真实时钟与批准依赖

本轮固定 CPython 3.12.14，重新核其解释器 SHA-256，并在普通只读组件中取 `QPC → GetTickCount64 → QPC` 与真实 QPC 频率。观察的四元组为 **`[1233445108190,123344484,1233445108224,10000000]`**，该解释器 `time.monotonic()` 仍报告 `GetTickCount64()`。原 QPC 括号宽 34 个计数，按该次 10 MHz 样本折合 3.4 微秒。这个区间只定位这次实际读调用，不能推成 GetTickCount64 的量化或精度上界。普通四元组的紧凑 JSON 本身 48 字节；放入旧样例用同一 `clock` 字段则增加 57。没有建立 Job、读正式原件、执行项目入口或改变系统时钟。 [原固定解释器与外层时钟分域](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_HOST_TARGET_CLOCK_DOMAINS.md)

四元组正式定义为 `[qpc_before, tick_ms, qpc_after, qpc_hz]`，各项须绑定相同实际观察者、同一引导纪元与合法读取时点。目标 `external_start_monotonic` 继续按目标域、原精度和经批准的实际起点生成。外层用自己的 QPC 看守相应窗口。原 R62 的 Approval 核对最终 Policy 的完整原文摘要，其中包含目标域的实际起点。先签过采用假定起点的原文后，不能凭新 PLAN 或终态回执修正冻结的 Policy。正式可用顺序依旧是允许的真实采样、原文物化、独立核准及一次发起，费用和时间从指定原纪元计算。 [原实际起点及原文审批依赖](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EPOCH_APPROVAL_DEPENDENCY.md) · [原 R62 最终 Policy 哈希门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:208)

## 合并与单独签发的准确费用

令 `E` 为既有量表在已留 1,067 字节十对象回执之后的 R6 余量，`E=96`。旧已列 G4 正文与签名成本保持原值。倘若在同一份未来批准的 PLAN 中同时写入实际时钟，签名仍按这条 PLAN 的原一份已经计价，下面只加正文差值。若另做一段独立记录，须支付自己的正文、真实签名和实际传递、归档或读回。 [已有 G4 六记录与签名费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

| 具名表示 | 该 PLAN 新正文大小或新物件小计 | 相对旧表新增 R6 | `E` 实际余量或缺口 |
|---|---:|---:|---:|
| 同一 JSON PLAN `clock`，三个 uint64，QPC 频率固定且实测 10 MHz | 960 | 82 | 余 14 |
| 同一 JSON PLAN `clock`，四项均给 uint64 最大位宽 | 972 | 94 | 余 2 |
| 同一 PLAN 带 10 MHz 时钟，再写独立观察者的 DWORD PID、FILETIME | 1,005 | 127 | 缺 31 |
| 另一个标准 CBOR 字数限界的四项时钟数组，附 64 字节分离签名 | 33 + 64 | 97 | 缺 1 |
| 前一独立记录还需在正文带已认证 PLAN SHA 原字节 | 33 + 34 + 64 | 131 | 缺 35 |
| 真正已付同域来源中有已核的频率，另签仅三个 uint64 | 28 + 64 | 92 | 余 4 |

单独的 CBOR 算例按实际字段：确定长度数组首部 1、三个宽整数各 9、已知最多 uint32 的频率 5。加入源 PLAN 的 32 字节哈希需长度首部 2 和正文 32；表按数组项数仍小于 24 计。后两种引用形式都必须签覆盖本案、域、旧对象和这次观察的规范上下文。若 context 仅靠规定位置取回，必须已有受信且被计费的前置对象身份和签名验证路径。上述 92 不包括额外传输、物理记录格式、EOF、失败摘要及 ROOT 动作。 [RFC 8949 数值与字节串表示](https://www.rfc-editor.org/rfc/rfc8949.html#section-3.1) · [上一轮终态字段的固定顺序与原物](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_TERMINAL_RECEIPT_HEADROOM.md)

若新 960 字节 PLAN 及 64 字节分离签名共同执行一次新的哨兵回读，明示请求为 `960+1+64+1=1,026` 字节，上一轮 R2 的 38,015 变为 **36,989**。若原已批准且同一次确切物理回读已经包括旧 878 和签名，唯一实付差为 82，余 **37,933**。二者不能都按有利数入账，实际身份、路径、签发对象稳定与同次复用须可证。一次未计的额外完整传输会用光这些 R6 余量。 [旧具名 R2 的外层份额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_TERMINAL_RECEIPT_HEADROOM.md)

`R62_STAGED_LAUNCH_CLOCK_CONTEXT_CONDITIONAL_WIDTH_BOUND`。旧 PLAN 仅可借用其字段形状。只有实际独立 signer、前置授权和时钟读证在同一已计的新签发对象闭合后，才能使用余 14（宽域余 2）的条件布局。下一项核定现有正式授权是否能让所指外侧在正确时间物化并签发最终两份原文和其 PLAN，再合实际原始输出等剩余费用。本轮仅有读源、算术和普通时钟读取，工程源码、正式批准、Job 与 CC02 恢复和回归实际次数保持原记录。 [既有集中授权状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)
