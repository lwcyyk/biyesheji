# R62 直接进程内 ABI 的拟审实现与验收范围 V1

**状态 `DRAFT_SCOPE_WITH_FROZEN_RETURN_ORACLES`。** 本稿冻结的是可审的工程范围和可独立复核的同行为门槛。直接 Win32 SDK 与 CPython C API 属于成熟实现路径。在当前环境中，自带 `_winapi` 功能不全，已安装 CFFI 的实际 PE 费用不适配具名 R2。仍需真实批准才能编写、链接、装载或试验拟议代码。本轮已核原函数原始回值，以及替换函数表仍会留下的 `ctypes` 使用。 [现有绑定实测排除](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WINAPI_CFFI_BINDING_ADMISSION.md) · [已有静态 ABI 工件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json)

## 1. 精确提出的代码和运行范围

冻结基线为 `D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py`，SHA-256 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73`，以当前固定 Win64 CPython 3.12.14、已审 SDK 和工具链为支撑。基线源保留原字节。下面是未创建的候选路径，未来如需改动超出所列范围，应以真实用途变更再审。 [原 24 接口与 ctypes ABI](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:473) · [静态编译和导入清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json)

| 候选新路径 | 最小任务与权限 | 验收及失败退回 |
|---|---|---|
| `D:\毕业设计\auth-lifecycle\native\r62_direct_abi.c` | 只申请同一进程里的 Win64 绑定源，限 24 个原入口及确实必要的 CPython 生命周期、同线程错误码、处理缓冲和所有权接口。 | 按原签名、原位宽、实际角色核成功/拒绝/未知效应。每次独立实际加载另行授权。失败时保留新版本和测试前缀，不以未批准的替代实现补跑。 |
| `D:\毕业设计\auth-lifecycle\scripts\build_r62_direct_abi.ps1` | 只申请能复核的本地构建范围，冻结实际编译器、SDK、Python 头、库、源 SHA、完整参数及见证。 | 构建产物、失败日志和同等 Open/Native 的真实费用独立留证。无依赖安装、提权或真实运行权限。 |
| `D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification_direct_abi.py` | 只申请受限的 R62 派生。变更局限在 Native ABI、列明的必要缓冲与原子输出传递，及批准新源码身份所必需的表。 | 以冻结 R62 为对照核 `admit` 的独立批准、初始失败、原件/Claim、Barrier、真实 Stop 和尾部。另列有效实际命令及未完整处置的后果。 |

候选构建产物原位定义在已允许审查的 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\R62_DIRECT_ABI_BUILD_V1` 的独立树下，拟名 `r62_direct_abi.cp312-win_amd64.pyd`。实际目录、编译请求和第一次加载、源及最终 SHA、源 pin 路径、临时文件、发布、清理权限各须按后继批准真实固定。R62 的 `-I -S` 及原 argv 不会自动加载该目录的新模块。正式源验证要由批准后的精确物理路径、完整前置来源和实际执行版本建立。选择在原 `admit` 后的 Native 初始化阶段加载，才能保留 W 在 `_ctypes.pyd` 已绑定的原末项预期失败之前不会加载新 Native 的事实。在开发和正式运行两个阶段，旧 `SELF`／解释器／来源证书仍分别绑定已核版本。 [原 `plain_path` 物理范围门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:76) · [原 `admit` 与角色首次 Native](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:884) · [W 原末项失败预期](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md)

