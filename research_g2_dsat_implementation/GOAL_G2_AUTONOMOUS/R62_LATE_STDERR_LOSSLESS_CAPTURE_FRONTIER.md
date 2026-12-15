# R62 晚回执大 stderr 的无损留存费用

已封存的 **765,099 字节** stderr 样本，在同一固定 Python 中用标准 zlib 编码后是 **1,893 字节**，且解码逐字节相等。如果保留原协议的外层管道发送，只向持久存储写这一个编码对象，具名旧账的 R6 增加 1,893 字节。若要求同时持久化原始 stderr，累计写入超原 2 MiB **723,191 字节**。同长的高熵十六进制普通对照编码实得 436,183 字节。结果只给具体样本和编解码可证边界，保留原正式证据合同。 [已封存大 stderr 原件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_NATIVE_FILE_LOCK_STDERR_FALLBACK.raw) · [原单副本具名预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

## 输入与实测方法

原 stderr 物理文件长 `765099`，SHA-256 为 `3494212849d851078d4747244ab36cfad545012650156c3df5095df8771ee19b`，与既有封存相符。旧实测是一个普通受控的 stderr 写入失败、默认 CPython 回退和末尾补写的组合形状。这里复用它的原字节，维持「条件计费样本」的原定级别。正式 R62 的实际可达性、最终具体输出仍待证。 [较大 stderr 的三段与取证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1178)

使用固定 CPython 3.12.14（SHA-256 `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869`），`-I -S -B -X utf8`，从自有旧样本作一次 cap 加哨兵读取。按 4,096 字节块依次交给 `zlib.compressobj`，以默认单 zlib 流 `flush()` 输出闭合，再用 `decompressobj` 校验全长、全文 SHA、严格编码终点和无多余输入。结果全部保留在内存中。固定解释器实际报告 zlib 构建／运行版本均为 `1.3.2`，`__spec__.origin` 为 `built-in`。普通进程在已有 `ctypes` 和验证依赖加载后，import 前后实际映像集合无新增，Python 模块增量仅 `zlib`。这份局部结果没有替编解码观察者结清初始解释器、物理来源或隐式 I/O 的 G4 责任。 [固定解释器的来源与调用参数](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_COMMAND_AND_MASTER_TEMPLATE.json)

| 输入与压缩级别 | 编码长度 | 原始正文核验 |
|---|---:|---|
| 已封存 stderr，级别 1 | 4,767 | 765,099 字节逐字节相等 |
| 已封存 stderr，级别 6 | 1,924 | 765,099 字节逐字节相等 |
| 已封存 stderr，级别 9 | 1,893 | 765,099 字节逐字节相等 |
| 等长小写十六进制普通对照，级别 9 | 436,183 | 765,099 字节逐字节相等 |

级别 9 原样本编码 SHA-256 为 `4a4b560e28e70fefeb1b8d7425fc50bbf5404d0e96c7d76ca7f44d7e6a5163fe`。普通对照用 CPython `random.Random(20261118).randbytes((L+1)//2).hex().encode('ascii')[:L]`，同样分块和终结，其编码 SHA-256 为 `dc832079015b56a4918553ccc0349e0a5ac0184da0107fbb2f7e4a09bb84b9d5`。它检验的是表示域的归纳条件，未被认定为真实 R62 的 Windows 错误形状。 [原已验证的 ASCII Hex 复制费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_POST_STOP_STDERR_BRANCH_COST.md)

将级别 9 的同一编码流分别保持完整、去最后 1 字节、追加一个 `!`。三种解码都能得到完整原文 **765,099** 字节且逐字节相等。完整分支 `eof=True`、`unused_data=0`；末字节丢失仍是 `eof=False`；追加分支 `eof=True` 但 `unused_data=1`。因此解压原文、编码闭合和物理归档确认是独立验收项。同一对象的物理退出、同步与完整读回可核之后，才能核编码的正本长度、终点、无尾字节和完整原文恢复。已解码相等只覆盖其中的一项。 [原外侧末态和完整性边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

## 晚回执固定分支的 R6、R7、R2 尺寸

固定旧 `Q=32,U=0`、14 帧、单对象发布及同一个晚 Receipt 条件样本，令原外层字节 `L=765,099`，级别 9 编码 `K=1,893`。旧合计含 L 一次，R6 为 `2,053,351`、R7 为 `2,050,795`，其余项目分别为 `1,288,252`、`1,285,696`。按同样 R59 单位，管道发送写入与随后形成的文件各自计价。未实测单条四角色整案，表为同一具名预算的替换式。 [原单副本参数表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json) · [原 R59 资源单位](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json)

| 留存布局 | 具名 R6 总预算 | 具名 R7 共存预算 | R6 相对 2 MiB |
|---|---:|---:|---:|
| 出生绑定到单个原 stderr 文件，写入 `L` | 2,053,351 | 2,050,795 | 余 43,801 |
| 外侧管道发送，再写一个原 stderr 文件 `L+L` | 2,818,450 | 2,050,795 | 超 721,298 |
| 只写一个压缩对象，原管道发送照计 `L+K` | 2,055,244 | 1,287,589 | 余 41,908 |
| 管道发送及编码归档后，还需另写原文件并同时留存 `L+K+L` | 2,820,343 | 2,052,688 | 超 723,191 |

第三行的 R7 只在接受编码文件作为物理留存对象、验证时按实际规则复原至受控内存而未另写完整正本时适用。所有行另核物理目录、授权、身份、短写、同步和外侧证据。第三行节省存量，不会撤回原管道发送的 765,099 字节。现有 G2 目标需要保存原始文件；若相应原始文件必须以实体留存，采用第四行。把编码单文件作为未来等效留存方案要先核是否符合该精确对象合同，再审实际来源、失败语义和真实授权。当前没有改动实际留存格式。 [原外层接入责任与 Base64 计划上界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXTERNAL_CAPTURE_AND_R47_BASELINE.md)

按明确的一次同对象回读，直接原件为 `L+1=765,100` 个请求字节。压缩管道路径先实际取流。若管道读请求和实际返回总数完全相同，而且此后只对编码对象完整回读一次，则 `L+K+1=766,993` 字节，旧具名 R2 剩余 `39,084` 变为 **37,191**。若管道读请求大于实际返回，额外差额与 EOF、所用原始文件同步、加载、隐式 I/O、持久化见证都另付。没有额外 PE 加载的普通观察不能构成这些运行前提。 [旧 R2 39,084 差分](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1288)

若同时维持已经具名的 G4 R6 **35,183** 和另隔离 Witness 交错 **7,455** 的预留，则比直接保留旧基数只余 1,163。即便原样本压缩到 1,893，这一组合仍差 **730** 字节。这个排除属于静态并列预留，须先核 G4 与交错是否真的各自正交并需在同次发生。实际 B–H 全域仍需要逐分支证明。 [既有 G4 条件计划](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:1245) · [前缀与交错预留](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_RESERVE_INTERLEAVING.md)

## 可推广的严格边界

设只知道输入由小写十六进制字符组成且长 `L=765,099`，若要求任意这样的输入都能无损复原，一共有 (16^L) 种。长度至多 `b` 的二进制对象不足 (256^{b+1}/255) 种。当 `b≤382,549` 时，该数量已严格少于 (16^L)，所以这整个表示域总有至少需要 **382,550** 字节的输入。对由任意原始字节组成的相同长度域，最坏还需要至少 **765,099** 字节。这两个下界只依赖输出对象覆盖全部输入时的单射性，含长度的不同编码均已计入。它们直接排除用「看起来都是 Hex」来保证在旧 43,801 字节余量内。正式 R62 的可达 stderr 域可能远小于上述表示域，必须用实际输入、错误链、原管道数据和角色合同证明。现有大小差可用于挑出须先证的义务，不影响任何已经确认的原文字节。 [原正式失败与原文保持合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/R58_NATIVE_PROBE_EVIDENCE_CONTRACT.json)

`R62_LATE_STDERR_NAMED_ZLIB_SAMPLE_MEASURED_FULL_CAPACITY_OPEN`。下一项优先沿保留直接原始文件的现有合同，证明全部允许终端分支的实际字节支配及外层同物尾部；如另审压缩留存，先冻结原件实体要求与实际编码最坏上界。普通样本与证明未扩大 ROOT、CC02 或 Native 的权限，工程源及正式运行未变。 [当前资源验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:19)
