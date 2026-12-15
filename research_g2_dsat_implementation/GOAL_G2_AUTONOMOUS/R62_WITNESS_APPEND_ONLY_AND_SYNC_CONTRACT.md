# R62 追加专用写权限与逐条 Witness 同步的边界

原 `Evidence.event` 在逐条写入、flush 和 fsync 成功后才返回。L_s/W_s 的恢复许可以这个返回为前置。已具名的追加专用 `FILE_APPEND_DATA` 句柄有实际写入证据，**公开 Win32 同步合同要求 `GENERIC_WRITE`**。借本机固定 CPython 与 UCRT 的静态检查已确认，原 `os.fsync` 确实经过该 API。现有旧追加样本不足以给原来的逐条同步合同签发兼容证书，也未据此推断追加句柄在本机一定返回某个具体错误。 [原同步及许可先后](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PRERESUME_WITNESS_AND_UNREAD_PROOF.md) · [微软 FlushFileBuffers](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers)

## 固定源码和本机二进制的同步链

| 证据层 | 实际定位 |
|---|---|
| R62 | `Evidence.event` 在第 461 行调用 `os.fsync(self.witness.fileno())`，返回才更新 confirmed 和 unknown 长度。写前拒绝或 fsync 错误均无法进入需要这条记录的许可分支。 |
| CPython | 上游 3.12.14 的 Windows 构建将 `fsync` 绑定 `_commit`。本机固定 `python312.dll` 的 IAT 加以核实，进口为 `api-ms-win-crt-stdio-l1-1-0.dll!_commit`。 |
| UCRT | 现机 `ucrtbase.dll` 的 `_commit` 导出 RVA 为 `0x85cb0`。对有效的 C 描述符，实际静态路径在 `0x85df7` 取得相应本机句柄，再经 `0x85dff` 呼叫 IAT `0xfd7d8` 的 `FlushFileBuffers`。成功分支返回 0。失败分支在 `0x85e11` 取得 Win32 最后错误，最终返回非零并设置 CRT errno。 |

固定 DLL SHA 继续为 `2282a411081ddcb1a0ccac97b9bf9cdc1ab2b0d2976a7aeb5b3985096be92597` 和 `dedb7611e1abc1ff3852dcac3d4c93a048d729e25b061973b9969f22698f14ca`。可用只读 `dumpbin /imports`、`/exports` 和以 image base `0x180000000` 为基数的 `objdump` 窄区间复核。独立解析实际 PE 进口槽确认 `0xfd7d8` 和 `0xfd6e0` 分别是 `FlushFileBuffers`、`GetLastError`。CRT errno 与原始 Win32 错误是两项证据，正式取证仍需核独立调用与错误源。后继实际 P 的加载关系需要同次复核。 [CPython 3.12.14 Windows 宏](https://github.com/python/cpython/blob/v3.12.14/Modules/posixmodule.c#L346) · [微软 CRT _commit](https://learn.microsoft.com/en-us/cpp/c-runtime-library/reference/commit) · [已核本机 CRT 共享模式及来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_XB_AND_UCRT_SHARING.md)

## 旧追加成功样本的覆盖范围

历史普通样本中的 stderr 子端以 `0x00100084` 打开，即 `FILE_APPEND_DATA | FILE_READ_ATTRIBUTES | SYNCHRONIZE`，实际完整留存 765,099 字节。它证明普通追加、退出和独立收尾。复现文本中可定位的 `os.fsync(own_file.fileno())` 发生于另一个 `TemporaryFile(mode="w+b")` 的累计量对照。旧 stderr 的实际接收和终态收尾也由拥有宽权限的外端掌握。**这里没有窄追加句柄自己承接逐条 `os.fsync` 的成功回证。** 原 stderr 的普通 flush、完整长度以及等待进程退出，各自缺少 Witness 在每条控制许可之前需要的持久确认。 [原追加实际证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_APPEND_ONLY_STDERR_FALLBACK.json) · [样本作用域](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPEND_ONLY_STDERR_ACCOUNTABILITY.md)

`FILE_APPEND_DATA` 用于允许追加并在缺少 `FILE_WRITE_DATA` 时约束已存正文。微软文件访问定义中的 `GENERIC_WRITE` 同时包含两者，能力范围更宽。收窄到追加权后的写入等价不能推出同步等价。采用原 Windows 同步 API 的现行合同，要么保留获准的可同步写能力并独立排除额外写者，要么审定新的、同物的同步者和确认路径。假设系统接受目标更窄的实际掩码，也必须有具名同物、版本和失败分支的证据，由权限和正式授权另审。文件写穿透标志属于另一份完成与恢复语义，不能静默代替原逐条 fsync 或目录持久化。 [微软文件访问常量](https://learn.microsoft.com/en-us/windows/win32/fileio/file-access-rights-constants) · [写缓冲和刷新](https://learn.microsoft.com/en-us/windows/win32/fileio/flushing-system-buffered-i-o-data-to-disk)

## 外层同步候选的因果责任和已列成本

若采用受信 S 持有同物可同步柄，P 只持允许追加的写能力，则对每条实际被确认的 Witness 行，顺序必须为 **P 确认完整写入 → S 对该确切对象同步成功 → P 获知当行确认 → P 才能继续**。文件身份、已接受区间、当行编号和真实同步结果都要绑定同一 Attempt。外层在末尾一次批量同步可以保全末态，无法为此前已经发出的许可补出这个前置因果。已有看起来完整却在 fsync 拒绝的内存反例也继续适用。实际 S 的可写句柄本身须在威胁边界之外并被逐阶段监控，因为它具有改写正文的能力；共享模式、最后写端以及此前持有者的作用域依旧要核验。 [原 fsync 反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PRERESUME_WITNESS_AND_UNREAD_PROOF.md) · [同对象读取围栏](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_INCEPTION_AND_POSTEXIT_READ_FENCE.md)

按此前具名晚 Receipt 分支的 `Q=32,U=0`，P 的 122 条 Native 完成记录、四条 P 收到的子角色报告、一条 STOP 合计 **127 次** Witness 同步。这个计数只覆盖 Witness，其余七件原输出各自的合同另计。若外层替换每一次同步且逐次新增至少一字节请求及一字节应答，仅该纸面传输就增加 **254 字节 R6**，在原 14 字节口径下超 **240**。这只排除按该传输做全量逐条替换，不能外推为所有成熟同步通知的字节下界。即使采用无正文事件，仍要独立核实每一条的真实提交、没有错配或旧事件复用、等待和异常退出，并按各责任实际计价。只同步三条恢复前置行可支持那组局部推论，但尚不足以替代其它 Witness 行的原有同步合同。 [原具名 Native 计数与前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json) · [原 14 字节模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_RECEIPT_INPUT_ARCHIVE_JOINT_BUDGET.md) · [只等待事件的证据边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ROLE_APPROVAL_RELEASE_AND_READ_EVIDENCE.md)

`R62_WITNESS_APPEND_ONLY_SYNC_CONTRACT_AND_PER_RECORD_COST_OPEN`。下一项从两套可验工程职责中作有证据的选择，一套由受保护的唯一 P 写柄保持原同步语义，另一套由获准 S 对同物在真正释放前负责逐条同步。任何现场验证和前置改动须覆盖文件权限、角色身份、实际源、返回、绑定和超时。本轮只有官方规则查证、冻结 AST、PE 静态核对和字节复算，未打开实际目标或运行正式试验。 [现行审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
