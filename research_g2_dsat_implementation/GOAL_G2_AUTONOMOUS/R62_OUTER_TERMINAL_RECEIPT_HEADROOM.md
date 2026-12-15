# R62 外层终态回执在 1,163 字节余量内的边界

**完整十个文件的具名终态元数据，按标准 CBOR 固定顺序并由既有启动记录提供前置绑定，候选费用为 1,067 字节，剩余 96。** 继续使用逐文件名的 CBOR 映射时为 1,224 字节，超 61；使用相同完整字段的 JSON 为 2,208 字节。上述都是字段宽度及一次签名单写的条件规划，同次的原始 stdout、stderr、故障正文和外部观察者还须另有证据和费用。 [测量与复现命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_TERMINAL_RECORD_WIDTHS.json) · [既有 1,163 字节的条件来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPEND_SINK_ACCEPTANCE_CEILING.md)

## 原 P 收据与外层职责

R58 把 P 本地记录、真实外侧观察和原始物理产物分开。`PROBE_RECEIPT` 取 `writer.records` 当时的前缀，并对自己的同步、关闭以及最终 P 退出明示未核。前段普通文件记录只有 `requested`、`returned` 和 `protocol`。本轮提取冻结 `Evidence.write`，给同一个内存 `stdout.raw` 分别写入 64 个 `A` 或 64 个 `B`。两个原文件的记录逐字段都为 `(64,64,CONFIRMED)`，但 SHA-256 分别为 `d53eda7a637c99cc7fb566d96e9fa109bf15c478410a3f5eb4d4c4e26cd081f6` 与 `c422e7070cb1cb455b5de9afee0d975e303d0239c72030cd7414ab5c382d3ae8`。旧收据不能靠这些字段认证后来实际复核的文件身份或内容。 [原每个文件的协议字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:427) · [原 P 自身回执边界](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1254) · [原验收外部观察范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/R58_NATIVE_PROBE_EVIDENCE_CONTRACT.json)

这里计入两个外侧原文件及 P 原八项实体，共十个物理对象。前置 `launch_sha256` 只绑定已经独立认证并可读回的实际启动来源、权源、外层职责和纪元，不能预先承诺尚未产生的实际内容。十个 File ID 与各原始正文摘要仍由实际末态观察填入本次签名记录。任一对象不存在或实际未核，保留原来的 `UNKNOWN` 或其他真实分支。给只含外侧原文和 P Receipt 的三对象方案另计数；其余七个对象只有在既有已付的独立物理证据能完整绑定时才可不在这一份中重复。目录路径与「协议确认」均不能代替这条物理证明。 [独立 ROOT 的权源、起点和实际尾部](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_ROOT_TRUST_AND_QUALIFICATION.json)

## 字段域与确定性宽度

固定元数据正文使用如下具名字段。数字采用独立位宽上界，实际最大值无需同时出现。字段类型与坐标解释随使用前已核的布局一同绑定。

| 字段 | 内容及已列宽度 |
|---|---|
| 任务与启动 | 任务 `run_id` 和已核启动记录摘要各 32 字节，JSON 各为 64 个小写十六进制字符 |
| 外层观察者与 P | 外层 `[PID,创建时间]`，P `[PID,创建时间,退出时间,退出码]`，DWORD 至多 32 位，FILETIME 至多 64 位 |
| 时钟 | 经确认 QPC 时钟来源，记录 `[频率,外窗起点,截止,确认实际进程退出,原物尾部确认]`，均留正或零 uint64 宽度。原生等待的返回与 LastError 各留 DWORD，未取得原值可用 null |
| 同卷和每件原物 | 共用已验证的 NTFS 卷号 8 字节。每件 `[FileID,最终长度,SHA-256,这一回读的请求字节数,已结清所有写能力,同步获证,精确原文已读回]`。其中 ID 16 字节、SHA 32 字节，长度≤2,097,152，具名一次回读≤2,097,153，三态确认用布尔或 null |
| 整体状态 | `tail` 用固定已定义枚举 `COMPLETE/INCOMPLETE/UNKNOWN`。真正非定长 traceback、Win32 诊断原文、证据文件自己的写入确认及求解范围须由原合同的其它证据覆盖 |

