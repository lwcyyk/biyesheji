# R62 C 盘联合导入阶段、无缓存条件与 Native 来源边界

已在同一解释器上联合观察了固定宽度 parser 和 `_sha2` 两项调整。在普通诊断中，进入 `ctypes` 前只有 17 个映像，其中 15 个进入旧账的独立外部组。导入 `ctypes` 新增 11 个映像，其中 10 个独立外部对象共 **11,069,936 字节**。之后 `msvcrt` 和 24 个原 Native 导出名解析在本样本没有再增加映像。另独立核实标准无缓存前缀可以在同一 C 盘解释器上实际生效。两项均为本机普通组件，尚无正式 R62 或替代 Native 的加载与调用证据。 [原始联合观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_JOINT_IMPORT_PHASES_EXTERNAL_MODULES.json) · [旧 SHA 和 parser 分开合账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SHA2_PARSER_AND_EXTERNAL_PE_COMBINED_LEDGER.md)

## 1. 两个同解释器阶段样本

两个新建普通进程均用锁定的 C 盘 Python 3.12.14，固定 `-I -S -B -X utf8`、原项目 cwd 及 `SystemRoot` 和 `WINDIR`。以原 R62 `runtime` 导入和标准 parser 结构为基线。联合样本改以 standard built-in `_sha2` 提供该接口，并给标准 `HelpFormatter` 宽度 78。角色参数定义照原形，解析空参数，停在进程内的阶段标记。外层通过所创真实进程的 `Process.Modules` 读取映像，按报告路径取实际文件长度；诊断程序自身在最早三个阶段没有导入 `ctypes` 或为了枚举映像加载额外模块。后续只导入 `ctypes` 和 `msvcrt`，并从标准 `kernel32.dll` 获得相同 24 个导出。解析查名没有执行任一 Native 目标调用。两个样本实际退出 0，stderr 均空，等待均已收尾。没有正式目标源码导入、实际原件或 Job。 [冻结 runtime 参数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:60) · [冻结 Native 导入与实际导出表](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:520) · [原始阶段与命令输入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_JOINT_IMPORT_PHASES_EXTERNAL_MODULES.json)

| 外侧观察切面 | 原普通基线映像数／各路径文件总字节 | 两项联合普通样本 |
|---|---:|---:|
| BOOT，冻结函数前 | 15／21,285,144 | 15／21,285,144 |
| 原 runtime 导入轮结束 | 26／35,547,432 | 17／21,393,272 |
| parser 注册结束、未 import ctypes | 28／35,804,552 | 17／21,393,272 |
| import ctypes 后 | 33／42,509,072 | 28／32,595,096 |
| import msvcrt 与 24 名解析后 | 33／42,509,072 | 28／32,595,096 |

具体归因以同一进程阶段差为准。在联合模式中，`user32.dll`、`gdi32full.dll` 等原来在 stock runtime 阶段已见的映像，改在 `ctypes` 阶段进入。它们**推迟**出现。只用联合 parser 切面不能为四角色最终阶段减去这些对象。联合样本最终相对原基线确实少 `_hashlib.pyd`、`libcrypto-3-x64.dll`、`crypt32.dll`、`_bz2.pyd`、`_lzma.pyd` 五项，其他最终路径未新增。新联合最终按当时路径 stat 核对的 25 个外部对象，盘卷、File ID 与长度均匹配旧 SHA2 普通样本里的同路径对象。这是当前实体的物理比对；`Process.Modules` 只报告实际映像路径和模块状态，没有将外层读直接绑定到活的 load-event 文件句柄。未逐个取得本次装载对象的真实版本或历史受保护区间。 [旧 SHA2 物理原样本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SHA2_CURRENT_ORIGIN_CENSUS.json)

对仍计一次的外部组，联合模式 `PARSER` 阶段去掉已在旧固定或共同表付款的 `python.exe` 和 `_queue.pyd`，是 **15 个、21,249,816 字节**。最终另去掉同样已计共同表的 `_ctypes.pyd`，为 **25 个、32,319,752 字节**。两者差的 10 项共 **11,069,936 字节**，是 `ole32.dll`、`combase.dll`、`OLEAUT32.dll`、`libffi-8.dll` 及 `user32.dll`、`gdi32.dll`、`gdi32full.dll`、`win32u.dll`、`msvcp_win.dll`、`imm32.dll`。这证明这些对象在本普通导入轮随 `ctypes` 出现。对任一未来的实际 FFI 实现，它们是否仍是必需必须按真实 ABI、延迟加载与失效路线分别验证，普通前缀关系不为全部 Win32 API 负担提供最终上界。 [两个阶段的原始实体明细](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_JOINT_IMPORT_PHASES_EXTERNAL_MODULES.json)

