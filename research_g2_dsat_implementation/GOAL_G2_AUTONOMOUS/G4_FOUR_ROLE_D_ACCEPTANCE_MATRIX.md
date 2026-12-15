# G4 四角色 D 盘方案的验收矩阵

本次冻结纸面对象和淘汰条件。方案选用同一份 D 盘 CPython 启动四个角色，保留 R62 的 `ctypes` 和原生接口语义。对照以 R62 驱动 SHA-256 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73` 为准。当前源只接受 C 盘解释器。D 盘方案需要独立核定路径合同、来源和资源。本次只读取来源、现有报告和文件元数据。项目源码、目录权限、已执行的 V1 证据和审批包保留原字节。正式输入读取、V2 启动、目标进程、Job 和回归均为零。 [角色与 ABI 来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_PREPARED_RUNTIME_ROLE_BINDINGS_AND_ABI_COVERAGE.json)

## 角色和真实启动边

本案的共同解释器路径取现有准备位置 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_EARLY_PRE_WRITER_V1\runtime\python.exe`。既有准备记录的 SHA-256 为 `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869`，卷为 `ea66413a66410931`，File ID 为 `2d451b00000002000000000000000000`。同 SHA 的 C 盘对象和旧 `bootstrap_read.exe` 各有独立映像身份。该 D 路径只用来指定审查对象。旧保护清单和既有授权未覆盖增补该目录。 [实际准备记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json)

| 角色 | 启动方和进入条件 | 持有与独立观察 | 退出责任 |
|---|---|---|---|
| `P` | 独立宿主启动所绑定的 D 映像，封存外部启动和来源回证。确认 P 在 R 外后，才开始子进程序列。 | P 拥有 R、H_s 的创建返回进程柄，以及独立打开的 L_s、W_s 进程柄。P 取得 O、I 的短期 query 副本并检查各层归属。 | P 发起 R 的终止并确认三个子退出和 R 为空。独立宿主记录 P 自身退出、管道尾部和已发布回证。 |
| `H_s` | P 在 R 中挂起创建。P 复核同一子对象的身份和 R 归属后恢复，随后发送绑定的 BOOTSTRAP。 | H_s 持有 O，创建 L_s，转发子证据。P 使用保有的 H_s 进程柄复制 O 查询柄。 | Barrier 确认后 H_s 只等待输入。R 终止后由 P 独立观察退出。活着进入异常处理时，H_s 负责自身 O 和子通道收尾。 |
| `L_s` | H_s 在 O 中挂起创建。P 独立打开 L_s 并复核 R、O 和 H_s 在 O 外，验证后才发恢复许可。 | L_s 持有 I 并创建 W_s。P 使用对 L_s 的保有进程柄复制 I 查询柄。 | R 终止后由 P 独立观察退出。活着进入异常处理时，L_s 负责自身 I 和子通道收尾。 |
| `W_s` | L_s 挂起创建后显式分配至 I，保持挂起直至 P 查验同一对象的 R、O、I 归属及 L_s 在 I 外。 | W_s 使用限定的三个 stdio 继承柄，发出 READY 后等待。P 在其恢复许可前关闭 O、I 的 query 副本。 | P 确认退出码和 R 空集。进程对象退出、最后写端关闭、读线程回收和实际 EOF 分别取证。 |

