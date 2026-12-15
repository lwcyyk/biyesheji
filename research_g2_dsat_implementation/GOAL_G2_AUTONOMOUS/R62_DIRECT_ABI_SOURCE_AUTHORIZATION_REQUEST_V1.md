# R62 直接 ABI 源码编写审签 V1

**表决状态 `UNDECIDED`。** 本请求针对一个独立决定 `DIRECT_ABI_SOURCE`，只授权按所列顺序编写三个工程源并作静态复核。批准属于标准 Win32 SDK 与 CPython 直接绑定的工程范围，其他阶段沿各自实际证据审定。该请求使用既有 24 项验收和首次装载证据，无须重复以往源审。 [原 24 项验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_ACCEPTANCE_SCOPE_V1.md) · [首次加载的原物证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ABSOLUTE_ABI_LOAD_AND_FAILURE_ADMISSION.md)

## 可表决的具体操作

- **基线及范围。** 冻结 `D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py`，SHA-256 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73`。批准只用于 R62 专用的标准 Win64 调用绑定，作用于同一既有 24 Win32 接口、精确原错误输出、资源可观察字段和其安全生命周期。在新的独立派生路径体现变更，既有其它工程及已批准失败规则作为对照。 [冻结原程序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py)
- **审批主体。** 由研究者确认下表是否适合两年课题中这项工程资格工作。此项不涉及替 CC02 候选保管者授予角色、设 Windows 安全描述符、读取实际授权原件或签发运行许可。CC02 正式角色 V1 与本项分开登记。 [独立角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
- **当前状态。** 三个拟新源及 `R62_DIRECT_ABI_BUILD_V1` 构建根均不存在。已只读检查四个候选位置中的现有祖先，全部无重解析属性。`D:\毕业设计\auth-lifecycle\native` 目前不存在。直接批准本项以后，允许创建该路径的一个普通源目录，以便落第一份待审源。其余源目录已在当前工程。 [源范围提案](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_ACCEPTANCE_SCOPE_V1.md)

| 允许的新源绝对路径 | 此阶段完成条件 | 暂停和回退 |
|---|---|---|
| `D:\毕业设计\auth-lifecycle\native\r62_direct_abi.c` | 仅实现原 24 项运行时接口及其直接感知的参数/输出槽、线程错误码、实际同一所有权所必需的标准 CPython/Win32 SDK 接口。源级保留实际归属、返回 NULL/BOOL/DWORD/void、可变缓冲和对应的并发边界。 | 发现与原 24 项任一实际失败语义不对应时，定位原条目和候选变化，保留源，不以带动态调用的测试补救。 |
| `D:\毕业设计\auth-lifecycle\scripts\build_r62_direct_abi.ps1` | 仅编写可静态审查的本机构建配方。列前置目录、真实工具、SDK 和临时输出及失败留存，并明确构建须有另行措施和有效批准后才执行。 | 阶段内仅以文本进行核查。需要增加依赖、目标或构建输出位置时停在静态审查。 |
| `D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification_direct_abi.py` | 用独立派生路径表达必要的 24 项连接、真实来源绑定和原 `ctypes` 缓冲替换。按原 `admit`、Policy/Approval 阶段、H/L/W、Barrier、Stop、tail 及错误类型逐段核。 | 涉及改变原授权、用例判定或阶段门时，保留明确作用域差分交回，当前源范围不作为新行为授权。 |

- **实际验证及留存。** 源决定通过后，先逐条核准入范围，保持冻结原件，产出三份源的实际长度、SHA、静态语法结果及逐项比对。只使用已有项目内工具进行静态检查。真实源码及证据报告作为本轮工程留存。遇到路径身份变化、目标已存在、误碰历史或发现要同时编译/运行时，在该边界停住，不替换来源。源记录所需的常规验收账继续记录。 [原历史来源锁的原则](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)
- **主要差异风险。** 只有函数名相同无法保留原内核返回、两个实际槽、伪柄和 LastError。`module_from_spec` 在登记 Python 模块前可能产生映射，错误退出也可能留有映像副作用。P 在 Native 入口失败仍可能已建八个内部产物流；子角色在对应点还未建 ROLE_BUS 和内部 Writer。必须在源码审定中尊重这些既有事实及真正初次加载的来源边界。 [双返回与清理职责](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_ACCEPTANCE_SCOPE_V1.md) · [实际装载失败和 P/H 原分支](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ABSOLUTE_ABI_LOAD_AND_FAILURE_ADMISSION.md)

## 当前工具链与依赖实际回核

复用原静态 ABI 的工具链输入 8 行及 SDK/Python 头 245 行。按实际绝对路径去重共 **250 个**，当前分别以同一只读柄核体量和完整 SHA，盘卷加 File ID 也各不同。所有条目均与封存记录一致，实际正文共 **11,200,158 字节**，每项一个哨兵请求的合计为 **11,200,408 字节**。此为工具链研究查核，未运行 cl、link、编译或动态装载。旧静态夹具的工具/头来源不能代替最终新 C 源、编译器进程的实际运行依赖、链接结果与已授权加载。 [原 253 条来源记录及工具参数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json)

现有 `_winapi` 及当前 CFFI 不能在同一 24 项合同和具名预算里直接换用。使用既有 Win32 SDK 与标准 CPython C 接口是拟议实现路径。本请求不登记针对成熟直接绑定的严格分离。若后来拟增加新候选机制，沿用已有分离门槛。头与库的只读复核可作为真实后继签审的前置证据，只有变更或实际加载所需的项目才再核，不重新重复已完成的 ABI 矩阵。 [已查现成绑定的证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WINAPI_CFFI_BINDING_ADMISSION.md)

## 后续阶段独立决定

1. **构建。** 待实际写出的三份源、逐项比对、真实编译器／库版本及完整命令冻结后，再依正式范围审工具运行、创建和留存的实际资源。当前拟构建根尚不存在。实际构建截止与落盘上限由其后冻结，不由本次源码写入许可给出。
2. **第一次加载。** 取得真实产物 SHA 后，先验真实文件、批准路径、源/当前版本/依赖、入口名称和保护期，并绑定运行加载事件中的同一个物理对象。前置要求要覆盖 `module_from_spec` 的真实首次执行和其失败仍映射的分支。所列具名 R2 规划的当前余量 **3,220,097** 仍须接受包括实际 `pyd` 及外侧真实读取的计费。 [绝对 loader 的证据与标准费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ABSOLUTE_ABI_LOAD_AND_FAILURE_ADMISSION.md)
3. **行为与正式运行。** 以实际角色、已批准实物和明确的失败输入为准，给出真实 ABI Thread LastError、句柄、阶段、副作用与清理的独立证据。对 Job、原件、八类资源额度、真实定向回归仍按各自完整批准。任何失效或中断只按确认前缀及 UNKNOWN 处理。 [待审的 24 项输入与失败验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_ACCEPTANCE_SCOPE_V1.md)

请在真实回复里引用本文件的 SHA-256，并写下 `DIRECT_ABI_SOURCE=APPROVE`、`DIRECT_ABI_SOURCE=REJECT` 或 `DIRECT_ABI_SOURCE=REQUEST_REVISION`。软件的后续构建、加载或运行仍分别待决。现仅冻结请求，三份工程源、构建树、批准事件与真实运行均未产生。
