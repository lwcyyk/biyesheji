# R62 自带 Windows 绑定与 CFFI 的实际准入边界

**当前自带 `_winapi` 无法完整承接原 R62，现成 CFFI 2.1.1 也无法进入上一轮具名 R2 预算。** 固定解释器中的 `_winapi` 仅匹配 24 个必需入口中的 10 个，缺少实际 Job 管理和原角色绑定能力。CFFI 即使在没有缓存的普通组件里使用，也会重新载入已纳入减费目标的六个外部 DLL。仅独立导入它的 backend、排除 Python 端的声明解析后仍出现同一组。 [前轮的 Native 外部 10 项及余额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_C_IMPORT_PHASES_AND_CACHE_SCOPE.md) · [CFFI 分阶段原观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_CFFI_BINDING_STAGE_SOURCES.json)

## 1. 冻结解释器自带接口

以锁定的 C 盘 CPython 3.12.14 和原冻结 R62 的 `signatures` AST 进行只读库存核查，没导入冻结驱动或调用任何 G2 API。`_winapi` 为该版本 built-in。按同名或 `CreateProcessW` 对应的 `CreateProcess` 专用封装，下列实际可调用项存在：

`CreatePipe`, `CreateProcess`, `GetCurrentProcess`, `WaitForSingleObject`, `GetExitCodeProcess`, `CloseHandle`, `OpenProcess`, `DuplicateHandle`, `ReadFile`, `WriteFile`。

**缺少的原接口**为 `CreateJobObjectW`、`SetInformationJobObject`、`QueryInformationJobObject`、`AssignProcessToJobObject`、`IsProcessInJob`、`TerminateJobObject`、`SetHandleInformation`、`InitializeProcThreadAttributeList`、`UpdateProcThreadAttribute`、`DeleteProcThreadAttributeList`、`GetProcessId`、`GetProcessTimes`、`QueryFullProcessImageNameW`、`ResumeThread`。同时核查不含任何一个 `JobObject` 命名的可调用封装。内置 `msvcrt` 所能做的 CRT 句柄转换也无法填上 Job 能力。 [24 原入口及参数表](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:520) · [原生 STOP 角色](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:685)

库存中的 10 项仍须单项验证等价。已观察 `_winapi.ReadFile(handle, size, overlapped=False)`、`WriteFile(handle, buffer, overlapped=False)` 与 `CreateProcess(..., startup_info)` 的 Python 形式。原 R62 在实际调用前保留大小和输出槽，读取同一线程 LastError、数量和原始返回，并区分成功副作用及其后见证失败。二者的调用表相似，仍须核照返回值及部分输出的证据。尤其不能用单进程 TerminateProcess 和已报告子 PID 替换同一个 R Job 的全员停止及未报告出生。只凭 `subprocess` 构造的 `handle_list` 也无法证明原本由实际 Job 属性产生的归属。 [原 R62 原生调用和 pending](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560) · [已查当前 subprocess 句柄链](<C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/subprocess.py:1482>) · [未报告出生条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)

## 2. 本机已安装的 CFFI 条件样本

在当前 C 盘解释器所对应的 `Lib\site-packages` 观察到 `cffi` **2.1.1**、`pycparser` **3.12** 和 `_cffi_backend.cp312-win_amd64.pyd` **196,912 字节**。D 盘准备树的已查路径无此包，原隔离运行也未批准引入这些实际路径。如下所述只在普通诊断中明确添加当前安装的 site 目录，不修改解释器、包或正式 argv。后端 SHA-256 `8b253791b556f210ac41bb7db108815d9c79a1651f3eb8839aa04ebf56689984`。已用本地原有 dumpbin 核独立导入表，直接列有 `USER32.dll`、`KERNEL32.dll`、`python312.dll`、`VCRUNTIME140.dll` 及若干 CRT API-set。 [当前分发元数据](<C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/cffi-2.1.1.dist-info/METADATA>) · [CFFI 绑定器的真实初始化](<C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/cffi/api.py:34>)

实际诊断保持 C 盘解释器、已证固定宽度 parser 与 `_sha2`，以及缺失的已核缓存前缀。进程只导入包，创建 `FFI()`，解析一个不会被实际调用的 Windows 原型、被动查其地址，并格式化常量 109 的错误。外侧在各阶段进程在场时用 `Process.Modules` 枚举，完整记录 Python 模块路径及当前实物尺寸。所有阶段均验证未载入 `ctypes`。诊断实际正常退出，缓存树未创建。 [阶段原始证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_CFFI_BINDING_STAGE_SOURCES.json)

| 普通诊断位置 | Python 实际关联源文件数／正文 | PE 数／路径文件总字节 |
|---|---:|---:|
| 原 no-cache 联合 parser 基线 | 55／1,407,673 | 17／21,393,272 |
| `import cffi` 后 | 61／1,495,086 | 17／21,393,272 |
| `cffi.FFI()`、backend 与解析器模块在场 | 79／2,421,489 | 24／26,087,488 |
| 被动查名、格式化 109 后 | 79／2,421,489 | 24／26,087,488 |