AST 按 `(作用域, 行号, 属性名)` 去重有 **78** 处 `ctypes`，其中 **18** 处在 Native 类之外，分布为 `spawn` 14、`duplicate_query` 2、`observe_exit` 2。另有 `Native.__init__` 的 import 本身。只替换 24 个查名或函数表仍会通过其他路径加载该模块。新作用域须覆盖 `STARTUPINFOEXW`、进程线程输出槽、归属查询结构、明确输入/输出缓冲、Job 查询结构及 DWORD 出态。保留原上下文而新增缓冲复制时，R2、R3、R5、R6/R7 及时限仍需按实际量付费。 [spawn 的原 ctypes 布局及参数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [原类外输出和签名](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:968)

## 2. 冻结回值、权源与原生阶段的实际核查

以 R62 原 `Native.call`、`good`、`adopt`、`observe_exit`、`resume` 及原首次尺寸探测的两条 AST 在内存核关键回值。仅替换本地时钟、Windows API 返回、待观察任务、关闭和发送。未发生任何实际 Win32 调用或目标模块导入，未写工程文件。 [原生封装](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:550) · [原复核退出码](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:976)

| 具名内存事件 | 原源码实得结果 |
|---|---|
| `InitializeProcThreadAttributeList(NULL, count=2, flags=0, &size)` 返回 0、122、实际 size 64 | 原尺寸门通过，后续真正初始化才可进入。不能先按一般 `good` 抛异常。 |
| `DeleteProcThreadAttributeList` 的结果 `None` | 记录的 `returned` 为 JSON `null`。一个通用 False/0 转换改变实际原纪录。 |
| BOOL 替身返回 2 | `good` 成功，但 Witness 数值是 2，原数据不收缩为 1。仅比较了可表示的合成数值。 |
| `GetCurrentProcess` 返回 64 位伪句柄 `18446744073709551615` | `good` 可用。将该值试做 owned 被原 `adopt` 拒绝 `INVALID_OWNED_HANDLE`。 |
| 等待原值 0、退出码 1 | 退出已观察。原值 0、码 259 则为 `EXIT_UNKNOWN`。 |
| 等待原值 258／`4294967295` | 前者返回尚未观察到退出，后者走 `WAIT_FAILED`。 |
| `ResumeThread` 返回 0、1、2、`4294967295` | 只有 1 才置 resumed、关闭线程柄并发送 Bootstrap 各一次。其它三个均报 `SUSPEND_COUNT_UNKNOWN`。 |

新绑定在批准的运行中须保留真正的 Win64 类型和阶段。HANDLE 与 SIZE_T 全宽，DWORD 与 BOOL 原始 32 位值与各自的语义分开。对 NULL 尺寸探测、void、伪句柄和 Wait 特值的归一化不能丢原值；发失败不得用成功的相似对象替换。必须遵循同一线程实际调用前初始化和调用后第一步的 LastError 捕获。若需释放 GIL 让阻塞 Native 执行和真实 watchdog 能够同时进展，原返回及错误仍须在适用的线程内保存，回到任何可失败的 Python 分配之前完成。 [原尺寸探测与恢复守卫](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:812) · [旧 ABI 底层结构及接口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json)

## 3. 24 个入口的拟验收表

以下均需确切真实角色、源对象、作用域、先后次序和资源。常规错误须保存原返回、适用 LastError 和已核数量。未观察或没有可靠归属使用 UNKNOWN。结果对照不能通过自行重启修饰。 [原 24 签名定义](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:521) · [原历史首次 ABI 责任](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_FOUR_ROLE_D_ACCEPTANCE_MATRIX.md)

| 原入口 | 必须保留的具体输出、所有权和具名对照 |
|---|---|
| `CreateJobObjectW` | 原 HANDLE，零主返回的失败和 R/O/I 新自有所有权，各自当前根、匿名标志和关闭责任。 |
| `SetInformationJobObject` | 原 BOOL、class 9 结构及传入字节数完整，失败和后继读回各自可见。 |
| `QueryInformationJobObject` | 原 BOOL 与 class 9/1/3 三类输出内容、请求／实际返回宽度。非原子 PID 及账户各自记录原值。 |
| `CreatePipe` | BOOL 加两个独立 HANDLE 槽。对失败、成功与第二槽尚未交到 Python 时的已知或未知归属分别留证。 |
| `SetHandleInformation` | 指定端准确 flags/mask；某一端失败不抹已创建的管道两端。 |
| `InitializeProcThreadAttributeList` | 真的第一次 `0/122/SIZE_T`，然后对已拨缓冲真实初始化。失败、初始化时点和可释放归属分别验。 |
| `UpdateProcThreadAttribute` | 同一实际属性表的句柄白名单与 Job 列表，分别核原类型、地址、长度和新状态。 |
| `DeleteProcThreadAttributeList` | 保留 void 原状态。至多释放已初始化对象一次，维护属性表存储的有效期。 |
| `CreateProcessW` | 原 BOOL、进程柄、线程柄、PID/TID 和挂起与实际继承。原参数包括可写宽字符命令缓冲，自有两个输出槽独立可回收。 |
| `AssignProcessToJobObject` | BOOL 原归属，失败要保留已产生的挂起对象和根覆盖的真实状态。 |
| `IsProcessInJob` | 原 BOOL 和成员结果两个维度，P 在 R 外及两种归属值用真实对象确认。 |
| `GetCurrentProcess` | 原 Win64 HANDLE 值、借用伪柄，既不作为新的 owned，也不执行实际关闭。 |
| `GetProcessId` | 原 DWORD、真假实际对象及返回 0 的错误。 |
| `GetProcessTimes` | 原 BOOL 和四个 FILETIME 输出。同物创建与终态时间各自可归因。 |
| `QueryFullProcessImageNameW` | 原 BOOL、传入/实际字符数和真实映像。实际使用宽字符缓冲和输出尺寸确认。 |
| `ResumeThread` | 保留原 DWORD，只有 1 入恢复证据。先登记 Resume 的真实结果，再依据原门关闭及发 Bootstrap。 |
| `WaitForSingleObject` | 原 DWORD（0、258、0xffffffff），区分等待返回和进程退出码查询。阻塞等待时外部控制仍需正常调度。 |
| `GetExitCodeProcess` | 原 BOOL 和实际 DWORD 出态。259 及失败各自留存，符合冻结观察逻辑。 |
| `TerminateJobObject` | 原 BOOL、已确认请求相位、真实 R 对象及回证。根空和各角色结束仍分别验。 |
| `CloseHandle` | 原 BOOL，实际已知 owner 与关闭/未关闭。遵守原禁止在途读、watchdog 及隔离柄关闭的前置条件。 |
| `OpenProcess` | 原 HANDLE、实际权限和对象身份；确认成功时的新所有权，未获或身份失败时的证据。 |
| `DuplicateHandle` | 原 BOOL、真实源和目标及返回新柄。保持源选项、权限和不可继承，只确认已知源/副本的实际寿命。 |
| `ReadFile` | 原 BOOL、每笔请求宽度、实际 DWORD 返回量及原始有效字节。正量、短读、109、995、在途返回不明全部单列。 |
| `WriteFile` | 原 BOOL、每笔全请求及实际接受数。持久记录短写与未知前缀，失败不自动重发。 |

## 4. 请求、回值及实物归属要单独完成

调用前固定真实 Attempt、角色、原调用序号、参数类型、请求宽度和能够在异常中保留的输出槽。成功内核侧返回以后至少分清 **已下发、真实返回、外部对象已产生/消失、输出槽可恢复、完成证据已落盘**。`CreatePipe` 和 `CreateProcessW` 的两个槽在故障后都须可审计。若只以可分配的 Python 元组作为输出，一次成功的原生创建仍可能因 Python 异常丢掉有效句柄，不能拿无元组作为源无作用证据。实际候选要明确在分配可能失败的点之前如何保存两个真实槽及角色所有权。它还应保留原始错误并在失败路径核实际关闭和持久状态。若某种实现将原内核成功后拒绝改成调用前拒绝，该差异必须明确列待准，不能作为等价路线默认接受。 [现成双槽登记失败证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_R3_MULTI_HANDLE_CAPTURE.json) · [原 Stop 观察的同回证反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_DISPATCH_WITNESS_AND_RESERVE.md)

共享一个必须等当前阻塞 Native 完成才可释放的全局结果槽时，实际看门狗、读取和停止的并发将有变化。若候选为每个活线程预先保一份在途槽，在原角色形状中，P 最多有主线程、两个读者及一个 watchdog，H/L 各有主线程与三个读者，W 有主线程与一个读者，共 **14 个线程位置**。该数对应待计的工程形状。实际峰值及资源批准另行验收。至少对同一 ABI 的阻塞读写、看门狗 Stop 和真实 EOF 分别测时。静态 GIL 调用符号只能支持接口核查。错误中的全部显式读写或未确认状态都应按实际观察付费。 [R62 冻结 reader 和 watchdog](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:735) · [旧 G4 线程和已核签名](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json)

## 5. 来源、费用与批准顺序

前一具名无缓存候选仅在实际 10 个 ctypes 阶段外部 PE 义务已消失且其它原账保留时，给新实现及未列项目留下 **3,520,277** 字节。若拟议 `.pyd` 正文同时要给四角色各一份真实 pin，另需一次独立实际物理映像验证，光这五次等长读取就要求正文上限 `floor(3520277/5)=704055`，其它所有费用暂按零。该值只给规划的上限。绝对路径验证、确实加载的 PE、编译/运行各自来源、缓存与终点、真实输入批准、存档和 R3–R8 均不能用该数字代替。旧仅有直接两项导入的 SDK 夹具仍没有可执行地址与加载观察，不能拿其 21,504 字节当新版本的实际运行费。 [当前 R2 候选余额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_C_IMPORT_PHASES_AND_CACHE_SCOPE.md) · [旧 ABI 夹具的适用性](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json)

审批先核候选实现职责和三个独立新路径，之后才可按获准范围提交可执行源和实际版源证书。成功组件、故障注入、真实 Job 单次与回归须绑定各自已批准的范围、次数和物理对象。没有形成新研究机制对成熟直接 Win32 绑定的严格分离。该申请只定义使用既有标准 API 的工程等价、最小源范围和可证伪失败条件。角色审签 V1 仍待实际答复。所有基线源、系统包、真实原件及运行计数保持当前状态。 [当前角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md) · [原 R1–R8 责任](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json)
