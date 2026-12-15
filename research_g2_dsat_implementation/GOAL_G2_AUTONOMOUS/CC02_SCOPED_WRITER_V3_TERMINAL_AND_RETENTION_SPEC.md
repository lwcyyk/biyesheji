# CC02 后继合成范围的终点身份与留存规格

本文件是待审规格。实际 V2 单次已消费，裁决仍为 `CC02_SCOPED_WRITER_STOPPED`。工程源码、冻结诊断及 V1、V2 暂存物均尚无新的操作。本机普通进程提供同一系统上的 API 对照，尚无后继 AppContainer 复测。 [V2 裁决及真实回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V2_ACTUAL_DECISION.md)

## 1. 两个必须共同修正的准入点

**终点重查。** 普通独立测试持有一次真实创建返回的进程句柄。在活体中记录映像、PID 和 64 位创建时刻，确认零等待返回 258，再放行子进程退出。末态对同一个仍持有的句柄确认零等待返回 0、真实退出码 37。此时 `QueryFullProcessImageNameW` 再次返回了 Win32 31，而先后两次 `GetProcessTimes` 均成功，创建时刻与活体一致，退出时刻一致。关闭句柄发生在观察之后。由此在同一 Windows 上实证区分了终点时间与终点映像查询。原 V2 的同一前置失败从未执行其内部后续时间查询，仍按 STOPPED 记录。 [普通持有对象观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_HELD_PROCESS_EXIT_TIME_VS_IMAGE_QUERY.json) · [V2 原复查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:562)

**留存命名空间。** 现 staging 同时留存 V1 的 0 字节对象及 V2 的 7 字节对象。原 `prepare` 只容许 staging 有 V1 一个名称，原历史检查还同时硬性要求该对象为零字节。旧代码即使只修改终点查询，也会在启动前因目录集合不相符而停止。新纸面合同需要同时接受两件确切留存物，仍在目录实际名称集合有缺项或额外对象时停机。不得为通过预检删除或搬动旧物。 [唯一旧名检查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:271)

## 2. 终点放行谓词

实际创建所得为 (h)，活体记录含真实映像、创建时刻与 PID。合同要求挂起态映像、创建时刻、DACL 和六项权限核验原样通过。持有者从活体观察到末态期间一直登记、持有同一个已经确认的进程对象柄，无释放或换绑。不经 PID 再打开。Windows 进程句柄在关闭前保持有效，故同一 (h) 的终止可归属于活体已核对象。只有当所有权连续和以下末态条件都通过，才允许继续新样本的内容验证。

| 观察 | 放行条件 | 异常和未确认责任 |
|---|---|---|
| 同对象持有 | 原始登记的值和 `self.pi.process` 一致，且冻结持有区间无释放、替换和重新打开。 | 无原始活体记录、持有断开或柄不明均停止。PID、相同句柄数值或相同路径不能各自承担连续性。 |
| 两路 EOF 和实际终止 | 两条原捕获通道都确认 EOF，真实对象 `WaitForSingleObject(h,0)` 返回 0，随后 `GetExitCodeProcess(h)` 调用成功且实际为 37。 | TIMEOUT 仍属于观察窗口或走冻结清理；WAIT_FAILED、异常码或退出读取不明均不推进。 |
| 一次末态时间查询 | 在同一 (h) 上真实调用已绑定的 `GetProcessTimes`，实际成功，创建时刻按完整 64 位值和活体记录完全相等。按实际返回保留退出时刻。 | API 拒绝记录原 Win32 错误并停止。创建时刻不等为身份不一致。退出时间作为实际观测，不借单纯比较墙钟时间制造新的时限证明。 |
| 当次子回执 | 依原冻结条件核实际 PID、输出、标准错误为空及当前 7 字节与声明摘要。 | 读回、格式、对象、职权、关闭或输出任一未知时，保留事实和暂存物。子自报不能取代后续独立文件正文核验。 |

