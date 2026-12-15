# CC02 同一 Attempt 的跨阶段盘点复用与句柄下界

**在当前逐案 32 MiB 的具名读账下，若文件只允许通过持续持有已核只读句柄来复用第一次核验，至少要跨两个阶段同时保留 93 个不同运行包文件。** V3 原 18 柄上限即使全部留给最大的 18 个文件，第二阶段仍至少要请求 **2,032,936 字节**，比旧具名读余量多 **1,613,161 字节**。这一结论针对同一 Attempt 的保管写端和 P 两个阶段，留存对象、第二阶段实际加载及剩余费用仍需与正式合同相符。 [逐案 33,134,657 字节原账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md) · [V3 原柄上限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:208)

## 适用的来源模型

保留第一次完整盘点及之前具名费用。对 184 个运行包文件，第二阶段若无已审定的连续保护与同物消费证据，就按原盘点形状独立重读该物全文及一个哨兵。若有连续保护且真实加载匹配，可按批准规则复用第一份证据。仅比较一种限于原文件逐柄保护的成熟路线。每个被复用文件需要一个从第一次读前保留到第二阶段消费的独立物理对象柄，保持已证读分享和命名空间条件。若采用其他等效的权威包版本保护，须独立核定其作用域及成本。前次读过相同路径、同一账户还在运行或工作区保留原 SHA，都不足以证明后来加载的是同一已保护版本。 [原来逐物核验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:341) · [CreateFileW 的分享生效区间](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew)

归档准备清单中，这 184 个条目对应 184 个不同的「卷号、File ID」对，硬链接数均为 1。每物旧请求大小是 `length+1`，合计 10,234,341 字节。首次盘点关闭全部普通文件的读柄，只保留解释器 `image`。因此冻结 V3 没有同时持有后面算出的句柄集合。原约束以该旧模型的具名 419,775 字节余额为起点，正式独立权源、不同源码、失败及其余读取尚未从这份余额扣除。 [184 项准备事实](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json) · [旧 V3 文件关闭时点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:354) · [既有角色来源边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ROLE_SOURCE_CONTINUITY.md)

## 字节与调用次数的联合下界

设保留 `h` 个不同文件，最多可省下其旧请求大小的 `h` 项降序前缀和。交换任意未选的大文件和已选的小文件，节省量不下降。因此仅靠选择其他 `h` 个柄无法优于前缀和。需要总共省至少 **9,814,566 字节**。按旧准备清单复算如下。

| 连续保留的文件数 | 可省的最大请求量 | 至少仍要追加的请求量 | 相对 419,775 字节 |
|---:|---:|---:|---:|
| 18 | 8,201,405 | 2,032,936 | 超 1,613,161 |
| 92 | 9,809,593 | 424,748 | 超 4,973 |
| 93 | 9,822,707 | 411,634 | 余 8,141 |

93 是这个字节子问题的精确最小值。最后一行只表示，在所有选中项都取得实际复用资格时，所列正文请求能够落入旧名义余量。一个新角色若仍须真实读取源码、映像或原件，这些请求照计。 [原每案账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md) · [不同阶段的加载来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ROLE_SOURCE_CONTINUITY.md)

调用账分开算。以前一轮选定的成功盘点接口为准，每个普通文件有 **19 次**所列方法和 API，十个目录及枚举有 **393–413 次**。为使下界偏向可行，取旧剩余区间的最大值，并假定保留的每件文件能省掉全部 19 次，无另付连续绑定和实际角色加载费用。若目录首查已获得连续保证，第二查的文件部分至少是 `19×(184−h)`；若仍重复目录及枚举，至少再加 393。任意其他未计动作只会抬高该路线的要求。 [前一轮逐项次数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_R2_NAMED_OVERHEAD.md)

| 时槽样例 | 旧具名动作后的最大余量 | 目录盘点已连续时的最少留柄数 | 仍重复目录盘点时的最少留柄数 | 目录盘点已连续，兼顾 32 MiB 的最少留柄数 |
|---:|---:|---:|---:|---:|
| 60 ms | 205 | 174 | 194，超 184 项库存 | 174 |
| 75 ms | 1,370 | 112 | 133 | 112 |
| 100 ms | 2,540 | 51 | 71 | 93 |

表中最后一列是两项必要条件的最大值。若只对费用模型内的文件检查和读取优化，选最大的相应文件可以同时达到这两个简化条件。真实重新核实和其他开支不在该充分性内。在旧逐案 P 出生切面，四对管道和 Policy 只读柄、返回进程及线程共 **11** 个待计句柄，与运行包文件不同。若运行包保护仍跨该出生切面，则这一旧形状分别至少为 **185、123、104** 个宿主柄。正式 R3 限额仍待批准。这里排除的是直接保留 V3 的旧 18 柄约束并靠逐文件持柄完成该复用的方案。 [P 出生切面与费用语义](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md)

## 目录级复用的验收责任

要让一次盘点以较少宿主句柄覆盖两个真实阶段，先给出独立的**目录及文件版本连续保护**。其内容应能逐项核查。

- 在第一次完整盘点前确认根及祖先、合法名字和物理对象、真实写者权限与既有写能力，明确保护设立后的范围。检查至少包括正文覆盖、删除或替换、可写映射、可引入或重定向的来源及授权谁能改动 DACL。只持目录属性柄不能替代该证据。已有 NTFS 普通对照中，对该目录只取属性且不分享删除，普通改名仍能发生。 [原目录与祖先实验边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ARCHIVE_ROLE_BOOT_AND_CONTINUITY.md)
- 在两阶段及中间审批等待中维持同一受信、可复核的保护，不用已关闭的单文件分享保护填补间隙。绑定保管写端、P 的两个实际加载来源和失败语义。合法从该命名空间重新打开和读取的结果仍要真实看见。保存版证可使一次完整内容认证服务两阶段，不能替代本来要求的实际加载、读返回、失败及截止事件。 [原真实读失败与保护区别](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ARCHIVE_ROLE_BOOT_AND_CONTINUITY.md) · [两阶段实际发起方案](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md)

下一项是核定**实际 S 与运行包目录的连续保护范围**，将可更改的主体、已有写端以及两个进程的真实加载核验落到同一个审签对象。若该保护不成立，按上表重新选择可核支持的来源范围和真实额度。当前只复算已封存盘点，并核旧源码与接口合同。正式源码、ACL 和授权保持原记录，两阶段、Job 及定向回归尚未运行。 [正式角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)

## 当前目录的实际只读核对

对已准备环境根、`runtime` 根、`python.exe` 和 `python312.dll` 读取当前 Windows 安全描述符。四个对象均为受保护的 DACL，所有者均与当前账户 SID 一致。四个描述符都分别给该 SID 一条非继承的显式 `Allow FullControl`。这证实当前目录方案没有用 DACL 排除同一普通账户对样本来源的更改权。它没有证明某个实际进程在已施加分享限制、受限令牌或其他防护时能够写入。用户选定的目录所有者若同时作为 S，后续必须明确哪些持有同账户能力的进程纳入受信范围，或者取得可验证的额外隔离和保护区间。现场只读取安全描述符，未打开正文、请求写权或更改任何 ACL。 [现有角色候选与保护条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md:27)
