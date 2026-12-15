# R62 直接 ABI 的绝对路径加载与失败准入

标准绝对路径扩展加载存在一个实际早于 `sys.modules` 注册的系统副作用。两个普通进程对同一已锁 `_bz2.pyd` 分别使用正确、缺失的初始化名称，均在 `module_from_spec` 返回或抛错时已能观察到该 PE。原 `sys.modules` 证书在此之前不提供实际加载对象的绑定。现据此锁定拟议 R62 ABI 的可信加载时点、P 与子角色的失败边界和重新计算的源码费用。没有实际 ABI 构建、Job 或真实目标运行。 [原 24 项验收和拟路径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_ACCEPTANCE_SCOPE_V1.md) · [原始阶段记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_ABSOLUTE_EXTENSION_LOAD_PHASES.json)

## 1. 普通扩展的实际映射和初始化边界

两个普通观察进程均采用锁定的 C 盘 CPython 3.12.14、`-I -S -B -X utf8`、已核不存在的缓存前缀以及与上一验收相同的固定 formatter 和 `_sha2` 前缀。它们不加载 `ctypes`、CFFI 或 R62。以 CPython 装置中的同一份 `DLLs\_bz2.pyd` 为普通良性样本，86.8 KiB，即 **88,880 字节**，前后 SHA-256 均为 `8d91917ebf2eea3161d3f6b7834935caca29fa368a597392451f356ba9bf74c9`。这次只通过标准 `importlib.util.spec_from_file_location` 对该绝对路径用实际 `_bz2`、或一个确定无对应入口的测试名称。没有替换文件或创建可执行工件。两个子进程均正常关闭。外层的实际 `Process.Modules` 只证明映像路径和当时存在，未取得真实 load-event hFile。 [当前实际标准文件](<C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/DLLs/_bz2.pyd>) · [实际测试代码和镜像记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_ABSOLUTE_EXTENSION_LOAD_PHASES.json)

| 观测点 | 正确名称的实际结果 | 缺失初始化名称的实际结果 |
|---|---|---|
| 导入 `importlib.util` 前、之后以及构造 spec 后 | 均为原 17 个映像，目标未映射，模块未登记。 | 同样为 17，目标未映射。 |
| `module_from_spec` 完成或拒绝时 | 返回模块对象。`sys.modules` 尚未登记，外层已见 `_bz2.pyd`，共 18 个映像。 | `ImportError`，报缺 `PyInit_r62_bz2_name_only_negative`。模块未登记，外层仍见 `_bz2.pyd`，共 18 个映像。 |
| 最后阶段 | 经实际 `exec_module`，同一路径模块已登记。 | 没有进入 `exec_module`，目标仍未登记，外层仍见该 PE。 |

因此初次实际可信验证必须在 **`module_from_spec` 之前**闭合。虽然所有具名输入都指向已锁的良性模块，但本对照否决将「未入 sys.modules」「导入失败」或「未调用 exec_module」当作“未有 PE 副作用”的证据。候选 S 需在候选 ABI 的首次装载前核明确模块名、预期导出、批准的实际对象、稳定完整原文和真实版本。经核的保护及独立装载见证要覆盖完成和失败路径。只有调用后在 `verify_module_origins` 读取 Python 模块表，无法收回已发生的装载。正式证书不能以原文件 SHA 或当前同路径 stat 补上缺失的真实 hFile、持续保护期或实际 PE 身份。 [CPython 扩展 create_module 与 exec_module](<C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/importlib/_bootstrap_external.py:1291>) · [R62 原 `sys.modules` 检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:163) · [旧实际装载对象绑定条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PE_BODY_REUSE_CONTRACT_AND_GUARD.json)

## 2. 冻结入口在 P 和子角色的先后

原 P `controller` 先构造 `Evidence` 再构造 `Native`，前者先影响输出根及八份排他的产物流。在 `Native` 构造开始前，原 `admit` 及原件门已走完，但还未进入真正 R Stop 的 try/finally，`ROLE_BUS` 未建，`WRITE` 已有。子 `child_role` 中 `Native` 为第一项，之后才有 `current_stdio`、原 Claim、可信 bus 和角色读线程。本次在内存提取冻结 `main`，以及 `controller`、`child_role` 直到 `Native` 的原先前缀。以 stub 包住 `Evidence`、预置原件状态标量，并在 `Native` 入口抛 `ImportError`。没有执行真实输出、读取实际原件或启动原生角色。 [P 构造顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1089) · [原 Evidence 的八份流](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:394) · [原子角色首构造](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:884)