末态时间读取在 V2 已有 API 绑定和原指纹助手调用序列中。新规格保留真正的末态时间条件，撤销退出后重新取得映像路径的成功前提；活体映像核验仍为强制条件。末态时间获取不增加原顺序的 API 或申请权，原来这里先查路径再查时间。若上位合同要求退出后实际映像查询必须成功，采用本规格需要明确变更该项。活体路径观测、末态同对象归属及完整物理已加载映像仍分开。任何后来落盘的状态不得改写 V2 的停止回证。 [实际 API 绑定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:184) · [老助手调用顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_SOURCE_DRAFT.py.txt:261) · [Windows 进程句柄](https://learn.microsoft.com/en-us/windows/win32/procthread/process-handles-and-identifiers) · [GetProcessTimes](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesstimes)

## 3. 最小待审改动、固定对象与失败停止

纸面变更仅包含下一轮新诊断的版本绑定、`collect` 的身份终点、`prepare` 的目录白名单和有名留存物的元数据核对，及它们对应的结构化证据。禁止回改 V2 脚本、原执行源、原审批输入和三份原始回证。建议使用从未使用的新 staging 与 published 名称 `CC02_SCOPE_PROBE_V3.raw`，位置与原两目录相同。所有实际 V3 名称、文件 SHA、精确 argv、授权摘要和生效阶段须在用量批准前另行冻结。

| 固定保留在 staging 的对象 | 卷 | File ID | 长度 |
|---|---|---|---:|
| `CC02_SCOPE_PROBE_V1.raw` | `ea66413a66410931` | `154e1b00000002000000000000000000` | 0 |
| `CC02_SCOPE_PROBE_V2.raw` | `ea66413a66410931` | `27501b00000002000000000000000000` | 7 |

两件均按各自 File ID、真实路径、文件种类、单硬链接、长度及预期受保护 ACL 绑定。ACL 字节锚沿原创建回证 `08c2d4b8c474ebd2838199b755cf6e8dcb10ca1736b9551c5de441b359dfef46`，待下一次真实核对。旧物只允许申请属性及安全描述符权限 `0x20080`，继续沿原不分享写或删除的保护模式，两个命名元数据保护柄连续保管至解围。前后分别记录真实核验回证。不得打开旧物正文、移动、写入、改 ACL 或删除。V2 的 7 字节只核已存在的长度，不借子回报摘要当作原文权威。任一旧物身份、属性或 ACL 缺证，停在新内容写入前。若操作期间出现漂移或未知写者，按照真实阶段保留已产生的部分和证据。 [V1/V2 真实状态及范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V2_ACTUAL_DECISION.md) · [原 V1 元数据保护形式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:288)

后续若获得新的精确执行批准，只允许新对象一份完全相同的 7 字节测试内容。目录根、保持的 AppContainer、真实 DACL 限制、std 继承四个明示句柄及只用一次恢复先前约束继续适用。终点身份通过后才走新 staging 同对象 8 字节请求、一次同卷无覆盖发布、两目录真实同步、同物 8 字节复核及八项实际最终访问拒绝。删除只在核对完整的新对象回证之后按 File ID 进行。失败保留新对象，不自动重试。正式 Grant、原件读取、Attempt、Job、P1/P2 与回归均无新资格。 [原发布与删除路径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:584)

## 4. 可检验的费用门

保守提醒，明示宿主句柄容量和整机总句柄不同。按上述具名保持两个旧对象，原生挂起阶段按命名计的同时持有为 4 个 Archive 目录、2 个旧物属性柄、1 个 runtime 映像柄、1 个新样本写柄、6 个管道柄、进程和线程各 1、子令牌 1，共 **17**。新的身份观察复用进程柄。非映像运行库及 ACL 的其他暂存资源须依旧分别清理和计费。示例 17 只对确认的命名句柄结构成立，不证明本机全部原生资源或异常部分输出的峰值。

若下一版八份固定控制输入仍采用同样的分类，只有一个获准决定文件、一个待审新源替换原始相应控制项，其他六份正文合计 551,800 字节保持。决定文件上限 524,288，待审源 65,536。加活动锁 1,048,576、绑定源 65,536、内部回执 65,536 和 11 个哨兵，得到内层控制读上界 **2,321,283 字节**。Runtime 已列 10,234,341，内层管道两路各 4,097，新样本两次各 8，得到 **10,242,551**。继续按原外侧 3,007,290 上界，全部已列读 **15,571,124**，写请求包络仍为三份各 65,536 的证据及 7 字节原文，合计 **196,615**。当前预算下没有额外完整输入 read 的余量。若增加旧物正文读取、另读一份批准或证据正文、使运行包拓扑改变，必须完整重新核算并取得相应批准。 [V2 原分项预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

字段局部复算沿旧 ASCII 紧凑规范 JSON。用 V1/V2 两个已知身份形状，以一个 `preserved_previous_fixtures` 数组替换原有单对象字段，局部增量为 **313 字节**。若终点记录只含固定状态、Win32 时间查询结果和两个整数 FILETIME，以最大 DWORD 和两个最大 64 位数测得该独立包装至多 **178 字节**。两项合计的具名增量估计 **491 字节**，仍须用真实新稿验证全部帧。禁止借该局部计算将任意异常文本缩为固定字段。

不扩大原证据帧限制。待审实际文本须证明新终点记录与两条旧物元数据进入已有三帧上限 4,096、16,384 和 45,056，合计 65,536。超出时停止并保留可知前缀。上述数字只为新草案的静态验收条件。

## 5. 待审范围与执行额度

建议在现有研究目录仅新增一份 `CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_SOURCE_DRAFT.py.txt`，用于后继源码的静态验收。范围严格限于第 2、3 节中的新身份谓词、目录及保留物扩展和所需绑定、证据字段。授权范围可包括静态 AST、内存编译、源锁及预算核对。实际诊断子进程、AppContainer 启动、创建新样本及旧物操作不在此阶段。待稿件合格后才冻结完整新摘要、唯一外层命令、正式作用范围、读写和次数，供独立单次复测审批。V2 现存对象、回证及用量维持原合同。