每个文件元数据的最大 CBOR 确切分量为 **65** 字节。数组首部为 1，16 字节 ID 的确定长度串为 17，两项限定 uint 各 5，32 字节 SHA 为 34，最后三态字段各 1。将字节串变回冻结 JSON 的大小写和字宽可保留同一字段语义。文件卷相同必须按实际逐一验证；多个卷须另算字段。此定长范围只含已核的一次回读，重读和错误扩展另计。这里使用 RFC 8949 的确定长度常用表示计价，未生成 CBOR 编码器、运行时新逻辑或真实签名。 [RFC 8949 §3.1](https://www.rfc-editor.org/rfc/rfc8949.html#section-3.1) · [原 G4 条件计划的独立签名宽度](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1243)

逐文件名布局在每行附该文件名称。较短布局保留外侧 stdout、stderr 和 P Receipt 三个命名记录。P 其余七个元组按冻结 `FILES` 顺序排成一个数组，依次为 `SOURCE_AND_PLATFORM_LOCK.json`、`NATIVE_CALL_WITNESS.jsonl`、`PROCESS_AND_JOB_IDENTITIES.json`、`OWNERSHIP_LEDGER.json`、`EXIT_AND_CLEANUP.json`、`stdout.raw`、`stderr.raw`。顺序和行数以实际源码 AST 抽取核对，所有名下的原始文件本身仍须持久留存和真实回读。签名还必须覆盖版本、次序、全部内容和可信任务关联。冻结源码或所授权的布局变化之后不能继续用旧顺序认证。 [冻结 `FILES`](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:18) · [计价脚本和精确字段表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_TERMINAL_RECORD_WIDTHS.json)

## 与 2 MiB 条件预算的对应

JSON 一列以原 R62 `canonical` 按严格 ASCII 字段计算，含结尾 LF。CBOR 使用相同数据域的确定长度字段计价，关联完全相同的一份实际启动记录。签名字节只预留通常 64 字节的分离签名；另有签名包装、密钥指纹变化、复制和额外失败资料时按实际收费。下表的「剩余」均相对既有具名 R6 的 1,163 字节。实际正式签名数量 0。 [原 `canonical` 实作](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:71) · [既有 Ed25519 证据费用边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1243)

| 具名表示 | 正文 | 加 64 字节签名并各写一次 | 剩余／缺口 |
|---|---:|---:|---:|
| JSON 三件元数据，启动记录引用 | 994 | 1,058 | 余 105 |
| JSON 三件元数据，源、批准、启动计划三指纹分别内联 | 1,165 | 1,229 | 缺 66 |
| JSON 十件元数据，逐件名 | 2,144 | 2,208 | 缺 1,045 |
| CBOR 十件元数据，逐件名 | 1,160 | 1,224 | 缺 61 |
| CBOR 十件元数据，七件固定顺序及启动记录引用 | **1,003** | **1,067** | **余 96** |
| 同上顺序，三指纹分别内联 | 1,104 | 1,168 | 缺 5 |

把最后可放入的十对象方案的 1,067 字节再以完整管道发送后写入，在原 `R6` 口径下为 2,134，超本项余量 **971**。要实现余 96 的布局，必须是已授权独立观察者在原位完成一次写入，且无其他全量传递。把签名字节内联进该同一 CBOR 对象，原同范围长度为 1,079，R6 余 **84**，仍需确认具体签名体边界、写与同步。分离写入后一轮正文和签名各加一哨兵，明示读请求共 **1,069**；从旧具名 R2 余量 39,084 减此只余 **38,015** 给其他新事项。旧 P 八件一次全文回读的已列预算只有在实际同一物理读、长度和证据被授权复用时才承接。 [先前 R2 读回预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1288) · [原 R59 累计写入单位](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json)

这份样例价格支配结构化的同次终态元数据。现有来源并未证明可直接成立的启动引用、真实 signer、外层实际 stdout 空、全部关闭、各原件持久化和完整错误正文。余 96 也需要容纳同一条件分支其余未计外层对象，任何新元数据均照实际支出。若实际要求保留非定长 JSON 错误正文或另存所有已签编码的同时解码文件，须同时支付其真实占用。标准 CBOR 这里只做窄字段算术，未替代原合同里的任何文件或权限。 [上轮外层原始接受量与实体条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPEND_SINK_ACCEPTANCE_CEILING.md)

`R62_OUTER_TERMINAL_RECORD_CONDITIONAL_1067_BYTES_FULL_RUN_OPEN`。下一项是给原有启动记录和真实外层 signer 建立单次同物、同域、单写的批准与观测链，同时证明获准故障分支的原始输出与剩余项目能装入同案。所有正式实验、工程源码、历史批准和旧原始证据保持原状。 [统一验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md)