| 同样的本地 `ImportError` | 原 `CC01_INPUT_EVIDENCE` | 原末端动作及可观察范围 |
|---|---|---|
| P，原 writer 已建立 | `WRITER_PHASE_ERROR`。`writer_received=false`，原件标量均 `RAW_CAPTURED`，`recovery=EVIDENCE_INCOMPLETE`。 | `ROLE_BUS` 尚无，原 `main` 对所建 8 个未尝试流全部调用 close。此处为 8 次假动作。实际目录、对象和可能的未知关闭要逐项验。 |
| H_s，在首个 `Native` 之前／同一步失败 | `PRE_WRITER_REJECTED`。`writer_received=false`，相同原件标量及 `EVIDENCE_INCOMPLETE`。 | `ROLE_BUS` 和 `WRITE` 均无，0 次本地流 close。该子角色的外侧 stderr 和 loader 已知／未知单独留证。 |

两轨迹都由原 `main` 保留 `ImportError` 为首个异常，并加独立 CC01 条目。此处 `RAW_CAPTURED` 是专门模拟此前 `admit` 已经完成的具名故障前缀，**不是** CC02 两案正式恢复所要保留的 `Approval=UNREAD`。W 若仍在原 `admit` 末个 `pinned` 内拒绝，连这两个加载分支也未进入。设计时须保持替代模块装载的此后位置，不能以提前引入“验证工具”改变原件读取授权与域区分。P `ImportError` 路径的输出文件/目录实际存在和关闭亦不能由看不到最终 Receipt 或 Python bus 来判为零。 [原 main 的错误登记和最后关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1310) · [原 W 末项分支的读取账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md)

## 3. 绝对路径加载的独立 R2 费用

从普通联合前缀进入标准 `importlib.util`，两个实验的 PE 枚举在 `SPEC_READY` 前未增添。Python 关联绝对源另出现四项，按正常存在的物理路径正文合计 **74,189 字节**：`importlib._bootstrap` 57,057、`importlib` 4,784、`importlib._abc` 1,354、`importlib.util` 10,994。逐项同前已假设的 59 项 C 盘无缓存旧清单相比，四项均未被旧账覆盖。`_bootstrap` 等冻结的关联绝对 `__file__` 仍须按 R62 来源路径门计入，不能从冻结性质移除费用。标准紧凑 `files` 三键表另加 **856 字节/角色**。若实际采用这四项且还保留四角色完整独立 pin，保留原 W 晚读前缀，则哪怕 W 不进入 loader，它仍已读取共享 `origin.files` 中这四项。新增最低正文和证书计 `4×(74189+856)=300180` 字节。 [原绝对关联文件规则](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:163) · [无缓存暨外部组原规划](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_C_IMPORT_PHASES_AND_CACHE_SCOPE.md)

在最有利无缓存 Native 规划原余 3,520,277 的条件下，支付上述四项只剩 **3,220,097 字节**给所有未列内容。保留四角色各一次真实 pin、一次独立同物 PE 读的原计费形状，纵使给其它项目零，候选 `.pyd` 正文的规划上限降至 `floor(3220097/5)=644019`。实际新模块、传递 PE 及证书、认证回执、失败路径的源码与物理读写、对象生命期和完整外部终结另计。88,880 字节是 `_bz2` 样本，未作为拟议 ABI 的体量。没有给尚未验证的加载器分支虚构共同读取的扣减。 [直接 ABI 先前五笔口径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_ACCEPTANCE_SCOPE_V1.md)

## 4. 明确的授权先后与拒绝条件

合格的实际请求须先划定旧冻结基线、三个拟创建工程源、真实构建目标和准确的使用方标识。编译必须在与实际加载分开的授权内，以真实报出的工具链、源、编译与链接参数及完整载体证明归属。候选存在后才能先冻结 `.pyd` 文件 RAW SHA、真实物理身份与实际 `PyInit`，再让独立 S 保持可信区间和失败时第一个 load-event 的证据能力。即使构建源通过，也不能预演实际的二进制认证。每次运行若只见 Python 导入失败并无 PE 真实记录，完整来源维持未知。对于 P，还要真实核 8 流前缀与额外关闭结果；子角色原本无内部 writer 的状态不应混到 P 的条件账。 [原直接 ABI 实际实施候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_ACCEPTANCE_SCOPE_V1.md) · [已有物理文件/版本绑定条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PE_BODY_REUSE_CONTRACT_AND_GUARD.json)

`EXTENSION_MAPPING_PRECEDES_REGISTRATION_AND_CAN_SURVIVE_INIT_NAME_ERROR`。本轮已完成绝对路径和失败例的普通装载、P/H 原起点的隔离复核及具名费用。下一项应把「第一次执行之前的物理来源」与实际构建、ABI 24 入口和失败范围一起冻结为可签版本，独立列初次加载及停止时所有者的证据。对应工程以真实许可范围为准。角色审签 V1 仍待真实回复。工程及系统原件保持原字节，正式 Job、两案恢复与定向回归仍未运行。 [当前角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