进一步隔离了一个普通进程，只从固定目录导入 `_cffi_backend`，同时断言 `cffi`、`pycparser`、`ctypes` 都未载入。外侧再次从实际存活进程核模块列表。从 17 增至 24。新增是后端 `.pyd` 及以下 **6 个外部真实路径、共 4,497,304 字节**：`USER32.dll` 2,003,968，`win32u.dll` 182,632，`GDI32.dll` 187,456，`gdi32full.dll` 1,241,232，`msvcp_win.dll` 657,784，`IMM32.dll` 224,232。这个结果把六项增量定位到已安装后端。只把 Python 侧的动态 C 声明改为事先离线生成，且在实际隐含依赖中仍用该相同后端时，不能据此取消六项完整 PE 认证。两个普通诊断均未发生正式 Native 或实际 Policy/Approval 读取。上述为模块路径和现时文件长度。实际 load-event 句柄、版本保护和对应位宽仍是正式证据责任。 [对照 ctypes 新增中相同六项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_C_IMPORT_PHASES_AND_CACHE_SCOPE.md)

## 3. 旧具名 R2 的同一基准合账

沿上一轮最有利的无缓存具名候选，保持 P/H/L/W 的原件读取、W 在 `_ctypes.pyd` 的旧末项拒绝、C 错误终端和一次归档。给所有原 `ctypes` 十外部项移除且其它未列外物为零时，旧规划余量 **3,520,277**。这次以真实命名的 CFFI 源占用对比旧 59 项清单，保留 `_ctypes.pyd` 的原测试实体，避免从故障范围偷偷扣该测试。逐路径核交集和同大小后，24 个新增 Python/`.pyd` 文件在原账均未付款，正文每角色合 **1,013,816**。原紧凑 `files` 格式要另加每角色 **5,233**。在原设计中 P/H/L/W 都读同一正文清单，W 虽在其后的末项拒绝，这 24 个均为此前须证明的来源。新增 PE 排除已经进入 24 查表的后端本体，完整一次只加入上述 4,497,304。 [旧无缓存余量与 cache 条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_C_IMPORT_PHASES_AND_CACHE_SCOPE.md) · [原 W 失败末项读取位置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md)

| 条件变动 | 额外预算（字节） | 相对旧最有利余量超额（字节） |
|---|---:|---:|
| 所列 inline CFFI，各原保留费用不动 | `4×(1,013,816+5,233)+4,497,304=8,573,500` | **5,053,223** |
| 把普通样本末态未列的 `hashlib.py`、`ctypes/__init__.py`、`ctypes/_endian.py` 三项全部许可减费 | 8,450,616 | **4,930,339** |
| 给新辅助 Python 正文、清单和后端本体费用皆取零，只保留同 backend 的六个实际 PE 作为外部完整一次 | 4,497,304 | **977,027** |

前两行是按个别物理体量代入的同一种预算规划，尚未加入新的 cdef 和实际 24 调用路径的成功、失败行为。第三行给出在该具名规划已留档、终端与实际来源条件下，任何仍使用这份已测 backend 的 CFFI 封装所遇到的直接剩余量冲突。其它 CFFI 构建、物理认证安排或运行时须分别核算。原首次实际加载的安全证明仍需真正的授权与新的证据。 [旧原件和终端费用条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md)

## 4. 可保留的 ABI 证据与下一项

`STOCK_WINAPI_INCOMPLETE_AND_STOCK_CFFI_OUTSIDE_NAMED_R2_BOUND`。现有 CFFI 还提供 `ffi.errno` 与 `ffi.getwinerror(code=-1)`，后者已在普通诊断中对显式错误 109 验证。但这里没有认定它与原 ctypes 的调用前清零、同线程即时捕获、调用后的正常返回和失败回调完全等价。若选择实际直接 ABI 接入，在具体 **24 项**合同上核 GIL、LastError、已被内核占用的输出槽、期间内存不足、失败返回及作用域完成。此前两项直接导入的静态 SDK 夹具仍是有价值的基线。它无可执行段、导出或入口点，现有证据只表明可编译/链接的类型和名称。只有真正获准的可执行绑定加真实载入证据才能在实际 R2 列入所获节省。 [当前 CFFI 辅助错误接口](<C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/site-packages/cffi/api.py:468>) · [静态 SDK 与直接导入基线](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json) · [旧全 24 项验收原则](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_FOUR_ROLE_D_ACCEPTANCE_MATRIX.md)

下一项从已核原接口制作实际可批准的直接进程内 ABI 验收范围。以清晰可区分的原输出槽和失败测试为准，并纳入模块来源、实际路径、R1–R8、真实原件和材料。当前工程及系统包均未改字节，CC02 角色审签 V1 仍无答复，正式 Native、恢复及回归均未运行。 [当前审签依据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