## 2. 无缓存方案的实际行为和冻结边界

另以相同 C 盘解释器比较两次普通完成的联合导入，阶段包括标准 formatter、`_sha2`、`ctypes`、`msvcrt`。两次都用 `-B`。第二次另加 `-X pycache_prefix=<已核不存在的绝对路径>`。在公开的标准 `sys.addaudithook` 安装后只计源码和缓存路径打开事件，并核 `__cached__` 的实际路径是否存在。该目录未创建，退出码均为 0，无子诊断文件写入或目标调用。 [前期缓存对照和可读范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SAME_RUN_ORIGIN_CENSUS.json)

| 联合普通样本 | 被报告的去重缓存路径 | 实有的缓存路径 | 打开请求中存在的 pyc／缺失的 pyc／存在的 py |
|---|---:|---:|---:|
| 只有 `-B` | 45 | 45 | 42／0／0 |
| `-B` 加空前缀 | 45 | 0 | 0／42／42 |

这证明在所列当前实例里 `-B` 仅抑制缓存写入，显式前缀才使已报告缓存路径转到不存在的树。审计只记录真实已发起的打开请求和所测路径是否存在，不能给每笔返回、关闭结果或解释器预初始化作全量证明。新模式也仍有 42 个对缺失 `.pyc` 的请求和实际源路径开销。旧冻结代码先把 `__cached__` 交给 `plain_path(...,"source")`，再检查 `path.exists()`。本次路径在原 `BASE` 内并保持缺失，但真实运行还须核查规范路径、权限、实际引导与所有祖先。改变 `-X pycache_prefix` 必须把已批准绝对值覆盖 P、H、L、W 的每次实际 argv，冻结 `spawn` 不会替子进程自动传入 P 的进程内设置。此项未改真实启动契约或现有 C 缓存。 [原 cache 路径门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:163) · [原允许的 source 路径](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:76) · [原后继 argv](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:823)

## 3. 将实际阶段界用于已有同分支 R2 账

保持上轮满 `S=128,000`、W 原真实拒绝、C 终端与 400,384 字节存档预留。假设一个实际受权的成熟 Native 对照能保持所有现有 API、对象归属、边界及故障语义，并证明 10 个外部对象都不再进入需独立读的集合。给最高优惠，去掉全部外部 11,069,936，源账保留实际的 **21,249,816** 外部**正文**。不扣内侧 `_ctypes.pyd`，避免把 W 原先必须经过的最终源对象悄悄改成另一个测试。新增实际 Native 宿主、编译、真实 hFile、外部收尾和其它未知费用先置零，只给容量门槛。 [原同形态 R2 两组规划](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SHA2_PARSER_AND_EXTERNAL_PE_COMBINED_LEDGER.md)

| 具名 R2 规划 | 原有缓存项 | 同前缀无缓存对照 |
|---|---:|---:|
| 保留当前全部 25 外部对象的上一轮规划 | 45,911,007 | 41,104,091 |
| 10 外部对象均实际消失后的最有利规划 | **34,841,071** | **30,034,155** |
| 对 32 MiB 余量 | **仍超 1,286,639** | **暂余 3,520,277** |

前者说明单凭替掉 `ctypes` 这组外部依赖仍不足以适配旧有缓存项。后者只给真实新入口、剩余读、负责 R2 的保护原件和退出费用划出可能空间。现有 21,504 字节的 SDK 静态 ABI 夹具只验证 24 目标名和相关辅助符号可用来构造两个直接引入项的 PE，实际无入口点、无导出、无可执行 section，未曾加载。它不能为一个真实可运行 ABI 包勾销上表外部对象。该说明也不假设非 Python 形式的 S 本身免费。 [已完成的静态 ABI 证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json)

## 4. 下一项与验收状态

`JOINT_C_IMPORT_PREFIX_OBSERVED_CTYPES_EXTERNAL_DELTA_BOUNDED`。联合导入、额外 10 项和标准无缓存前缀已有普通组件原证，未核完整 Native 行为。下一项沿已锁 ABI 接口检查有没有可授权的成熟直接绑定实现，能逐项保持 24 个原入口、线程 LastError、成功返回前的柄归属、阻塞时 GIL 释放、真实 Job 与输出失败语义。对实际可运行版本再以同一对象的加载、范围及费用证明核那 **3,520,277** 的余额，并绑定完整 G4 和 R1–R8。角色审签等待真实决定，工程基线原字节未改，正式恢复、Job、定向回归均未运行。 [原 Stop 和清理的真实边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_DISPATCH_WITNESS_AND_RESERVE.md) · [当前角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