上表的前两条子边使用创建时 Job 属性。第三条使用创建后分配。第三条可检验的是 W_s 恢复前 I 归属、整个出生前缀仍受祖先 R 覆盖，以及异常时独立监督能否回收。它不能作证 W_s 出生时就属于 I。每条边都须分别绑定实际 `lpApplicationName`、`argv[0]`、完整命令行、父与子 PID/创建时间、真实映像及对象来源、有效令牌、角色、合法工作目录、环境和继承列表。子边还须绑定持有者、出生时所在 Job、显示在子端的柄值及打开权限。独立宿主在同一次资格范围内见证这些事实。R62 的 `admit` 检查 `sys.executable` 和 Policy 参照，`identity` 检查原生映像路径，`spawn` 用同一冻结常量填充两处路径。只改一处会在其余门上失败。 [准入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:225) · [映像核对](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:609) · [启动调用](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [父子观察](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172)

## 首个淘汰门和最低读取费用

现有裸 D 解释器在 parser 前缀已实测缺 `shutil`。为这条保留标准 CPython 导入及 `ctypes` 的路线，实际加载闭包须核定 `shutil.py`、`_compression.py`、`bz2.py`、`lzma.py`、`_ctypes.pyd`、`_bz2.pyd`、`_lzma.pyd` 和 `libffi-8.dll` 的加载与来源。它们当前在 D 准备树对应位置均缺。只读元数据确认两个 ctypes 源在 D 树可定位，C 对照的长度为 18,210 和 2,535 字节，C 对照 `_ctypes.pyd` 长 131,888 字节。四份压缩相关 Python 源的对应 C 长度合计 87,003 字节。旧 overlay 的两份 wrapper 只观察到打开请求，不能凭事后模块名判定正文读取成功。选用内置 `_sha2` 对应的具体加载物和退出前缀也须在同一方案确证。正式目录与映像来自保存的实际加载对象，附状态、权限、流身份、版本、字节及保护区间。只查路径存在的结果用于本节的假设推导。 [现有准备包及 ABI](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_PREPARED_RUNTIME_ROLE_BINDINGS_AND_ABI_COVERAGE.json) · [导入与读取对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json)

取已有具名完整正文模型。设 `E` 为该模型中另付一次完整正文的实际 PE 集合的请求下界。沿用旧正常分支的 44+2 份编译来源正文、58 项源核验原文、各角色分别核验，以及最大 `S=128000` 与三个子角色完整读取内联 claim。为了给方案最有利的比较，只为两个 ctypes Python 源分别计实际编译与独立 pin 两次，为 `_ctypes.pyd` 计各角色独立 pin 一次。若完整 PE 核验是同一物理请求，则该请求只进入对应一项，须用下述独立计费前提或重新计算。实现授权、证书、关闭 I/O、两份压缩 pyd 的新 pin、所有尾部和额外请求各取零。前提是编译取字节、角色 pin 和另付的 PE 验证为独立请求。

| 已列费用 | 计算 | 字节 |
|---|---|---:|
| 44+2 份编译正文及 58 份独立 pin，四角色 | `4 × (1104893 + 61879 + 1478901)` | 10,582,692 |
| 原件、内联 claim | `10 × 128000` | 1,280,000 |
| ctypes 的两份编译源及两份独立 pin、扩展的独立 pin | `4 × (2 × (18210 + 2535) + 131888)` | 693,512 |
| 小计，加另付的实际 PE | `12556204 + E` | 12,556,204 + E |

在这些条件下，`E ≤ 20,998,228` 是 32 MiB 承诺的必要条件。若实际 D-only PE 账达到旧独立组件观测的 22,199,392 字节水平，则上述模型至少超 **1,201,164 字节**。旧组件含另一启动器，故此为阈值对照，不能当作这条四角色路线已观察到的集合。解除该排除需要实际证明某些请求可以合并并保留原位授权与真实 I/O 失败语义，或给出小于阈值且还付足其他正项的真实闭包。只替换 P 的旧混合路线仍受独立的 3,633,856 字节缺口裁定。 [旧正文模型与条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json) · [真实读取与五读边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_READ_AUTHORITY_AND_FIVE_READ_BOUNDARY.json)

**最先核对的 16 个 PE 对象。** 从已有 19 个实际 PE 的正文账中直接免除旧启动器 102,400 字节、`apphelp.dll` 678,520 字节和 `bcrypt.dll` 195,128 字节，把 D 解释器以及所有其他新增 PE 的独立验证费用取零。其余 16 个对象的完整单读仍需 **21,223,344 字节**，超上述必要条件 **225,116 字节**。此算例对新路线没有主张这三个对象一定消失，也没有主张余下 16 个一定载入。它给出一项可先核查的有限命题。若余下 16 个按原来源字节及独立读取语义都保留，必须从独立请求中另外扣除至少 225,116 字节，且需另容纳各个正费用。若有对象消失，按新真实闭包重算。两条 `python3.dll` 原观察的卷、File ID、路径、字节和摘要均一致，账上只占一个正文。 [实际 PE 事件与逐对象身份](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_NATIVE_RESOLUTION_AND_PE.json)

## 隔离规则与观察权的组合反例

V1 的一次真实执行只启动了挂起子进程。执行器模拟实际受限令牌，对**该挂起子进程**申请 `PROCESS_DUP_HANDLE`，实际获准，随即在恢复前终止，子退出码 254。外层 stdout EOF 未确认。申请目标与 G4 持证进程及宿主分别是不同对象。旧样本目前只核到暂存文件长度为零。V2 在独立合成对象创建时应用的新描述符仍未运行。 [V1 原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_RESULT.jsonl) · [外层回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_HOST_EXECUTION.json)

设同一普通非提升账户的 P 携原调用进行独立观察，且将 V2 合成描述符原样用作 L_s 与 W_s 进程对象的 DACL，无其他权源或已有充分进程柄。普通账户 ACE 授予 `0x120401`，Owner Rights ACE 授予 `READ_CONTROL`，两者均缺 `0x40`。保存的内存 AccessCheck 也对普通识别令牌拒绝单独请求 `0x40`。冻结 P 的 `import_process` 请求 `0x100000 | 0x1000 | 0x40 = 0x101040`。复合请求含被拒绝位，因此这条把描述符直接照搬到观察对象的路线无法跨过相应 OpenProcess 门。即使 H_s 的原创建句柄已经满足 O 查询复制，P 仍会在首次独立打开 L_s 时停止。W_s 的冻结分支也请求相同掩码，虽然在代码中 W_s 句柄没有用作 Job 复制源。这里的结论来自源码和内存描述符，无真实描述符安装或四角色启动。 [V2 描述符与现有审批范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json:5338) · [实际内存权限结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json) · [观察与复制打开](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:961) · [Windows 进程对象访问权](https://learn.microsoft.com/en-us/windows/win32/procthread/process-security-and-access-rights)

验收分三类对象。受保护的保管者和来源持有者须阻止 Worker 取得写能力或从其进程复制敏感柄。P 至 H_s、L_s 的两条 Job query 复制边须验证 P 真实受信已有柄的有效权限、Job 源和副本低权限。P 至 L_s、W_s 的打开边须在实际 P 令牌下覆盖冻结所请求的全部位。V2 对一只合成子进程的六项否定检查继续按本身范围登记。允许列表、对象属性、已有柄和其他可达权源均单独绑定。无须将同一 DACL 推广至所有对象。 [冻结控制器](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172)

## 尚待真实调用的 19 项

此前普通组件实际调用过五项身份/退出接口，其他 19 项只有已解析地址和静态 ABI 证据。这里列出成功、拒绝和收尾见证要点。调用数据基线为 R62 的 AMD64 类型、缓冲宽度和返回值。每项保留角色、对象、调用序号、请求参数宽度、返回原值及适用的 LastError。LastError 在下一次调用、格式化和记录之前捕获；成功时的旧值不作为错误。原生句柄与输出槽所有权先冻结，后执行可能失败的 Python 记录、异常构造或内存分配。对无证明归属的部分输出保留 UNKNOWN。失败用例须给出独立退出和回收证据，且取证预算包含观察者自身。 [R62 类型与调用](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:487) · [静态 ABI 证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json)

| API | 同一候选需要的见证 |
|---|---|
| CreatePipe | 原始返回及读写两个输出槽分别确定。成功后至少覆盖一个登记失败位置；失败或部分槽无法证明时保留未知所有权。 |
| SetHandleInformation | 仅选中的父端取消继承；失败时保留已创建两端并核实际关闭；子端继承与真实继承列表交叉核对。 |
| ReadFile | 保留请求宽度、正量短读、原始 bytes、109、其他错误和未完成槽。遇正量前缀后的 EOF 按错误记录。独立确认尾部和读线程回收。 |
| WriteFile | 首次请求宽度计费，对完整、短写、断管与未知状态保留原字节和边界。短写不转成成功或自动重发。 |
| InitializeProcThreadAttributeList | 空槽尺寸探测必须是失败且 LastError 为 122，并保存输出尺寸；真正初始化单独记录状态。 |
| UpdateProcThreadAttribute | 分别验证句柄清单、Job 属性、原指针和大小。更新失败保持挂起策略并回收已拥有对象。 |
| DeleteProcThreadAttributeList | 仅对完成初始化的存储释放一次。该接口为 void。证明终止、释放和后续存储寿命。 |
| CreateProcessW | P、H_s、L_s 三条边的真实映像、挂起状态与继承对象分别绑定。原始返回、PID/TID 与进程和线程两个槽分别保全。失败或封装分配失败需能说明已知句柄和可能存活的对象。 |
| OpenProcess | 用实际 P 令牌获取 L_s/W_s，检查准确权限和创建时间，保存拒绝及同 PID 失配时的清理。 |
| DuplicateHandle | H_s 的 O 和 L_s 的 I 分别复制到 P，新句柄只请求 Job query、不可继承。对失败或输出槽不明的情形独立保留和观测。 |
| ResumeThread | 只有旧挂起计数为 1 时可认定恢复符合合同。0、其他计数与 `0xffffffff` 分别保留，走失败收尾。 |
| CreateJobObjectW | R/O/I 三个匿名对象归属明确。逐个确认创建返回、失败槽、持有者和最后关闭。 |
| SetInformationJobObject | 核对 Job 承载、kill-on-close、内存限额和相应实际生效字段。失败后不得把部分配置登记为通过。 |
| QueryInformationJobObject | 分别核 class 9、1、3 的回证、实际返回长度和完整 PID 集。账户与 PID 快照的非原子性显式保留。 |
| AssignProcessToJobObject | W_s 在恢复前显式进入 I，另验分配拒绝时仍可终止和回收，记录出生前缀的 R 与 O 祖先约束。 |
| IsProcessInJob | 分开保存 API 成功与成员布尔值；核各层正例、P 在 R 外的否定和 W_s 在 I 中，防止句柄或身份替换。 |
| TerminateJobObject | 记录 P 在 Barrier 后调用和真实返回。调用成功与全树退出、空 Job 分别验收，失败不伪装成退出。 |
| WaitForSingleObject | 区分 signaled、timeout 和失败，必要时结合真实退出码。验证阻塞 I/O 时监控仍有进展，不能由 GIL 争用掩盖停机。 |
| CloseHandle | 逐对象证明关闭结果及唯一关闭尝试，隔离 live reader 与 pending 槽。另核三子退出、两路 EOF、线程回收及独立宿主关闭。 |

成功线要求四个实际角色走完整的出生、协议、Job 及退出前缀。故障责任需单独覆盖每支原生副作用后的首个可失败记录点。对 R62 的独立观察语义，仍应实际确认 LastError、GIL、两个返回槽、源句柄权限和真实安全回收；普通模块成功导入与链接通过只作前置证据。正式验收同时要求 R1–R8 覆盖完整尝试日志、失败与外部清理、来源可用性和目标原件的合法阶段。无原始比较数据、正预算或真实权限时，该行保持待验。 [清理条件](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988) · [本地与外部回证的边界](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1252)

**双输出的首失败纸面见证。** 令 R 已确认排除 P，P 的 `CreateProcessW` 成功返回两个有效柄，首个进程柄在 `adopt` 内尝试登记到 `owned` 时发生 `MemoryError`。该异常分支设置 `ownership_unknown` 并重抛。之后第二个线程柄的登记未执行，原生记录还停在 `pending`，`spawn` 也未返回 `child`。调用者的 `children` 无此新对象，清理只能从 `owned` 追索已登记的对象。即使以 R 终止使该挂起子进程退出，已退出的事实和 P 内每个输出柄的确切关闭仍是两个义务。按现冻结条件，`pending` 或 `ownership_unknown` 足以阻止 `CLEANUP_CONFIRMED`，最终是否由外层完整回收须另证。将首个登记故障置于 `CreatePipe` 成功后的读柄登记处，同理会令写柄登记未执行。此为明确的验证用例与可见状态推导，未动态注入故障。 [登记与原生返回](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:550) · [管道双输出](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:650) · [创建双输出](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:832) · [清理完成条件](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1062)

下一项源合同检查是对完整 D-only 候选建立逐对象 R2 账。先区分不可合并的 `pinned` 实际读、同角色可安全绑定的来源读，以及独立 PE 读。若保留全部独立读取，先核对 20,998,228 字节的必要条件；若选择合并，先证明至少能消除达到该阈值所需的独立请求成本，并列出保留真实打开及失败的责任。CC02 V2 单独等待两项真实确认，V1 的授权次数已经消耗。
