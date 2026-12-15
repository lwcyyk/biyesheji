# G2 自主推进日志

## 2026-11-18（Asia/Shanghai）

从 R64 继续。R62 驱动和 R64 的 3,128 项历史保护记录在当前主机重新回读，差异为零。R41 Runner、R51 Driver、R55 Validator、R56 H 和 R47 Supervisor 的现有源码 SHA 也均匹配。DCL 的材料及权限记录未用于本轮。 [静态证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

### 现机资格

只读系统记录确认 Windows 11 家庭版 Build 26200，64 位，D 盘为固定 NTFS。当前用户是已核验的 a1887，令牌为中等完整性，Administrators SID 标为 Group used for deny only。观察到两个启用的 Codex 沙箱账户，未找到可将其用于 G2 的授权。服务使用的共享系统身份也缺对应 G2 授权。

拟议专用保管根为 D:\毕业设计\research_g2_dsat_implementation\CC02_SYNTHETIC_VAULT，当前不存在。D:\、D:\毕业设计及研究根的观察 DACL 均可见 AU 的 0x1301bf；该掩码含 DELETE。仅配置末级保护 DACL，无法据此证明祖先路径不可替换。需由实际管理方核对未来 P／Worker 令牌、组件 File ID、发布时 ACL 和路径保护。若可提供已经具备同等证据的现有对象，可复用。 [集中审批包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

### 实际来源与容量

用固定解释器运行了普通只读审计进程。该进程只报告解释器路径及版本并等待标准输入 EOF。读取其模块清单和磁盘哈希后，关闭输入，确认该审计进程退出。它没有加载目标驱动，也没有运行实验。四个已映射相关 DLL 共 14,710,696 字节，其中三个 Windows DLL 已不同于 R59 的磁盘快照。当前 R62 每角色固定已知读取为 213,461 字节。若这些 DLL 进入每角色完整文件复读的同一来源目录，则四角色下界为 59,696,628 字节，至少超出 32 MiB 26,142,196 字节。该下界尚不包含 Policy、Approval、证书长度、其他来源、CC02 或隐式读取。R59 历史对象与旧 pin 保留，现机源的变化另行记录。 [现机对象与公式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

R6 局部门仅覆盖四个 Meter。若按 R63 保留 263,938 字节的外部 CC02 累计写入，四角色联合额度至多 1,833,214 字节，且须再减外部 stderr、ROOT 等费用。机器证书包含一组通过现有局部配额不等式的数值，精确说明其不能蕴涵联合预算成立。R5 的正整数校验也容许 2^64+1，超出 AMD64 SIZE_T 表示域。两项为源码和算式核验，未观察到获批运行中的超限或 Windows 调用。

对 B–H 的正常子路径继续量化。已固定的正常 P 收帧数为 4。以头部 C、帧界 F、普通 Native 回执数 Np 为参数，在证书给出的数值域内，P Native Witness 子项上界为 Np×(C+32+539)，收帧 Witness 子项上界为 4×(C+32+273+3F+8)。Ownership Ledger 的 Native、IO 分片数组及 Hex 副本另计。Stop/Exit、原异常和 CPython stderr、外部观察者与其尾部仍需独立有界证书。

### 执行与授权

本轮工程源码、已有 ACL、账户、目录和旧锁原字节保持。实验目录未创建，运行期 Approval 保持未读。19 项 CC01、CC02 恢复、目标 Job、G2 的 14 项及 20 变体、历史 28 项及 54 个内部变体均为 NOT_RUN。八类 approved_limit 均为 null，真实运行次数为零。可供当前讨论的是 ENV_PRINCIPAL 和 ENV_VAULT_ACL。Grant、实现范围、来源合同、额度、恢复验证、一次 Native 和 G2 回归各自保持独立待审。

只读环境证据的复核入口为 Get-CimInstance Win32_OperatingSystem、whoami /user 及 /groups、Get-LocalUser、Get-Volume 和 Get-Acl。保管候选与祖先路径见审批包。加载图的只读取证使用相同固定解释器的 -I -S -B -X utf8 基础进程，按当次 PID 查询 Get-Process -Module，再对所列四个磁盘路径取 SHA。完整目标命令尚待资格、额度与授权共同确定。

### 基础标准库闭包补证

核对现有审批包仍无决定，专用根仍未创建。固定解释器以相同启动参数导入 R62 的 runtime 标准库清单，逐个记录绝对模块文件、已有缓存和 frozen 名称。在引入 AST 核验模块前取得快照。101 个观察文件的长度和 SHA 已锁定。目标驱动、Native 与验收测试均未执行。

57 个绝对模块文件共 1,487,470 字节，44 个额外缓存共 1,164,016 字节。若四角色保持该模块集合，且同一来源证书在每角色完整读取 python312.dll，单计固定读取、该 DLL 与绝对模块文件，就需 34,745,804 字节，超 32 MiB 1,191,372 字节。这个下界不计缓存或 Windows DLL。机器证据还固定了 24 个绝对模块文件的子集，在相同前提下已超出 78,724 字节。

四个已观测 DLL 与完整基础标准库快照都纳入逐角色读取时，下界为 70,302,572 字节。对所列共享文件仅校验一次、其余固定读取仍按四角色计，对应下界为 18,216,026 字节。该值只用来比较重复读取成本。完整来源、真实映像绑定、其他读入及持久化确认仍需核验。来源合同的选择和实施资格分别待审。 [逐文件快照和预算下界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

### 正常 P 八产物参数总界

独立核对 R62 的规范序列化、正常写入点及失败分类。正常完成前提下，P 的读取线程为 2 个、归属记录为 13 条、身份记录为 3 份、接收报告为 4 条。六份文件在本地收据之前完成协议记录，Witness 以前缀字段进入收据，收据本身未在序列化前登记。各键均与源码 AST 比对。

正常停止 Witness 扩展上界为 733 字节，因此 CC01 的 C≤4,096 时整条至多 4,829 字节。按相同序列化规则给出退出、身份、所有权及本地收据文件的逐项界。八产物规范内容总和上界为 **10C + 2S + 22F + Np×(C+868) + 143Pr + 146Pw + 2(R+T) + Xout + Xerr + 7,454** 字节。F 为帧正文界，Np 为 P 的 Native 返回记录数，Pr/Pw 为 P 的读写记录数，R/T 为记入 IO 记录的原始双向字节数，Xout/Xerr 为 P 两份 raw 文件的 cap。22F 逐项涵盖 Witness 的 12F、身份账本的 7F 和退出文件的 3F。停止 Witness 已在 Witness 总界中计一次。

这项推导覆盖 local_ok 为 true 且所有目标一次写产物和 Witness 确认提交的正常路径。各参数仍待绑定实际授权，异常全文、解释器 stderr 的发送方费用、ROOT 外部尾部和 CC02 外部写入未从该式扣除或推定合格。现机账户和目录也仍未建立，运行、审批和源码修改次数为零。 [可复核逐项上界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

### 解除原管理员环境等待

收到用户授权后，在工作区新建合成隔离夹具，使用现有未提升的 Windows 令牌验证替代路线。原 G2CC02Probe 账户及旧拟议根保持未创建，没有修改祖先 ACL、共享桌面 ACL、现有解释器或 R62 驱动。

完全受限令牌的文件访问测试确认封存可读、暂存拒绝和修改拒绝。首次启动探针缺主令牌赋予句柄权限，补齐后可创建并核对受限主令牌，子进程仍在初始化时退出 0xC0000142。普通令牌对照通过。仅写受限变体仍能读取暂存，未作为候选。无网络能力的临时 AppContainer 可以正常执行系统程序，原固定解释器路径对照退出 0xC0000135。

随后在新夹具内放入 129 个 SHA 核对过的运行副本文件，共 8,832,184 字节。实际 AppContainer 主令牌的文件门通过。受控诊断定位到 Python 无法列目录寻找 encodings。只调整新副本的 runtime、Lib 和 encodings 三处为 AppContainer 可读可列目录，保管和暂存 ACL 保持。子进程以实际 AppContainer 主令牌执行 Python，读出的合成封存原件逐字节匹配，暂存读取和封存写入均拒绝，最后以约定退出码 37 退出。父进程以该子进程令牌作 38 项修改权检查，结果全部拒绝。File ID 和实际保护 DACL 已回读。4 个本轮新建临时 profile 均确认清理。

合成启动对照共创建 11 个普通子进程，另有 3 次创建失败。R62 目标驱动、目标 Job、回归和真实 Approval 读取均为零。原管理员环境等待已关闭，目标状态转为 ACTIVE_TECHNICAL_INTEGRATION。当前运行副本与原解释器 SHA 相同，但路径不同，且旧观测的 101 个来源项中有 96 项未包含在启动夹具内。下一步核验正式 AppContainer 的源路径、完整运行依赖和每角色加载身份，解决 32 MiB 四读约束，再绑定 CC02 实际 Attempt。 [成功实测原始记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_APPCONTAINER_RUNTIME_LISTING.json)

### 冻结驱动的接入边界

R62 的入口在第 227 行逐字比较解释器路径，第 835 行也为子进程指定同一个原解释器。实测副本 SHA-256 相同且路径有别，直接使用副本会触发 `ISOLATED_PYTHON`。第 250 行逐项读取共享来源目录，第 1278 行使四个角色都进入 `admit`，第 278 行限制其读预算总和。若四角色均复读 `python312.dll` 及已观测的 57 个绝对模块文件，扣除已知固定读取后，这组模块每角色至多可占 1,189,627 B，实际项合计 1,487,470 B。四角色最低 34,745,804 B，超额 1,191,372 B。实际目标加载闭包仍待取证。 [冻结驱动](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:227)

共享核验候选须同时满足两条证据链。独立观察者给出持久化的来源内容和对象身份记录，各角色给出实际加载对象到同一批已核验对象的绑定。路径或 SHA 单独相等均不足以证明实际加载。对已观察 DLL 和标准库集合，单次完整读取加四角色固定读取的下界为 18,216,026 B。若同一额度再计第二次全集读取，下界达到 35,578,208 B，超 32 MiB 2,023,776 B。各次复制、回读、缺失来源、跨进程核验、隐含 I/O 和退出尾部按实际合同独立列项。下一项技术检查是提交确切的 G4 对象绑定与完整读取账，判断一次共享核验是否能同时满足来源完整性及预算。该候选尚未接线。 [结构化核算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

### 现机 PE 依赖的完整单读下界

只读核对了 26 个本机 PE 的导入表、长度和 SHA-256。当前 `_hashlib.pyd` 的普通导入包含 8,003,376 字节的 `libcrypto-3-x64.dll`。R62 进入 Native 时导入 `ctypes`，本机 `_ctypes.pyd` 引用 `ole32.dll` 和 `OLEAUT32.dll`，两者均引用 3,892,080 字节的 `combase.dll`。这些是磁盘证据，物理解析仍需关联实际目标进程。 [PE 导入表](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format#import-directory-table) · [Windows DLL 解析](https://learn.microsoft.com/en-us/windows/win32/dlls/dynamic-link-library-search-order)

如果这些导入解析到所列现机对象，且同一 32 MiB 额度覆盖完整文件，18 个不同 PE 各读一次就需 **34,795,568 B**，超额 **1,241,136 B**。扩至 24 个有导入边的对象为 38,438,608 B。解释器 exe、Python 源码和缓存、角色控制读取、证书、Policy、Approval、异常和退出均另计。先前 18,216,026 B 对应较小的观察子集。这个下界关闭保留当前依赖的完整单读子域。 [逐文件证据与计算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

两组普通解释器诊断验证了内置 SHA-256。空串、abc 和两个 7 字节合成 JSON 的摘要与现行后端一致。模拟 `_hashlib` 缺失时，未修改的标准库使用 `_sha2.sha256`。精简运行时仍须证明 OpenSSL 和其他拟排除对象在所有阶段均不可达。若仅排除核算中列出的三个对象，仍保留其余对象、UCRT、所见普通 Python 文件和四角色已知固定读取，即使排除旧缓存，基线亦为 32,452,274 B。再计现有 10S 项，在 S=128,000 时超额 177,842 B，证书和退出读取另计。该条件结果要求进一步减依赖或消除重复读取，CC01 的原合格域继续适用。

Windows 的进程及 DLL 调试事件可供给映像句柄，有效句柄可用卷号和文件 ID 比较对象。空句柄和调试暂停的时限影响仍需验证。CPython 的预初始化 `open_code` 钩子可供给已核代码字节，原生映像、普通读取后的编译、缓存与退出另有覆盖责任。正式 CC02、R62、Job 和回归均为 NOT_RUN。 [Windows 调试事件](https://learn.microsoft.com/en-us/windows/win32/debug/debugging-events) · [文件身份](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_id_info) · [PEP 578](https://peps.python.org/pep-0578/)

下一项检查是冻结精简运行时的逐对象纳入和排除，落实 UCRT 解析和每角色实际加载证据，完成覆盖 CC01 最大输入的读取账。

### 精简导入实测与子进程交接计费

用固定 Python 运行两种普通导入对照。两者复用 R62 的标准库导入顺序，随后加载其 Native 入口所需的 `ctypes`、`kernel32.dll` 和 `msvcrt`。对照在两个阶段分别停在父进程控制的读取点，由父进程按 PID 取实际映像路径快照。模拟 `_hashlib` 缺失的进程使用 `_sha2`，SHA-256 结果与对照相同。两组均核到了 `ucrtbase.dll`。快照和磁盘 SHA 独立登记，目标运行的使用时文件身份仍需另证。 [探针、快照和逐文件摘要](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_RUNTIME_PROJECTION.json)

| 观察阶段 | 原标准库路线的映像字节 | 内置 SHA-256 路线的映像字节 |
|---|---:|---:|
| R62 标准库入口导入后 | 35,547,432 | 21,393,272 |
| Native 依赖加载后 | 42,251,952 | 32,595,096 |

Native 依赖加载后，回退组少了 `_hashlib.pyd`、`libcrypto-3-x64.dll` 和 `crypt32.dll`，合计减少 9,656,856 字节。它仍有 28 个映像，距 32 MiB 只余 959,336 字节。若完整读取这些对象并保留 10S 的重复输入账，S=128,000 时，单这两项就超出 **320,664 字节**。若继续纳入当前逐模块绝对路径校验覆盖的 57 个额外 Python 文件，则其 1,401,623 字节与映像相加为 **33,996,719 字节**。在这个合同子域，输入或凭证即使完全去重，下界仍超 442,287 字节。该 Python 文件小计按路径校验范围计费，其中 frozen 模块的关联路径单独作为合同责任，切勿推断其源码实际被导入器读取。

R62 的三名子进程读取整份 `SOURCE_AND_PLATFORM_LOCK.json`，AST 显示只使用 `run_id`、`policy_digest`、`nonce` 和 `controller`。保留完整原件产物，并从已确认提交的同一次尝试发出受保护的四字段投影。设原空 Hex 上下文为 C，投影字节数为 J，则规范序列化有 J≤C≤4,096。完整读取从 10S+3C 降为 4S+3J，S=128,000 时减少至少 768,000 字节。四角色各自的 Policy 和 Approval 读取门仍执行。正常状态投影等价要求验证四字段及绑定，原件提交未确认或全文件已不可用时必须维持拒绝或 UNKNOWN。独立投影的提交、读取、检查、IPC、错误保留及 A/B–H 费用另计。即便给现机已观测的映像和 Python 文件做完美去重，单靠这个投影仍无法覆盖 32 MiB。 [子进程读取点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:885) · [原件写入确认点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1142)

回退组只加载 R62 标准库入口时为 21,393,272 字节，加载现有 Native 依赖后新增 11 个映像共 11,201,824 字节。下一步以这一实测差异审查 Win32 调用层，确定标准 Windows ABI 窄适配能否避免引入 COM/图形依赖并保留 Job、时限、保管和失败证据语义。实际目标路径、完整闭包和审批仍待核。现有源码、测试和实际授权状态均由来源锁及项目状态记录。

只读提取的 Native 接口有 24 项 Win32 调用和 10 项结构尺寸断言。实际 kernel32 导出全部存在，进程属性列表的三个接口经 API-set 转发。本机已核对 Visual Studio x64 工具、Windows SDK 与当前 Python 开发头和导入库。窄适配首先要保持线程级 LastError、阻塞读写期间释放 GIL、成功返回后可恢复归属和所有故障证据。因此接口名对应只支持缩减方向，仍需调用期来源与全域验收。 [完整接口清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

### Windows SDK 静态链接与等价边界

用现有 Visual Studio x64 工具链和 Windows SDK 10.0.26100.0 编译了只含断言和数据标记的夹具。67 项断言覆盖 R62 的结构尺寸、关键字段偏移、三进程 PID 缓冲布局、启动标志和 Job 常量。链接时逐一要求原 24 个 Win32 符号，再加线程错误码和 Python GIL 接口各两个。独立 PE 解析和 `dumpbin` 一致确认，21,504 字节的产物只直接导入 `kernel32.dll` 和 `python312.dll`，无入口点、导出或可执行节。夹具只经历编译、链接和离线解析，未被加载。保留编译源、命令、实际 245 个头文件的 pin 和解析结果。 [静态链接原始记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json)

这项结果验证了当前工具链能以较少的**直接导入**表示同一 Win32 接口表。实际适配器仍须证明 API-set 转发和 API 调用期间的传递加载，尤其是启动、异常、关停和外部监督。仍可保留三子进程读取完整原件产物的现有顺序。用上一轮精简入口的 21,393,272 字节映像、所见 1,401,623 字节模块关联文件、853,844 字节既有四角色固定读量和最大输入项 `10×128,000+3×4,096` 计，已列部分为 **24,941,027 字节**。余下 **8,613,405 字节**须覆盖实际适配器、其他来源、证书、装载、保管及退出读取。这个余量是待证各项的容量，不能作为整账已经适配的结论。

运行等价的最小故障见证为 `CreatePipe` 成功交回两个句柄，Python 返回转换随即因内存不足失败。直接由适配器在成功后新建 Python 返回对象，会让两个已取得句柄退出既有归属登记路径。候选接口须在调用前验证并保留结果槽和待处理记录，系统调用返回后先保存原始返回值、线程错误码和输出句柄，使返回转换与异常清理都能由同一槽恢复。阻塞管道操作须保持 GIL 释放及看门狗可运行，错误码应在同一线程立即采集。该条件同样约束进程、Job 和复制句柄的交接。已有原件、Policy 和 Approval 阶段门、定时及 Job 归属仍是独立验收项。 [CPython 线程接口](https://docs.python.org/3.12/c-api/init.html#releasing-the-gil-from-extension-code) · [Windows 线程错误码](https://learn.microsoft.com/en-us/windows/win32/api/errhandlingapi/nf-errhandlingapi-getlasterror)

24 项可恢复返回槽的纸面合同已经列明。属性列表的借用数组须保留至删除完成，系统调用成功与输出可接受分别判断。实际转发、调用期新增映像及完整容量仍是下一项验证。正式适配器、CC02、Job 和回归均保持待验。 [API 证据和逐项合同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

### 实际符号归属和读取预算前置条件

在一个普通诊断解释器内，通过 `GetProcAddress` 得到实际解析地址，以 `GetModuleHandleExW` 和 `K32GetMappedFileNameW` 核对地址所属映像。原 24 个符号全部可解析。其中 21 个落在 `kernel32.dll`，三个进程属性列表接口落在 `kernelbase.dll`。补充的 `GetLastError` 和 `SetLastError` 均落在 `kernel32.dll`。两个磁盘映像与本轮固定 pin 一致，也都已计入精简入口的 17 个映像。此结果只裁定本机地址解析，诊断过程本身用到 `ctypes`，各 Win32 调用执行后新增的加载与正式进程的物理同一性仍待验证。 [地址归属、映射路径和磁盘 pin](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_RESOLVED_WIN32.json)

冻结驱动在一次完整稳定读中，对每个路径分量各做一次 `lstat`，再做五项显式操作。以 d 表示包含盘根和叶名的路径部件数，则每个文件需 **d+5** 次。若 17 个映像及 57 个模块关联文件使用共享首次完整读取，按已核路径需 1,053 次，四角色已知固定读取及三次 claim 读取需 217 次，P 的八个产物固定操作需 94 次。已列小计 **1,364 次**。正常队列还需计四角色各读取的 Policy、Approval、来源证书和容量证书，累计 11 次缓存检查遍历中的各请求，以及每条 Witness 的三次操作。适配、外部监督、失败和退出另计。每角色读取两个证书，故沿用 32 MiB、整个 CC01 域及当前完整 claim 时，证书与其余成本须满足 `4T+U≤8,613,405`。T 是一对证书的原字节。U 包含所有尚未进入已列小计的读取。已列结果尚不足以批准运行。 [预算证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

**冻结 R62 的首读和清理各有一项独立的预算证明责任。** 第一，Policy 在第 186 行读取，第 203 行才设置角色读取限额。若独立角色限额低于已选 Policy 的大小或成功读的路径调用数，本地只能事后拒绝。可信启动方须在读取前确认确切 Policy 对象和额度，预留路径检查、读和必要关闭费用，之后核对 Policy 内宣告的额度。第二，第 141 行读取返回后，第 143 行先关句柄，第 144 行才累计字节。若读成功而关闭抛异常，本地累计遗漏已返回的字节。该分支随后退出，不能据此推断跨过绝对字节门。需在发生其他可能失败的清理动作前保存已知计量，对未能观测的返回则保留 UNKNOWN。两项均为源码控制流证据。 [冻结读路径](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130) · [冻结准入路径](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182)

R63 的交接可使用现有 `launch_approval_sha256` 绑定独立执行审批记录中的预读预算。绑定对象仍须在首读前可核，且明确绑定角色、Attempt 和实际 Policy 对象。此设计无需为 Handoff 增加字段，审批记录读取、认证、保留和定位仍需逐项计费。Policy 早拒绝时 Approval 正文仍为 UNREAD。下一项核验要把前置预算和实际加载来源一并落入受保护交接的纸面算式。目标调用、正式 CC02、Job 和回归均未运行。 [既有交接字段与保管合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json)

将 R63 的单次保管、回读和授权恢复调度并入算式，新增读取上界使用 3S+4M。按 R63 当前字段布局得 399,876 字节。按完整 CC01 的 M≤4,096 留额时为 **400,384 字节**。把这项按上界留足后，两个证书的四角色读取与其余费用合计须≤**8,213,021 字节**。执行审批记录、物理身份确认与实际额外元数据仍须逐项匹配 R63 已收项或另计，避免重复或漏计。首读前锁定预算、先记读量再关句柄以及保留未知返回预留的条件已补入结构化算式。 [R63 读取调度](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json)

### 冷启动到退出的映像句柄实测

用受控 Windows 调试事件观察一个新建的普通 Python 进程。该进程执行已验证的内置 SHA-256 路线并按预期退出。28 条事件含 19 条映像事件，均得到可读文件句柄。按卷序列号和 128 位 File ID 去重得到 18 个对象，使用事件句柄直接读取 **21,525,784 字节**，没有用路径重开来替代实际加载对象。每次完整读取前后核对同一对象身份、尺寸与修改状态。退出事件与独立进程句柄回读均为 37。重复的 `python3.dll` 映像事件记录为同一 ID 与观测元数据，无第二次内容读取。长期内容不变性仍需受保护留置或相当证据。 [探针和原始事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_COLD_IMAGE_HANDLES.json) · [Windows 调试事件](https://learn.microsoft.com/en-us/windows/win32/debug/debugging-events)

这次运行完整记录的映像集合包含此前入口快照的 17 个对象，另外记录到 `kernel.appcore.dll`，增量 **132,512 字节**。它在程序退出前有加载事件，具体触发阶段尚未定位。在前轮保留完整 CC01 域、R63 读取调度和现有 claim 规则的候选账中，计入增量后，未计读取费用余量从 8,213,021 降至 **8,080,509 字节**。该余量仍须覆盖其他映像、适配器、代码读取验证、证书、保管、监督与失败清理等费用。此项结果是普通诊断进程的实测，正式 G2 的 AppContainer、窄适配和 Job 会话仍要按实际加载取证。

本次实际做了 338 次映像内容 `ReadFile`。若采用该观察路线，单个健康进程的可列原生操作数为 `5+2E+6I+4U+R`，本次至多 **585 次**。E 为调试事件，I 为可读映像事件，U 为完整哈希的不同对象数，R 为内容读取调用；公式计入创建、两种退出检查和至多两次初始句柄关闭。映像观察若取代上一轮的 17 路径包装读，可将显式调用已列小计从 1,364 调整为至多 1,770，未把其当作四角色失败和退出的全程上界。调试通知会短暂停住进程，当前耗时也不能用于正式的 120 秒保证。若后来某映像事件给出空句柄，需保留身份未知并单独核验，禁止靠同名路径补造身份。

下一项检查是证明如何从启动到退出为 Python 源码、缓存和异常读取提供可核对象，以及如何在四角色间保持映像对象的单次读取资格。方案需计入持续持有的句柄与故障退出成本。正式 CC02、Job 和回归保持待验。

### Python 实际代码打开与文件共享边界

在普通嵌入式 CPython 合成进程中，于初始化前登记 C 层 `PyFile_SetOpenCodeHook` 和一般打开审计。代码回调直接查询随后交给解释器的那个文件对象的 OS 句柄。记录 **45 个不同的 .pyc 对象**，合计 **1,263,830 字节**；其中 3 个在脚本开始前，41 个在正常导入时，1 个在合成异常格式化时。关闭缓存写入的设置仍会读取已有缓存。回调核对的是打开对象的卷序列号、File ID 和文件尺寸，未在回调内读取或哈希内容。该探针使用独立启动器，正式解释器进程和四角色实际加载仍须重新绑定。 [句柄事件与构建复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PYTHON_CODE_HANDLES.json) · [CPython 文件接口](https://docs.python.org/3.12/c-api/file.html)

合成异常格式化还产生了对 `json/__init__.py` 与 `json/decoder.py` 的一般打开请求。这两项没有对应的代码回调，故 `open_code` 单独无法覆盖完整的失败读取路径。需要分别验证映像、代码/缓存以及普通读取。若按每个观察到的缓存对象完整核验一次，在保留原目录、完整 CC01 与已列 CC02 调度的候选账中，8,080,509 字节的余量降至 **6,816,679 字节**。普通读的请求证据不能作为实际传输量。若对上述两个源码额外各预留一份完整读取，共 26,545 字节，余量为 6,790,134 字节。证书、受保护启动、剩余检查、回读和退出仍须计入。 [普通读取的源码定位](C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/linecache.py:141)

NTFS 合成文件的独立测试验证，共享模式仅含 `FILE_SHARE_READ` 的留置读句柄拒绝同一 File ID 的写打开，包括另一硬链接名。已有写句柄或仍存活的可写映射，也会使这种读句柄打开失败。两者释放后可正常打开。命名空间结果有别。主名称的 DELETE 权限打开被拒绝，第二个名称取得 DELETE 权限；独立夹具中，第二个名称在留置主句柄期间实际改名并恢复。原文件字节完整，两个夹具均清理。**文件内容防改、别名稳定和加载时身份必须分别核验。** 不可把一个共享读句柄当作所有路径的保护证明，也不可仅靠 File ID 回填已读字节。 [原生打开、映射和别名记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FILE_SHARE_GUARD.json) · [Windows 共享模式](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew)

下一项验收应将三类读取证据绑定到同一次受保护 Attempt。目录保护约束命名空间，事件或实际读口提供所使用句柄，已验证的内容及保持窗口决定是否可以共享一次校验。所有保留句柄、失败路径、预读额度及退出费用都要进入相应配额。正式适配、CC02、Job 和回归保持待验。

### 同一合成执行的三类来源证据

把冷启动映像观察、Python 代码回调和异常格式化的普通读口放进同一合成运行。外部进程句柄、创建事件和子进程诊断标记的 PID 与创建时间一致。预先留置的探针映像读句柄与创建事件的文件句柄给出相同卷号、File ID、尺寸和修改状态，事件句柄的完整 SHA-256 也与启动前的探针一致。此次以退出码 37 结束，退出通知和独立等待均确认。 [同一执行的原始证据与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_JOINED_ATTEMPT_ORIGINS.json)

29 条调试事件含 20 条映像事件。按首次读取计，19 个映像共读取 22,113,376 字节，348 次内容调用。45 个缓存文件的 File ID 和尺寸与前一次独立探针完全一致。两个普通文件句柄来自异常格式化实际得到的文件对象，分别对应 `json/__init__.py` 与 `json/decoder.py`，大小合计 26,545 字节。后两类有对象身份，没有同一读返回内容的摘要或实际传输量；读取请求与已返回内容仍要分别记账。

相对上一轮固定解释器样本，嵌入式探针替换了启动映像，并多加载 678,520 字节的 `apphelp.dll`。若后续正式配置保留原解释器、还需要该 DLL，则原候选 6,816,679 字节余量降至 6,138,159；再给这两次普通源码读取按完整文件预留，余量为 **6,111,614 字节**。这个条件计入已列样本费用，探针的路径、字节总量或装载情况不能推定为正式闭包。

证据容量也有独立约束。这次共出现 66 个不同的文件身份。若按每对象字面保存十六进制卷号、File ID 和 SHA-256，即使不计键名和其他字段也需要 66×112=7,392 字节。将这种逐对象清单直接放进 CC02 的 M 或空 Hex 上下文 C，会超过各自 4,096 字节上限。可沿用已有执行审批绑定来引用外置来源证据，但完整清单与实际读回执仍需存放和计费，摘要只承担绑定。 [R63 现有 Handoff 与元数据约束](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json)

正式验收须把三个证据通道绑定到同一个已授权 Attempt 和角色。匹配 PID 与创建时间只回答进程关联，外部仍须核验保护根、预先批准的映像、实际读对象及其内容。当前样本的探针二进制处于自有临时目录，只有探针映像留置了共享读句柄。尚未验证正式 AppContainer 四角色、普通读完整返回或故障下的外部收尾。下一项工作应收口受保护交接的认证和费用，按明示范围形成 G4 与 CC02 的最小接线验收。

冻结 R62 的配额键集恰好等于现有八项，直接设第九项会被拒绝。即使合并 C 的全部 4,096 字节和 R63 已列 M 的 127 字节余量，也只有 4,223 字节，仍容不下本样本 66 个对象的字面三元组。外置来源和监督记录须共享原总容量。在 A 预留 655,360 字节后，七项原有非 A 预留与外部证据共存上界之和须≤1,441,792 字节。若旧预留已经分满，外部记录便无份额。下一项审定据此核验 R6/R7 失败成本和可信外部记录，再划定实际接线。 [配额校验](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:296)

### 外部证据定长部分与失败前缀

外部来源回执的定长部分可以单独封顶。按候选固定 JSONL 字段以及无符号 32/64 位整数、定长 ASCII 摘要和有限状态字面量逐项序列化，头部最多 813 字节、对象行 309 字节、事件行 564 字节、尾部 907 字节。给定对象数 K 和事件数 N，净元数据上界为 `1,720+309K+564N`。对已观察的一个合成运行，K=66、选取 N=76 时为 64,978 字节。保留一份额外完整元数据副本时为 129,956 字节。**该式只覆盖固定字段。** 完整异常、stdout/stderr、源路径表、原始字节和独立回执均按实际产物另外计费，样本事件数不得作为正式四角色的上界。

R62 的 Witness 容量有一个精确静态反例。进入控制器后，首个 `GetCurrentProcess` 调用发生在 P 身份写入之前。按固定版本和上下文，即使把返回值、时间和计数缩到位数下界，第一条规范化 Witness 仍至少 **744 字节**。设置 `failure_reserve_bytes=8,192`、Witness 文件 cap 为 8,935，可通过现有 R7 配额形状检查，却只留下 743 字节供首条记录。若其余执行前提满足，原生调用可以已返回，随后记录在写出前被拒绝。这是对局部配额蕴涵完整证据的反例，未执行该配置。失败保留也要单独满足末尾记录宽度与生成成本。 [配额入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:296) · [Witness 持久化检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447)

另有一个有界的管道反例。原 reader 容量拒绝时保存已接收前缀和首个拒绝片段，随后退出读取循环。若 stderr 容量为一字节，先收到相同的 `a`，下一次收到相同且被拒绝的 `b`，生产者之后写出的 `c` 或 `d` 对该读取者均不可见。同一前缀和拒绝片段无法恢复哪个尾部实际产生。仅补一个外部 P.stderr 收集器仍不能观测这个独立子进程管道。此为指定分片串行故障模型的接口反例。正式部署须证明完整生产量不会触发拒绝，或由单一可信读取方从原端点连续取得全文，并对其存储、转发、故障和退出全部计费。 [当前管道读者](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:707)

在保留 CC02 的 R63 调度时，R7 要求七个现有非 A 产物预留与外部证据实际共存上界之和≤1,441,792。R6 要求四个角色的联合写入限额、外部封存写入和其余外部写入上界之和≤2,097,152。按现有 R63 字段布局，封存写入最多 263,938 字节。按同样一次暂存和一次发布的调度为完整 M≤4,096 预留时取 264,192 字节，给四角色和其余外部写入留下 1,832,960 字节。外部写入包括为完成契约而实际写过的原始管道、暂存、转发和尾部，未知写入回执保留请求额度。尾部记录只能描述其写入以前的事实，自己的发布确认须由适用的独立观察或持久化模型提供，否则保留 UNKNOWN。

R56 和 R47 的原有监督器不能直接为此试验签发准入。R56 固定审批动作、R55 Validator 和内层产物域。R47 固定旧 Poison Driver 摘要及 `--execution-lock` 入口。两者的现有执行合约都无法接受 R62 场景。可沿用已有资源归属与尾部设计，实际启动来源和授权仍须绑定本次对象。 [R56 准入](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:232) · [R47 启动命令](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor.py:556)

### 实际管道尾部与故障输出计费

普通 Windows 匿名管道诊断做了两次受控分片。接收方都先接收 `a`，因一字节容量上限拒绝 `b`，然后停止读取。生产方继续写出不同尾字节，独立退出状态和外侧 stdout 回执保持一致。停止以后从同一端点独立回收，分别得到 `c` 和 `d`。因此接收前缀、拒绝片段、外侧 stdout 和退出码合起来，也无法决定未读尾部。在这个实验中，唯一变化是后续端点的真实内容；后续调度由探针安排，正式 R62 到达同一轨迹仍须证明。 [Windows 实测与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_FAILURE_CHANNEL_DIAGNOSTICS.json)

固定 CPython 对相应合成故障结构的渲染同样完成。原 4,096 字节经 accepted raw 与 explicit_IO 两个字段进入 Hex 后，stderr 共 **17,024 字节**。在固定四千字节量级的读取分片和现有样本字段下，精确边界为 520,477 个输入字节恰好输出 2,097,152 字节；增加一个原始字节即输出 **2,097,156 字节**。只给该输出使用扣除 CC02 完整调度后的 1,832,960 字节时，相关边界为 454,889 与 454,890。此系合成结构在 CPython 中的实测，正式角色能否产生如此多输入未从结果外推。 [实测边界与计算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

源码给出可用于真实轨迹的部分上界。设某角色的有效消息额度为 M、正文上限为 F，令 G=max(F+4,4096)，令 H 是该角色各实际读取线程的一段最大帧或块之和。每个正常循环在完成后收取一次消息额度；每线程在拒绝、解析异常、额度耗尽或退出时最多留下一个还未收费的段。因此有记录的成功接收原字节数 R≤M·G+H。设 B 是已入 raw 的字节数，T 是请求发送且原文已进入 IO 账的字节数。若完整渲染 `AVAILABLE_ROLE_CHANNEL_PREFIX`，已列四类 Hex 的字节上界为 `2B+2R+2T+4H`。其中 H 还用于照顾每线程一次拒绝块和最近段。该式只覆盖这些 Hex 字段，JSON/错误文本、其他重复产物和未知 I/O 仍单列。 [实际读取及消息收费](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:734) · [退出时错误拼装](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323)

下一项准入需要对正式故障域中的普通诊断宽度、输入端点实际可取得性和退出顺序取得证据。保留 R6 累计写入与 R7 共存分开记账；接收文件 cap 的限制继续只作为接受前缀的守卫。正式目标调用和审批不由这些普通诊断推定。

### 解析失败的原始字段与退出条件

固定版 CPython 的两组输入实测得到相同的完整 stderr，但异常原始载荷不同。两份普通非法 JSON 分别为 `!A` 和 `!B`，stderr 均为 801 字节且摘要相同，`JSONDecodeError.doc` 不同。两份含同一非法 UTF-8 首字节的输入同样各输出 408 字节，`UnicodeDecodeError.object` 不同。按固定编码规则从确切原始字节重建，两组测试都恢复了对应字段及原异常参数。正式 CC02 若采用此关联，须先有已确认的原件存档和实际读取绑定，再保留必要的异常标量及全部要求的原始诊断。 [解析失败原始实验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_PARSER_AND_TERMINAL_BOUNDARY.json)

对本机使用的内置 `_json` 和固定 CPython 标签核对字面消息。在 S≤128,000 的输入域，JSON 解析错误消息词汇最多 49 个 ASCII 字节，三个位置数字各最多六位，`str(JSONDecodeError)` 至多 **90 字节**。以原件 SHA/字节数、已知编码、消息和三个位置构成的候选标量记录使用现有 canonical JSONL 至多 **277 字节**。这不含完整 traceback 和诊断输出。若同时将全部 `.doc` 按字面 ASCII JSON 再保存，128,000 个 `0x01` 字节的样本实测需要 **768,002 字节**。该样本说明重放时必须保有真实原文，额外字面副本也须计费。Unicode 异常和其他故障的全文宽度不由这条 JSON 数值上界代替。 [CPython 消息来源](https://github.com/python/cpython/blob/v3.12.14/Modules/_json.c) · [本地解析对象](C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/json/decoder.py:20)

终止诊断中，独立进程句柄先确认生产者已退出且退出码为 37。收走已写出的 `A` 后，因观察方仍保有另一个写端，`PeekNamedPipe` 继续成功且可读字节为零。释放该写端以后，才收到 Win32 错误 109 和真实 EOF。正式尾部成功须分别核验目标退出、写端所有权终结、负载已完整收集和证据已按合同发布，任一缺项应保留相应 UNKNOWN。 [退出和管道顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_PARSER_AND_TERMINAL_BOUNDARY.json) · [Windows 管道句柄](https://learn.microsoft.com/en-us/windows/win32/ipc/pipe-handle-inheritance)

### R59 两原件的独立早期验收范围

对已冻结的两份 7 字节 witness，稳定且授权读取后，R62 会在 `len(rows)==8` 处拒绝。其后才有角色预算声明、Approval 获取及 Native 准入。该分支没有 Evidence Writer、Job 或子进程，因而可独立验证原件恢复，无需先跑正式单次 Job 套件。正式早期验收仍要绑定实际解释器/启动、原件和保护目录，验证首读预算、输出完整与退出；原程序在读取之前缺少受信外部保管与实际 Attempt 回执。 [两原件的继承证明](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json) · [早拒绝控制流](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182)

R63 原布局只保留 Policy 这一侧时，候选 metadata 小计为 3,019 字节。沿用一次暂存、一次发布、一次回读和一次恢复的既有调度，每份 7 字节档案的 A 侧共存、累计写入和读取留额分别为 **6,059、6,052、12,097 字节**。这几个数只覆盖上述档案与回执，实际启动、独立故障输出和完整资源另计。两份运行仍须独立绑定 Attempt，若同时保留产物须核对组合峰值和两次实际写入，不复用消费名额。Approval 保持 UNREAD。最小下一项可先审定该两次早拒绝验收的来源、故障额度和受控执行范围，同时保留后续 G2 目标。

### 预 Writer 两原件的运行包与独立准备范围

通过 Windows 只读文件句柄重新核验了 R59 两份原始 7 字节见证。两份文件分别有独立 File ID，原始字节和 SHA 均匹配，查询时只有一个硬链接且路径成分无重解析。这是历史原件的现机确认。将来两次实际读取须使用各自正式提交的槽与新 File ID，并绑定同一 Attempt 中的读取回执。

早拒绝虽在 Native 层之前，冻结 R62 的 `runtime()` 已导入 `hashlib`。按现机未改动 Python 导入样本，若完整验证相同的 26 个映像一次，映像就要 **35,547,432 字节**，超过 32 MiB **1,993,000 字节**，来源处置仍要单独落实。检测了一种标准 CPython 路线。受控运行包使用仅列出 `Lib` 与 `DLLs` 的 `python312._pth`，包内未放置 `_hashlib.pyd`，也未预置字节码缓存。实际普通子进程用内置 `_sha2`，完整执行与冻结 R62 相同的启动导入清单和一项合成异常格式化，独立退出码为 37。未在进程内篡改 `sys.modules` 来选后端。该样本 184 个包文件合计 10,234,157 字节；快照对应的系统映像为 14,067,768 字节。已列内容合计 **24,301,925 字节**，完整加载与读取闭包仍须另证。 [运行包与搜索路径观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_EARLY_RUNTIME_PATH_CONFIGURATION.json) · [CPython 路径初始化](https://docs.python.org/3.12/library/sys_path_init.html)

相同运行包在新临时 AppContainer 中完成了上述导入、搜索路径、内置 SHA-256、无缓存写入标志及格式化检查。实际主令牌能读取合成封存原件，暂存读取和修改权被拒绝，子进程以 37 退出。第一次布置先保护父目录，未设置显式权限的子目录掉了继承权限，清理返回 WinError 5。恢复 200 个已核自有对象的权限，并逐项验证原临时路径与非重解析后清理。修正为先登记和保护子项、最后保护父目录，再次验证通过，临时夹具和 profile 均已回收。第一次子进程结果未封存，保持未确认。正式 R62 与正式原件均未进入这两轮诊断。 [AppContainer 权限与退出](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_EARLY_PATH_APPCONTAINER.json)

独立准备范围登记了 184 个运行包文件、一个逐字节相同的驱动副本及两个合成种子，最多 187 个文件。拟议写入 10,306,973 字节，原件来源读取加一次完整回读为 20,613,935 字节；逐文件最多再读一个结束探测字节时额外预留 373 字节。本项准备的复制成本不能挪入正式单次运行的剩余额度。对一次早拒绝，已列表中的运行包、系统映像、驱动、R63 读留额和 P 的 7 字节输入合计 **24,386,831 字节**。剩余 R2 需要完整计入实际加载新增项、观察、关闭、诊断、读取和命令成本。R63 正式保护目录与提交槽仍待独立建立。

申请只冻结准备目录、拟使用账号和派生的 AppContainer SID、逐项 DACL、输入范围、写入与回读上界及回退。它不授予 CC02 读取执行、接线、Job 或 Regression。正式两次早拒绝还须验证已提交的 File ID、首读预算、解析前的真实读取确认和尾部。未批准项留作待决，先前全局 G2 合同继续适用。 [集中审批与范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

### NTFS 无覆盖发布与进程终止后的回读

在本机 D 盘 NTFS 的自有临时目录做了三次普通写入进程实验。原始记录含 BOM、空格和 CRLF，共七字节。仅同步暂存文件后终止，独立读取方只看到暂存名；同卷发布后终止，能从最终名读取七个原字节，并核对到写入时同一卷号和 File ID。将源目录与目标目录分开、同卷移动后分别同步两个目录，再终止写入进程，仍得到同样的最终名、原字节和原身份。所有独立读取都发生在写入进程实际退出以后。 [原始运行与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_NTFS_PUBLICATION_BOUNDARY.json)

`MoveFileExW` 使用 WRITE_THROUGH 且无替换或跨卷复制标志。已占用目标名的对照返回 Win32 183。旧文件的 File ID 和内容不变，暂存源也完整保留。目录使用 `FILE_FLAG_BACKUP_SEMANTICS` 打开。只读句柄的 `FlushFileBuffers` 返回 Win32 5；仅写和读写句柄均成功。本机普通保管方可执行这一同步，正式被隔离角色仍只能使用其获准的只读对象。 [移动 API](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-movefileexw) · [同步 API](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers)

对 R63，已验证的局部顺序可用于正式合约审查：完整写入并同步暂存，关闭后同卷无覆盖发布，按受影响目录分别同步，最后回读名称、身份、长度和原字节。两个不同父目录的打开、同步和关闭至少是六个显式操作，另计文件、路径、回执和失败成本。需要 (k) 次这种独立发布时，不能只按一次目录同步计整段。只有写入与发布阶段都按合同确认，才允许后续提交；发布目标碰撞或确认未知，保留已证前缀和相应状态。可从最终名读回只证明已观察到文件，不能替代 Commit、实际 P 的使用记录或对自身尾部的确认。

这三次实验只覆盖写入进程终止且操作系统仍运行的条件。未据此认定宿主崩溃、掉电下的完整持久化或正式 CC02 已通过。正式准备项仍待其独立决策，实际目标路径仍未创建。此项本机证据可纳入早拒绝两见证的存储验收，主 G2 的全部运行和故障范围继续保持。

### 一次性消费、进程创建和恢复

复核了现机 D1-B1 的 `dsat_authority_live.py`。正常入口先核独占租约与 epoch，经 `claim_start` 调用 `consume_start_approval`，追加并同步 CLAIMED 后才允许后续效果。R25 现有材料中 F26 和 T45 已验证相应离线跨进程性质。现组件的独立作用域固定为旧 R22 离线 Supervisor，其 `STARTED` effect 记录保存的是消费方和 epoch，缺少 R63 要验的实际 P 进程身份及真实读取回执。代码接受的消费日志读入上限为 16,384 字节，这个上限也不能直接作为 CC02 的 4,096 字节元数据证书。可复用有证租约、持久前缀和拒绝重放规则，现有许可与 effect 记录仅对旧作用域有效。 [消费入口](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:129) · [读取与状态转换](D:/毕业设计/auth-lifecycle/src/auth_lifecycle/online_state/dsat_authority_live.py:332) · [F26/T45 证据](D:/毕业设计/research_g2_dsat_implementation/2026-11-12_r25/R25_CROSS_PROCESS_AUDIT.json)

本轮用普通合成进程验证两个窗口。两个写入者各自已经同步同内容的实验记录后被独立终止。一段历史在创建进程前终止，另一段创建的普通子进程已经真实退出 37，再终止启动者。两边只留下相同字节和 SHA 的 claim，均无持久启动回执。另做了 `CreateFileW(CREATE_NEW)` 对照，两进程竞争同一名字时一个成功，另一个返回 Win32 80。占有者建立零字节槽后被终止，后来的创建仍返回 80。零字节槽足以挡住重放，仍不足以证明完成了有效消费或启动。 [运行记录及复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_CONSUMPTION_AND_LAUNCH_GAP.json)

R63 的最小安全规则可沿用已有 Handoff 槽。实际发起人先按受保护命名空间、真实 Grant、Attempt 和已确认 Policy Commit 排他占位，持续保持槽的唯一性；只有本次所有者取得完整记录及同步回证，才可进入一次启动分派。分派前应设本次活进程内单次门。恢复方见到已有槽，无论有效、零字节或部分写入，均不得重新分派同一 Attempt。有效已同步记录能证明名额被占用；实际 P 还须用所见创建结果、PID、创建时间、映像及绑定事实另证，未见时保留 UNKNOWN。发生确认不明时，重新运行只能来自新独立批准和新 Attempt。

在这些前提下，不同进程的第二次分派会被同一排他槽阻止，同一所有者的第二次分派会被本进程单次门阻止。两个历史的实测表明，已同步消费和未见启动回执不能说明进程是否曾启动；安全代价是未知窗口内消耗一次资格，即使没有启动效果。槽不可删除或更换、退出前全部实际读回，及更强崩溃后的真实性仍需正式保护与验收。该规则使用已有消费边界，持久化和恢复读取、目录同步、尾部及失效均继续逐项收费。

正式早拒绝准备项仍待独立决定，正式目标路径未创建。本轮合成操作不产生任何 CC02 Grant、P 启动或正式消费记录。

### 实际 AppContainer 只读交接与解析前回执

在自有临时夹具中，将一份合成原件的已打开只读句柄和两端通信句柄纳入显式继承名单。实际 AppContainer 主令牌无法按名称直接打开任一合成原件。正例启动前，外层从挂起进程的实际句柄表取得同权观察句柄，确认卷号和 File ID。该副本的写测试返回 Win32 5。子进程从继承句柄读回全部 7 字节并回报 PID、挑战值和摘要。外层再次核验同一进程的创建时间和实际句柄身份，才发送解析确认。子进程随后报告解析结果并以 37 退出，独立端点读到了 EOF。 [实测与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_READ_HANDLE_HANDOFF.json)

反例的文件与预期原件内容、长度和 SHA 相同，File ID 不同。外层在挂起状态确认实际继承的是另一个对象，没有恢复执行或发送解析许可。进程退出码为 38，端点闭合，无读回和解析结果。这明确了以内容摘要作为充分放行条件会丢失的对象差异。正式合约应同时核验已获准的原件、实际读取对象、原始内容和本次进程的真实身份。

这一交接只验证自有合成端点与已测 AppContainer。正式 R63 需要从受保护 Grant 和真实 Attempt 授予同一 Policy 的只读句柄，保留既有映像与来源、路径、类型及容量检查。外层受信启动者须固定实际父子身份和传递的句柄，解析前回执需要与真实原件 Commit、实际 P 读取和明确的阶段确认绑定；未匹配或未确认统一留在拒绝或 UNKNOWN。实际 P 上线还须核对读回、stdout/stderr 和关闭的完整范围。正式 Approval 的取得继续在独立门之后，已有 Handoff 摘要不能充当该门。 [R63 读取与回执合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json)

已回收临时 profile、目录和所有本次持有句柄。正式准备路径及两个真实验收对象尚未建立，现有准备项维持待独立决定。真实 CC02、目标进程和后续 Job 保持待验。

### 预 Writer 接线的最小源码范围和回执账

冻结 R62 的 `read_input` 会先关闭读句柄，再返回给 `admit` 解析。上一轮实际进程核验要求外层在解析前仍能从该进程获取原读取句柄，故直接在旧返回点后附加确认无法取得该证据。候选只在两份已选定早拒绝见证的显式模式中增加解析前交接，将一般路径和现有额度检查保留。正式模型从可信外层取得已核定的真实对象和首读预算，转交同一文件的只读句柄。P 先执行允许路径、正规文件、长度与来源约束，在持有已交接的句柄时回报实际字节并等待许可，收到匹配确认后关闭读流，才按原 `admit` 顺序解析。若读取、回执、关闭或对象不明，拒绝或保留 UNKNOWN。旧 `--stdin-handle` 等参数仍服务原 Child，不能作为此次许可来源。 [冻结函数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130) · [AppContainer 交接实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_READ_HANDLE_HANDOFF.json)

候选实现只审议一个独立的早拒绝驱动版本与一个外层保管启动脚本。驱动从当前 R62 的 pin 派生，源码差异限定 `parser`、`admit` 和一个只读交接辅助函数。P 通过 CRT 接管已核的 Win32 句柄，同一个底层句柄有且只有一个关闭责任。外层负责真实授权、完整发布、实际进程的启动与 File ID 观察、预读额度和退出回执。该路径只接受两份指定见证，资源门应早拒绝；任何非预期越过早拒绝的输入均在进入 Approval 之前停止。正式的 Policy 对象、外层源码、受保护授权和实际范围仍须先冻结，候选文件本轮未创建。 [CRT 句柄所有权](https://learn.microsoft.com/en-us/cpp/c-runtime-library/reference/open-osfhandle?view=msvc-170)

账面量化采用三条候选规范 JSON 帧和每帧四字节长度，字段值为受限 ASCII 摘要、32/64 位非负计数、有限枚举和七字节原文的 Hex。序列化上界分别为 **841、507、251 字节**，单次传输共 **1,599 字节**。三帧的留额超过早拒绝 A 侧预留后的 1,077 字节元数据余量。保持现有 R63 记录时，原始帧应作为独立外部证据计入相应产物。若每帧只写一次管道，再存一份同样完整的原始帧记录并完整回读，则新增 R6 写入和 R2 读取留额分别为 3,198 字节，R7 多一份至多 1,599 字节的记录。暂存复制、重复记账、部分未知结果、完整异常、外部存储与退出不在此局部算式内。

可信外层须先耐久记录已获准的消费，再创建挂起进程以实际 PID、创建时间和映像验真，写入启动见证后才交付首帧。许可摘要绑定已接收的实际读回，挑战与作用域是关联字段。真实权限从独立 Grant 和实际端点的持有关系取得。完整的 R63 原件内容以及实际运行证据仍须留存。此接线保持两份验收输入的 Approval 未读，后续 G2 的其他阶段继续独立验证。 [准备、源码和运行待决项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

### 解析前交接的信道终结与实际读界

固定 CPython 的普通 Windows 对照实测了标准输出的两个关闭层次。子进程在 `sys.stdout.close()` 后仍可检查该底层描述符；外层观察到写端仍打开、可读字节为零。对照中的实际描述符关闭后，外层才收到 Win32 109，此时子进程还未退出。另外，在写入 256 字节的对照中，调用缓冲层的 `read(1)` 后，其余 255 字节可能已经进入缓冲；直接从未缓冲层读取一个字节时，第二次读取仍能从原端点得到第二个字节。前者不能用于验证底层 I/O 只读了一个结束探测字节。 [关闭和预读实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_HANDOFF_CHANNEL_CLOSURE.json)

维持双向帧必须完整终结的候选范围时，若仅收到正确许可前缀就解析，仍无法排除其后追加内容。若外层等待读回信道 EOF，而 P 等到收到解析许可后才关闭自己的回执写端，则双方互等。故候选采用有独立关闭责任的专用读回写端。P 保留原件读句柄，发出一条读回后关闭专用写端，再等待许可；外层在读完整帧并确认 EOF 后核对对象和回执，按合同留存后发给 P 唯一许可并关闭控制写端。P 通过未缓冲读口核对许可和控制 EOF 后才解析。原 stdout/stderr 各自作为原样诊断流留存，避免与读回帧互相混杂。

三个实际普通管道对照分别完成了正常解析并退出 37、正确许可后有尾随字节而拒绝解析并退出 38、读回信道有尾随字节且外层不给许可并退出 39。实验使用合成短帧，验证的是端点行为与顺序。正式候选的五个显式继承对象为原件读句柄、控制读端、专用读回写端、原 stdout 和原 stderr。两种协议向上调用未缓冲读取，端点闭合与关闭异常按实际观测。正式 AppContainer 交接授权、R3 句柄和真实资源的合计仍待审。 [三项端点对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_HANDOFF_CHANNEL_CLOSURE.json)

正常三帧上界仍为 1,599 字节。若两端分别以最多一个字节的未缓冲读取核验 EOF，则已接收前缀最多 1,601 字节，包含可能发现的两个尾随探测字节。若再原样留存这一前缀并完整回读一次，局部 R2 留额为 **3,202 字节**。案卷创建、失败全文和外部退出另计；这一上界不限制违规生产者在未观察端点可能发出的总量，原样诊断与实际累计写入的责任保持。已观察 P 退出也不能代替任一信道的 EOF。

正式准备项仍待决定。候选源码范围附上独立读回句柄，原件与两条控制收发通道的关闭责任分别记录。任何新文件、真实 Grant、正式启动和执行均继续按批准范围办理。

### 同步管道读取的取消和收尾

在同一个普通 Windows 进程内，对自有线程与匿名管道做了两项对照。读取下发前请求取消，返回 Win32 1168；开始等待后，该条同步读仍能下发。对空管道挂起读发出取消请求后，读取者实际返回 Win32 995、零已收字节。另一对照中，读取者正常取得 `A`，随后发出的取消请求也返回 1168。因此只凭 1168 无法确定之后不会开始读取，也无法确定之前没有发生正常读取。 [Windows 实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_SYNCHRONOUS_PIPE_CANCEL_BOUNDARY.json) · [取消 API](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-cancelsynchronousio)

两个对照还分别核对了读取返回、线程退出及 EOF。读取已完成时线程仍存活，写端打开且可读字节为零。回收读取线程后，须关闭最后写端才观察到 Win32 109 和实际 EOF。真实诊断字节 `A` 与 995 中止事实分别保留。冻结 R62 已拒绝关闭含 pending ReadFile 的句柄，对 109 与其他失败也走分别分支。本轮并未给原源码新增取消接口。 [现有 pending 保护及读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:597)

正式尾部若采用取消，可使用下列准入顺序：记录停止，关闭新的读取下发；把已经获准但尚未提交的调用保持在待核槽；对实际持有的正确线程请求取消；从实际返回核对已收到的字节或明确 UNKNOWN；最后独立等待线程与具体进程、核验写端归属闭合、取得 EOF 与实际持久化回执。取消请求成功不替代任何确认；返回 1168 时禁止放弃仍未结清的下发槽。未取得足够权限、完成状态或时间证据时按原规则保持 UNKNOWN 并计入失败收尾。

若要从以上步骤证明严格时间，仍需要取消请求、读者实际返回、线程或进程退出、写端关闭和证据持久化的真实延迟上界。此次合成观测仅证明指定 Windows 和自有管道上的具体行为。正式准备、目标 Job 和全局 R8 证书维持各自独立状态。

### 有限等待也可能越过收尾截点

冻结 R62 的 `Meter.admit` 只检查下发时刻早于对应阶段截止。`cleanup` 对尚未确认退出的进程可随后调用 `WaitForSingleObject(..., 10)`，传入固定的 10 毫秒。设准入时距离本地收尾截点尚余 1 毫秒。即使没有永久挂起，只要这次已准入操作仍需超过 1 毫秒，实际返回便越过截止。后来看到截止并拒绝下一个操作，无法把已下发操作的返回提前。 [准入和固定等待](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:371) · [收尾调用](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1017)

在普通自有 Windows 进程上先固定这 1 毫秒余量，再执行三次有限等待，均实际返回 WAIT_TIMEOUT 且越过设定截点。额外对照用 QueryPerformanceCounter 计得三次实际等待约 **23.1、15.9、14.9 毫秒**。两个对照进程均在收到明确结束信号后退出 37。本机固定 CPython 的 `time.monotonic` 实现报告 `GetTickCount64`、粒度 15.625 毫秒，应用状态应记录实际时间基准。样本测得的延迟和对应粒度都不能充当全域最坏界。 [实测时间与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_FINITE_WAIT_DEADLINE_BOUNDARY.json)

一个可审计的完成上界须把外层真实时钟映射误差、检查到实际下发、API 完成、返回数据及回执的时间均进入同一账。若阶段剩余时间只有 (D-a)，独立证明成本 (epsilon+d_mathrm{下发}+d_mathrm{执行}+d_mathrm{收证}le D-a) 才允许依赖该操作在阶段内完成。即使把超时参数改成剩余时间，也仍须留足其余成本。按给定调度在外层 115 秒时才开始最终退出与持久化确认，所有串行余项合计至多 5 秒才能满足 120 秒。执行线程、最后写端、读者退出及独立持久化仍须分别回证。保守记录 UNKNOWN 不能算作完整收尾已在限内完成。

本轮证明的是冻结准入谓词不蕴涵完成时间，并在普通 Windows 上给出有限等待反例。正式 R62、Job 和真正外层资源限额尚未运行或批准。正式准备项仍待独立决定。

### 证据链复核与固定早拒绝的诊断留额

按本轮读入的活动来源锁、审批包、状态和静态证据逐项核验字节长度和 SHA。585 条引用匹配。其中一些对象被多个材料引用，统计单位为引用。另有三条按生命周期单列：上一版来源锁摘要只记录旧版本；两个路径字段指向实验已清理的同一个临时编译产物，其当时摘要和完整实验源码在已锁的原始观测中。历史保护表 3,128 项重新核验，3,123 项匹配，5 项维持已记缺失。正式准备路径及两个候选源文件仍未创建，正式运行数为零。 [来源锁和语义区分](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

对两份 7 字节见证的预期 `RESOURCE_LIMIT_NOT_APPROVED` 分支，按冻结 R62 中六个位置、两个平坦异常和固定的 `CC01_INPUT_EVIDENCE` 字段构造格式化诊断。本轮只将合成 traceback 交给固定 CPython 的原生异常格式器，未编译或运行 R62 业务代码。原路径的无列号指示输出为 **1,833 字节**，另一个普通对照带合成指示行为 1,901 字节。按六个真实源码行的最大已知字符宽度预留所有指示行，加 344 字节，原路径为 2,177 字节。若原 R62 字节内容直接放在已列候选准备位置，六次路径显示多出 372 字节，该预期分支的计算上界为 **2,549 字节**。 [原生格式化与字段证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json) · [CPython 原生 traceback](https://github.com/python/cpython/blob/v3.12.14/Python/traceback.c)

此数字只适用于同版解释器、已列路径和原源码行、成功取得七字节后按预期早拒绝、默认原生格式化且无额外诊断的轨迹。若一份 stderr 从管道送出、再原样存档并回读一次，则为该受限分支增加 R6 写入留额 5,098 字节、R7 单份存档 2,549 字节和 R2 读取留额 5,098 字节。正式派生版本须对实际路径、变更后的堆栈、整段错误及关闭重新计算。启动、输入读取或观察器失败的宽度与全局故障证书保持独立。

### R5 的角色限额、读回与工作集证据

冻结 R62 接受每个角色独立的 `working_set_bytes` 和 `commit_bytes`，但给 R/O/I 设置 `ProcessMemoryLimit` 时取所有角色提交额度的最大值。一个满足局部正整数条件的配置可给 P、H、L、W 分别配置 64、32、16、16 MiB，再给 Job 树 128 MiB。此时三个 Job 的单进程提交限额均为 64 MiB。H 的 48 MiB 属于用户配置希望拒绝的状态，却未超出这些 Job 的实际统一限额。这是对逐角色保证的源级反例，未尝试付诸正式 Job，也未声称该状态在完整 G2 轨迹已实测。 [设置源码](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:625)

R62 的 `verify_job` 只检查活动进程数和几项终止、breakaway 标志，未核对有效内存标志、两个内存限额或返回长度；该查询的成功不能直接认证这些内存字段。源码另保证 P 位于 R 外，所以 R/O/I 的设置无法替代对 P 本身的内存验收。Windows 文档将当前用到的两个 Job 限额定义为已提交虚拟内存的限制。R62 的工作集字段未参与这些调用，输出也标明 whole_RSS 为 NOT_MEASURED。 [读回和 P 排除](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:636) · [Job 内存语义](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information)

本机一个普通合成进程只读映射 16 MiB 文件并触及每页。工作集实测增加 **16,809,984 字节**，私有提交量增加 **32,768 字节**。独立观察者保持同一个进程句柄，确认退出码 37 后，成功读回当前工作集 32,768 字节、当前私有提交量 77,824 字节和工作集峰值 27,590,656 字节。这个峰值比进程退出前最后一次观测高 4,096 字节。当前值、已提交量和生命周期峰值须分别取证。此现象来自一次自有文件映射与同句柄复核，未设置任何 Job 内存限制。 [原始计数与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_R5_MAPPED_WORKING_SET.json) · [工作集计数字段](https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters_ex)

正式 R5 需维持三项独立判断：批准的大小能无损写入相应整数域，设置及已证角色归属可读回，实际工作集/提交和独立观察者的资源另有覆盖。持有同一进程句柄并在退出后收集峰值是本机已观察到的可用取证条件；峰值测量本身不提供事前约束。若合同采用逐角色峰值相加作为总驻留上界，须完整枚举角色和实际观察者，报告此量对共享页的计数口径。正式准备项及 R5 额度继续待决。

### R3 多句柄取得、登记与实际清理

冻结 R62 的 `Native.call` 先调用 Windows API，再执行 `capture`。取得句柄后，`adopt` 先写入登记表，随后检查额度。对 `CreatePipe` 和 `CreateProcessW`，同一次调用已返回两个原生句柄，代码再逐个登记。若现有 (L) 个句柄且余量不足两个，事后检查不能保证实际调用没有越过额度。正常路径的 R58 推导仍给出 P/H/L/W 登记峰值 9/9/9/0，这一反例的前提是已准入的较高占用或中间失败，不能推断正常情况下已经超限。 [获取与登记顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:550) · [正常路径计数](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/sources/RESOURCE_INTEGER_DERIVATION.json)

自有合成匿名管道实验实际取得两个 Windows 句柄。在登记第一个以后注入受控异常，按该登记表审视和关闭后，第一个已失效，未进表的第二个依然能由 GetHandleInformation 查询。独立的夹具收尾随后确认两个句柄均已关闭。冻结 R62 的清理主要沿 `native.owned` 查找资源，pending 记录没有这个未登记结果的句柄值。其 UNKNOWN 可以阻止误判完整清理，但不能自动接管遗漏的资源。这是局部故障反例，未加载源驱动或执行正式目标。 [原始调用结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_R3_MULTI_HANDLE_CAPTURE.json) · [清理遍历](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988)

对允许的接线，须在原生下发前预留该调用可能返回的全部句柄，包括未知返回的最坏数。记录已持有和待取得的配额，并保留固定可定位的所有原生结果槽。结果返回后，先确保所有非空结果均由其槽持续可见，再做逐个对象转换、身份检查或错误发射。若其中任一步失败，所有结果仍能独立接管、确认关闭，或保留 UNKNOWN。未知返回不得既取消预留又假定没有资源。逻辑上，只要每次下发都维持 `已证仍持有+待确认保留+本次最坏新增≤批准上限`，且仅在真实关闭/释放回证后退额度，便可把检查置于原生效果之前。

现有预 Writer 候选拟显式继承 5 个对象。按目前四条独立管道、一个原件读句柄、返回的进程和主线程两个句柄计，外层在 CreateProcessW 成功而尚未关闭传递端的瞬间至少新增 **11 个句柄**；同时计子进程的五个继承句柄，至少为 **16 个句柄条目**。这是候选顺序的局部下界，未计运行时、证据文件、观察副本、旧保留资源或失败清理。原先的登记峰值不能为外层提供自动额度。准备项和正式 CC02、Job、R3 实际预算均保持待验。

### R1 时钟与消息、R2 读取目录和关闭账

冻结 R62 对四个角色各自完整核对同一份 `origin.files`。设其中有 (K) 条。成功读取每条记录的路径至少四个成分，且每角色执行 (d+5) 次显式包装操作，因此四角色至少为 (36K) 次。这按条目计，重复列入同一个文件仍发生读取。再计已知种类和路径的 217 次、四条实际早期控制路径每角色至少九次共 144 次，以及 P 八项产物的 94 次固定操作，完整正常轨迹的联合下界为 **36K+455**。10,000 次上限由此要求 (Kle265)。即使文件极小，来源目录的 4,096 条形式检查也无法提供全链运行容量。 [来源路径与读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:76) · [联合配额](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:269)

在 R58 已列成功基础轨迹中，P 的 90 项固定原生记录、4 个入帧和 1 个停止见证至少各有三次写、flush、fsync。加入这 285 次，联合下界为 **36K+740**，要求 (Kle257)。此较强数字限于保留这些记录的基础轨迹，未计 cache、额外读、外部证据和失败。沿用该轨迹，P 首次 Meter 准入、至少 90 项原生调用的前后时钟、94 项固定 I/O 和 285 项见证 I/O，合计至少 **560 次显式时钟读取**。这同样只是必要下界，不取代完整计费或时限证明。 [已有 R58 原生计数与作用域](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/sources/RESOURCE_INTEGER_DERIVATION.json)

`Meter.take` 先加计数再检查，限额拒绝可能导致账面数值超过上限，却没有下发下一底层动作。队列账也独立：已获准的数据入队先收取消息额度，EOF 尝试不收取该消息额度。按固定的读线程数，P/H/L/W 各有至多 2/3/3/1 次额外 EOF 入队尝试。消息计数和队列操作不可互相替代；实际 EOF、溢出和退出仍须按对应证据判断。 [计次和读取者](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:361)

源码还显示两个关闭前缀。文件和原生句柄均可在调用各自包装器前留下 `close_attempted`；紧接的 I/O 或时钟守卫可在下发底层 close 前拒绝，后续清理又会跳过该已标记资源。这证明标记可表示关闭尝试的控制前缀，不能当作已经下发或已完成关闭的证据。即使保留 96 个 Native 额度，若所需时钟额度已满，第一次收尾仍可在下发前被拒绝。验收应分别记录预算占用、调度下发和真实返回。未证实的关闭继续按原 UNKNOWN 与拒绝补跑规则处理。 [文件关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:465) · [原生关闭与保留](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:559)

这些是冻结源码和已有计数下的必要条件。正式准备、逐角色事实上界、新的资源批准和实际 G2 运行仍独立核验。

### 子进程错误片段的转发与证据副本

从冻结 R62 取一条条件故障路径：W 的一段长度 (nle4096) 的 stderr 被 L 的未封帧读取口完整取得，其后 L 发出 `DESCENDANT_CHANNEL_FAILURE`，H 在收到该子端点帧时用 `RELAY` 转发，P 在 Barrier 完成前接到这条关系及序号均通过的帧。L 先从 `observation.raw_stderr_hex` 保留一份内容，又用 `original_wire_hex` 保留同一原字节，因而 (n) 使 L 的帧增加 (4n)。H 的 Hex 包裹 L 整条帧后增加 (8n)。P 写 Witness 时同时存外层帧 Hex 和已经解包的 L 记录，单条增加至少 (20n)。这些系数可由字段逐项复核。该路径需要实际成功发出和收到帧，调度或资源提前拒绝按另一失败前缀处理。 [子渠道转发](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:941) · [P 的接收与持久化顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1159)

对一个 4,096 字节块，按固定源码字段、现机 Python 版本和各整数的保守最窄形式计算，L 与 H 的帧体分别至少 **17,112 和 35,312 字节**。因此即使 L 已发出，32,768 字节帧额度也会阻断此故障分支的 H 转发。P 的单条 Witness 至少 **88,465 字节**，且 `P_RECEIVED_CHILD_FRAME` 按默认非最终写入，在 P 识别意外事件之前就经普通 Witness 扣保留后的额度检查。只加最终失败保留份额不能认证这一条；正常区域还须容纳此记录和它之前的全量前缀。 [非最终写入扣额](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447)

若保留完整的相关 (P) 失败证据，stdout.raw、IO 记账的 payload Hex、身份报告的解包记录以及 Witness 分别增加 (8n,16n,4n,20n)。四项累计增加 **48n**，也就是 4,096 字节故障段造成至少 **196,608 字节**的原文表示增量。把 W 的原始写入以及 L 和 H 两次发送计入，新增为 **61n**，对应 **249,856 字节**，数值尚不含其他独立故障、回执、文件提交和非增量上下文。显式程序额度与实际全局副本费用仍分别验收。 [四份表示的来源](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1237)

以上为静态字段推导与序列化复核。尚未认定正式 W 会在完整已批轨迹发出此块，未运行实际 G2；其他失败域、出入口成本及正式准备保持待验。

### 正常 14 帧的逐边容量与故障路径对照

沿冻结 R62 的预先规定正常轨迹记录全部 14 次发送。P 发 4 次，H 发 6 次，L 发 3 次，W 发 1 次。对每个发出事件分别计固定 JSON 字段、身份、原生记录前缀与 Relay 内容。P 收到的四条是 H 的 L 出生报告、H 转发的 W 出生报告、H 转发的两层 W 就绪报告以及 H 的 Barrier 确认。保留 R59 的原生记录宽度公式。若一项前缀最多 (k) 条，原生序号最多 (d) 位，在空数组骨架上最多再加 (k(284+d)+max(0,k-1)) 字节。每级 Relay 对内层整条帧计 `2×(4+内层帧体)` 个 Hex 字符，并计该层自己的一条 ResumeThread 记录。 [R62 的发送与转发](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:720) · [原生记录宽度](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/sources/NATIVE_RECORD_WIDTH_ARITHMETIC.json)

条件例按现机解释器的固定文本和路径、Win32 身份整数字段与三位原生序号计费。若 H 出生和 Barrier 各最多携带 64 条记录、L 出生最多 44 条、W 就绪最多 16 条，最大帧体上界为 **28,851 字节**，14 帧含头合计至多 **130,556 字节**，P 接收四条含头合计至多 **92,905 字节**。这是一组明确条件下的容量算式，所需前缀上限仍须验证，只比对正常基础轨迹的发送，不含失败、终止竞态和后续运行成本。 [逐边骨架与算术](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

同一条件例中，P 四条解包记录的紧凑内容至多 58,012 字节。仅计原始流、Witness、IO payload Hex 和身份记录中已定位的重复内容，可用 (5×92,905+2×58,012=580,549) 字节作为已列内容上界，键、其他记录、提交与所有外部副本另计。把这一数字与所有 14 次发送分别收费，不把发送对象与持久化副本混为一次费用。

32 KiB 帧额度在这组正常前缀条件下可覆盖 14 条帧，而先前的 4,096 字节 stderr 条件故障路径要求 H 帧体至少 35,312 字节。两项结论作用域不同，正常帧留额不能代替正式故障额度。真实前缀数、其他 B–H 生产者、完整故障域和资源批准均继续核验。本轮只推导和复核序列化，正式准备项与目标运行未推进。

### 正常基础轨迹的 R6 与 R7 联合留额

在冻结 R62 的已列正常轨迹上，按同版 CPython、字面固定映像路径、Windows 26200、32 位 PID、64 位创建时间和已列摘要宽度序列化。空原文 Hex 的 Source Lock 头部至多 **761 字节**，单份进程身份最多 **164 字节**。把上一轮四条具体接收帧的上界分别代入 Witness、原始流、IO Hex、身份报告及退出记录，保留旧账中的固定字段与原生记录上界。条件例取 (S=128,000)、(M=4,096)、P 的已返回 Native 记录至多 160 条、读与写记录分别至多 32 条和 4 条，且正式正常路径无额外 stderr、部分帧或清理错误。读、观察和消息的实际范围仍须证实。 [头部与八项产物计算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

该条件例的原文内联文件最多 256,761 字节。其余七项合计留额 868,867 字节，其中 Witness 预留 462,700 字节，含正常停止记录所需的 1,494 字节。用完整 A 侧规划包络 655,360 字节计入原件保管与候选额外副本后，**R7 共存留额总计 1,524,227 字节**，给其他外部产物留下 572,925 字节。此处的停止留额只覆盖已列正常停止记录，不能用于已知 stderr 故障分支或全异常域的批准。 [冻结八项键集与 A 侧门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1120)

正常 A 写入前，P 已花的 payload 均是已确认 Witness 前缀。把两者代入冻结的准入式，可消去这一个重复计量，P 所需留额为 `A 内联上界+其余产物留额+4×(声明帧上界+4)`。例中声明帧上界采用原接口允许的 65,536 字节，因此 P 须留 1,387,788 字节。另给 H/L/W 的正常发送分别留 94,814、26,774 和 5,337 字节，再为完整 (M) 的 CC02 独立写入留 264,192 字节，**R6 累计写入留额总计 1,778,905 字节**，给其他外部写入留下 318,247 字节。 [P 的预留式](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1129)

条件例按当前门可以同时安排正常的 R6 与 R7 份额。按同一组假设，P 四条实际发送的上界只为 3,631 字节，声明帧上界造成的额外准入留额为 258,529 字节。这个差额是准入容量，不是实测写量，也不能在同一旧合约内自动释放给其他用途。真正的外部来源、全量诊断、终止与失败的上界仍须分别放进两个余量。本轮未执行正式目标或以正常数值替代完整 G2 合同，准备项仍待决定。

### CC02 发布后的留存权限

在当前 NTFS 盘的自有临时夹具上复核同卷无覆盖发布。文件的 File ID 和原有显式 DACL 在移动前后相同。文件 DACL 未授予 DELETE 时，只要最终父目录仍授予 FILE_DELETE_CHILD，新的 DELETE 打开仍成功。移除该父目录的删除子项权限后，新的 DELETE 打开返回 Win32 5；该实验中父目录仍可用 GENERIC_WRITE 打开并成功同步。测试没有删除作为证据的已发布文件。 [同卷发布与父目录实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_NTFS_RETENTION_ACCESS_BOUNDARY.json) · [Windows 删除与移动权限](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-movefileexw)

确认了另一个独立窗口。文件 DACL 收紧后，新开的写句柄返回 Win32 5，但收紧前已经取得的写句柄仍成功写了一个合成字节。由此可知，观察新打开失败不能认证旧的写能力已经终止。R63 在确认封存前须验证旧写句柄和相关副本实际关闭，再核对发布名、父目录、保护根及命中的文件身份和原始内容。任何权限或所有权未结清时，不应生成正式 Commit。

已列的预 Writer 准备模板向实际目录所有者授予 FA，其他 AppContainer 读取范围经过独立验证。该模板适用于本轮提议的准备对象。正式留存还须验证保管、启动与留存的有效权限：归档对象上的写入、DELETE、WRITE_DAC/WRITE_OWNER，父目录上的 DELETE_CHILD，以及能换名或换对象的祖先权限。两个进程使用同样的有效令牌和权限时，职责名称本身不能形成 OS 隔离。若实际保管方需要同步目录，必须另外确认这份权限的范围与留存职责不冲突，不能由一次同步成功推出容器内所有路径均受限。 [准备和正式授权状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json) · [R64 留存规则](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md)

本次观察者保留对自有临时目录和文件的受控 WRITE_DAC 用于回收。它不代表正式普通保管方的留存权限。临时夹具已清理，未建立正式保护目录、实际 Grant 或目标运行；准备项维持待独立决定。

### 受限写入者、留存方与已发布文件的实测交接

在自有临时目录中用非提升 Windows 账号作夹具留存方，创建限定的 AppContainer 写入者。写入者只经显式名单取得限定暂存文件的写句柄及两个通信端。它尝试按路径写暂存文件和另一个私有文件均被拒绝，却能通过实际继承句柄写入全部七个合成原字节并同步。外层确认进程实际 SID 与创建时间，关闭自己的旧写句柄后才恢复子进程；其后看到写流关闭记录、退出码 37 和管道 EOF，回读暂存对象仍是原 File ID 与完整字节。这里的原文来自固定合成夹具，未执行真实的授权 Policy 选取或读取。 [实测与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_SCOPED_WRITER_PUBLICATION.json)

留存方在这个写入者已经退出后，才设置发布文件的受限 ACL，执行同卷无覆盖发布，并以留存方的有效目录权限同步两处父目录。最终名仍对应原 File ID 和七个字节。当初写入者的真实令牌保留下来用于有效权复核。复核可读发布原件，私有暂存仍不可读，文件和祖先的 **38 项修改权限**均被拒绝。没有将路径改名或新进程名称当作权限消失。 [权限核验与原件记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_SCOPED_WRITER_PUBLICATION.json)

该合成结果验证了当前机器上无需提升即可分开三件事：给普通受限进程一次具体的暂存写能力，由独立有效权限的留存者完成最后发布及目录同步，再使受限令牌在封存后只能读取。正式 CC02 仍须以独立授权绑定实际历史原件、实际 P、保护根、所有存活写端、无重放 Commit 和运行资源；仅本次受控名单的闭合不能覆盖未知外部副本、其他账户或更强崩溃。运行包、profile、临时文件及本次句柄全部回收。正式准备授权继续根据已列范围作决定。

### 两份七字节见证的合成回读链

重新核验 R59 已冻结的两份原始研究文件，精确保留其内容，再各自建立临时种子和独占暂存对象。原历史对象、种子和暂存 File ID 分开记录。对每一份，实际 AppContainer 写入者获得只读种子句柄与限定暂存写句柄。外层在挂起状态用实际进程句柄复制观察两个对象的身份，关闭自身负责的写及观察副本后才恢复进程。写入者从指定种子读原文，经限定句柄写入、同步和关闭，外层确认退出码 37 和 EOF 后回读完整暂存。 [两份实际轨迹](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_TWO_FIXTURES_COMPOSED_HANDOFF.json)

同一暂存 File ID 经留存方同卷无覆盖发布并同步源、目标目录后仍保持。另一实际 AppContainer SID 的读取者只有特定发布对象的通过验证的只读句柄，无法按路径直接取得夹具数据。两份均在核对同一进程已持有句柄、File ID、原字节和摘要后才准予解析，由独立外层确认退出与 EOF。读回的两条分别为 `7b227a223a307d` 与 `7b227a223a317d`，与各自历史原件一致。两条链的字节和对象对应不混用。

本合成执行实际组合了已单独验证的种子交接、受限暂存、完整发布、终止和解析前读取。每份的写入者取得的明确文件内容为写前读 7 字节、暂存写 7 字节，独立读取者从发布对象再读 7 字节。实际父侧来源校验、额外回读、输出和设置须分别计入资源，该局部数量不能作为正式完整 R2/R6 上界。同卷发布保留的是暂存实体的 File ID，复制过程的证据依赖原字节与两端的独立身份关系。

四个受限进程运行合成脚本，没有调用冻结 R62、建立正式 Grant、执行实际 CC02 消费或提交、访问 Approval 正文或运行 Job。两组临时角色、目录、文件和所持句柄均已清理。由此获得的是两份具体内容的合成组合证据；正式预 Writer 恢复仍须在获准对象和运行套件内取得。当前准备项未决定，正式路径仍保持未创建。

### 交接帧的原字节和类型验收

把固定三帧的 JSONL 字段作为合成输入，在已锁 CPython 上核对默认解码、字典比较和确定性重编码。下列五个样本都低于其各自帧体上限。包含两个 pid 同名字段的启动体为 817 字节，解码结果与有效字段字典比较相等，规范字节却不匹配。删除许可体末尾换行后，246 字节的帧仍得到同一字典。读回体把整数长度 7 改作浮点 7.0，477 字节仍是该对象的规范字节，且 Python 字典比较返回相等。另有超出 DWORD 的整数在规范编码后仍能落进启动帧额度；Infinity 由默认解码得到浮点，但 `allow_nan=False` 的规范编码拒绝。参数和进程值都是合成样本，未向实际接线发送。 [等价与非等价样本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json) · [现有 R62 的规范发帧](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:71)

候选早拒绝接线应先核验四字节头声明的长度，然后按既定未缓冲边界和 EOF 规则取得整条帧。对帧体验证精确字段集、枚举、ASCII 十六进制宽度、整数的精确类型和值域，再检查规范重编码的全部字节与接收帧体一致。规范体没有重复键。精确字节比较因此排除默认解码合并的重复键及其他重写形式；精确类型又排除 7.0 和 7 的比较等价。在这个已证字段域内，原来的 837/503/247 字节帧体界仍成立。

`read_frame_sha256` 的域定为实际验证的四字节小端长度头加完整 canonical body，含原版末尾 LF。实算全帧与只哈希帧体的结果不同。许可还须匹配当前 Attempt、独立启动回执、真实端点和预期角色；摘要和值匹配不签发 Grant。保持原样失败前缀及真实传输记录，非法帧、对象错配、EOF 或消费不明均留在原拒绝或 UNKNOWN 规则内。该条件只审定早拒绝新接口，保持原 R62 其他路径和实际 Approval 读门的既有批准边界。

本轮未创建候选源码或正式目录。正式准备项仍待决定。

### CC02 准备范围的只读预检

在锁定的 Python 中完成一次只读检查，退出码为 0。186 个不同源文件通过同句柄读取核对了路径、卷、File ID、长度和 SHA-256。目标清单含 187 个文件、13 个目录，按每对象一项共 200 项保护 DACL，最长路径 134 个 UTF-16 代码单元。准备阶段已列内容上限为写入 10,306,973 字节、读取 20,614,308 字节，读上限计入 373 字节哨兵预留。 [清单与复核依据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_INVENTORY.json)

现有父目录由当前普通账户持有，该账户实际取得 FILE_ADD_SUBDIRECTORY 请求所需访问权。父目录仍继承 Authenticated Users 的读写相关 ACE。取得创建权只支持物化准备，正式隔离需在实际对象上核对 DACL、身份和 Worker 有效权限；若要求从创建起隔离，须在写入任何内容前确认新对象权限。

准备决定仍为 UNDECIDED。此次未创建准备对象，未改 ACL、项目源码和历史证据，也未启动任何正式运行。

### R2 文件读取计数与管道读取留额

冻结 R62 的文件内容经过 read_input，由 INPUT["bytes"] 和各角色 read_bytes 计数。管道从 Native.bytes_read 进入 Native.call，收取 Native 调用次数，成功返回数量进入 io_results。该路径没有扣减 read_bytes。因此即使文件读取余量已用完，只要独立的 Native 条件仍成立，程序仍可下发管道读取。全局证书若覆盖文件和管道两类读取，须为管道另列留额并纳入总和。仅要求冻结源码中的文件读取门时，照原单位解释其计数。 [文件计数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130) · [管道计数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658)

设 F 为帧体上限，O、E 为 stdout.raw、stderr.raw 的捕获上限。读取四字节头和读取不超过 F 的帧体，每次调用最多请求 max(4,F) 字节。非帧读取每次请求 4,096 字节。每个读线程在下一次请求前都必须将上一份正字节结果纳入捕获，或因拒绝、异常或终止停止。锁内捕获保证每角色的累计已捕获字节受 O、E 限制。每个线程至多另有一笔未纳入捕获的最后请求，按它的请求上限留额，涵盖截断、拒绝及捕获前的失败。该留额可覆盖返回字节数未知的尾部。 [捕获和读线程](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:710) · [ReadFile 请求参数](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile)

| 角色 | 帧读线程 | 非帧读线程 | 管道内容上界 |
|---|---|---|---|
| P | 1 | 1 | O + E + max(4,F) + 4,096 |
| H_s | 2 | 1 | O + E + 2max(4,F) + 4,096 |
| L_s | 2 | 1 | O + E + 2max(4,F) + 4,096 |
| W_s | 1 | 0 | O + max(4,F) |

读端来自冻结角色分支。四角色共享同一参数时，合计 **4O + 3E + 6max(4,F) + 12,288**。代入既有条件配置 O=92,905、E=1、F=65,536，上界为 **777,127 字节**。若同一 32 MiB 包络同时覆盖文件与管道，按该管道留额在计入其他读项前剩 **32,777,305 字节**。既有正常 14 帧的较紧条件界分别为 P 92,905、H_s 29,366、L_s 7,246、W_s 1,039，合计 **130,556 字节**，不含失败帧、额外 stderr 和退出收尾。 [子角色读端](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:893) · [P 读端](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1156) · [已有正常帧数据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

该上界核算冻结读线程交付到用户缓冲区的内容。内核隐式 I/O、外部采集、CC02 及文件回读另计。收到 EOF、未读尾部核对、故障证据保真和 R8 截止仍需独立证据。本轮为纸面证明和独立算术复核。正式准备、项目源码和目标试验没有变更。

### Job 终止动作、确认状态与收尾留额

冻结 R62 对同一 Native 对象内的同一有效 Job 句柄，在锁内只登记一次停止请求。第一个调用者登记后解锁，才可能下发 TerminateJobObject。后续调用者取得同一记录，无需再次下发，也无完成等待。因此，在冻结作用域和句柄有效期内，同一角色对该 Job 至多下发一次终止调用。TERMINATION_REQUESTED 表示程序已记录动作意图。 [停止登记和调用](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:685)

以下两个条件前缀的停止布尔字段同为 true、false。第一种在停止登记后，clock 入场检查拒绝，Native 尚未下发。第二种通过入场，且 Windows API 返回成功。源码将结果写入 pending 中的记录，随后返回时的计数因下一单位 clock 额度不足而拒绝，本地确认仍为 false。另一处确认窗口位于 Native.log 登记返回后、P 侧 Witness 成功前。三种前缀各有对应的记录，布尔字段只反映本地确认阶段。 [原生调用与回证顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560) · [Witness 发布](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447)

P 的 watchdog 与主收尾可先后读取同一可变停止记录。主收尾复制返回标记后，若停止线程恰好在下一次检查前完成，则快照仍可含 false，而后续检查已见 true。watchdog 发起停止前已登记逾期或故障，所以这条前缀不能达到本地成功。早期 UNKNOWN 与后续回证应分别保留其发生顺序。正式验收分别核对同一 Job 的实际调用返回、相关进程实际退出、Job 归属与空集查询、管道收尾和最终发布。P 的收据将自身退出留给外部观察者。 [快照与检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1000) · [watchdog](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1067) · [本地收据](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1231)

#### P 主线程的成功收尾前缀

一次 P 的成功停止包装调用至少需 1 次 Native 额度、5 次 clock、3 次显式 I/O 和该条 Witness 的 b 字节 payload 与产物空间。5 次时钟分别来自下发前、返回后和 Witness 写入、flush、fsync 的各自准入。还需 Witness 前缀无未知写入、实际宽度满足余量、各次操作通过阶段门。子角色的无 Witness 包装在此调用上占 1 次 Native、2 次 clock。并行线程的费用独立预留。 [I/O 包装](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:107) · [Witness 追加](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447)

在 P 主线程发起唯一停止、已保留三名子进程句柄、有两个读线程和一个 watchdog 的成功收尾中，设 h 为此阶段成功包装的 CloseHandle 数，u 为最终观察到退出前返回 WAIT_TIMEOUT 的零时长退出检查次数。每次未观察到退出还跟一次固定 10ms Wait。Job 最终查询用两次 Native，每名子进程的正式退出观测用一次零时长 Wait 和一次退出码查询。所以 N = 9 + h + 2u 次 Native。到 cleanup 返回，主线程独立需要 5N+6+u 次 clock、3N 次显式 I/O 和 3+u 次 polls，以及各条原生 Witness 的字节和。附加时钟来自三名子进程每次轮询的准入、两个读线程 join 的余量计算和一次 watchdog join 的余量计算。随后 P_STOP_AND_EXIT 和 Witness close 合计再需 4 次 clock、4 次 I/O，并计最终记录字节。 [退出观测及收尾](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:976) · [读线程 join](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:796) · [收尾记录与关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1235)

这是固定正常收尾前缀的分量费用。并发读线程和 watchdog、失败诊断、后续六个产物及外层观察仍需计费。完整证书还须证明在实际时限内退出和发布。本轮依据为冻结源码和纸面推导。

### 正式产物的发布归属与外层回读计费

冻结 R62 先排除已经存在的两级输出目录，再按普通 mkdir 创建它们，以排他模式建立八个产物。当前两级目录均不存在。直接承载它们的既有研究目录继承可传播给子项的 Authenticated Users 读写相关 ACE。AS-IS 创建路径没有为这些新对象明确设置独立的保护 DACL。这里只读观察父目录描述符，尚无新对象或具体非信任令牌的实际访问测试。若当前威胁模型允许具有相应有效权的非信任方，则排他创建只解决创建冲突，无法提供创建之后的独占写入证明。 [产物创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:406) · [本机描述符与范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

内置收据的 protocols_before_receipt 记录六个先前写入产物的请求、返回长度和确认状态。Witness 通过单独的已确认前缀长度引用。收据本身的写入、同步、关闭以及 P 退出发生在构建收据之后。从独立可信的正常返回链可取得更强的证据。前提是实际 P 已通过进程身份和加载来源绑定，并有证据确认其确经冻结入口正常返回 0。若该前提成立，源码次序推出写入收据的包装已完成完整写、flush、fsync 和检查实际关闭，主入口也未留下已捕获错误。单个原生退出码需要独立核对来源和退出原因。 [单项写入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:427) · [收据与返回](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1254) · [入口错误收口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1325)

产物归属还需记录从创建到回读的保护。允许未受信写入时，长度相同的两个产物版本可对应相同的内部收据长度和同样的 P 正常退出。外部查阅后算得的摘要只绑定读取时见到的版本，无法从这些事实确定哪一版由 P 写出。将事后的 DACL 或当前 File ID 当作早期写入隔离也会遗漏此前已存在的写句柄。正式验收可用从创建即生效的保护与同一文件对象持续绑定补齐，再对八个名称逐一回读。此前实验已验证收紧 DACL 后旧写句柄的能力需要独立终结。 [NTFS 留存边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_NTFS_RETENTION_ACCESS_BOUNDARY.json)

在持续保护、实际身份均已核验的条件下，外层对每项产物一次有界读取，可边核对原字节边记录文件身份、长度和摘要。读取前文件长度 b 需通过 b≤cap，按 b+1 请求并要求完整 b 字节及有效终边界。短读、长度或身份变化按 UNKNOWN，费用保守留给该次完整请求。证明的八项内容读取上界为八项 cap 之和加八个哨兵字节。这一读法无需将八项内容再写一份，外层索引的写入、同步、发布以及对其独立核对的成本另计。路径和 ACL 查询、文件句柄、实际读写时间也另计。

代入已有条件配置，八项 cap 合计 1,125,628 字节，加哨兵为 **1,125,636 字节**。若仍按上一轮的全四角色管道上界 777,127 字节，并把这两项计入同一 32 MiB 包络，则文件来源、CC02 和其他读取在继续扣费前共余 **31,651,669 字节**。该资源例沿用正常配置，尚未覆盖完整失败域。正常返回的证明只确认此运行的程序级写入协议，进一步的介质故障和断电持久性按独立故障模型验收。 [八项条件容量与来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

决定性场景检查是冻结输出对象从创建到回读的有效写入主体，并绑定 ROOT 实际观察的退出行为和发布。当前保留纸面证明和目标父目录只读观测，正式输出、目标运行和外层证书仍无实测。

### 启动证书与运行产物的依赖次序

冻结 R62 的 P 在进入 controller 前已完成 admit，并在此期间逐条完整读取 origin.files。SOURCE_AND_PLATFORM_LOCK.json 需要等到 controller 创建两级输出目录、选取 nonce 并写入后才存在，随后才创建首个子进程。将该文件加入当前运行的事前 origin.files，在规范的新鲜输出场景必遇到 MISSING_PATH。若输出已预建且保持到 controller，则违反 RUN_ALREADY_CLAIMED。两种情况合起来排除了直接把运行原件和事前完整文件 pin 放进同一份冻结目录的编译路线。日后从独立的运行回证中核验该对象仍可行。 [事前查读](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:237) · [新鲜输出门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:408) · [写入和首个子进程](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1145)

还有一类顺序约束来自摘要。Policy 固定 runtime_certificate 与 capacity_certificate 的完整 SHA-256，Approval 再固定 Policy 原文 SHA-256。若往其中的 runtime_certificate 或其事前文件清单塞入同一 Policy、Approval 或 runtime_certificate 自身的完整摘要，便会产生先后依赖环。按先完成各对象字节、再为引用对象取摘要的普通签发顺序，环内不存在可先完成的对象。这排除的是该签发顺序。没有断言 SHA-256 方程的固定点在数学上不存在。 [精确 pin](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:154) · [Approval 与 Policy](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:214) · [证书来源及配额绑定](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:237)

可行的签发和取证顺序在纸面上如下。先确定独立前置配额、冻结源码和候选程序来源，生成来源与容量证明。Policy 固定两份证书，Approval 固定 Policy 原文。预启动批准和确切启动参数绑定这条记录链，并保持 P 的原 Approval 读取门。随后，P 写出绑定 nonce 的运行锁，子进程经原有阶段读取该锁并核对继承通道。最后，由独立观察者为同一 Attempt 补齐实际进程、加载对象、文件及管道事实。当前子进程仅核对锁中的 Policy 摘要、run_id 和后续已绑定消息，实际文件发布归属仍依赖上一轮确定的连续保护证据。事前证书表述可执行约束与资格，实际加载、退出和收尾回证进入该 Attempt 的后验记录。将已经创建的运行对象绑定到本次历史证据，可在链尾引用上游摘要，无需回写 Policy。 [子进程参数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:826) · [子进程读锁及通道核对](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:884)

#### R2 合并计费

设该运行锁字节数为 b。冻结成功路径中，恰有三名子进程为引导各读一次该文件。原 10S+3C 的 6S+3C 正是这三次已返回内容。若按请求额含哨兵留额，则为 3(b+1)，在完整 CC01 的 C≤4,096、S≤128,000 下至多 780,291 字节。在先前的正常条件例中，锁文件配置 cap 为 256,761 字节，此项至多 770,286 字节。两项分别用于各自条件，合并总账只扣一次。 [内联大小守卫](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1105) · [子进程读锁](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:889)

继续按该正常例和已有共享一次来源读取的候选算式合账。32 MiB 在扣除管道与外层八项回读留额后余 31,651,669 字节。再扣选定来源 22,794,895、冻结固定文件 853,844、四角色 Policy 与 Approval 512,000、子进程读锁 770,286，以及独立 CC02 完整域预留 400,384 字节。结果为 **4T+U≤6,320,260 字节**。T 是每角色两份证书的合计请求留额。U 计上述未计来源、其他哨兵、独立观察、退出及特殊失败读取。若仅作 U=0 的算术对照，T 至多 1,580,065 字节。冻结 R62 目前仍逐角色复读 origin.files，这组数值以已有的一次共享候选路线及所列容量条件成立为前提。 [来源与容量基数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json) · [此前外层计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:415)

正式 G4 核查需要完整来源和实际启动证据。当前结果关闭了将未来产物扁平并入启动清单的路线，并确定了证书构造与保留运行证据所需的先后关系。无目标正式执行。

### Approval 读取前缀与拒绝证据的容量边界

冻结 R62 先按原阶段条件读取 Policy，获得角色的 bootstrap 额度，核对执行声明与 Approval 参数。随后读取 Approval 正文并完成读句柄关闭，才检查两份原文字节和不超过 128,000。Approval 完整摘要和 JSON 内容的核对还在长度检查之后。这里的 128,000 界适用于通过该检查的原文对。拒绝路径的读取费用由读取前的守卫和实际请求决定。 [Approval 入场及原文读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:199)

设已经稳定读回的 Policy 原文长 p，已从 Policy 得到的本角色 bootstrap 读字节上限经冻结守卫截为 B=min(33,554,432,角色声明额)。假设 Approval 的原阶段门已通过，调用次数等另行满足。此时读函数的文件长度检查接受 a≤min(2,097,152,B−p) 的普通稳定 Approval 文件。单次请求为 min(a+1,B−p)，可达 2,097,153 字节，含一个哨兵。稳定文件返回 a 字节，长度或对象变化另按原读函数报错。不同路径不共用成功分支的 128,000 留额。 [读前元数据、请求和归账](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130)

因此，只要阶段条件和 B 允许，a=2,097,152 的合成稳定文件也可在纸面路径内完整返回。任意 p>0 且已通过前置的 Policy 配它，都会在随后拒绝 CC01 输入域时留下 Policy 和 Approval 均为 RAW_CAPTURED、archive_reference_status 为 UNAVAILABLE、recovery 为 EVIDENCE_INCOMPLETE 的内存诊断事实。此处尚未通过 Approval 摘要检查，P Writer 尚未创建，诊断能否完整输出还须另证。按 p≤128,000 的上限，两份文件在该前缀的稳定返回合计至多 2,225,152 字节。以上是现有源码允许的条件路径，本轮未生成或读取这样的 Approval 文件。 [原文域拒绝次序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:210) · [预 Writer 诊断](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1295)

#### 对正式证书的责任

若证书同时要求任何这样的拒绝都新增一份完整 Approval 原件，且该副本与非空元数据同计 2 MiB，则 a=2,097,152 已耗尽全部空间。此成员无法满足两项要求。R63/R64 的局部证书仍按合格原文域及实际阶段许可成立，不能外推到这一纸面域外前缀。原证据保真条件以及实际失败和缺失分类继续适用。 [R63 恢复合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json) · [R64 阶段权限](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md)

因此，正式方案须证明读前已绑定受信任的对象和额度，或将仍能到达的域外读取独立计费并按实际状态报告恢复。对于受保护合格域，原 Approval 门通过后，再验证独立权限与同一打开对象的身份、预期长度及剩余 p 的预算，才允许正文读取。稳定对象的内容限为 128,000−p，若使用哨兵须另留至多一字节请求额。读后继续绑定完整原文及摘要。早期 Policy 拒绝维持 Approval 为 UNREAD。涉及超域时采用哪种捕获语义，应由正式对象、保护权限与既有证据合同共同确定。此处只审定接口所需的条件和计费界。

### 共享来源验证的句柄与复读取舍

沿用三个来源通道。实际加载、缓存和普通读应绑定到同一 Attempt 的真实端点。一次检测过的内容要供下一角色使用，仍须证明这段时间的同一文件内容受保护，并把下一次打开或加载绑定到该版本。既有 NTFS 实测表明留置共享读句柄可约束同一对象上的写打开，但不能保护所有名称。已存在的写句柄、可写映射及别名须独立处理。以下只核算以连续留置为版本证据、没有其他可信版本证明的路线。 [文件共享实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FILE_SHARE_GUARD.json) · [实际读对象证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_JOINED_ATTEMPT_ORIGINS.json)

设四个顺序验证点每次均需要 K 个已列对象的完整内容，第一次验证的文件字节和为 W。名次按各对象的字节数从大到小排列。每个验证点之间最多持续留置 H 个对象，波次内短期开启、加载和其他监督句柄另计。若某文件跨一个间隔没有留置证据，下次需要重新取得其完整内容，并在当次重新核对实际使用对象。一个间隔最多节约前 H 大对象的字节和 W_H。三个间隔合计下界为 **W+3(W−W_H)**。选择前 H 大对象贯穿三个间隔，并在各点重新读取其余对象，即可达到所列内容成本。因而公式给出这个受限模型的最优值。若存在等价的外部完整性证据，可以在相应间隔另行证明复用。达到内容公式仍以文件可用、各波次内保护和实际使用身份核定为条件。

更一般的已知使用清单可以把同一对象相邻两次验证之间映射为一个区间，每个区间的收益为省去一次该对象的完整读取。每个对象的验证序列在断开的间隔之后重新记一次完整读取。选择区间的目标是使重叠数至多 H 且省下的字节最多。可用标准最小费用流作基线。沿时间顺序的空闲边容量 H、费用 0，每个可持续区间添加从起点到终点的容量 1 边，费用为其负字节数，从时间线首端到末端送 H 单位流。整数流对应 H 条留置时间线，流和区间选择的费用一致。实际事件时间、其他保护手段和 R3 峰值超出此模型的部分独立计费。本轮未实现求解器。

#### 已有样本的条件预算

从已锁样本取 17 个入口映像及 57 个尚未包含在 Native 映像集中的模块关联文件，按路径去重为 74 项，总计 22,794,895 字节。计算假设它们在本次正式规划中对应 74 个需要分别验证的实际文件内容。该样本的 OS 映像、实际加载路径与完整来源仍要逐对象合证。 [样本输入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_RUNTIME_PROJECTION.json)

按上一轮共享一次读取候选账 4T+U≤6,320,260，以三次重复读取的最小费用扣除能用于证书及其余读取的空间。表内 I/O 只按冻结路径包装的已列次数计算。

| 跨验证点留置 H | 相对一次读的最少额外内容字节 | 该留置选择下额外显式 I/O | 剩余字节 |
|---|---|---|---|
| 8 | 11,920,677 | 2,928 | −5,600,417 |
| 10 | 7,623,957 | 2,874 | −1,303,697 |
| 11 | 5,975,781 | 2,847 | 344,479 |
| 17 | 3,880,503 | 2,601 | 2,439,757 |
| 32 | 1,464,627 | 1,935 | 4,855,633 |
| 74 | 0 | 0 | 6,320,260 |

在这组四波次、同一 74 项且其余计费沿用旧留额的候选模型内，即使先忽略证书和其他未计费用，至少需 **11 个跨点留置槽** 才有非负余量。若仅留置 11 个，四角色证书和其他费用合计最多 344,479 字节。32 是一个条件算例，冻结 Native 句柄额度还覆盖同一角色原有资源，外层留置槽、短时打开、事件句柄和全进程资源仍需单列。所列 I/O 是按字节最优选择计算的费用，其他目标权重可能给出不同选择。 [先前合并留额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:429) · [冻结来源读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:250)

这组结果给出了共享路线可核验的保留数量和条件式。决定性验收是先取得四角色真正需要连续验证的文件和间隔，再核对允许留置的实际槽、有效权及 R2 其余费用。正式来源闭包、运行和容量批准仍开放。

### R3 同时持有量与 G4 留置分配

沿冻结 R62 的成功出生及 Barrier 前缀，R58 已证的 9/9/9/0 是四角色各自 Native.owned 登记峰值。原代码为 P 另开八个 FileIO 产物句柄，SOURCE_AND_PLATFORM_LOCK 在首次创建 Job 前已成功关闭，后续保留七个流。三个合成子角色各继承三个标准流，源码将其交给 CRT 负责。Native.owned 的大小检查独立于这两类句柄。以下按可核 OS 句柄条目计，管道两个端点及进程间继承的副本分别收费。 [P 产物开放](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:394) · [Job 前的写入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1145) · [R58 登记上界](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r58/sources/RESOURCE_INTEGER_DERIVATION.json)

| 关键前缀 | P/H/L/W 的登记量 | P 产物流 | 子进程标准流 | 合计 |
|---|---|---|---|---|
| P 创建 H，已捕获返回句柄，尚未关闭传递端 | 9 / 0 / 0 / 0 | 7 | 3 | 19 |
| H 创建 L，已捕获返回句柄，尚未关闭传递端 | 5 / 9 / 0 / 0 | 7 | 6 | 27 |
| P 已取得 O 查询句柄，L 仍挂起 | 7 / 6 / 0 / 0 | 7 | 6 | 26 |
| L 创建 W，已捕获返回句柄，尚未关闭传递端 | 7 / 5 / 9 / 0 | 7 | 9 | **37** |
| P 同时取得 I/O 查询句柄，W 仍挂起 | 9 / 5 / 6 / 0 | 7 | 9 | 36 |
| I/O 查询副本及 W 主线程句柄已经关闭，W 就绪 | 7 / 5 / 5 / 0 | 7 | 9 | 33 |

每次创建成功后的父角色暂时持有一个 Job、六个管道端和两个进程/线程返回句柄，合计九个。关闭三个传递端后剩六个，恢复并关闭返回的主线程句柄再减一。P 在向 H 发允许恢复 L 的消息前，已另取 L 进程及 O 查询句柄。接到 W 出生报告后，才取得 W 进程及 I 查询句柄。获得这些观察项依赖的消息位于已列关闭之后。用这一顺序可排除把不同角色的创建峰值简单叠加。最重可核前缀是 L 创建 W 的瞬间，三类条目同时达到 37。该表覆盖成功出生和正常协议链的指定类别，实际 CRT 隐式对象、P 自己的标准流、线程运行时句柄、观察器和失败中未登记的返回均另计。 [创建、继承、关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [恢复与 Bootstrap](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:852) · [P 查询前缀](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172)

#### 和上一轮 11 个跨点留置槽合账

如果对 74 项条件样本采用同一组 H 个受保护句柄跨越全部四个验证点，那么，这组留置与上述出生前缀同时存在。最少 H=11 的候选，已列最重前缀至少 37+11=**48** 个条目。这是四角色及保护持有者合计的下界。若改用各间隔不同的选择，应按实际的跨点重叠重算。若持有者采用等价的非句柄版本保证，本下界的附加 H 项不适用。 [共享验证的预算模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:459)

P 在创建 H 及确认 W 观察身份的峰值前缀，有 9 个登记条目和 7 个产物流，共 16 个。若规划另对 P 的全部实际条目设 32 上限，且由 P 持有 11 个跨点槽，则该前缀已承担 27 个，至多还剩 **5** 个给其余条目。一般必要条件为 16+H+q≤B_P，其中 q 则是当时其他实际并存项，B_P 是 P 全部实际条目的候选上限。R62 的 9 至 32 配置只在 Native.owned 上检查，当前没有已批准的 P 全量上限。改由外部持有时，H 按实际交接计入外部账，并与外部观察和持有资源合计。正式方案须明确选择持有者、可核存活时间和全部并发峰值。 [登记门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:550)

以上为循环前缀的源码与整数核算。R3 全量、受保护来源及正式行为仍待验收。

### Windows 创建子进程的命令行和环境宽度

冻结 R62 用固定 Python 路径作 lpApplicationName，并以 CPython 的 list2cmdline 构造完整 Unicode 命令，经可写缓冲区传给 CreateProcessW。Microsoft 规定这条命令的最大长度为 32,767 个 WCHAR，包含末尾 NUL。该界是整个命令的上限。文件路径是否可打开还受单项路径、实际进程和平台配置约束。 [创建代码](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:826) · [CreateProcessW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw) · [Windows 路径长度](https://learn.microsoft.com/en-us/windows/win32/fileio/maximum-file-path-limitation)

子进程传入已经规范化的两条 .json 路径。原路径守卫拒绝内嵌双引号和控制字符，规范路径以 .json 结束。对这类参数，只有含普通空格时才需要一对外层双引号。反斜杠不会在路径末尾增加额外转义。计数须按 UTF-16 代码单元，补充平面字符占两个单元。冻结 Python、驱动、固定标志、三字角色、经准入的 64 字符十六进制摘要、三只最多 20 位十进制的正 HANDLE 数值、分隔符和末尾 NUL 合计至多 406 单元。因此设两条路径的 UTF-16 长度为 p、a，含空格的路径条数为 s，三种子角色的保守命令宽度为 **406+p+a+2s**。允许的两路径及引号合计不超过 **32,361** 单元。启用长路径后仍需遵守这个合计上限。 [路径守卫和参数回填](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:76) · [Microsoft CRT 参数规则](https://learn.microsoft.com/en-us/cpp/c-language/parsing-c-command-line-arguments?view=msvc-170)

若正式合成 Policy 与 Approval 最终使用各至多 259 个代码单元的普通绝对路径，则最坏子命令长为 **928** 个单元，含终止符，宽字符缓冲区为 1,856 字节。沿同一选定直接启动模板，P 无三个继承 HANDLE 参数，角色为 P，固定部分为 294 单元，故两条普通路径下至多 816 单元。P 的数值仅用于相应模板，正式 actual_argv 仍为空。只读检查观察到本机 LongPathsEnabled=0、D 盘为 NTFS。这些事实未替代正式路径的实际打开、身份、权限及启动者核验。 [两类入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1264)

在锁定的 CPython 3.12 上，分别用普通路径、含空格路径和含补充平面字符路径只核对内存中的序列化与宽字符缓冲。含 NUL 的观测分别为 428、450、430 个单元，逐字节和上述公式一致。冻结环境块的两项变量和双 NUL 分隔共 41 单元，create_unicode_buffer 实际分配 42 单元，第三个 NUL 位于环境块停止符之后。冻结 0x400 标志明确传 Unicode 环境。该检查确认字符串构造和已列缓冲字节量，未调用目标驱动或进程创建 API。Python 对象的其余内存、实际加载及退出照原合同另证。 [本机字符串来源与复核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

正式单次启动批准应固定两条实际路径的身份和逐字符 argv。现有普通路径条件足以关闭命令总宽度这一项，只读结果不签发任何运行。

### 启动宿主的外层 Job 与容量前提

用锁定解释器运行一个只读诊断。IsProcessInJob 对当前诊断进程和空 Job 句柄返回成功，确认它属于某个 Job。随后 QueryInformationJobObject 的空句柄查询都成功，返回 144、48、4 字节。按 Windows 接口语义，在嵌套时这些仅描述当前最内层 Job。该 Job 的标志是 0x2800，活动进程上限未启用，UI 限制为零，观察当时有三个活动进程。瞬时计数没有标明这三个进程的身份，也不代表将来的其他占用。只读诊断未创建或设置 Job，未读取其他进程信息。 [读 Job 归属](https://learn.microsoft.com/en-us/windows/win32/api/jobapi/nf-jobapi-isprocessinjob) · [读当前 Job](https://learn.microsoft.com/en-us/windows/win32/api/jobapi2/nf-jobapi2-queryinformationjobobject) · [原始字段](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

冻结 R62 验证 P 在自己新建的 R 之外。这个检查只针对持有的 R 句柄，因而可与 P 属于启动宿主的外层 Job 同时成立。H 与 L 的出生使用 Job 列表，W 在挂起出生后的分支取得 I 的显式归属。冻结的创建标志不请求 breakaway。Windows 在嵌套条件下会考虑父链继承、Job 的实际限制和归属。这次诊断只为当前普通启动路径取得外层环境的确证。正式的 AppContainer、可信启动器或另一宿主仍要按自己的实际令牌和整条 Job 链核对。 [冻结创建路径](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [P 的指定对象检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1147) · [Job 列表](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-updateprocthreadattribute) · [嵌套 Job](https://learn.microsoft.com/en-us/windows/win32/procthread/nested-jobs)

取正常 Barrier 前缀，P、H、L、W 四个同次尝试进程必须同时可用。如果拟用某外层 Job 包含这四个角色，在同一时刻该 Job 还有 e 个其他活动进程，启用的活动进程限额至少须为 **4+e**。更内层的 R 将 P 排除，因而其三子进程限额 3 与外层所需四项可同时成立。把内层的 3 用作一个也包含 P 的外层上限，会在固定成功轨迹前阻断至少一个角色的归属或存活。即刻 Job 查询成功并且当前未启用此上限，也无法覆盖更外层 Job 的占用、配额或存活。 [Barrier 前的存活检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1207) · [活动进程上限](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information)

正式资格需逐个确认纳入的真实外层，核对 P 排除于 R、四角色在外层的归属和外层以外的可信控制者。活动进程槽、共享提交、界面限制、Job 最后一份句柄的生命周期和退出取证应按被批准的实际启动环境分开验证。此处仅证明外层容量的必要条件并记录当前诊断环境。正式 Job、源码、CC02 对象和批准记录均未变更。

### Windows 进程句柄总体计数的对照

在锁定的普通解释器上，用 GetCurrentProcess 的伪句柄查询自身已打开条目总数。先完成查询接口所需的初始化，再在同一进程中按 R62 的 runtime 导入清单前后取样，并核对标准流的实际有效句柄。先用工具的普通方式启动，另做一次受控标准流对照。对照用同一解释器、同一诊断、相同隔离标志，由 subprocess 在 Windows 上使用 close_fds=True、shell=False 和标准流重定向启动。只传输合成诊断源码及其 JSON 结果。未采用项目驱动或正式数据。 [GetProcessHandleCount](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesshandlecount) · [当前进程伪句柄](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getcurrentprocess) · [R62 原导入清单](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:60)

| 诊断启动方式 | 原导入清单之前 | 导入后 | 核对标准流后 | 独立有效标准流句柄 |
|---|---|---|---|---|
| 工具普通启动 | 153 | 164 | 165 | 3 |
| 只传受控标准流 | 124 | 135 | 136 | 3 |

两种普通启动在读取项目输入、创建 P 的项目产物流或开展 Job 之前，进程总句柄数已超过 32。三个时点均为观测值。样本差异可能含启动器、继承和运行时差异，无法把 29 项差异全部归给单一原因。对照确认即使只传正常标准流，仍有大量基础条目未进入项目登记账。实际 P、AppContainer 和外层监督仍需重新观察。受控子进程退出码 0，无 stderr，自动重试为零。 [原始值与复核命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

R62 的 P 参数限制不允许在 P 的 argv 传入三个子角色句柄号。Windows 启动仍可能向 P 建立有效标准流。源码的 9 至 32 只验证 Native.owned 的自有条目，既有条件证明的 P 峰值 16 另含其产物流。若候选同时保留 11 个 G4 句柄，另假设实际 P 全量限额 32，则所有未列同时持有条目只能占 5 项。当前两个普通启动样本均无法为这个假设提供验收。也不能把当前 124 或 153 静态加到正式 P 峰值，资源可能在被核前缀前关闭或改变。 [Native 登记门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:550) · [P 参数门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [已有显式并存账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:486)

正式证书须先分清自有登记额度与全进程实际计数。在实际 P 的正式启动、Writer 开放、出生、峰值及退出阶段，将同一进程的全量读回与受控占用记录合账。任一单次或定时抽样只证明观测值，硬上限仍需对应的事前预留及未知生产者证据。此轮为独立普通诊断，未创建 Job、运行项目驱动、改动保护对象或执行正式验收。

### CC02 保管者与冻结 Windows 运行树的访问边界

冻结 R62 的三代子进程使用普通 CreateProcessW，属性列表只传标准流与所需的 Job。源码没有为这些角色切换主令牌或设置 SECURITY_CAPABILITIES。Windows 普通进程创建采用调用者的安全上下文。把 Job、角色参数或 PID 当作 NTFS 权限分界，无法证明 Worker 写入隔离。 [冻结创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [CreateProcessW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw)

用锁定解释器启动一个仅传正常标准流的普通子进程。父子各只读查询自身主令牌，最终比较 8 个字段。用户 SID、组 SID 与属性、权限与属性、主令牌类型、提升标志、完整性等级、AppContainer 标志及受限 SID 列表均相同。父本身为普通非提升令牌，组 15、权限 5、受限 SID 0。子退出码为 0，无 stderr。记录保留比较和数量，未保存 SID 值。诊断前缀曾因固定大小字段的长度假设在父端拒绝，修正后只使用已核字段完成一次子对照。此结果仅覆盖八个被测属性，未替代正式令牌、实际对象或全量有效访问核对。 [本机比较与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

对同一受保护 NTFS 对象，若保管方 C 和 Worker W 对本次写打开的有效访问上下文等价，且描述符、请求与对象状态相同，Windows ACL 检查给出相同结果。若 C 的上下文凭该 DACL 能获得写入，W 在这些条件下也能获得写入。此结论要求真正的有效上下文等价，不能只比较同一用户 SID。由此排除同一可写运行身份同时承担归档保管和对 Worker 隔离的路线。 [DACL 访问判断](https://learn.microsoft.com/en-us/windows/win32/secauthz/how-dacls-control-access-to-an-object)

已有 R63/R64 设计允许把受保护写入和 Commit 放到运行树之外的保管者。P、H、L、W 可以共享对 Archive 无写权的运行身份，同时 P 按冻结程序拥有自己的八项执行产物的单独输出权限。这项写入隔离可通过限制整个运行树的权限实现。正式接线须在同一 Attempt 实证：保管者对指定对象的最小写权限、整条运行树在对象与祖先上的实际修改拒绝，以及流向运行树的句柄权限和旧写端终结。若阶段合同还限制不同角色何时读取 Approval，仍需独立绑定原阶段授权及有限只读能力。已有合成 AppContainer 对照证明受限权限路线在本机可能成立，正式的来源、绝对解释器路径及实际启动仍待验收。 [R64 授权草案](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md) · [受限写入与发布实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_SCOPED_WRITER_PUBLICATION.json)

本轮只比较普通合成进程并证明访问边界。实际 Archive 对象和 Worker 的隔离仍须按正式授权核验，项目内容、保护目录和目标运行保持原状态。

### 已批准的 CC02 目录准备

已核验研究者对该项精确清单的回复“执行目录准备”。使用指定普通非提升账户，在既有父目录中排他创建 13 个目录和 187 个文件。每个对象创建时直接使用冻结的保护 DACL，按子项到根的次序复核，根目录最后。采用创建时保护避免了先继承再收紧的窗口。未修改现有祖先 DACL。 [批准事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_DECISION.json)

186 个来源按实际句柄重新核对卷、File ID 和内容。独立打开及回读全部 187 个目标文件，长度和 SHA-256 一致，全部写入同步且关闭。物化对象的 200 项显式保护 DACL 和实际 File ID 已确认，目录成员集合和清单一致。根卷序列号为 ea66413a66410931，File ID 为 03441b00000002000000000000000000。内容写入 10,306,973 字节，实际内容读取 20,613,935 字节，计入 373 字节哨兵后累计读取请求 20,614,308 字节。以上为批准的复制与回读内容口径。 [逐对象和计费证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json)

两份七字节种子及逐字驱动副本已获得事实对象身份。种子目录的保护 DACL 仍只向保管侧开放，实际运行 profile、Archive 尝试槽、正文交接和正式测试均未建立。正式 Grant 所用对象可从当前结果记录选择，实际保管权限、运行令牌、独立 Attempt 及有效读取授权留待相应阶段核验。

按新准备结果，两个有别的七字节文件已分别绑定到 CASE_A 与 CASE_B 的历史 SHA-256。二者在已批准准备根中拥有不同 File ID。保管候选仍是已观测到的普通所有者，准备时的实际根与种子目录权限已有记录。当前两份副本只作为未来 Policy 候选，实际 Attempt 和已提交归档槽仍未分配。两个候选早拒绝只计划交付各自一份 Policy，不交付 Approval 对象或句柄。以后检查 UNREAD 时要绑定实际尝试、角色、进程和对象，不以诊断标签单独证明未读。现有候选 AppContainer SID 来自合成证据，实际正式 profile、运行令牌、留存授权范围仍待核定。 [候选对象与范围绑定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

### 已准备运行路径的 AppContainer 资格审签

在当前普通非提升账户用 Windows 只读再次派生精确名称 G2CC02EarlyWitness.20261118.V1 的 SID，与已准备 ACL 一致。派生只核名称映射，实际 profile 是否存在与令牌有效权限须分别观察。将独立 AppContainer 资格限定到既有准备目录、已复制的 Python 及一个内联诊断。用于审签的目标合同 SHA-256 为 48f341864809d5486076e97cc6f941a723bd4cd37bcc73bc04a4b448d0e7124e。 [集中审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

实际令牌资格拟检查 8 个目录与 5 个选定文件。其中 102 项须得到访问拒绝，另有 5 项普通读取或列举权限的正向打开对照。所有权限查询均只打开现有对象，用于核对有效访问，取得句柄后即关闭，不转移原件字节或应用任何修改。启动前独立核对 184 项运行包，内容为 10,234,157 字节，至多 10,234,341 字节读取请求。只授权一次诊断发起，成功及失败的 profile 留存、清理与观察边界均已列在精确合同中。 [准备对象与指纹](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json) · [Windows profile 语义](https://learn.microsoft.com/en-us/windows/win32/api/userenv/nf-userenv-createappcontainerprofile)

这份申请负责取得真实运行方及准备根的有效权限证据。正式 Archive 配置与其所有者/留存职责，逐 Attempt 合法输入与持久化提交，以及手动批准的接入和运行范围仍分别核定。当前此项为 UNDECIDED，实际 profile 操作与诊断启动计数均为零。

### 已批准的启动资格尝试与环境修正范围

研究者批准原精确范围后，当前非提升账户逐个读回 184 个运行包文件。10,234,157 字节内容及 10,234,341 字节请求均符合批准。成功创建同名 profile 后，唯一一次 CreateProcessW 启动调用返回 Win32 203。无子进程，无实际令牌，107 项权限矩阵均未执行。关闭已持有的句柄后，DeleteAppContainerProfile 对本次创建的 profile 返回 0，未保留它。原尝试只读软件运行包，Policy/Approval 内容读取、准备根 ACL 变更、正式 Driver 和 Job 均为零。 [本次决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_PROFILE_DECISION.json) · [完整失败和回收记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_PROFILE_RESULT.json)

本机错误字符串指向缺失的环境选项。成功的旧合成夹具用 NULL 环境参数继承宿主，本次显式 Unicode 环境只有 SystemRoot、WINDIR。只读调用 CreateEnvironmentBlock 查到当前用户标准环境有 12 项候选 Windows 路径变量。证据记录变量存在性，保留其值在本机。错误 203 尚未确定到某个变量。下一申请只改变显式环境块，加入命名的有限 Windows 路径变量，保持同一权限诊断代码与 107 检查范围，禁止从通用宿主环境带入凭据或 PATH。一次新决定绑定摘要 6123c8330b95a7c3073185f407cba9c3fe6b93c95597e4188b38764f63a33cfb。 [改动与批准边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json) · [原执行来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_PROFILE_EXECUTION_SOURCE.ps1.txt)

首次额度已消费，未补跑。正式 Grant、目标运行和资源合同保持独立。该故障没有给出准备目录有效权限的裁决。

### 环境复测的实际令牌与诊断依赖

经研究者另行批准，保持前次诊断及 107 项检查的实际 argv，唯一操作改动为 12 项标准 Windows 用户路径变量的显式环境。一次 CreateProcessW 创建成功。挂起的子进程实际映像指向已准备 Python，实际 AppContainer SID 与冻结映射一致，同账户且 capability_count=0。环境修正足以在此样本跨过前次 203，确切缺失的单项变量仍未识别。 [批准事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_PROFILE_ENVIRONMENT_RETEST_DECISION.json) · [原始结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_PROFILE_ENVIRONMENT_RETEST_RESULT.json)

子诊断导入 ctypes 时，实际 stderr 报告 ModuleNotFoundError: No module named '_ctypes'。已准备清单含 ctypes 的 Python 源文件，目录没有它的 _ctypes 扩展。本次退出码为 1，双 EOF 和所有持有句柄关闭已确认。107 项有效权限检查未执行。按批准只删除了本次新建且已停止使用的 profile，返回成功。未读取 Policy/Approval、改 ACL 或运行实际 G2 目标。 [完整执行来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_PROFILE_ENVIRONMENT_RETEST_EXECUTION_SOURCE.ps1.txt)

已实证旧夹具由可信宿主用实际子令牌调用 ImpersonateLoggedOnUser，再做路径访问查询并 RevertToSelf。沿用此接口，下一候选在宿主侧用新实际子令牌检查同一 107 项并核验有效线程令牌，随后子端仅验证已准备运行包的启动条件，可避开子端诊断的 _ctypes 依赖。已准备文件和 ACL 保持为正式已核版本。此新单次范围摘要为 4852e4c27c3df45f0fc2b3b2df7977849168ea217812de22665fcffa911db35d。两次既有运行额度均已消费。 [既有宿主证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_EARLY_PATH_APPCONTAINER.json) · [集中审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

待批一次的权限修正诊断已完成执行器静态预检。只解析候选源码并核对 107 项作用域摘要，未执行任何 Win32 目标路径。拟运行时将检查实际线程令牌是否等于观察到的 AppContainer 主令牌身份与能力，并确认足够的模拟级别、恢复后线程无残余令牌。若验证线程或关闭状态不明，不以主线程自身权限替代检查，也不提前删除可能仍被使用的 profile。无真实审批事件则前置退出。原审批范围保持待定。 [静态候选及边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

### 已准备的两份早拒绝样本的字节复算

用 R63 七类记录的原定长示例重新执行 canonical JSON 计量。两份准备对象的候选授权相对路径都是 16 ASCII 字节，原件各 7 字节。每个早拒绝只计一个 POLICY 槽，保持 Grant 中未选定的 Approval 路径字段按原最大宽度收费，以免把这项计量误作真实授权。按 Grant、Manifest、Commit、Handoff、Launch Ack、Read Ack、失败回执分别得 890、397、258、443、289、284、271 字节，单次上界 **2,832 字节**。相比先前统一的 3,019 字节早拒绝包络减少 187 字节，在 4,096 字节 M 界中余 1,264 字节。实际 Grant 仍未签发。 [R63 原模式](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json) · [准备对象](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json)

仅按原件、一次 Archive 副本、串行暂存及定长元数据的原调度计，每次 A 侧 R6、R7、R2 分别为 5,678、5,685、11,349 字节。两次序列化尝试且保留第一份发布结果时，同口径峰值是 8,531 字节。旧三条有头交接帧的完整保存上界仍是 1,599 字节。按一轮传输和一份外部原样记录收费，单次 R6、R7、R2 分别为 8,876、7,284、14,547 字节，两次顺序保留的同口径 R7 峰值为 11,729 字节。认证签发、外部来源、失败与退出仍须另计。 [交接字段依据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json)

若把全部交接帧的一份原样记录与 A 定长元数据共塞进 M，两个上界的和为 4,431 字节。这个算式无法给出 4,096 字节证书，尚需证明两者的实际联合上界。若依法放在独立产物，必须保留原始字节且在总账中实计。此轮只复算冻结记录和准备清单，未读取原件内容或运行目标。

### Attempt 清理后的防重用条件

R63 的已有证明使用指定路径的排他创建，并以保留占位记录为前提。R64 同时允许由独立留存方进行到期清理。若在旧批准仍有效时连同原件和槽删除全部已消费或撤销证据，可构造两个观察一致的历史。第一条历史中同一批准仍可合法使用且槽从未创建，第二条历史中已消费并在清理后恢复为同样的空目录。两个历史中的批准和检查视图相同，验收却分别要求允许和拒绝。单调签发编号不解决这项区别，即使签发者从未签第二张同号批准。 [R63 消费与编号](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json) · [R64 留存范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md) · [已有槽存在时的证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_CONSUMPTION_AND_LAUNCH_GAP.json)

若有 h 个仍可独立使用的已签编号，且任意消费子集都可能出现，清理后可靠判断每个编号至少需区分 2^h 个状态。任意两组不同消费子集，总有一个编号需要给出相反结果。信息下界是 h 位，早于认证、原子提交和物理存储成本。到期或撤销若已由单调可信时钟或受保护权源证明，也能提供区分；此结论不要求永远保留原件。顺序未知时，不可以最大已见编号作失效前缀。例如 18 已用而 17 仍有效，水位 18 会误拒 17。

与现有合同相容的纸面口径是保留每个签发命名空间的连续终结前缀，并精确保留前缀之上已消费或永久终结的记录。消费提交须早于启动。清理原件前先证明防重用依据已稳定落地。压缩记录需先提交覆盖它的终结前缀，在未知提交、冲突或恢复回滚时拒分派。有效过期可作为永久终结依据时也要记录对应故障模型。正式保存占用、来源状态与记录成本分别进入后续权源及资源合同。此轮为边界证明与有限算式复核，未启动复测、未创建或清理真实 Attempt，也未改变已冻结的用量上限。

### Grant 有效期的时钟来源与重启边界

R63 的 from_ns、until_ns 最多 20 位，并要求在同一已核定时钟中解释。在当前锁定解释器的只读样本，monotonic 的实现为 GetTickCount64，Windows 定义它从本次系统启动累加。整数纳秒返回类型也不改变底层分辨率和参考起点。区间的数值合格无法单独证明验证者仍使用签发时的时钟域。另一个 time 时钟观测为可调系统时间，直接改用这一值还需要独立的防回拨证据。 [R63 时间字段](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json) · [Windows 计数起点](https://learn.microsoft.com/en-us/windows/win32/api/sysinfoapi/nf-sysinfoapi-gettickcount64)

取范围 [1 秒,3 秒) 的一份尚未消费、无独立持久失效标记的签发记录。首次启动计数到 2 秒时它仍有效；计数超过 3 秒后重启，新启动计数再次到 2 秒。若验证输入只有同一签发记录和值 2，两个历史提供相同视图。后一个历史的旧批准已过期。有效性和使用记录各有权威；仅改变 Attempt 槽状态或核对同一 File ID 无法填补此条时间证据。此为条件反例，未执行重启。 [R64 有效期和撤销](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md)

与原授信用语相容的充分条件是先绑定实际签发者和已核定时钟域，再比较时窗。采用半开区间时，若授信点真实读值只知在 [lo,hi]，需满足 from≤lo≤hi<until。若批准约束的是后来原生读取或分派发生的时刻，还须给该间隔 δ 合法上界，并证明 hi+δ<until。Windows 的一般采样能力没有证明该间隔。遇到无法关联的重启或时钟变化，是否可延续要由实际已核跨域权源或新的独立授权决定。已留存撤销及消费依据仍须独立核对。当前只测时钟类型和复核区间论证，实际 Grant、租约、跨启动权源及 R8 未获运行验收。

### RELAY 解包的字节和次数

冻结 R62 的帧体上界为 65,536 字节。一次 RELAY 解包先将 JSON 字段 wire_hex 解码为包含 4 字节头的内帧，再解析内帧 JSON 并绑定 run_id、Policy 摘要、源码摘要和 nonce。若外帧体长 n，容纳其他 JSON 字段至少要 c 字节，则内帧体至多 floor((n−c)/2)−4 字节。每个解码字节至少占两个 ASCII 十六进制字符。编码选择、转义或空白增加所占外层空间。以下算式只针对已有入口 JSON 对象的解包路径。 [帧体和队列入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:750) · [冻结解包](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:871)

只使用首层 RELAY、role 和 body.wire_hex 时，最小空外骨架为 49 字节，首个内帧体至多 32,739。任何一次绑定成功后，三个固定 64 字符字符串和 nonce 都在内层，即使首帧 nonce 宽度未知，后续处理所需的最小 RELAY 骨架为 301 字节，成功绑定的内层体最少 253 字节。逐步上界为 32,739、16,215、7,953、3,822、1,756、723；再下一层至多 207 字节，可能提交内层 JSON 解析，但已不足以完成绑定。因此每次 unwrap 最多成功 **6 层**，最多有 **7 次**内层 JSON 调用。包括最后可能失败的那次，累计内层 JSON 输入不超过 **63,415 字节**，已进入这些步骤的含头解码字节不超过 **63,443 字节**。 [已绑定字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:878)

普通收取分支若已核齐四个 64 字符字段，首帧骨架也可按更紧的 366 字节，最多第七次解包的内帧体为 140 字节。使用较宽算式时无需依赖这一先决事实。正常角色仍按原固定链路另有最多两级的协议证据。对于任一有界角色轨迹，可按其实际消耗的合格帧数乘上述字节上界计算解包输入负荷。对于单体 JSON 解析器分配、异常诊断原文、行号追溯、总产物和硬时间的保证，继续用相应证据独立验证。此轮读取并复核冻结源码和纯算式，无新增目标运行。 [P 接收与证据写入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1161)

### JSON 接收字节与规范记录字节的界

R62 接收原帧后，将解析出的对象嵌入 Witness 和进程身份报告。原帧以 Hex 形式留存时按每字节两个字符计，解析对象的规范编码须另行计。锁定运行时为 CPython 3.12.14、binary64、短形式浮点输出。对成功执行默认 json.loads 和 R62 canonical 的 n 字节普通 JSON，独立记录至多 **5n+1 字节**，加一来自结尾 LF；作为另一对象的已嵌入字段时只计 5n。 [冻结 canonical](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:71) · [对象重复保留位置](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1169)

证明按原词法消费的字节分配。紧凑编码的标点、关键字和整数字段无增加，排序及保留重复键的末次值不会引入新词元。对于字符串，规范 ASCII 转义所需字节不超过原样 UTF-8、UTF-16、UTF-32 或已转义内容的三倍。有限 binary64 值用 17 位十进制有效数字能往返：换算的最大相对误差为 5×10^−17，小于最小相对半间隔 2^−54。这也覆盖逼近下溢区域的有限非零值，零的编码更短。CPython 取最短往返数字序列，科学计数法至多 24 字符，定点分支至多 23 字符。长度至少 5 的浮点词元故可按五倍付费。三个字符的词元只有小数和一个数字指数的短形式，最多输出 12 字符。四个字符的词元最多可把一位尾数和两位非负指数写成 16 位整数加 .0；较大数按科学计数法，带符号和较长尾数的指数宽度相应缩小。通过固定 CPython 对两种短长度复核全部 300 和 6,400 种有限浮点拼写，最大分别为 12 和 18。1e15 是从 4 字节到 18 字节的纯数值例。非有限值和其他解析或编码失败另进入异常证据。 [浮点最短形式](https://raw.githubusercontent.com/python/cpython/v3.12.14/Python/dtoa.c) · [CPython 表示宽度分界](https://raw.githubusercontent.com/python/cpython/v3.12.14/Python/pystrtod.c) · [JSON 编码器](https://raw.githubusercontent.com/python/cpython/v3.12.14/Modules/_json.c)

原外层帧体至多 65,536 字节，一份解码后对象作为子字段至多 327,680 字节。若该记录至少经过一次已证 RELAY 解包，原内层体至多 32,739，子字段至多 163,695。两份此类子字段及一份外层带头 Hex 的分项合计上界相应为 786,440 和 458,470 字节。字段键名、上下文、独立 IO 账、其他副本和异常仍另计。这个条件界只量化正常构造成功的字段；不假设任何宽度例实际可在冻结合成业务轨迹中到达。当前仍欠全量 R6/R7 与失败域证明。本轮仅运行纯序列化小算式。

### P 四次控制发送的条件与 B–H 分项合账

冻结 P 预留其他产物时直接用四条最长控制帧的费用 4(F+4)。正常来源条件下，P 发一次 H Bootstrap、至多一次 L 恢复许可、至多一次 W 恢复许可和一次 Barrier。W 的冻结正文只发一条 WORKER_READY，H/L 各对已收到帧转发一次，发送失败没有原帧重试。只要实际来源与交付证据能保证这一条件，已知的合法错误前缀也没有更多控制帧。P 的 ARM_BARRIER 分支依赖身份、来源链和消息序号，未另把本次 Barrier 的就绪语义标记为一次。如果把未知、重复语义也纳入可达故障域，四帧不能只由该分支推出。 [Controller 预留式](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1129) · [W 发起](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:903) · [P 的 ARM 分支](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1202)

在不借用一次就绪假设的较宽接收计费中，设 P 的 messages 总授权额度 M、control 额度 C。每条进入实际帧写入的控制命令都先在两项各收费一次。除第一条 Bootstrap 外，每条都由本轮循环的一次独立输入记录触发。实际入队帧已收费，单纯 EOF 通知没有 event，无法触发发送。因而 k 条写入对应 M≥2k−1 和 C≥k，安全的 P 控制载荷式为 **min(C,⌊(M+1)/2⌋)(F+4)**。四条控制帧及四条正常相应接收构成正常路径，至少消耗 8 次 P messages。当前 M、C 均未获批准；既有四帧预留需要实际来源条件，或者重新按申请的额度证明可达总量。 [双计数发送](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:720) · [实际入队计数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:758)

结合前两轮的解析界，只计可定位的字段。记 B 为 P 已留在两条原始捕获流中的字节，U 为已读回但未获捕获的可能最后请求总界，P 的 U≤max(4,F)+4,096。令 Q0 和 Q1 分别为准备写入成对结构证据的直达和至少解包一次的完整带头线上帧长度，T 为 P 控制写入被 IO 账按原请求存 Hex 的长度。raw 文件收 B，IO 读取 Hex 收至多 2(B+U)，Witness 外层 Hex 收 2(Q0+Q1)，另两个结构化对象副本各自至多 5Q0+2.5Q1，IO 写入 Hex 收 2T。于是这些选定字段的 R7 上界为 **3B+2U+12Q0+7Q1+2T**。若计入同一窗口实际累计写出管道的 T，R6 的上述分项再加 T。系数只加在各自证据副本的位置；任何错误输出及压缩/二次拷贝要求需单独列入。 [Raw 与 IO 记录](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658) · [文件落地位置](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1237)

此算式覆盖已列 P 数据字段和发送配额的条件关系。它尚未覆盖所有 Native/终止元数据、全异常与外层 stderr、其他角色、CC02 的 A 侧或完整 R8。实际权限诊断仍待决定，未新增目标调用。

### 读者异常 Hex 与外层 stderr 的重复制

每个读取线程的最外层异常分支记录一次 last_raw_hex，然后退出。若异常源是 capture_raw 拒绝容量，另先记录当前完整块的 full_refused_chunk_hex。非帧读取先将当前块赋给 raw，因此一个被拒的 d 字节块可在 Native IO 的 payload_hex、full_refused_chunk_hex、last_raw_hex 各占 2d 字节。帧读取的 raw 赋值须等 exact(size) 返回。若在 exact 内失败，last_raw_hex 可来自上一完整帧；首块尚未赋值时可能为空。不能假设所有字段都指向同一块。 [读取和异常分支](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:710) · [Native IO Hex](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658)

设 F 为帧体上界，f、u 分别为帧与非帧读线程数，B_f 为已捕获的帧读取字节。每个帧读者至多保留一个长度 max(4,F) 的当前被拒块，再保留至多 F 字节已捕获的 last_raw。全体帧线程的 last_raw 字节和还受 B_f 限制。每个非帧读者这两项的每项至多 4,096 字节。故 emergency 的两组明确 Hex 字段合计至多 **2[f·max(4,F)+min(B_f,fF)+8192u]** 字节。F=65,536 且先不利用 B_f 时，P、H、L、W 的上界分别为 **278,528、540,672、540,672、262,144** 字节。字段键、序列化上下文、错误与 traceback 尚另计。 [线程位置与次数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:884) · [P 的两个读端](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1156)

P 写完 OWNERSHIP_LEDGER 后，还要依序写 EXIT 与 Receipt。后续写入或确认失败时，main 的 AVAILABLE_ROLE_CHANNEL_PREFIX 会把已捕获 raw、读取线程 emergency 和 Native IO 账带入异常组。若在不变前缀下完整渲染 Hex 字段，该份可见错误要另计 2B+2R+2T+E，其中 B 是 raw 缓冲已捕获字节，R 是 Native IO 账中的成功读载荷，T 是计费发送原请求长度，E 是上述 emergency Hex。OWNERSHIP_LEDGER 已写入时不能再把重复的 IO 与 emergency 当作免费引用。外部留存完整 stderr 时要再计它自身写入及与既有产物共存。解释器默认打印经过自己的 stderr，这段写入需要外层记账，不能由 Bus 和 Evidence 的局部 payload 限制推得已覆盖。若实际记录少于要求或未能读完，则证据完整性仍无法通过。 [Controller 末端写序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1237) · [main 分组异常](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323)

本轮为明确字段的条件计费。还需 Native 非 Hex、异常原文、关闭时序、ROOT 和全套 R6/R7 证明。无新增目标执行。

### IO 账的 Native 前置失败与定长字段预算

两个 Native 读写包装先将结构记录加入 io_results，再进入 Native.call。失败可能发生在时钟准入或为清理保留的 96 次额度检查，因而可留下尚未成功计 Native 的 IO 行。设单角色 Native 上限为 N，读写均走非清理模式。成功计数前要求此时计数加 96 小于 N，故每角色这样获得的 IO 调用计数至多 max(N−96,0)。每个串行读线程和每角色一个发送流，最多各留下一个未计 Native 的途中或末端行。冻结读者遇到这项异常即保存错误并结束，写者失败路径没有复发该写入。WATCHDOG 和退出清理不新增该类 IO 行。因此 P、H、L、W 的行数上界分别为 **max(N−96,0)+3、+4、+4、+2**。 [Native 准入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560) · [两处追加点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658) · [清理范围](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988)

固定读取和写入词元、正 Win64 句柄、最多 65,540 的请求、DWORD 或 UNKNOWN 返回、32 位错误码和分隔符均可独立计数。将读取失败的 UNKNOWN 字符串计入读骨架，成功载荷另按 Hex 实计。按锁定 canonical，读和写骨架分别至多 143、146 字节。Python repr 带空格的同字段为 154、157 字节。记 q_r、q_w 为两类行数，R、T 为 IO 账中已报告读取载荷与原写入请求的字节。完整列表的两个分项上界如下。

- 文件 JSON 为 **2 + 143q_r + 146q_w + max(0,q_r+q_w−1) + 2(R+T)**。
- 外层文本中同列表的一次完整 ASCII repr 为 **2 + 154q_r + 157q_w + 2max(0,q_r+q_w−1) + 2(R+T)**。

前者对应 OWNERSHIP_LEDGER 的子字段。后者用于末尾失败时异常组里额外保存的一份账，两项应按实际留存收费。算式独立于 Writer 外层键、上下文和异常 traceback。UNKNOWN 读量保留原始状态及调用预算，隐藏数据是否已回收仍需实际证据。其他产物和正式资源参数仍待审定。 [账的落地位置](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1244) · [外层异常复写](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1324)

### Native 调用账共存与记录迁移

冻结 R62 在成功计 Native 之后，用同一编号把记录加入 pending。返回记录完成后，持有 Native 的锁，先 append 到 log，再从 pending 删除。两条语句之间可能观察到同一记录现于两个容器。其他写者不能同时在该锁内搬移。每编号只分配一次且不重新加入 pending。若两个列表分别在无序时点采样，就不能默认两处记录互不重叠。 [实际记录迁移](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560)

OWNERSHIP_LEDGER 的原 canonical 使用 sort_keys=True，完整编码 Native_P 的顺序在 pending 之前。若同编号出现在两份已输出子字段中，它在两字段之间的公共时点已进入 log 且尚未从 pending 消失。所有这种重复都同时满足这一条件，因此最多有一个。N 为该角色已经批准的 Native 额度上限，完整成功编码的两处合计行数不超过 **N+1**。这给成功输出本身的数量界，无法据此声称整个所有权账是原子快照。若迭代或序列化异常，仍按 FAILURE 或 UNKNOWN 计。 [字段和拼接](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1244) · [排序的 canonical](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:71)

24 个固定 API 名最长为 33 ASCII 字符。用已证 binary64 至多 24 位的时间串、Win64 句柄和整数返回、32 位错误码、役名和 UNKNOWN 等固定字段，复算 Native 单记录最多 268+d 字节紧凑 JSON，最多 285+d 字节 ASCII repr，其中 d 为 N 的十进制位数。若实际两个字段分别有 l、p 条，则 JSON 中这两个子字段合计至多 **4+l(268+d)+p(271+2d)+max(l−1,0)+max(p−1,0)**，包括 pending 键和列表/映射分隔符。可用 **4+(N+1)(272+2d)** 作统一保守式。主异常组只再引用 native_pending，单一次 repr 值至多 **2+p(287+2d)+2max(p−1,0)**，其中 p≤N。原生记录再次进入 Witness 的次数与上下文字段仍独立收费。 [API 函数表](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:521) · [外层前缀](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323)

本轮仅解析源码和算字段宽度。实际 N、未确认调用与全容量承诺仍未批准，物理权限复测保持待定。

### 清理诊断条数与多处留存

cleanup 的同一 Job 终止分支至多得到两条错误：一次已有 stop.error 和一次确认失败。末端 Job 快照最多再增加一条。每个已知或恢复出的进程句柄有一次终端等待异常，即使内部轮询多次也只由外层 catch 记录一次。读者 join 至多一条，传入 watchdog 时 join 至多一条。首轮遍历关闭非 Job 句柄，末轮遍历尚未标记关闭的资源。若第一次在活读者或 pending 等前置条件拒绝，尚未打 close_attempted 标，末轮仍可能再次尝试并记录同一资源。Job 和查询副本只在末轮走关闭。冻结清理流程中的观察、停止、读取和关闭不再新增这种已登记句柄。 [清理与两轮关闭](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988) · [关闭标记位置](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:597)

记非 Job、Job 种类的已登记句柄为 r、j，进程观察对象数为 c，b 和 w 分别指传入 Job、watchdog，则一个完整返回的清理记录里至多 **K=c+1+w+2r+j+3b** 条诊断。沿用 P 的 c≤3、r+j≤9、j≥1、b=1、w≤1 条件，K≤25。P 子对象的布尔字段、两读端和最多三个 PID 的 Job 返回骨架含空 errors 列表共至多 524 字节。若每条完整诊断的规范宽度已证明至多 D，则实际含条件错误条数 k 的清理子对象至多 **524+kD+max(k−1,0)**。此处不替代 D 本身的证明。 [读取线程账](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:796) · [Job 快照数值域](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:642)

P_STOP_AND_EXIT Witness 与 EXIT_AND_CLEANUP 各保留一次 exit_record 及可能的主失败诊断。OWNERSHIP_LEDGER 还会保存一个 watchdog 错误及同一 R 的 stop.error。所列位置最多 **2K+4** 份诊断对象，在九句柄条件例为 **54 份**。一个 stop.error 可以在这三个产物位置展开三次。这里计的是对象在输出中的副本数，未假设所有最大同时可达或所有清理进展已成。其他字段、错误上界 D、完整异常和最终写入确认仍要合账。 [Witness 与退出文件](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1229) · [同一 Job 去重请求](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:685)

本轮为源级计数和字符串宽度复核，权限复测及所有正式运行保持原批准状态。

### 冻结 diagnostic 的 complete 范围

复用先前已经证明相同默认 stderr 可对应不同解析原文的两类字段。在固定解释器中，只从冻结 R62 的 AST 取 canonical 与 diagnostic 两个纯函数。在同一普通异常位置处理四份短合成数据，未调用项目 driver。两份非法 JSON 的真实 JSONDecodeError.doc 不同，冻结 diagnostic 输出字节却完全一致，均为 1,081 字节且 complete=true。两份含不同原文的非法 UTF-8 错误，冻结函数在检查含 bytes 的 args 时只生成 118 字节记录，complete=false，标记 FULL_ORIGINAL_ERROR_UNAVAILABLE。 [冻结 diagnostic](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:378) · [此前默认 stderr 原始证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_PARSER_AND_TERMINAL_BOUNDARY.json)

第一组表明即使所选字段编码成功，单份投影仍无法决定原异常的 doc。提高文件、R6 或 R7 额度无法从相同投影找回不同原文。实际 Writer / ROOT 验收需把成功捕获的对应原件和独立调用事实绑定。用同版本解释器、确定的解析方式和同一份真实输入，可重建受规范支持的确定性语法属性；这项再解析不能充当历史位置、调度和 traceback 的实际观察。因此收口条件包括同一 Attempt、角色、确切解析输入/位置及读取或分帧记录的可靠绑定。若失败路径没有这些真实证据，complete 标记不足以登记无损异常。 [R62 读者实际错误入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:758) · [可复现函数与结果指纹](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

结论只排除单靠诊断投影得出完整恢复。已证 R63 归档条件、可取得的实际通道原件及独立尾部仍应共同验证。动态资格和全域容量不从此纯函数实验推定。

### 现有管道证据的解析原字节对应范围

R62 的帧读取先读齐头和体、逐块捕获并检查长度，然后把完整 bytes 赋给 raw，再调用 json.loads(raw)。若已独立确定这一次终止失败发生在该解析点，异常入口记录的 last_raw_hex 就是当次解析的原字节。因此，diagnostic 漏掉 JSONDecodeError.doc 或 UnicodeDecodeError.object 时，这一同次 reader 的其余证据有条件补齐。读取失败若在下一次 exact(size) 内触发而尚未赋值，last_raw_hex 可能仍是上一帧，不能当作本次原文。 [冻结帧读取边界](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:750)

抽取冻结 Bus 与必要纯函数，以内存块替代平台读取，并用同步桩进入读者正文。在完整非法 JSON 和完整非法 UTF-8 两个样本，last_raw_hex 均为当次体。后者即使 diagnostic 只报告 FULL_ORIGINAL_ERROR_UNAVAILABLE，缓冲仍保有该体。另在先收一条完整空对象、下一条体仅一部分时触发拒绝，last_raw_hex 为前一条，而捕获缓冲包括下一条已获部分。上述实验只在独立普通解释器、无 Windows 管道和无目标运行的模型中执行。 [复现与结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

P 自己的内层 unwrap 解析失败属于另一阶段。P 仅有一个 H_s 帧读端，stderr 走独立不分帧读端。若已确认终止点是 unwrap 内解析且尚未 append 当前报告，在此前正常迭代中每帧正好留一条已完成报告。由 FIFO 得出本次对象是帧流的第 len(reports)+1 条。实际完整保留的带头 raw 与报告集合可用来定位并复核该输入；若任一产物不全，或失败点无法认证，则该推导不提供恢复保证。H/L 有多个帧读端共享 raw_out，需要另用已确认的每句柄字节顺序和角色联结。重新解析只重建兼容的错误原始数据，不替代历史执行、异常或真正落盘证据。 [P 读端与报告追加](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1156) · [实际留存字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1238)

本轮证明可复用的关联范围。还需核验实际保护、证据阶段、完整输出和确定的时序。107 项资格保持待定，项目源和正式执行范围均未变。

### 多读端原件重建与真实 EOF

H/L 的 up、down 两条帧读端都追加到 raw_out。仅看集合字节，无法区分通道分配。例如同一份合并内容可由 up 先给空对象、down 后给空数组形成，也可由 down 先给空对象、up 后给空数组形成。两种顺序的合并带头字节完全一致。冻结 ReadFile 账在每次调用前以句柄追加，单个读者的同句柄调用保留顺序。若同角色的实际进程身份和句柄生命周期已核，且所有成功返回及 Hex 长度匹配，可以按句柄归并到最后连续确知的前缀，再恢复每个通道的分帧输入。未确认返回不得当作零量跨过，异常捕获拒绝也不证明后续内容。 [实际读账](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658) · [活读者关闭门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:597)

P 的清理记录在 join 返回时保存名字和句柄，可在对应退出产物实际落盘的条件下复用。H/L 的 child_role 调用清理后丢弃其返回值，外层异常前缀带 explicit_IO 而不保证携带该映射。因此不能自动由外层 stderr 把两路数字句柄绑定为 up、down。还须来自实际可信启动或其他可核映射的数据，并与同一进程出生标识、角色和保留前缀绑定。两个合成空值只是不可区分性证明，无目标管道运行。 [清理映射](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:796) · [子角色清理](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:954) · [外层异常账](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1324)

Windows 对匿名管道区分两类空返回。读端在写端关闭时的已知分支是 ReadFile 返回 FALSE 且 LastError=109；成功返回零字节还可能表示对端发起零长度写。冻结 bytes_read 把两种结果都交给读者为空，读者的 EOF 队列标记因而只证明当前逻辑结束。正式尾部验收应区分 Native 原状态，结合已知同一端点、实际退出、写端终结和完整捕获证据。仅从成功零量、无缓冲可读计数、线程 join 或 EOF 字段不能登记物理完整。 [Windows ReadFile 语义](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile) · [R62 零量分支](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:665)

此轮只核对源、公开接口和纯组合反例。实际 ACL 资格、管道运行和异常落盘保持原证据等级。

### 驱动内单标签 Refusal 的字节界

只编译冻结 R62 源码并遍历代码对象，校验 109 个代码对象的 9,152 种 traceback 位置与无列号退化形状。锁定 CPython 格式器在精确冻结路径和源码行上生成的单帧贡献，进入 canonical ASCII 字符串后最多 **399 字节**。复核固定 Refusal 标签最长 48 字节，Meter 的动态标签来自已知计数名，最长 35 字节。重复栈压缩只用固定 40 字节加重复数位数代替被省略帧，仍不超过原始单帧预留的和。 [诊断字段与格式器](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:378) · [源码位置及格式器锁](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

若属于直接运行的 R62，Refusal 参数仅为一个上述标签，没有 cause、context、notes 或其他载荷，且所有 traceback 帧均在同一已锁源码，规范记录子对象上界为 **389+399h 字节**，h 是当次栈帧数。389 计固定字段、头尾和可选诊断失败状态的保守骨架。正常成功编码时该固定部分至多 334。举例，cleanup 捕获 Native.close 在第一组 need 守卫直接抛出的单标签错误，若无活动异常链，栈为 cleanup、close、need 三帧，故该分支可按 **1,586 字节**留额。其他错误需要独立核查，不从这一例推出全量 D。 [关闭前置守卫](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:597) · [真实 catch](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1040)

当前此项只合入受限诊断的分项预算。没有执行驱动或批准任何新的动态范围。

### 固定两参数 Native OSError 的定宽

R62 的 Native.good 及 ReadFile 失败各使用两参数构造 OSError。错误码从实际 ctypes LastError 取得，标签为固定 R58_ 加已列 API 名，其中最长 37 ASCII 字节。在锁定 CPython 3.12.14，用已定义错误值及几个边界整数在内存复核 105 个构造。传入码保留在 errno 及 args，winerror、filename 和 filename2 均为 None，标准正文为 [Errno n] 加标签。CPython 固定 errno 映射中最长异常名为 22 ASCII 字节。实际 Native 账仍须绑定对应调用的 LastError，不能从 winerror 缺失推断系统原因。 [Native 错误来源](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:560) · [构造及映射](https://raw.githubusercontent.com/python/cpython/v3.12.14/Objects/exceptions.c)

保持上轮已证单帧 399 字节，且只对同一冻结源码的 h 帧、没有异常链或额外 notes 的记录，编码成功时固定骨架至多 416 字节。兼容可选不完整状态的保守骨架至多 471 字节。因此该分项用 **471+399h**，直接由 cleanup 调用 Native.close → Native.good 而抛出的三帧 OSError 分支，保守界为 **1,668 字节**。这个数可与前轮 1,586 字节的单标签 Refusal 前置拒绝分别计。文件系统自带的有路径错误、复合异常、未观察调用的根因与外层 stderr 仍需其他证据。时间和完整 R6/R7 无新批准。 [关闭和 catch](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:597) · [实验与定宽记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

### 带路径 OSError 的分项字节界

冻结 diagnostic 保存 args、errno、winerror、filename、filename2、strerror 和 traceback。对 CPython 标准文件异常，若 args 已核为 errno 和 strerror、无异常链及附加注记，路径和消息可独立量化。记 E 为消息按 ASCII JSON 转义后的内容字节数，不含引号。消息出现在 args、strerror 和 traceback 末行，共按三份计。文件名的结构化字段每 UTF-16 单元最多六字节，traceback 内 repr 文件名经再转义每单元最多七字节，两端引号另计入骨架。BMP 不可打印字符、反斜杠、引号和补充字符都受该式约束。 [诊断字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:378) · [CPython 末行格式](https://raw.githubusercontent.com/python/cpython/v3.12.14/Objects/exceptions.c)

对同一冻结源码的 h 帧，单实际文件名 u 单元的子对象上界为 **374+399h+3E+13u 字节**。有两个文件名时式子为 **380+399h+3E+13(u1+u2)**。复核三种标准构造的 args 形状和转义贡献。此算式对已经核验实际对象与形状的标准错误留额，未诱发目标文件系统故障。 [计算及构造记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

CPython 的 Windows 错误路径之一以 FORMAT_MESSAGE_ALLOCATE_BUFFER 调用 FormatMessageW。文档规定格式化消息大于 128 KiB 时失败。若实际调用确属该已列分支，可粗留 65,536 UTF-16 单元，因此 E≤393,216。这个通用上界尚不足以闭合总容量；对应实际调用、允许的消息集合和传播链仍须确认。这个界也不覆盖 CRT 自己的消息生成路径或含异常链的全量输出。 [消息形成源](https://raw.githubusercontent.com/python/cpython/v3.12.14/Python/errors.c) · [Microsoft 格式消息限制](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-formatmessagew)

### 锁定运行时的 CRT 消息宽度

CPython 3.12.14 的 FileIO 在普通 Windows _wopen 失败分支调用 PyErr_SetFromErrnoWithFilenameObject。PyErr_SetFromErrno 路径在 errno 为零时用 Error，在正值小于 _sys_nerr 时使用 CRT 表；其他数字另走 FormatMessageW。os.fsync 通过其文件描述符包装，可达不带文件名的 errno 分支。具体失败仍须从实际生产函数及返回值核定。 [CPython FileIO](https://raw.githubusercontent.com/python/cpython/v3.12.14/Modules/_io/fileio.c) · [CPython 取消息分支](https://raw.githubusercontent.com/python/cpython/v3.12.14/Python/errors.c)

用本机 Windows SDK 已声明的 UCRT 导出观察这份实际解释器进程的消息表。已记录 python312.dll 与 ucrtbase.dll 的真实加载路径及磁盘指纹。读取表内 43 项，并逐个在独立普通解释器的当前线程调用它自己的 PyErr_SetFromErrno 核运行分支。所有表项都是 ASCII；errno=0 的 Error 与表内正文分别核验。43 个输入的 strerror 规范内容上界实测为 **35 字节**。测量只合成当前线程的错误值并恢复它，没有访问文件系统出错样本或调用目标驱动。 [CRT 表接口](https://learn.microsoft.com/en-us/cpp/c-runtime-library/errno-doserrno-sys-errlist-and-sys-nerr) · [完整复现与指纹](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

因此若同一实际运行来源的带路径标准诊断已核准来自这个表分支，E≤35。上一轮单文件名记录可收紧到 **479+399h+13u 字节**；在三帧和 259 单元的条件例为 **5,043 字节**。该有界证据不延伸到表外值、独立 Win32 错误路径、其他 OS 语言或异常链。实际故障允许域、其触发来源以及全量 R6/R7 继续核验。权限质检保持待决定。

### 普通异常链的附加宽度

冻结 diagnostic 的 args、类型、errno、路径等结构化字段只来自最外错误。traceback.format_exception 默认仍打印显式 cause 或未抑制的 context。R62 在配置核验与上下文核验使用 raise from，另外 Writer 的 finally 若在前一错误未消化时关闭失败，也会产生隐式链。不能只按一个错误的 traceback 头尾预留。 [诊断函数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:378) · [Writer finally](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:438)

沿用相同源码栈帧和普通、无附加注记的已证异常种类。锁定 CPython 实测一条显式链连接文案占规范 JSON 字符串 74 字节，隐式链 73 字节。对于一个包含 m 个这种可见节点的链，最外层固定结构只计一次。再计全部栈帧的 399·sum(h_i)、至多 74(m−1) 字节的连接文案，以及每个前置节点各自 Traceback 头和末行。单标签 Refusal 的该头尾最多 95 字节，固定两参数 Native OSError 为 119。带路径的前置 OSError 单/双路径头尾骨架分别为 91、99 字节，另计一次 E 和每路径 UTF-16 单元的 7 字节 repr 贡献。内层异常的结构化路径、args、strerror 没有在此再复制一份。 [已锁格式器及复算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

例如若形状已核为一条外层单标签 Refusal、唯一的内层为表内 CRT 单路径异常且以隐式 context 关联，路径至多 259 个 UTF-16 单元，消息 E≤35，则固定项为 389+73+91+35+7×259=**2,401 字节**。再加两者真实总帧数 H 的 399H。这个例子是样式条件，并未触发实际 Writer 失败。完整证书还需要实际原因上界、异常组、被保留原文和逐阶段资源合账。本轮只执行两个普通合成处理分支及编码算术。

### 最终异常组的成员数与外壳预算

冻结 main 至多保留一条进入阶段的主异常、CC01_INPUT_EVIDENCE 和 AVAILABLE_ROLE_CHANNEL_PREFIX 两条条件前缀，以及最多八个流的最终关闭异常。因此直接生成的 BaseExceptionGroup 的顶层成员至多 **11 条**。没有 Evidence Writer 的角色两种条件前缀互斥，组内最多 **2 条**。锁定 CPython 默认组宽 15，深度 10。因此在使用这一格式器的条件下，顶层 11 条不会仅因宽度限制而被省略。嵌套组、毫无记录的故障、编码输出和实际 EOF 仍须分别验收。 [R62 终点输出](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1310) · [Writer 名单](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:18)

用锁定 traceback.py 复算 1 至 11 个普通成员的组外壳。同一单层组对每个成员的每个输出行加六 ASCII 字节，根部每行四字节。m 条编号分线及闭合栏的规范字符串贡献为 42m+43+max(0,m−9) 字节，计入 LF 的转义。设根 traceback 有 h0 条已证同源栈帧，根文字及边距至多 148+411h0。成员 i 独立打印的已计字符串内容为 B_i，从原格式器片段算出的分行数为 L_i，则合计在根和栏线之外再加 sum(B_i+6L_i)。直接启动时根 traceback 若由两个冻结帧构成，m≤11 的固定根及栏线共不超过 **1,477 字节**。 [固定格式器与复算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

这些计数限于普通成员及此前已核规则的因果链，不给任意嵌套组或任意诊断正文的完整界。原样 stderr 若证明使用相应 UTF-8 及至多 CRLF 的 LF 转换，可采用该规范字符串字节界收费，实际写入和收尽仍是独立条件。本轮只渲染固定普通样例并复核源，不运行目标。

### 已核验的受限令牌和准备对象访问

研究者批准本次单次权限复测。将已检执行器只绑定实际表决项及当前来源锁，保持 107 项请求、12 项路径环境及既定检查。创建同名 profile 一次，启动实际已准备的 Python 一次。挂起时核实子进程映像、出生与实际 AppContainer SID、原用户和零能力令牌。宿主通过该令牌检查时，实际线程对应同一受限身份，模拟级别为 2。102 项访问拒绝和 5 项只开句柄的允许全部匹配，验证线程其后恢复为无残余令牌。 [批准记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_TOKEN_ACCESS_RETEST_DECISION.json) · [实际令牌及逐项回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_TOKEN_ACCESS_RETEST_RESULT.json)

读取范围仅涉及 184 个运行包文件，10,234,157 字节内容、10,234,341 字节显式请求。子 Python 在限定搜索路径完成预定启动检查，退出码 37，已验两路 EOF 和持有句柄关闭。按批准保留 profile。未读取 Policy/Approval 正文，未更改准备 ACL 或内容，无实际 Grant、Archive、Job 或正式运行。 [精确执行器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_TOKEN_ACCESS_RETEST_EXECUTION_SOURCE.py.txt)

该结果证明已准备树中选定对象对真实受限角色的有效权限，并取得可引用的运行资格。另一个将被用于原件留存的 Archive 还需核准物理身份、保管与销毁权限、Attempt 和正式授信，不能用这 107 条直接替代。

以已通过的真实 AppContainer 结果为前提，对独立空归档路径拟定四对象准备范围。Archive 根及 published 只给受限 SID 文件属性和穿越等定位能力，staging 与 authority 不向该 SID 开放。创建时直接使用保护 DACL。再次通过实际挂起诊断令牌核对 70 个原生打开结果，其中 68 个拒绝、2 个定位允许。终止本次已确认的唯一挂起诊断后核对退出；留存 profile 已存在，仍保持不变。此次申请只闭合空命名空间、真实物理身份和所列有效权限。保管、签发和留存仍分立，后续对象内容和 Attempt 必须分别批准。申请摘要 af1b36f69c54f1280339e392a9d3b80b481c85608278e052b2d7c04667e4131a，当前 UNDECIDED。 [集中审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

空 Archive 范围的静态执行器已备。验证保留 profile 的本机只读映射仍与先前受限 SID 相符，且 Archive 路径仍不存在。相同范围的候选只允许一次挂起进程，未包含恢复诊断子进程运行、创建 profile 或创建 Job 的代码路径。执行前须绑定真实批准及当时来源锁。对预期目录读回比较实物卷、File ID 和规范路径；目录内容增长造成的顺带元数据变化不作为身份变化。读取者或句柄状态不明时停止并保留实际证据。本轮只做 AST、范围和状态核对。 [静态执行准备](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_SOURCE_DRAFT.py.txt)

在空 Archive 授权待定时，用本机 Windows SDDL 接口只在内存中解析四份候选描述符。真实解析结果核对所有者、保护位、不继承的 ACE、SYSTEM／所有者及 Owner Rights，与预置字面一致。Archive 根、published 的受限 SID 掩码为 0x1200A0，包含文件属性与穿越等定位位，不含列举或写入。staging、authority 无此 SID 的 ACE。38 项新对象检查与其直接掩码关系相符；其余 32 项祖先请求的预期与前次实际受限令牌记录相符。它们仍需在本次实际 Archive 场景再核。此轮未创建目录、套用 ACL 或启动诊断。 [拟用范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json) · [解析及旧证据索引](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

### 两类外层补录异常的字节预算

冻结 main 额外构造 CC01_INPUT_EVIDENCE 与 AVAILABLE_ROLE_CHANNEL_PREFIX。二者只加入组，本身无抛出栈。第一项 11 个字段均可分解：原输入读回长度最多 7 位，context_observed_bytes 的 len 值按 Win64 的至多 19 位，固定状态字面和摘要照原样。用锁定格式器复算一行 Refusal 的 UTF-8／CRLF 上界为 **509 字节**，加标准单组的六字节前缀后为 **515 字节**。数字针对所列固定字段，实际失败正文是另一成员。 [原始字段与构造](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1293)

若数据是正常 JSON 编码成功的精确内置类型、有限数字及元组值，UTF-8 的 repr 宽度至多是紧凑 ASCII JSON 宽度 C 的两倍。普通标点空格最多双倍，单元素元组的一枚尾逗号由括号的剩余预留覆盖。字符串的特殊转义可能扩大，例如部分两字节 JSON 短转义会在 repr 变四字节，其他 Unicode 和控制字符仍可逐字符收费。复算 687 种小形状，普通 repr 不带实际分行符。这项关系用于实际 UTF-8 文本，若再把 repr 变成外层 JSON 字符串，其额外转义另核。 [分项脚本与结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

对 role 前缀，剔除三种实际值的固定外壳为 **156 字节**，再加 raw 捕获的 2B、emergency 的 repr 容器、pending 的 repr 和 IO 明细的 repr。沿用前两轮两份账的界。emergency 若有 a 个拒绝块记录、t 个终止记录，H 为已计 Hex，D_i 为各终止诊断的已证 canonical 宽度，则它的一份完整 repr 可按 **2+88a+54t+H+2sum(D_i)+2max(0,a+t−1)**。这些叶宽不证明组内其余异常，完整的 D_i、编码确实完成、真实 EOF 和留存仍须核。raw 字符串在构造时固定，emergency、pending、IO 仍可能是活容器，不能凭这一容量关系断言同一时点原子快照。 [role 前缀](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1323)

本轮只核范围、模板和序列化，没有实际启动 Archive 测试或改变批准。

### 最终 Receipt 同步失败的组合容量

取先前 14 帧正常例的所有前提，前三类角色和 P 的早期步骤、丢帧状态及清理均正常。再假定独立内容生产的唯一末端失败是 PROBE_RECEIPT 的 os.fsync 表内无文件名 OSError，且实际关闭成功。此前 SOURCE_AND_PLATFORM_LOCK 已确认，不添 CC01 输入叶；由于已经过全部读者清理，pending 和 emergency 为空，现存 IO 账不再随运行改变。R62 在此组中留下主失败和 AVAILABLE_ROLE_CHANNEL_PREFIX 两叶。主错误为 main、entered_main、controller、write、io 五个冻结帧，原生 fsync 无另一个 Python 帧。 [末尾文件次序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1235) · [实际关闭 finally](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:438)

沿正常例 B=R≤92,905，T≤3,631，读写记录分别≤32、4。该 IO 账的一份 repr 不超过 198,700 字节；累加 raw Hex、两个空容器、叶外壳和边距，role 叶至多 384,676。主 OSError 保守头尾 119 加五帧及其组缩进至多 2,216。两成员组根和分隔至多 1,097。故在锁定 UTF-8／CRLF 和完整收取的条件下，额外 stderr 可以 **387,989 字节**预留。此处结果来自旧预算的保守上界和冻结源计数，无本轮实际故障观测。 [先前正常证书条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json) · [当前合账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

若原样 stderr 写入既定原件文件并只发生一次这组字节的实际写入，先前条件物理 R6 和 R7 加本项分别为 **1,908,365** 和 **1,912,216 字节**。若外层通过管道接收后再另写一份 stdout/stderr tape，同一份错误要在 R6 计两次，合计为 **2,296,354 字节**的上界，不能用这个证书证明符合 2 MiB。即使是单写，仍不能把已为四个满帧占用的静态配额直接重用：持有原分配的保守和为 **2,166,894 字节**。物理一次写入的算式来自已知内容实际会低于原预留 258,529，授权内还需证明如何合法分配资源。超额的保守和不证明可达轨迹必超，也不改变既有批准与保护路线。

本轮得到一条明确末端故障分支的条件容量，因此可区分待证明的实际写路径与配额预留。完整 ROOT、完整失败域、独立其他产物、批准与物理权限仍待核。空 Archive 阶段没有启动。

### 现有帧配置下的 Receipt 故障留额

沿上节同一条件轨迹，旧证书的 14 条帧中，最大帧体上界为 H 转发 W 出生报告的 28,851 字节。R62 允许四角色使用 1 至 65,536 字节的共同帧体上限 F。发送和接收比较帧体本身，P 准入则按四笔 F 加四字节的帧头预留。因此 F≥28,851 可容纳该证书的全部 14 条帧。Receipt 同步失败发生在它们之后，P 自身的 Python stderr 使用外层端点，单列计费。 [逐帧证书](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json) · [四笔 P 预留](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1129)

沿用八项预留 1,125,628 字节，H/L/W 发送合计 126,925，CC02 候选写入留额 264,192，以及一次完整 P stderr 留存 387,989。设其他外部累计写入为 E6，R6 要求为 1,904,750+4F+E6≤2,097,152 字节。若 E6=0，这套预留容许 28,851≤F≤48,100。取 F=32,768 时，P 预留 1,256,716，四角色合计 1,383,641。全部已列 R6 预留为 **2,035,822 字节**，余 **61,330 字节**。R7 已列共存预留为 **1,912,216 字节**，余 **184,936 字节**。若仍计管道传输后再留存，以最小已证 F=28,851 计两笔的保守上界仍为 2,408,143 字节。这个数字只排除用同一套上界签证，实际超额需要另证。 [数字证书](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

单次留存需要外层独立的受保护文件，启动前核定 File ID 及写入者，P 的 stderr 直接写到该对象。驱动自身使用排他创建，并把子角色错误原始字节保存到内部 stderr.raw，单独的外层端点有独立归属。正式验收须核实际启动句柄、写端终结、完整编码、持久化及原件读回，相关 R2、R3、R8 同步计费。Receipt 自己的同步失败仍按 UNKNOWN。32 KiB 仅适用于已列正常帧后的该条末端故障；原先 4,096 字节的子角色故障转发要求 H 帧体至少 35,312 字节，须另行核证。 [产物独占创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:406) · [子角色 stderr 原件](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1239)

本轮回读确认了已获批权限诊断的 102 次拒绝、5 次成功及其关闭。帧上限、写入结构与资源数字均为条件证书。正式配置、代码、Archive 和目标启动保持待验。

### 空 Archive 正式准备与有效权限验收

研究者按范围 SHA-256 af1b36f69c54f1280339e392a9d3b80b481c85608278e052b2d7c04667e4131a 批准本次准备和验证。实际创建 Archive 根、staging、published、authority。四个对象均回读保护 DACL、所有者及卷序列和 File ID，子目录保持空。执行器沿固定宿主、已存 profile 和正式批准项运行一次。批准、实际结果和完整宿主运行输出已分别固定。 [实际批准](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_PREPARATION_DECISION.json) · [逐项结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_PREPARATION_RESULT.json) · [宿主执行记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_HOST_EXECUTION.json)

已准备映像只读请求 107,313 字节，实际取得 107,312 字节并命中原摘要。一个挂起进程在实际主令牌核验后始终保持挂起。相同实际受限身份的宿主线程完成 70 项打开尝试，其中 68 项返回 Win32 5，2 项只准定位且句柄已关闭。模拟线程确认恢复原身份。相同进程句柄观测唯一终止和退出码 254，登记句柄均已关闭。ROOT、Job、业务驱动和回归计数未动，两个 Policy 正文和 Approval 正文读取计数为零。 [状态账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json)

当前通过的是空目录和已测受限令牌的资格。正式保管的窄写能力、留存主体、Attempt、Grant、Handoff 以及提交和恢复须按真实用途另外绑定。

### 实物绑定后的保管、留存与两个早拒绝候选

把四个目录卷身份、File ID、ACL 回证和两份 7 字节种子的不同 File ID、pin 绑定到 Grant 候选。每份只使用一个独立 POLICY 槽，保留各自排他占位及消费记录；遇到不明启动不复用。两次都没有可交付的 Approval 对象。用于审议的拟顺序号只标识两行，正式 Attempt 等独立权源设立。原件内容此次未读取。 [候选对象逐项绑定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

已测普通所有者对现有四目录有完整控制，适合作为待确认的受信发布及留存方。普通保管执行需单独限到一份已授权输入的只读句柄及一个临时原件的写句柄。尽量复用已留存受限身份，在其写端完全结束后才发布、提交和启动消费方；尚须绑定实际源、互斥阶段和不可复制写端的有效边界。旧保管演练使用另一已清理的临时 AppContainer，提供可行性证据。四个当前保护 DACL 均未设置继承 ACE，实际新槽和文件的保护及同一身份回证须从创建开始单列。 [旧保管演练](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_SCOPED_WRITER_PUBLICATION.json) · [当前目录权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ARCHIVE_NAMESPACE_PREPARATION_RESULT.json)

沿用原合同的下一项检查是将实物和角色落入双 Grant。只授权 Policy 的实际编码、时间域、撤销与当前阶段许可需要按原 M 复算，不能从早拒绝路径推断存在 Approval 访问权。正式 Grant、独立实现与运行执行仍按各自决定。

### Archive 所有者实查与一次保管资格范围

以四个现有目录 File ID 和已测保护 DACL 快照为锚点。只打开 READ_CONTROL、READ_ATTRIBUTES，读取所有者、主组和 DACL。36 项 Windows AccessCheck 复核均允许，覆盖四个目录的创建、列举、删除子项、修改 DACL 等控制位。当前通过的是同一实测普通账户的自主访问控制。完整列表、每项请求值及实际 GrantedAccess 已入锁。首次描述符未取主组，API 返回 1338；补全只读字段后逐项成功，期间无目录、ACL 或正文写入。此前受限进程的对应权限仍据 68 次实际拒绝和 2 次定位允许。普通所有者具备受信发布及留存职责所需的目录控制，同时权限宽于普通保管角色的单对象写入要求。 [说明及完整读回](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json) · [Windows AccessCheck](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-accesscheck)

冻结一次合成验证范围 af7c31dc307b5a5f276c64fc6324d7c0f6babcf5becdb9f43cb34471f5d01ca6。只使用已留存 AppContainer、同一份历史通过的定长子程序和固定 7 字节内嵌样本。先以当前实际受限令牌检查进程句柄复制所需权限并关闭查询所得句柄，避免用文件 DACL 单独推导写端无法转交。在挂起创建时只移交一个暂存写句柄。通过权限核验并关闭宿主的写句柄后才恢复子进程，随后确认同一进程退出和写端闭合。随后用受信账户同卷无覆盖发布，核对 File ID、DACL 和原字节，实测发布文件的受限直接访问，并且只回收该合成对象。卡在权限、身份、写入、同步或退出时按原 UNKNOWN 规则保全事实。案 A、案 B 和 Approval 均不在该诊断输入。 [集中审批包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json) · [进程访问权限](https://learn.microsoft.com/en-us/windows/win32/procthread/process-security-and-access-rights)

子程序及其原始记录已锁。宿主接线、一次范围中源和全部观测的总费用仍须静态冻结，之后集中表决。未执行这项诊断，六个既有实际审批事件保持原有含义，正式权限与运行额度仍待证。

按历史子程序 AST 核对，该子程序对 7 字节合成内容只调用一次写入、一次同步和一次结构化 stdout 发射。以 Windows DWORD 最大 PID、64 个十六进制字符的摘要和 CRLF 计，成功 stdout 上界为 164 字节，正常成功时 stderr 应为空。错误路径仍须由独立端点监督。单路实收超过 4,096 字节、持有者未终结或缺 EOF 时，只能登记未完整，不得以已收前缀冒充全部错误。现有 10,242,551 字节是所列运行包直接读请求、两次对象读回和两路计哨兵观察的合计；静态宿主来源和观测操作仍须核算。 [冻结诊断范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

### 保管资格诊断的宿主冻结

沿用单对象操作摘要 af7c31dc307b5a5f276c64fc6324d7c0f6babcf5becdb9f43cb34471f5d01ca6。宿主从来源锁选取已经验过的 Windows 结构、对象身份、环境及令牌读取帮助定义，子程序仍是原先实测的 615 字节正文。挂起时确认实际角色以及进程复制权限的访问决定。创建后在同一对象另取只读元数据句柄，保留移交给子进程的原 GENERIC_WRITE。宿主确认唯一写端退出和两路 EOF，再做同卷无覆盖发布、两目录同步和八项文件访问回证。合格证据同步后才在已核定同一对象上请求删除。任何失败按已观测事实留存。 [宿主草稿](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_SOURCE_DRAFT.py.txt) · [同一对象重开接口](https://learn.microsoft.com/en-us/windows/desktop/api/winbase/nf-winbase-reopenfile)

完成语法、一次性操作位点、三处批准绑定和 194 项运行包物理目录结构的只读核查。四项内存证据测试覆盖规范记录、短写、分条超额及总额超限。预算为直接读请求至多 15,571,124 字节，合成内容及来源/证据显式写入至多 196,615 字节。包括宿主、外层绑定与记录的列项额度。30 秒观测和 10 秒收尾为程序等待预算，物理 I/O、RSS、全 Windows 调度和正式八类额度另核。 [审批包中的明细](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

本次集中审签摘要为 fa86bf03ead1d9bc712a7a92dc10b86ad7848ad86e0a39773e0e484af29ab0c9。研究者对一次用途表决，当前目录权限方独立确认本次发布和清理责任。仅接受实际正向决定对应的项目。诊断宿主和子进程启动数仍为零，Archive 内仍为空，正式 Grant、实际 Policy/Approval、Attempt 和 Job 各门保持原状态。

外层调用也已完成 PowerShell 语法核验。它只准对草稿绑定两项真实决定与当时来源锁，独占保存执行源，然后只启动一次冻结宿主。独立保存宿主原始两路输出、退出码与时间。每路显式接口最多请求 8,193 字节，最后一字节仅用于发现证据超界；没有实际 EOF 或发生超界时结论保留不完整。与既定一次操作和计费范围一致，未新增目录、扩大角色权限或启动宿主。 [冻结外层源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

### ROOT 外层 stderr 原件的一次留存条件

沿同一晚期 Receipt 故障算例，冻结驱动内 stderr.raw 仍是子角色内容。外层另创建一个专用空对象，通过明确启动句柄绑定 P 的 stderr。冻结 P 给后代只列三条各自新建的标准管道句柄。实际 P 的句柄归属、格式化完整性及任何其他复制须单独核实。若从创建开始的保护限制了其他主体，且实际写端只有外层与 P 两份，则 P 退出并确认其他写能力结束后，可保留一份只读身份锚，允许其与外层写端同时存在，但禁止删除共享。外层通过原写句柄同步同一个文件，再关闭写句柄。基于锚的 ReOpenFile 只授予读共享，成功后再关闭旧锚，由同一个物理对象给出稳定读回。按阶段仅需两条额外具名文件句柄。仍须观察运行时主体、真实读回和关闭。 [后代白名单](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [同物重开](https://learn.microsoft.com/en-us/windows/desktop/api/winbase/nf-winbase-reopenfile) · [同一文件同步](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers)

只做末端保护可出现反例。若 DACL 仍允许额外写者，外层关闭原写端后、取得最终拒绝写共享的读句柄前，该写者可以借中间只读锚允许的写共享修改文件并退出。两条轨迹的最终 File ID、长度和读句柄均一致。此后才计算的摘要只证明当时读到的版本。故最后的只读打开以及摘要无法给出之前的生产者归属，必须保持从创建到读回的写能力约束。 [Windows 双向共享规则](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew)

在完整 stderr 条件上界 387,989 字节下，独立同物读回按 387,990 字节预留，计入一字节结束探测。同步与同物重开不会再向第二个证据文件写这份正文。先前 F=32,768 条件配置的 R6、R7 对应已列预留仍为 2,035,822 和 1,912,216 字节。R2 的完整来源开销、外层回执的其他字节、异常结束和严格时限仍待核。此处为纸面闭合一个证据端点的权限和费用，当前无该端点的正式实现或运行。

### 来源清单、帧上限和证书对读取预算的共同约束

先前 74 项样本之外，冷启动及联动探针观察到 System32 的 apphelp.dll、kernel.appcore.dll、vcruntime140.dll，共 935,576 字节。包内与 System32 的 vcruntime140.dll 均为 124,544 字节，事件句柄读取摘要也相同，File ID 却不同。若同一计费域使用两个对象，按物理对象绑定的证书须分别认证。再纳入联动探针取得句柄的 45 个缓存，合计 1,263,830 字节。此候选并集共 122 项，首次完整校验为 **24,994,301 字节**。联动夹具的临时 EXE 不在清单内。两个普通读取位置已有原绝对路径条目，物理身份仍须核对，普通读取本身另留 26,545 字节。这个数字是所列两次读的费用预留。探针并集供规划，正式四角色的共同依赖须另行实测。 [联动读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_JOINED_ATTEMPT_ORIGINS.json) · [冷启动对象](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_COLD_IMAGE_HANDLES.json)

四次核验都使用同一清单、且只以持续留置复用内容时，完整来源费用为 W+3(W−W_H)。若将全部留置放入 P，假设 P 全进程上限为 32 项，并与已列 16 条显式句柄同时持有，最多剩 16 个来源槽。此时只计来源就要 **33,802,556 字节**，超出 32 MiB 248,124 字节。冻结 Native 登记上限与全进程上限各有独立口径。该下界只排除这里定义的同一 P 内留置配置。 [原并存账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:486)

沿用其他已列预留 4,439,277 字节，再计普通读取 26,545 和迟发故障外层 stderr 读回 387,990。F 从 65,536 降低时，已列管道请求额减少 6(65,536−F)。F=32,768、H=38 时，证书及未计费用前剩 88,331 字节。按固定选定路径、最短整数、紧凑 JSON，来源证书至少 24,563 字节，容量证书至少 2,186 字节。给路径编码采用有利的单字符分隔符，摘掉可变的冻结模块内容，仍有这一长度下界。四角色按原接口各读一对，正文至少 **106,996 字节**。因此 38 槽差 18,665 字节，39 槽才为实际证书比下界多出的部分和其他读取留出 133,414 字节。长度计算在内存完成，无证书或批准对象落地。 [来源与容量证书读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:237) · [复算与来源锁](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

在同一 38 槽及最有利证书宽度下，F 至多 **29,657**。已有 4,096 字节子角色 stderr 的条件反例要求其 H 转发帧体至少 35,312。若两种故障共享配置，38 槽无可行 F，在 F=35,312 已差 33,929 字节。两条故障分支分别核验。在正式来源能排除 45 项缓存的前提下，32 KiB 条件例需 16 槽。若再由实际加载证据排除 System32 CRT，降到 15 槽。共享读取仍须替代冻结代码逐角色复读并保留原认证条件，实际来源、其他读取和正式额度继续核定。

### 同一解释器的缓存前缀与源码编译计费

三组普通只读对照沿用 R62 runtime 导入表并触发一次合成 JSON 错误格式化。标准 -I -S -B 下，启动后审计记录 42 次指向已存在缓存的打开请求和 2 次已有源码请求；45 个报告缓存路径均存在。显式将 -X pycache_prefix 指向研究根内未创建的路径后，观察到 42 次缺失缓存请求、44 次已有源码请求。45 个报告缓存路径均不存在，观察到的模块源码路径和实际解释器保持一致。仅在工具环境设置 PYTHONPYCACHEPREFIX 时，第三组与标准组一致，实际 -I 启用了忽略环境。审计在引导后开始，记录请求与事后存在性。正式 Job、源码驱动和原件均未进入这三次诊断。 [原始观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PYCACHE_PREFIX_PROJECTION.json) · [CPython 命令行](https://docs.python.org/3.12/using/cmdline.html)

冻结 R62 给子角色重新组装参数与环境，两处都不传播该前缀。只给 P 增设该选项时，子角色仍用默认缓存目录。四角色共用前缀需要独立批准的接线或同等可信启动。若前缀位于 BASE 内并持续缺失或受保护为空，当前缓存存在性检查允许该类绝对路径，但仍会查询元数据。这条路径保留解释器绝对地址，Native 加载和正式源证据另核。 [解释器绑定](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:226) · [子角色启动](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:826)

补齐上轮仅移除缓存的费用。将 45 个观测缓存分别映射到源码，44 项已列入来源，ast.py 额外增加 **64,452 字节**。双 CRT 的无缓存候选因此共 78 项，首次读取 23,794,923 字节。保留 32 KiB 帧界、迟发故障与最短证书条件时，只计独立审计读取的最少来源句柄由 16 修正为 **17**。有真实加载证据可以排除 System32 CRT 时，单 CRT 条件例由 15 修正为 16。 [来源与费用复算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

45 份源码共 1,169,345 字节。若加载器和独立核验各读磁盘，且每个角色都从源码读回这 45 项，则合并返回内容会计增加 **4,677,380 字节**，双 CRT 模型需要至少 54 个来源句柄。只计 ast.py 在一个角色出现时为 50。标准 verified open hook 允许核验从真实文件句柄读取的字节，并把同一份字节交给加载器。若能核验实际对象、完整结果和已批准摘要，在这条纸面路线中 45 类加载读继续计费，独立重复审计读可取消，所列双 CRT 条件例回到 17 槽。正式宿主绑定、其他加载器、失败读请求、设备 I/O 和内存仍待验证。 [CPython 读口](C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/importlib/_bootstrap_external.py:1187) · [PEP 578](https://peps.python.org/pep-0578/#verified-open-hook)

### 一次合成保管验证在恢复前停止

按相同审签摘要，收到“批准一次合成验证”和“确认本次目录职责”两个独立答复。宿主和诊断 AppContainer 各启动一次。挂起时核对 PID 23040、创建时刻及预期无能力的实际受限身份，继承表为四个约定句柄。在该受限令牌上下文，OpenProcess 对 PROCESS_DUP_HANDLE 的请求实际成功，Win32 返回记录为 0，查询所得句柄随后关闭。冻结范围要求拒绝，故当场停止。此证据针对实际查询到的权限；没有调用句柄复制。产生允许的实际进程安全描述符当时未采集。 [原始内层日志](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_RESULT.jsonl)

诊断进程从未恢复。唯一终止及同一进程退出码 254 已确认，观测线程恢复身份，已登记句柄均关闭。内层两路管道 EOF 已确认，原字节为空。外层宿主退出码为 1，已收 stdout 的 323 字节可解析并绑定已同步日志的摘要，外层 stdout 未确认 EOF。外层 stderr 已确认 EOF。该收尾缺项独立保留。 [外层原始两个通道](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_HOST_EXECUTION.json)

暂存内保留本次同一 File ID 的零字节合成文件。运行包显式读请求为 10,234,341 字节，三份留存执行和证据文件合计 44,814 字节。无样本写入、发布或回收删除，实际 Policy/Approval、Attempt、Grant、Job 和回归均为零。显式事件账与 Win32/.NET 内部读取分别管理。一次范围已经用尽。旧审批和本次执行均已入来源锁。 [两项决定及结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

### 挂起进程创建权限与外层日志收尾的修正证据

执行源以空的进程安全属性创建子进程。官方接口在此情形使用默认描述符。实际许可来自哪个 ACE 或其他权源本次未观测。候选使用创建时保护 DACL，普通目录所有者只获等待、查询、读取安全描述符和终止权。Owner Rights 条目只授予读取，SYSTEM 保持系统职责。用实际普通账户的识别令牌对内存描述符做 11 项 AccessCheck。四项预期职责获准，PROCESS_DUP_HANDLE、WRITE_DAC、WRITE_OWNER 等七项拒绝。此次检查未对任何进程应用描述符。下一份范围须在实际挂起对象上回读 descriptor，并用已绑定受限令牌重新获得权限事实，再判断是否恢复。 [候选及逐项结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json) · [创建时进程安全属性](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw)

外层证据中的 stdout 323 字节可核对日志摘要，但没有观察到 EOF。冻结单字节循环每轮都会休眠。一个条件反例令 323 字节和 EOF 起初都可用，一次异步调用在下一轮才可见，每轮间隔 15.625 ms。第 10 秒只能处理 320 字节，EOF 至少在 10,109.375 ms 才能确认。这是对控制循环的反例，实际系统缺 EOF 的根因仍未知。候选应按异步读取完成信号推进两路，沿用请求总量和真实 EOF 判据。未知尾部继续保留，原报告不改。 [原外层回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_HOST_EXECUTION.json) · [有界等待接口](https://learn.microsoft.com/en-us/dotnet/api/system.threading.tasks.task.waitany)

此次只完成权限候选和计时反例。旧空文件仍按 File ID 保留。没有启动修正诊断，也没有补写新的批准事件。

### 合成保管修正复测的冻结范围

V2 在唯一新挂起进程创建时明确设置保护 DACL，并从原有进程句柄回读所有者、主组、保护状态及 ACE。回读失败或与预期不符时保留已取得的 ACE 原字节或失败状态。随后对同一实际受限令牌核对六项进程权限，任一结果与预期不符即在恢复前停止。V1 的空文件、记录和执行源继续保护，V2 只使用新文件名。内存用例验证读回匹配、摘要不符、ACE 超限和接口失败。 [V2 草稿](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt)

外层保持每路最多一个读取，已经就绪的数据立即取回，等待用完成信号或有界进程查询。原两路字节、实际退出与真实 EOF 仍独立核验。纯内存的 323、8,192、8,193 字节对照覆盖普通、刚好在界内和超界三个结果。待完成任务和实际已完成任务的选择也已核验。显式读请求及写入上限仍分别为 15,571,124 和 196,615 字节。元数据新增只核实际进程 descriptor 和旧失败文件；旧文件不读取正文。 [来源与回放](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

审签摘要为 a37bbd053d0a018270d24abd2db5144860ed5ace34e0c38167b97bc8e8a7ad3f。用途和本次目录责任分别决定。V2 启动、目录权限实际修改和正式 Grant、原件、Attempt、Job 的新增数目前均为零。 [完整复测范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

### G4 同一次文件读取的标准 CPython 证据

等待 V2 审签时，使用隔离的普通解释器验证 PEP 578 标准接口。进程初始化完成后登记 verified open hook。测试只创建一份 35 字节的 CRLF 合成源码。标准 SourceFileLoader.get_code 先遇到受控的缺失缓存，然后通过已登记读口打开该同一文件。正例请求 36 字节并返回 35，读前后的卷和 File ID 一致。核对预先固定的 SHA-256 后，将同一份原字节交给标准编译入口，摘要及源码字节完全匹配，合成常量按预期执行。错误摘要对照仍只读取一次，编译调用数为零。只删除实际核验属于本次的合成文件。 [原始结果及复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_CPYTHON_VERIFIED_SOURCE_READ.json) · [PEP 578](https://peps.python.org/pep-0578/#verified-open-hook)

该合成观察证实核验和编译可以共享同一返回字节，读取本身依旧计费。钩子登记发生于启动完成后，初始化读取和系统 DLL、原始输入及普通诊断读另有合同，不能从此处推导全部来源闭包。相同数据的驻留、复制和退出成本继续单列。V2 和正式驱动启动计数仍为零。

### 初始化阶段同一次读回完成来源核对和编译

用独立普通嵌入式 CPython 夹具，在解释器初始化前登记标准 verified open hook 及编译审计。仅允许固定解释器的三个已锁编码源文件，缓存前缀始终不存在。每个文件由同一个句柄查询卷与 File ID，返回原字节后用 Windows SHA-256 核对先前固定摘要，再把同一份原字节交给 CPython。三次显式读取请求 **22,569 字节**，实际返回 **22,566 字节**。三个编译事件均发生在 Py_InitializeFromConfig 返回前，入口字节与读回原文逐字节一致，主脚本随后以 37 退出。 [真实记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_CPYTHON_PREINIT_VERIFIED_READ.json)

错误摘要对照在第一份文件读回后停止，初始化失败，编译及主脚本次数为零。正负两次的第一份 File ID、大小和摘要一致，改变的仅是预期摘要。早先工具构建因链接器默认临时路径不可写返回 LNK1104，未启动样本。将 TEMP/TMP 明确限制到本次拥有的临时目录后，离线构建及普通对照完成。所有已确认拥有的构建文件已清理，绑定输出、C 源码和实际 argv 保留。 [同份构建及回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_CPYTHON_PREINIT_VERIFIED_READ.json)

本结果把同次读取的证据向前推进到固定的解释器初始化阶段。源读本身保持计费，夹具另有 22,569 字节的 C 留存缓冲，交给解释器的对象、动态映像和实际编译内存继续单列。正式 G2 执行须另验实际 P 与子角色的加载源、保护与批准链、引导中原生 DLL、其他代码及普通读。当前冻结 R62 路径和正式源码均保持原样，V2 审签仍待决定。 [标准接口](https://peps.python.org/pep-0578/#verified-open-hook)

### 同一次启动的 PE 文件对象、源码和真实退出

用已经锁定的 Win32 调试事件观察和 G4 启动前文件核验夹具同测。外层读取创建及加载事件提供的实际文件句柄，按卷与 File ID 去重，并在读取前后核对同一对象。启动程序自己报告的 PID 和完整 64 位创建时间与独立创建事件一致，三个编码源文件读取的摘要与实际编译原字节均匹配，独立退出为 37。确认证据的那次普通运行记录 25 个调试事件，其中 17 次包含映像记录，对应 **17 个不同映像文件**。 [原始调试和读回记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREINIT_SOURCE_AND_PE_SAME_RUN.json)

映像核验读取请求与返回都为 22,006,784 字节，345 次显式内容调用。启动前由留置句柄保护的启动程序路径预读为 17,920 字节；三个启动源码的请求另为 22,569 字节。因此本次已列三类正文请求总和为 **22,047,273 字节**。启动程序的两份实际完整读取分别计费。实际 System32 的 apphelp.dll、vcruntime140.dll、kernel.appcore.dll 同处本次记录。这里的调试和源码观测不能替代正式启动前签发，也未计系统隐含 I/O、外层过程加载或全系统失败和退出。 [逐文件记录和复现命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREINIT_SOURCE_AND_PE_SAME_RUN.json)

首次同类观察的工具摘要经过 JavaScript 数值转换，丢失了 FILETIME 低位。第二次普通诊断直接保存原始观察输出并由 Python 按整数核对。首次仅作为过程说明，两次的拥有临时夹具均已清理。旧保管探针与 V2 审签保持原状态，正式执行计数仍为零。

### 准备运行包的全部标准导入与合成异常同次取证

在持有清单的普通嵌入式 CPython 中，使用已准备的无缓存运行包，从实际打开句柄对照原清单的物理 File ID、长度及 SHA-256。执行 R62 标准库导入序列和一次合成 JSON 解码异常的格式化。177 份允许源码中实际读取和编译 **45 份**：引导中 3 份，正常 runtime 到就绪共 44 份，格式化另外读了 ast.py。编译输入皆等于各自同次取得的原字节。全部源码请求 **1,169,390 字节**，返回 1,169,345 字节。异常还发出了两次普通打开请求，分别为 json/__init__.py 和 json/decoder.py。这里只有请求和文件名，其返回量与源码校验分开。 [完整读取与编译事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_RUNTIME_IMPORTS_AND_PE.json)

同一次实际运行核验 19 个不同映像对象，含准备路径的 python312.dll、python3.dll 与 _queue.pyd。动态映像清单无 _hashlib.pyd、libcrypto-3-x64.dll 或 _ctypes.pyd，Python 侧确认使用内置 _sha2。确认 64 位进程创建时刻的全精度、映像句柄与进程自身输出一致，独立退出为 37。已列 PE 复核、启动器预核及来源单次读共 **23,465,038 字节**。在四角色各跑同样普通导入和格式化、PE 核验可靠共享一次且启动器预核一次的条件下，只计这三项须 **26,973,208 字节**，32 MiB 尚余 6,581,224 字节。四份独立 PE 扫描在该条件域仅映像就需 88,785,280 字节。此处的正式配置尚未启动，未把前述数值当成正式 R2 上界。 [逐事件、预算和复现实验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_RUNTIME_IMPORTS_AND_PE.json)

正式 Native 接线、启动前授权、普通读取实际返回字节、其他失败路径和外层收尾仍须验收。本轮仅使用已准备运行包的软件文件，没有启用正式驱动、读取 Policy/Approval 或触发 V2。普通诊断临时目录已回收。 

### 异常格式化两份普通源码的读回口径

对同两份准备包文件作独立普通读取。工具使用与准备包同摘要的 tokenize 实现，观察其真正取得的 FileIO 对象。两个卷和 File ID 均与同次联动记录的源码事件相符，全部字节及 SHA-256 也相符。两份原文实际合计返回 **26,545 字节**。其中两次 readinto 合计请求并返回 16,384 字节，其余 10,161 字节经两次 FileIO.readall 返回。逐片重建了每份原字节，文本解码也与标准包装结果一致，两只句柄都已关闭。 [原始普通读回](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_ORDINARY_TWO_BODY_READS.json)

首次仅观察 readinto 会遗漏 readall 的返回，故不作为完整证据。补充同一方法的观察后，仍不能把 readall 返回长度当作其内部 ReadFile 的全部请求尺寸。这一结论适用于独立工具对所列两份实际对象的读回，之前同次异常进程保留的仍是两个打开请求。正式 R2 如需合计全部原生请求，须使用可核的有界读口或另证库内部费用。两次独立普通工具均无文件写入，正式执行仍为零。

### 两次普通文本读回的源码级请求式与有界复现

按固定版本的 CPython 源码，FileIO.readall 在稳定普通文件上取得当前位置和文件大小，分配剩余 S 加一字节。对已观测的两文件，S 分别为 5,828 和 4,333。一次拿齐剩余字节时，读完还会发出一字节的 EOF 检查。与先前每文件 8,192 的 readinto 合并，两个成功序列分别是 8,192、5,829、1 和 8,192、4,334、1，共 **26,549 字节**。用本机同一已锁 UCRT 的 _read 显式重放得到这些返回及 EOF，两个 File ID 和完整原字节摘要仍匹配。这个实测只针对明确的 CRT 重放；原 FileIO.readall 的内部调用仍按源码条件推导。 [CPU 源码与实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_ORDINARY_READALL_MODEL_AND_REPLAY.json) · [CPython FileIO](https://raw.githubusercontent.com/python/cpython/v3.12.14/Modules/_io/fileio.c)

若每次成功可以只返回较少字节，设 q 次正量返回合计 S。第 i 次前已用量至少 i−1，故含末尾 EOF 的请求上界为 q(S+1)−q(q−1)/2+1。这是无重试且大小稳定的抽象短读会计，最宽可得两文件合计 26,401,864 字节。未据此声称 Windows 同一稳定文件实际出现该序列。文件扩张、未知重试和底层设备 I/O 不由该式覆盖。正式路径应按实际证据预充请求额及次数。 [方法与条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_ORDINARY_READALL_MODEL_AND_REPLAY.json)

两文件还用各一笔有界 ReadFile 独立实测，请求数值由旧尺寸加一固定，总请求 **26,547 字节**，实际返回原 26,545 字节。该结果使保留标准解码、改用有界输入的候选具有明确可计费入口。已有四角色条件组合可分别加入一次或四次普通费用，但未取得正式所需的其他对象、原生调用和外层结束证据。两组只读独立诊断均无真实输入、ACL、V2 或 Job 操作。

### 无 ctypes 准备包的 Win32 入口与实测模块归属

从冻结 R62 的 Native 签名表提取 24 个符号，在普通嵌入式准备包的同一次运行中解析。21 个地址归属 Kernel32，进程属性列表的初始化、更新和删除三个归属 KernelBase。每个地址来源都与独立调试事件实际映像的 File ID 和 SHA-256 匹合。随后实际调用五种只读进程查询。PID 与完整创建时间仍与同次外部记录一致，进程仍活跃的退出码字段为 259。短路径缓冲对照在调用处立即取得 Win32 122。最后真实退出为 37。作业创建、终止及其他有副作用 API 均未调用。 [同次实际入口、映像及退出](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_NATIVE_RESOLUTION_AND_PE.json)

同次普通 fixture 仍有 45 个实际源码对象，19 个不同映像。除启动器外的 18 个映像物理身份与摘要与前次准备包实验完全相同。新增编译探针使启动器增长 3,072 字节，因为已列路径预核及映像读取各计一次，三项正文请求由 23,465,038 增到 **23,471,182 字节**。该数据支持不依赖 ctypes 的 API 解析方案，正式接线仍须保留原返回槽、成功/失败时序、GetLastError 与清理语义。 [读取及范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_NATIVE_RESOLUTION_AND_PE.json)

编译器产生了额外的 exp 和 lib 文件，原保守清理分支保留全部。后来自动审批拒绝了对该临时目录的清理操作。只读核对了已知七份文件，另发现一个未打开的 Microsoft 子目录。没有删除其中任何对象。原始运行仍已结束，V2 及正式执行计数保持为零。

### 冻结 R62 的文件和管道请求额与返回量

普通文件计数当前加的是返回字节，显示值不能直接作为请求额。用冻结函数的内存替身跑两份合成文件，预算 3，文件大小 1 和 2，请求分别 2 和 2，返回账记 3。若第二次关闭抛错，实际请求前缀相同，账面只记 1。一般在某角色从入口起已预充固定返回额度 B、串行且末次异常后不再读文件的前提下，若实际下发 N 次 FileIO.read，则请求总和至多 B+N−1。每个成功读最多有一字节的额外请求，耗尽 B 时最后一个成功读没有额外字节。若最后是异常请求，则它至多取此前返还预算的剩余量。该式按 FileIO.read 接口下发计量，底层重试和读取前预算未知仍须检查。 [冻结读函数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130) · [内存复算和证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R2_REQUEST_AND_RETURN_ACCOUNTING.json)

自有普通匿名管道交付一个合成字节。两次实际 ReadFile 都请求 4,096，第一次成功返回 1，第二次返回 Win32 109 和零字节。两个句柄均关闭。以前 4O+3E+6max(4,F)+12,288 一式约束的是已列捕获和末次可能返回量。若此前把它作为完整请求预留，须替换。设 L=max(4,F)，可以按已捕获正量读和每端最多一次未捕获的尾部请求，分别计 L(4O+6) 和 4,096(3E+3)，再与实际非清理 Native 调用数量上限合用。该宽式不声称抽象最坏分拆在实际 G2 中可达。 [源读取点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658) · [自有管道实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R2_REQUEST_AND_RETURN_ACCOUNTING.json)

若分别保留帧读取中所有已捕获正量短读的请求差额 Wf，则另一有效上界是 4O+6L+4,096(3E+3)+Wf。沿用 O=92,905、E=1、F=32,768，即使暂置 Wf=0，旧合账的 580,519 也须改按 592,804 字节，为当前假设多留 12,285。其他条件相同的 H=39 算例给尚未核证费用的余量从 133,414 变为 121,129，实际帧短读另扣。H=38、F=28,851 的较宽松证书例仍差 7,448。这些数字是保守预留算例，正式批准与物理请求的完整度未改变。创建 IO 账目发生在候选下发之前，未知记录不能当作真实下发，也不能视作零成本释放。正式版本须在动作前独立预充请求额，把已证实下发与可证未下发区分；记录返回及余下未知结果。

在限定成功前缀中，可以进一步按帧自己的大小计算短读差额。一个 n 字节组若分 q 次正量返回，请求至多 qn−q(q−1)/2。第 k 个额外调用的增量为 n−k。每组增量递减，取各组中最大的 K 个增量即给出抽象上界，可为并列项选择保留组内前缀的顺序。四角色 14 帧共有 28 个头/体组，已列正常线上上限为 130,556 字节。只在这 28 组有正量捕获且各端终端请求独立留额时，指定 F=32,768、E=1 的管道基础请求为 351,740，另加这些短读增量。内存枚举了 448 个小形状与精确最大值核对。沿先前最短证书算例，H=39 时短读预留前剩 362,193 字节。若其他未核费用暂置零，至多 12 个额外正量读时该条件上界仍留下 16,059 字节。这里没有证明正式系统只会出现这 14 帧或已执行 K 门。无法排除额外帧、失败或其他读取时，须回到通用请求预留。 [公式和条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

### R5 的源码对象、队列准入与证据物化

用固定 CPython 的相同 32,768 字节 JSON 比较平坦字符串与包含空字典的数组。单帧解码后，按去重的可达 Python 对象计，分别为 33,027 与 794,910 字节。保留两个队列项及其原始捕获副本的内存示例分别为 197,443 与 **1,721,209 字节**，两例线上字节均为 65,544。该计数来自 sys.getsizeof 所覆盖的对象，不含解析暂存、内存分配器、栈、映像和进程峰值。输入是内存合成数据，尚无授权是否允许实际 G2 Worker 出现此类语义体的结论。 [本机对象观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_JSON_OBJECTS_AND_QUEUE_ADMISSION.json)

用冻结 Bus 源和内存替身再核队列条数为 1 的拒绝。第二帧到达 put_nowait 时未入队，但两帧解码图已经占 **1,589,820 字节**，随后才记录 Full。源顺序为先捕获和解析，再尝试入队，故 R5 须独立覆盖读线程解码中的对象。冻结 Evidence.write 也会在产物预算检查前重编码数据；内存对照以 64 字节 cap 拒绝时，已产生 32,769 字节的编码结果，无平台写入。磁盘封套不能用于证明此前的内存占用。 [读者顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:735) · [产物检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:427) · [内存回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_JSON_OBJECTS_AND_QUEUE_ADMISSION.json)

本机 bytes.hex 的紧凑 ASCII 字符串对象尺寸为 41+2n 字节。在保留原始捕获及独立读写 Hex 的窗口，若捕获与已记录返回同为 R，写出正文 W，则仅这些内容为 3R+2W。旧名义四帧参数 R=92,905 与 P 的 W=3,631 对应 **285,977 字节**内容，尚未计对象头及其他副本。实际峰值还须核合法结构、在途读、日志与编解码暂存、P 控制器和外部宿主，并区分 Python 记录对象、私有提交和 OS 工作集。此次未执行原驱动或创建 Job，R5 正式额度和 V2 审签保持未决。 [保留的原始与 IO 记录](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1237)

### R5 固定 JSON 扫描器的对象边界

固定 Windows x64 CPython 3.12.14 的默认 C 扫描器，对 n 字节正文成功返回的 JSON 图按去重 sys.getsizeof 求和，得到 **62n 字节**上界。容器按各语法层的标点、键值字符串按引号与原始字符、原子按 token 分开计费。精确 Unicode 键的无删除 combined dict 由源码的空表、扩容和已有键覆盖分支锁定。字典一次初始分配每键最多 120 字节，列表的附加槽位最多每项 32 字节。保留了 0 至 65,536 项的容器观测与 1,042 项图核验，覆盖 Unicode 转义、四种编码和重复键。 [定理、源锚与原始结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_JSON_DECODE_SIZE_ENVELOPE.json)

冻结 Bus 先把已读正文累计到角色自己的 raw_out 再解码。因此原始帧的成功返回图总量至多 62O，O 是该角色的 stdout.raw 额度，含入队拒绝前已经成功构造的对象。每次 relay 子正文长度不超过父正文的一半再扣 4 字节帧头。每个出队根只沿一条 unwrap 链消费，故含 relay 的成功图至多 124O。名义 O=92,905 时分别为 **5,760,110** 和 **11,520,220 字节**。 [冻结帧读口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:735) · [relay](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:871)

语法错误前的完整或部分容器、完成的标量及本次 C scanner.memo 共用 **120n+64 字节**的结构子界。对已提交的列表元素计左括号与前导逗号，字典增长计冒号，memo 的键表增长计首次键 token 的两侧引号。Unicode 源串、转义字符串 writer 和字典扩容的新旧表另列。14 组普通跟踪中，32 KiB 的重复键例只返回 487 字节对象图，此前观测到 113,187 字节的 tracemalloc 峰值。尾部多余字符例触发 JSONDecodeError，异常观测点仍有 829,434 字节被跟踪。剩余工作包括数字和字节解码暂存、异常与 traceback、证据重编码，以及实际进程提交和工作集。V2 审签、八类正式额度及正式运行计数保持原状态。 [逐项观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_JSON_DECODE_SIZE_ENVELOPE.json)

### R5 证据合并、排序和 ASCII 编码的前置物化

Evidence.write 的 JSON 路径依次持有旧 bytes、解码字典、合并输入与新编码结果，随后检查该产物上限。对于来自 canonical 的合格对象，若旧参数宽度为 W0、上下文 canonical 宽度为 C，二者均含 LF，则合并后的宽度至多 **W0+C−2**。键重叠时由入站对象决定取值，重复键归并后尺寸非增。75 组普通对照全部满足，其中 25 组达到等号。这个子界把待证明的输入宽度置于容量检查之前。 [冻结写口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:427) · [逐式证明、回证及复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_CANONICAL_ENCODER_COMPONENTS.json)

C 编码器为一个 m 项 exact dict 预分配排序列表和 m 个二元组，按本机布局合计 **56+64m 字节**。在成功产生 E 字节 ASCII 正文的调用，按每项独占的四个标点，可统一按 30E 计这些对象，另外计费 Timsort 动态区和循环路径 marker 字典。ASCII 输出的逻辑 writer/令牌及完稿/UTF-8/LF 共存亦已有独立子界。排序项数从 1 到 4,096 的七个窗口已核验。失败前缀仍需按已到达的原容器计，并为 traceback 保留、初次异常格式化及进程峰值补证。V2、正式 G2、Job 和回归计数保持原值。 [编码预算证明及原始观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_CANONICAL_ENCODER_COMPONENTS.json)

### R5 文件解析失败的 traceback 保留与诊断宽度

冻结 main 构造异常组时保留实际原异常。CPython 的默认 JSONDecoder.decode 在检查尾部多余字符前已给局部 obj 赋值。异常组沿 error → traceback → decode frame 可以同时保留这个对象图、解码源串和原始读取帧中的 bytes。用冻结 main 及 admit 至第 189 行的源码片段和合成内存替身核验五个分支。同为 128,000 字节、同在位置 127,999 失败的两个输入，诊断记录均为 1,196 字节，组格式化样本均为 1,949 字节，两组结果逐字段摘要相同。两条已完成前缀的对象图分别为 **56** 与 **3,081,624** 字节；合计 raw、doc 和得出的图后是 **256,130** 与 **3,337,698** 字节。另观测 UTF-8 解码失败可留下与源不同身份的第二份 bytes。以上是本机对象图计量，正式进程提交和工作集另核。 [持有关系、输入摘要和复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_FAILURE_TRACEBACK_AND_PARSE_WIDTH.json)

Policy 和 Approval 的 128,000 字节门在取得返回正文之后、进入相应 JSON 解析之前。前置读取缓冲按 read_input 原额度及单字节哨兵计，证书和子角色 claim 解析另按具体宽度。给定已到达的文件正文顺序，若先前成功解析的字节和为 W_prev，本次解析 n 字节，则不含原缓冲、后续对象变更和进程内存的结构子账可用 **62W_prev+120n+64**。Extra data 在异常保留窗口内持有的本次完整图可用 62n 单列。capacity_certificate 的 whole_process_memory_bound 申明在文书解析之后核验，事前内存要有独立来源和宽度。 [读取阶段与量词](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_FAILURE_TRACEBACK_AND_PARSE_WIDTH.json)

单个默认 C JSONDecodeError 在冻结源码、无可见异常链及额外注记的条件下，诊断嵌入 JSON 的宽度至多 **1247+399h+6·digits(n+1)**。h 为冻结驱动帧数，三种标准库帧位置合计 836 字节。Bus.reader 的本地 catch 用 h=1、n≤65,536，得 **1,676 字节**，另留 last_raw_hex、真实源对象、格式化临时和终端费用。外层 AVAILABLE_ROLE_CHANNEL_PREFIX 的完整 repr、跨生产者保留与 Windows 实测仍须合账。 [定宽证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_FAILURE_TRACEBACK_AND_PARSE_WIDTH.json)

### R5 外层角色前缀的 repr 与默认 C 终端输出

固定 CPython 3.12.14 自带 sys.__excepthook__ 通过 PyErr_Display 进入 C 组格式器。Python traceback.format_exception 的既有证书继续只适用于经绑定的 Python 格式器。C 路径分别写入成员边距、类型、冒号空格、原消息和换行。直接执行的 R62 中，AVAILABLE_ROLE_CHANNEL_PREFIX 的 Refusal 消息若有 u 字节 UTF-8，标准 Windows 重定向 UTF-8/CRLF 流的该成员线为 **u+17 字节**。普通内存核验中，大样本的消息为 **382,172** 字节，成员线为 **382,189** 字节。C 口的消息写与终止换行互相独立，Python traceback.print_exception 则把整条成员线交给一次文本写。 [C/Python 分片回证与源锚](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_ROOT_REPR_AND_C_TERMINAL.json)

main 所构造的两个 Hex 字段各在赋值时持有不可变副本。emergency、pending 和 I/O 账仍按共享引用进入 repr。用最终化替身得到原 Hex 仍是 7 字节、原 raw 已增长至 8 字节且 I/O 的后加记录被显示的同一次内存观察。该性质要求对成员里的字段分别按实际取值点或最坏允许前缀计费。设已复制 raw 字节总量为 B，该成员精确 repr 宽度是 **151+2B+Σ(w_X−2)**，X 遍历三个容器字段，w 选其原 repr 的字符或 UTF-8 宽度。已知原错误、traceback 及其他角色数据继续计共同保留量。 [字段身份与结构算式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_ROOT_REPR_AND_C_TERMINAL.json)

固定内建容器的 repr 计费可沿活跃路径摊到最终字符。容器的预留最小量可分别由自身标点计，正在构造的各层前缀也互不重合。对 r 字符、最大 D 层活跃 writer，Windows 内部的逻辑 writer/已完成子 repr 保守界为 **120D+60+28r** 字节，ASCII 专用为 **82D+41+7r**，另加 repr 路径指针列表和数字字面暂存。默认 C 写入期另有消息、UTF-8 编码与标准文本层的短分片合并。当纯 ASCII 的 r 达到实际 chunk_size 且标准输出条件成立，这些特指大对象用 **74+2r** 字节计，标准 BufferedWriter 固定缓冲、共享输入和 Windows 内存另计。该成员构造和写入依序发生，可以分别求新增峰值。 [空间证明和 528 个算术对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_ROOT_REPR_AND_C_TERMINAL.json)

已有 Receipt 同步失败条件算例预留外层 stderr 387,989 字节。完整 C 组壳和主 OSError 的冻结 traceback 仍须换用 C 路径复算。默认 C 在终端写失败时还可能调用 _PyObject_Dump 并直接向 CRT stderr 输出 lost sys.stderr。此故障路径须独立处理，真实完整性依靠外层原字节、退出和失败观察。 [适用宽度及下一项检查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R5_ROOT_REPR_AND_C_TERMINAL.json)

### 默认 C 终端下的 Receipt 同步失败复算

沿用已冻十四帧和收尾完成的条件，主异常为最后一次 Receipt fsync 的无路径 CRT OSError，其它到达终端的成员只有 AVAILABLE_ROLE_CHANNEL_PREFIX。默认 C 固定组头、两个根帧、根消息和分隔至多 **780 字节**；主 OSError 的标题、五帧和消息至多 **1,364 字节**；角色前缀整行至多 **384,676 字节**。实际内存替身用固定的七个源帧和独立无路径 OSError 复核，C 输出按标准 Windows UTF-8/CRLF 投影为 383,947 字节。完整正常终端上界为 **386,820**，原预留 **387,989** 可覆盖并余 **1,169**。继续以一次完整目的地和原有其余前提计算时，名义 F=32,768 的 R6、R7 候选为 2,034,653 和 1,911,047 字节。正式继承、落地和真实退出仍须核对。 [完整分项和合成回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DEFAULT_C_LATE_RECEIPT_TERMINAL_AND_R2.json)

同一组若在普通写入中途失败，默认 C 可在已写前缀之后用 CRT stderr 追加对象 dump 和 lost sys.stderr。这一趟 repr 与固定标记的条件上界为 **385,023 字节**，两条路径的序列化体合计上界为 771,843，最后 flush、真实部分写和实际留存另计。一个纯事件算例为写完合成组的前缀、在最后分隔处失败，随后把 CRT repr 完整送达同一收取者，则仅已写前缀与 repr 已有 766,184 字节。该算例没有触发真实终端故障。原正常限额不能直接用作这个双路径域的证书。 [CRT 退化形式及计费边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DEFAULT_C_LATE_RECEIPT_TERMINAL_AND_R2.json)

C traceback 为这七帧各打开同一固定源码一次，从 offset 0 读到对应行，七个必需源码前缀合计至少 **384,852 字节**。同次只读观测记录了 **49 次** readinto，合计 **401,408 字节请求、396,778 字节返回**，七个 FileIO 对象均关闭，插桩与普通 C 输出一致。CRT 编码探测中的复制 fd、读请求与失败清理保持独立。H=39 的 122 对象模型即使释放原普通读取的 26,545 字节与一份外部 stderr 回读可省的 1,169 字节，仍差 **11,501 字节**。同样本和四轮回读前提下，H=40 可比 H=39 省 139,179 字节，完全不抵扣时余 **99,964 字节**，至多覆盖三次最坏额外正量短读并留下 13,417 字节给其它费用。此候选仍需真实 R3 生命周期与剩余开销证明。 [逐帧 I/O、旧预留重算与 H 敏感性](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DEFAULT_C_LATE_RECEIPT_TERMINAL_AND_R2.json)

### 冻结四份来源复读、R3 持有者与 CRT 编码探测

四角色沿冻结源码用同一已绑定 Policy、Approval 和来源表进入 admit。每角色都逐项执行 pinned，从独立读取到摘要核验全覆盖。额外共同固定输入至少为驱动 72,802、解释器 107,312、实现授权记录 24,555 和 R61 决定 8,792 字节。若共同表字节和为 W，四角色成功的必要条件为 **4(W+213,461)≤33,554,432**，即其它费用前 W≤**8,175,147**。当前 122 项样本 W=24,994,301，必要返回量已达 **100,831,048**，超上限 **67,276,616**。持有同一文件句柄不会删除这些显式读取。此前 H=40 的节省仍适用于允许以真实外部版本证据替代完整重读的条件模型。正式闭包是否能合法缩小，需要按模块和证书条目逐项证明。 [冻结正文、复算和范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R2_R3_SHARED_SOURCE_AND_CRT_HANDLES.json)

若保留 H=40 条目跨全部四个验证点，L 创建挂起 W 的 37 条登记、继承或 P 产物流与它们同时存在。四角色加来源持有者的已列并存下界是 **77**。源码把单角色 Native.owned 上限限制到 32，40 个外部条目须有独立实际持有者、身份和生命周期。若 P 同时拥有它们，已有 16 项峰值与留置项合计至少 56，仍须加隐式资源。这次由排序表核对第 40 项是 46,393 字节的 traceback.py，默认 C 终端重开的是冻结驱动源码，后者的保护另外计。终端阶段的临时句柄与前一出生峰值依真实时序合账。 [持有者、并发下界及来源身份](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R2_R3_SHARED_SOURCE_AND_CRT_HANDLES.json)

同一固定七帧的普通默认 C 输出增量为 56 次读取、425,450 字节返回。扣掉逐帧明确记录的 49 次和 396,778 字节后，编码探测独立贡献 **7 次、28,672 字节返回**，逐帧对照均为 4,096。已观测主读取请求仍是 401,408 字节，故这次两分量合计的已知请求下界为 **430,080 字节**。另以同一锁定文件及 UCRT 复核复制所有权，全进程相对句柄数顺序为 **0→1→2→2→1→0**。两个不同句柄同卷同 File ID，正常 fclose 后原句柄仍有效。实际编码探测的独立原生请求宽度和异常清理继续另证。加这笔已知费用后，摊还模型 H=39 的乐观缺口升到 40,173；H=40 无抵扣的余量最多 71,292，两次最坏额外正量短读后尚余 13,593。 [同次全进程计数、独立复制生命周期和舍入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R2_R3_SHARED_SOURCE_AND_CRT_HANDLES.json)

### 冻结模块条目与外部 PE 来源的分账

verify_module_origins 分别要求绝对 __file__、当时存在的 __cached__ 和 frozen 名称清单。某 frozen 模块同时携带绝对路径时仍计正文。原生扩展若出现在 sys.modules 的绝对 __file__ 下也须进入 origin.files。解释器和 SELF 等已独立 pinned 的固定正文沿用原账。没有模块文件属性的 PE 依赖，可由外部可信来源负责证实实际映像。该外侧仍须核定实际加载对象、使用时点和全部费用。 [冻结校验](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:163) · [分账证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_MODULE_ORIGIN_SPLIT_AND_PE_REPLAY.json)

普通诊断复现冻结 runtime、argparse、ctypes 及 msvcrt 的导入前缀，采用与子角色一致的隔离选项和两个环境键。可比校验状态见 **66 个模块文件 1,984,226 字节**，**50 个缓存文件 1,295,118 字节**，不重叠合计 116 项 **3,279,344 字节**。另一普通调试子进程使用实际加载事件 hFile 完整核验 13 个选定映像。两份诊断之间的范围内卷号、文件标识、映射路径和 SHA-256 逐一匹配。正式四角色和同一 Attempt 仍须独立核验。 [两组观察与身份证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_MODULE_ORIGIN_SPLIT_AND_PE_REPLAY.json)

维持上述标签及四角色读法，外部账去掉解释器和五个已列入模块的 pyd，外部只另外完整读一次 python312.dll、libcrypto、KernelBase 和 UCRT 即需 20,676,704 字节。加模块及四类固定正文至少 **34,647,924 字节**，超 32 MiB **1,093,492**。仅移除已观察缓存并保留同一 66 个绝对模块路径时，另七个实际 hFile 对象各完整读一次，联合下界 **33,620,580 字节**，仍超 **66,148**。两式均尚未计控制文书、余下 PE、普通来源读取、管道和终端。结论限定于这些运行前缀和外侧正文整读路线。 [算式及原资源范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_MODULE_ORIGIN_SPLIT_AND_PE_REPLAY.json)

七个锁定外部 PE 的属性证书表占 **299,912 字节**，全部在头部与节的原始文件区间之外。微软 PE 规范明确属性证书表不作为映像内存加载。映像视图缺少这些文件 SHA 所需字节，复用已验完整正文须另证授权、持续防改及实际加载身份。 [PE 文件结构及原文定位](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_MODULE_ORIGIN_SPLIT_AND_PE_REPLAY.json)

### 外部 PE 完整字节证明的受保护复用

旧 13 项实际 hFile 证据可证明旧观察时的完整正文和映像来源。相应事件句柄已关闭，未证明到后续指定加载的保护连续性。正式复用要求获准的完整读证，可信持有者在读取前建立并持续保持对象防改，实际使用时以同进程身份、映像区段和有效 hFile 核准同卷同 File ID。既有 NTFS 实测支持同一对象的写开放冲突，但另一个硬链接名称仍可移动。已验旧写句柄也可能继续写入已改 DACL 的对象。这要求独立核对真实对象归属和内容保护。KnownDLL 或其它早于保护建成的映像区段仍需证明对应的历史版本。 [现有证据审定及 Windows 规范](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PE_BODY_REUSE_CONTRACT_AND_GUARD.json)

新建自有普通 PE 样本，用 GENERIC_READ 和 FILE_SHARE_READ 从完整哈希之前持续保持保护到两个独立子进程完成加载并退出。完整读取 **88,880 字节**，分两次请求。两个实际 LOAD_DLL hFile 都与仍打开的保护柄同卷同 File ID、元数据和映射路径匹配，退出均为 37。观察者在两次消费时各未对该对象再次读取正文。诊断本身的复制、源验证与前后复核独立计费，临时对象按实际身份清理。Windows 加载器、其他元数据、R3–R8 及正式签发均独立承担。 [两次实际装载的原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PE_BODY_REUSE_CONTRACT_AND_GUARD.json)

设外部 PE 正文总量为 P_EX，本次允许消费已保护且验过的正文为 V。同一资源合同下首次建立至少读 V，第一次使用还需 P_EX−V，故一次性总计至少 P_EX。若允许在独立获准阶段建立并完整入账，每次正式消费再分别核预算。沿用已见 27 个外部 PE、116 项内侧正文和已量到的终端读取，已知条件下限要求 **22,753,028 字节**具备可用复用证据。仅复用解释器自带的五个外部 PE 可节省至多 15,229,248，仍差 **7,523,780 字节**。这把下一项决定性检查集中到 Windows 系统映像的连续版本或合格运行包真正缩减。 [生命周期合账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PE_BODY_REUSE_CONTRACT_AND_GUARD.json)

### 系统映像区段的版本证明与单项复用容量检验

当前 64 位 KnownDLLs 只读配置与先前 27 个外部 PE 清单有 **12 项**匹配，共 **13,766,312 字节**。先前自有子进程的 ntdll、KernelBase、ucrtbase 事件都早于首次调试断点，这三项在当前注册名称列表之外。注册表、当前事件 hFile 与映像位置可以共同核对观察时的对象，已有记录仍欠区段首建时的完整版本及连续性。 [只读配置和实际事件顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_WINDOWS_IMAGE_VERSION_AND_KERNELBASE_BUDGET.json)

普通自有 PE 样本加载前、新开只读数据 view 时和独立进程确认退出后，向同一对象请求写访问打开均成功；可执行映像活跃时返回 **Win32 32**。父进程未为这一阶段持有额外共享拒写柄，所有访问探测使用 OPEN_EXISTING，最终正文与原数据一致，自有临时文件已安全清理。该结果与微软映像区段刷新规则相符，能支持版本保护的一个环节。正式系统映像还须证明同一区段保持以及无先存可写路径。 [普通观察与 Microsoft 区段规则](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_WINDOWS_IMAGE_VERSION_AND_KERNELBASE_BUDGET.json)

微软明确区分 Authenticode 与 flat SHA-256，当前已见七个 PE 的 Authenticode 排除项中，可点名的完整原文字节至少 299,996。App Control 的 3076/3077 能有 flat SHA 字段，属于模拟阻止和实际阻止的事件，3089 的哈希语义须按关联字段核实。现有资料可提供独立版本证据的线索，仍需合法完整原文、区段建立和本次真实消费三端关联。通用 Measured Boot 或未实际接入的 Defender 遥测未给出该组合证明。 [权威字段与使用条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_WINDOWS_IMAGE_VERSION_AND_KERNELBASE_BUDGET.json)

在已经核定的 116 项内侧清单与十四帧后 Receipt 故障保留范围，若 12 个已配置系统对象和三个早期对象仍全读，最乐观已有 36,430,428 字节。即使给予其他外部 PE 零读取、再给最大一个 KernelBase 的完整复用抵扣，四角色证书的结构下界仍为 111,584，十四帧实际接收宽度下界为 20,476，并有 10S+3C 的原文与三份 claim。C 单由两个真实 Hex 字段即至少 54 字节。在 S=128,000 的条件输入上仍超 **66 字节**，尚无其它费用；同构下只复用一个系统 PE 所允许的 S 至多 127,993。若再独立原样回读外侧 stderr，单按 P 已接收帧的 Hex 最少加 20,744，S 上界进一步至 125,919。已列来源包装及存在的缓存谓词亦至少 8,211 次，其他元数据/故障仍须独立闭合。 [完整必要下界及算式复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_WINDOWS_IMAGE_VERSION_AND_KERNELBASE_BUDGET.json)

### 精简运行包的参数解析与同次来源读账

在原准备包 python.exe 的普通只读对照中，原样构造冻结 R62 parser 时发现缺失 shutil。在进入原件读取前，argparse.add_argument 即需要 formatter，即便关闭 add_help。后一普通对照仅在该诊断进程临时用固定 Stock Lib 补足动态查找。新的读取请求为 shutil.py、bz2.py、_compression.py、lzma.py，共 **87,003 字节**文件量；其中两项成功驻留共 **61,879 字节**。其余两个 wrapper 有打开请求，实际返回仍须计量。继续观察到无缓存、内置 SHA、无 ctypes。两个诊断均未读取真实输入或写准备包。 [原始错误与逐对象观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json)

解析后共同绝对路径为 **58 项、1,478,901 字节**。已测 C boot/runtime verified-open 加两项新增驻留文件能覆盖其中 46 个路径。另 **12 项、312,129 字节**是仍须完整处理的绝对路径，其中 _queue.pyd 已有 PE hFile，预算暂不凭未证跨通道复用减账。若同一资料完整编译读与冻结 admit 四次独立复读均保留，连同 19 个映像一次完整读和满 S 时的三份完整 claim，纵然不计其它固定项与证书，下界 **34,062,084 字节**，超 **507,652**。 [字段对齐及必要费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json)

若获准在独立物理身份保证下，以角色内 verified-open 核过的实际同一字节承担现有完整正文责任，12 项余下的路径继续各角色整读。保留完整 Policy/Approval 及 claim、CC02 读、一次 R62 全产物回读、晚 Receipt 的外侧 stderr、固定 C 源读等。F=35,312 同时保留已知另一条 W stderr 失败所需的帧宽。十四帧后晚 Receipt、无先前 Python 格式化的条件账，计入证书结构下界后余 **317,335 字节**；如用较宽管道模型，余 **76,271 字节**。两项都是面向剩余来源、短读、实际证书与监督的差额。目前 24 符号解析和 67 布局断言的实测范围不承担真实 Job 或故障。正式接线仍须守住返回/输出槽、GIL、LastError、启动路径与镜像证据、阶段授权和全部失败域。 [联合算式与归责边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json)

### 预初始化源码读证的本角色消费边界

普通只读叠加诊断补充 compile 与 exec 入口观察。shutil.py、_compression.py、bz2.py、lzma.py 各有完整 bytes 到达编译入口，实际合计 **87,003 字节**，长度和 SHA 与独立只读源一致。bz2 和 lzma 的 **25,124 字节**也提交到执行入口，但这两个模块未留驻。用末态 sys.modules 不能覆盖实际源消费。纳入这笔四角色原文后，保留准入完整复读的同一预算下界为 **34,162,580 字节**，超 **608,148**。Windows 实体请求/返回和初始化失败仍是独立证据。 [实际编译及执行入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_RECEIPT_BINDING_AND_COMPILER_PATHS.json)

条件规则要求受信的启动前来源计划、实际文件句柄、完整字节验证、跨观察期的对象保护、同一角色与 Attempt 的独立进程身份。按原门读取 Policy 和 Approval 并核对真实 runtime_certificate 后，只有匹配该条目的已提交完成证据可消费。未打开、半读、未校验、保护断开或身份不明继续走原核验或拒绝；付款仍记录真实已发生的请求和返回。完整读证能证明内容，编译及留驻事实各有单独层。单独的 audit 标签可由调用方发出，不能授权来源。runtime() 会重置 INPUT，故预初始化支出须由可信外侧保留并进入实际角色预算。 [时序、保护条件、可反驳案例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_RECEIPT_BINDING_AND_COMPILER_PATHS.json)

已列四角色正常见证样例为每角色 60 行，覆盖 58 项准入来源与两个未驻留代码输入。逐行完整写路径的规范 JSON 为 **70,808 字节**；引用同一获准路径表的唯一序号可表示相同字段，共 **38,240 字节**。在已列 R6 余量 52,323 的条件下，前一种一次写即超 18,485，后者只写一次余 **14,083**，再次完整写入则差 24,157。较宽 R2 模型内再读这份编号证据一次，余 **38,031**。目前未给新证据格式、签发者、实际外置落地及其他费用开具授权，失败原文字段仍须完整计。原件和真实性要求保持。 [规范形状与可核费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_RECEIPT_BINDING_AND_COMPILER_PATHS.json)

### G4 可信持有者、准入前缀和一次持久化

已有普通 Archive 目录所有者具备对已测目录的系统权限，实际确认限已结束的单次 V1 合成保管。R56 将 ROOT 外侧观察和 H 来源约束置于 W 自报之外。当前独立的 G4 来源合同、可信启动与持有人仍待实际签发。R62 每个后继在父角色通过 admit 后方才创建，此后才会有实际进程身份及源码读证。因而完整四角色实际读证不能作为 P 的先行条件，也不能事后附加到已被 Policy 锁定摘要的原固定证书体。静态批准计划、逐角色实际完成证据和最终已观测汇总各有明确的时点。三个原有 std handles 和后置 BOOTSTRAP 仍由旧协议使用。 [权限记录、条款和严格先后关系](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json)

正常 240 行示例中，完整实际 SHA 已由有权观察者与同一不可变目录验证相等时，可按目录索引重建这个已知摘要。实际失配或 UNKNOWN 仍保留完整观察事实。此条件表示可生成按顺序的 PLAN、四角色前缀和 FINAL 共 **23,535 字节**，含散列关联结构示例，未含新的实际签发费用。若每角色重读全体已有前缀再独立回读终态，共 **83,079 字节**，超宽式 R2 余量 **6,808**。若确证只需两遍已列完整数据读取，R2 余 **29,201**；再增加一次独立完整源表读则余 **15,660**，若源表重复读四次仍超 **24,963**。23,535 字节各在传递和同物持久化写一次，再给四个单向 32 字节摘要回执留额，R6 余 **5,125 字节**。真实载体、认证、诊断及失败仍需另扣。 [同权字段示例和逐项费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json)

普通自有文件实验以三只同 File ID 句柄分开通用写持有、追加写入和读回。两次同物通用写同步返回成功。合成尾追加后，先前的 20 字节前缀仍逐字节一致。该样本下窄追加句柄的 flush 也返回成功；微软文档要求 GENERIC_WRITE，因此拟正式证明保留受信的同物同步能力并计入句柄和时序。实验有 26 字节写入及 48 请求/46 返回的两次读取。该观察支持原子副本以外的单物写入阶段，严格掉电持久语义和真实竞争隔离未从中推定。 [普通原生观察及 Windows 规则](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json)

### 预启动来源计划的一次读取与只读视图

静态源表若写入以后审批事件的摘要，而审批又要绑定最终源表摘要，双方就有先后依赖冲突。可审议的顺序为先固定静态表和实际启动器，再批准绑定两者的确切 Attempt、角色和额度，之后保存逐角色进程与当前实际读回。现有 R62 创建仅有三个 std handles，argv 与 env 也为固定内容，子角色的 BOOTSTRAP 在它的 admit 之后消费。因此新增只读描述符和初始读取位置需要独立批准的源接线，完整原件门保持。 [顺序与现有条款](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_PLAN_READONLY_INHERITANCE_AND_BUDGET.json)

自有 pagefile-backed 样本试验一次填入 **14,632 字节**，关闭可写视图和原可写句柄后，从外侧向四层普通父子链分别按白名单传给只读柄。各层读出同一完整摘要，逻辑共消费 **58,528 字节**，用实际收到的句柄开直接写视图各返回 Win32 5。Map/hash 短区间四组普通进程 I/O counters 无增量。该结果覆盖当前特定描述符传递和视图，仍需核对目标受限身份的 DACL、复制进程权限及重新获得共享写能力的路径。样本在 CPython 初始化后观察，不能拿它证明已完成真实预初始化、磁盘页调度零费用或正式持久化。 [原始试验和 Win32 版本边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_PLAN_READONLY_INHERITANCE_AND_BUDGET.json)

按静态样例去掉未发生的批准 SHA 和 Attempt，60 项计划正文为 **14,464 字节**，后置独立标记样例为 **439 字节**。此前 23,535 字节的四角色证据两次回读及两次支付后的原余量继续适用。若再付一次源表和一次标记读取，条件 R2 余 **14,298**；若为四角色分别重读整份静态表，仍超 **28,655**。若在同一费用域新写一整份源表，条件 R6 差 **9,339**；已有批准静态表且只新登记标记时余 **4,686**。复制、签发、物理 I/O、内存及失败仍须基于同一授权而核准，逻辑读与磁盘实际读均应明确管辖范围。 [可复算表格与待验条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_PLAN_READONLY_INHERITANCE_AND_BUDGET.json)

### 只读文件背板与目录页锁的证据边界

普通自有 14,464 字节目录样本的写访问探测在守护柄前后均允许，存续期间由 Win32 32 拒绝。PAGE_READONLY 创建柄本身与继承子句柄开共享写 view 均返回 5。持有者 VirtualLock 成功，QueryWorkingSetEx 确认 4 个页在子读者前后均有效、锁定且只读，父子全长映射摘要一致。观测窗口的父、子进程 I/O counters 均无增量。测试仅在热缓存自有对象上进行，最后以确切 File ID 回收。 [实测、源及 Windows 接口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FILE_BACKED_READONLY_LOCKED_CATALOGUE.json)

已验证的文本目录应在受信文件保护期从实际消费的整个映射取摘要。Windows 说明独立 ReadFile/WriteFile 和映射访问无普遍一致保证。映射本身的同物、最大保护、namespace 和连续持有人需同时证实。VirtualLock 只保证被锁页在持有人持续期间的驻留和不写页文件；初次冷触页、其它进程建立视图、故障及超时另证。V1 的实测权限反例和 V2 独立待签保持原范围，不能由普通文件试验推定实际持有人权限合格。 [版本与保护条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FILE_BACKED_READONLY_LOCKED_CATALOGUE.json)

此前目录一次读取和启动标记已计后，R2 条件余 **14,298 字节**。若还发生第二次 14,464 字节完整目录读取，仍差 **166 字节**。以一个 16,384 字节页向量作名义预留、替代先前的 14,464 读取价格，尚余 12,378；这不提供卷层实际请求上界，FILE_FLAG_NO_BUFFERING 也不约束内存映射读取。正式持有人、初次物理获取、其他未计费用及 R3/R5/R8 仍需闭合。 [冷读与完整预算边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FILE_BACKED_READONLY_LOCKED_CATALOGUE.json)


### 一次对齐读取、页锁交接与正式额度前提

一份自有 NTFS 目录样本的逻辑扇区为 512 字节，物理和有效报告值为 4,096 字节。一次同步 ReadFile 在偏移 0 请求 16,384 字节，返回并验证目录全长 14,464 字节。该进程读计数增加 1 次、14,464 字节。初始化写视图先锁住四页，在解锁前同一区段的只读持有视图已锁住四页。关闭写视图及写句柄后，子进程读回相同 SHA，直接以收到的柄申请共享写入返回 Win32 5。持有者在子进程退出后仍观察到四个有效、锁定、只读页。样本和自有临时目录均已回收。 [对齐读与页锁原始证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_UNBUFFERED_CATALOGUE_AND_LOCK_TRANSFER.json)

R59 对调用次数、显式来源字节和物理 I/O 分项。对这条既有算术支路，扣除 439 字节的标记后，目录及剩余读项可共用 28,762 字节。一次 16,384 字节请求留下 **12,378 字节**，第二次同宽请求即超 **4,006 字节**。失败、短读、EOF 或调用完成未知一律按已发请求预留。接受要求该请求完成、返回数为已绑定的长度、摘要匹配，并保证长度和 File ID 等前置证据有效。短读或失败走拒绝或 UNKNOWN，条件账中的单次额度无复读。4,096 对齐是该样本采用的保守配置。依据文档区分长度为逻辑扇区倍数与地址按物理扇区对齐，固定该设备几何时最小逻辑对齐候选为 14,848 字节，可留 13,914；它尚无同链实证，现账仍采用 16,384。普通单次缓冲 ReadFile 对固定 14,464 字节文件也能以 14,464 作为调用宽度上界，另需同物身份、保护、短读及底层费用证据。当前样本支持明确计价的成熟组件，未建立相对最强通用方案的分离。 [R59 八类资源合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json) · [Microsoft File Buffering](https://learn.microsoft.com/en-us/windows/win32/fileio/file-buffering) · [ReadFile](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile)

文件背板的 PAGE_READONLY 可以约束同一映射对象的共享写视图。其输入版本还须持续受守护，核清同物旧写柄、其它映射和命名空间。文件映射冷读的预算条件为 **可归因的目录初次获取和其它未计读项之和 ≤28,762 字节**，前提是这些项适用当前条件账的同一字节单位，且用该路径取代已有的目录正文读。若两个层面纳入分开的额度，就保留分维计数。VirtualLock 只承诺成功锁定后的持有期间；目前文档和热缓存样本均不给初次冷触页、文件系统元数据、卷层及介质传输的完整上界。显式 NO_BUFFERING 约束当前用户态读口的请求，卷层可能另处理元数据，硬件缓存也有独立边界。进程计数及单次设备跟踪只能报告相应窗口内的观察。若实需另外保留整表显式认证读，则该算式还要加上它的全额。 [映射读与页锁原证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FILE_BACKED_READONLY_LOCKED_CATALOGUE.json) · [创建映射](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-createfilemappingw) · [VirtualLock](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-virtuallock) · [进程 I/O 计数](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getprocessiocounters)

页文件区段在关闭初始化写柄后仍具有 PAGE_READWRITE 最大保护。正式充分条件须覆盖从发布到最后一次受信消费的整个区间。发布前受信持有者须验证并关闭所有残留写视图与写柄，发布后实际 Worker 只能获得允许清单内的只读能力。随后取得共享写权限、改变对象所有者或 DACL、取得持有者及其高权限句柄、改变持有者内存或停止其锁页责任的路径均须按实际角色排除。Microsoft 对 DuplicateHandle 明确把可否增加权限交给对象类型及实际访问规则，文件柄的例子无法证明区段重复制的普遍上界。只读柄申请写视图返回 5，仅覆盖该请求。旧 AppContainer 记录缺实际令牌完整性级别。新未命名区段的权限查询只返回 20 字节描述符头；先前 AccessCheck 的 1338 不能作为允许或拒绝。V1 另已观察到实际挂起子令牌对宿主 PROCESS_DUP_HANDLE 的权限检查允许，子进程恢复次数为 0。两种现象分别取证。决定性见证须绑定同一正式角色和同一区段，含实际授权的所有者、DACL、必要的完整性标签和有效令牌、受信持有者的进程访问边界、继承及重复权限和完整生命周期。任一保留写能力或不明的持有区间足以拒绝候选。 [文件映射访问权](https://learn.microsoft.com/en-us/windows/win32/memory/file-mapping-security-and-access-rights) · [句柄复制规则](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle) · [对象所有者](https://learn.microsoft.com/en-us/windows/win32/secauthz/owner-of-a-new-object) · [进程访问权](https://learn.microsoft.com/en-us/windows/win32/procthread/process-security-and-access-rights) · [强制完整性控制](https://learn.microsoft.com/en-us/windows/win32/secauthz/mandatory-integrity-control)

R3 在普通样本页锁重叠点同时持有一个文件柄和两个区段柄，另有两个映射视图，后续传递柄和子进程项单独按并存窗口记。R5 在重叠期有两个各 16,384 字节的虚拟范围，共用同一区段的四个背板页。该局部账未计读者运行时、摘要拷贝、提交量、内核对象及失败证据共存。R8 的单次同步调用宽度只约束字节；返回、取消后实际回收、持有者退出、句柄清理和失败证据持久化需要独立时限。R2 元数据和原生调用次数、全部底层物理 I/O，以及正式 R3/R5/R8 总量仍待证。当前来源合同及八类额度均未获批。下一项决定性检查是在已授权、同一来源条件下，用真实消费者令牌完成区段和持有者的权利闭包核验，同时拿到所在路径的 R2 归因口径。此前保留两条路线的条件证据，无新的正式运行。 [对齐读与页锁原始证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_UNBUFFERED_CATALOGUE_AND_LOCK_TRANSFER.json)

### 逐角色私有副本的目录值认证

**条件命题。** 令 A 为有权主体批准的静态来源表原文，N=|A|，G=SHA-256(A)。对同一 Attempt 的每个目标角色，可信启动输入须在使用目录之前独立绑定 N、G、启动器版本、有效期及角色身份。角色从共享载体取至多 N 字节，形成归该可信验证器控制的完整私有副本 B。全部拷贝完成后，仅对该副本验长度和摘要。后续解析、索引查表及证据重建只使用认证后的副本或可证明来自它的只读表示。验证器、摘要输入和副本在认证至消费期间均须免于受限角色修改。 [原静态目录及签发顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_PLAN_READONLY_INHERITANCE_AND_BUDGET.json)

对任何共享载体的变化，若某角色接受并消费 B，则有 |B|=N 且 SHA-256(B)=G。若 B≠A，该轨迹给出了针对获批 A 的同长第二原像。在该计算安全假设下，成功角色消费同一获批目录值，即使拷贝期间曾读到混合版本。缺字、读取故障或摘要不匹配时拒绝该次输入，按原义保留故障或 UNKNOWN，限定一次有界复制，避免失败复读成本。验后再从共享区段取行会破坏证明，因为验证读取与后续读取可分别观察两个值。同一未经认证通道同时提供 B 和 G 时，任意不同目录均可带上自己的真实摘要，独立预期值是必要的信任输入。仅创建 FILE_MAP_COPY 视图也缺少完整私有快照证据，系统在该进程写入对应页面时才为其制作私有页。 [SHA-256 规范](https://csrc.nist.gov/pubs/fips/180-4/upd1/final) · [Windows 映射访问与写时复制](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-mapviewoffile)

这项命题支持目录值的真实性和角色间一致性，范围止于成功认证后的目录消费。已获批目录值可以出现在两个 File ID 不同的文件中，因此即使字节和摘要完全相同，也仍须独立核验受保护目录对象及应用实际加载的源码、缓存和 PE。共享载体被破坏仍可导致拒绝，不能用该证明替代可用性、Archive 写隔离、批准原件、持续持有者保护或预 Writer 恢复。允许使用目录索引生成 MATCH 还需要可信观察器逐项提供实际 File ID、真实读取与消费、Attempt、角色和进程身份，失败和 UNKNOWN 仍保留原证据。 [按角色的读证责任与字段保真](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json)

**现有启动入口。** R62 的三柄白名单、固定 argv/env 以及后于 admit 的 BOOTSTRAP 均缺少已授权的 Python 初始化前目录摘要入口。现有 approval-sha256 绑定 Approval 原文字节，admit 在读完原件后才消费 runtime_certificate。R56 的 ROOT ticket 也在 Python 已运行后由 main 调用 admit 读取，R56 创建 launcher 时仅继承三只标准流柄。因此现有两条入口均不能直接兑现上述条件。认证器所属的最小启动来源也不能从它尚未验证的目录派生信任。需要独立外层先取得真实获批且固定的启动和认证身份，再让它关联 G、批准事件及后续各角色的实际来源。不得提前读取凭据正文取得 G，也不得把 G 冒充原字段。 [R62 准入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182) · [R62 子进程创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [R56 创建路径](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:691) · [R56 ROOT 门](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:975)

**独立计费。** 四角色各复制一次 14,464 字节，逻辑读取和私有写入各为 57,856 字节。四份同时驻留且各用独立页对齐内存时，额外提交 16 个 4,096 字节页，共 65,536 字节。若原目录的四个共享页也在同窗保持，已列数据页合计 81,920 字节。R5 还须计哈希、解析及后续表示、启动器和 CRT。私有内存本身无额外文件或 section 句柄，原映射句柄、继承贷款与释放仍入 R3，存续到必须向下一角色交付的期限。若沿用一次 16,384 字节显式读，四次内存拷贝可避免四次额外显式目录读，条件 R2 在计其余费用前仍余 12,378。若合同还在同一额度计逻辑目录内存读取，仅复制便超 45,478。若四角色各再从同一 R2 范围显式读取一份 439 字节启动标记，已付一份外追加 1,317，条件余 11,061，真实认证封套仍另计。物理页入、元数据、原生调用、认证输出及失败退出、R6/R7 持久证据和 R8 实际完成仍需分项证明；纯内存申请值不能充当正式 Windows 工作集上界。 [前一读取条件账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_UNBUFFERED_CATALOGUE_AND_LOCK_TRANSFER.json) · [Windows 私有页面分配与提交](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-virtualalloc)

**裁决。** 来源议题当前要求实际 G4 闭包、身份和完整证据，未批准任何目录交接方式。全时共享防写是已有原样消费路线的充分条件；可信私有副本可替代它对目录值真实性的作用。两者在来源对象、故障可用性与权限隔离上的责任继续按正式合同验收。标准的获批摘要、复制后验证和同一副本消费没有严格分离实例，本轮完成纸面判断并排除冻结 R62/R56 的直接接入，实施与正式运行尚无资格。下一项决定性动作是绑定一条真实可审计且非循环的启动前权源，并审定其许可、输入和已加载基础映像；这项条件对两条交付路线均有效。

### G4 首次受信执行前的映像来源与复读必要界

**判定时点。** 对从创建时进入调试监视的 Windows 目标，创建调试事件先于该目标执行用户态代码。通知调试事件时，目标线程保持暂停，直至观察者继续事件。新目标的系统初始断点位于主映像和静态 DLL 已映射之后、DLL 初始化例程之前。可据此把启动器的映像准入分为三个时段。第一，独立受信宿主先取得获批目录摘要与启动授权，在创建事件上核验实际目标进程与主映像。第二，Windows 早期加载器由已授权的基础信任承担。独立观察者核对映射前缀，在已确认的初始断点继续前审定静态映像闭包。第三，对随后加载的对象按实际消费点验证，覆盖目录的第一次受约束读取。初始断点已经晚于主映像和静态映像的映射，也晚于 Windows 加载器自身的执行。子进程证据无法反过来授予观察者信任。 [Windows 调试事件](https://learn.microsoft.com/en-us/windows/win32/debug/debugging-events) · [初始断点时序](https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/initial-breakpoint)

**已有实测。** 从三份独立普通诊断的原始序列，取各自首次记录的 first-chance 断点之前的创建与 DLL 装载事件。按同卷、File ID 去重，每条映像记录均有实际 hFile 的完整读取。本次核对捕获边界与读费。正式使用需确认事件确为目标创建和系统初始断点。另一份 PID 不同、在事件 20 记录首断点的旧简表来自不同运行。 [普通 Python](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_COLD_IMAGE_HANDLES.json) · [嵌入启动器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREINIT_SOURCE_AND_PE_SAME_RUN.json) · [预备包启动器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_NATIVE_RESOLUTION_AND_PE.json)

| 普通诊断前缀 | 首断点事件 | 映像数 | 一遍正文/字节 | 四角色分别全读的下界/字节 | 只计该前缀时至少跨点保护的对象数 |
|---|---:|---:|---:|---:|---:|
| Python | 18 | 14 | 20,552,360 | 82,209,440 | 5 |
| 嵌入 Python 的启动器 | 19 | 15 | 21,141,488 | 84,565,952 | 6 |
| 预备包原生启动器 | 19 | 15 | 21,225,968 | 84,903,872 | 6 |

四读下界假定四角色均在同一 R2 额度重复某一表行所示前缀并完整读取。仅预备包一行已超 **51,349,440 字节**，其余文件、短读、失败和监督费用均未计。沿用既有连续保护模型，若每个相邻验证点至多保留 H 个对象的版本证明，最少正文为 W+3(W−W_H)，其中 W_H 为 H 个最宽对象的字节和。该行 H=5 时为 35,610,080，H=6 时为 33,024,032，因此 6 仅是忽略其他费用的必要下界。若之前的 R2 紧条件账已为该同一前缀逐对象支付一次正文，且其它付费项、启动器和实际对象集合均保持，余量为 12,378 字节。该行最小映像为 55,192 字节，任何一个映像再全读都会超至少 **42,814 字节**。该结论仅适用于所列同一计费前提。 [四验证点连续保护模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/EXECUTION_LOG.md:458) · [12,378 字节的适用账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_UNBUFFERED_CATALOGUE_AND_LOCK_TRANSFER.json)

**物理来源。** 普通 Python 从解释器目录映射 vcruntime140.dll，嵌入启动器从 System32 映射同名文件。二者均为 124,544 字节且完整 SHA 相同，实际事件 File ID 相异。预备包从 D 卷加载 python312.dll，普通嵌入路线从系统盘的解释器目录加载它。二者同为 6,985,520 字节且 SHA 相同，实际卷和 File ID 不同。嵌入和预备路线都在断点前出现 678,520 字节的 apphelp.dll，普通 Python 轨迹中未观察到它。按直接导入、名称或 SHA 合并来源会遗漏这些加载差异。旧 ABI 两项直接导入的 21,504 字节 PE 无入口和可执行节，只证明接口可静态链接。Windows 允许 hFile 为空。此时须使用另有授权且能定位同一次加载的完整证据，缺证则保留 UNKNOWN。按名称重开后即使 SHA 相同也无法还原事件对象。 [预备包实际来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_NATIVE_RESOLUTION_AND_PE.json) · [静态 ABI 对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json) · [Windows DLL 事件结构](https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ns-minwinbase-load_dll_debug_info)

**下一项决定性核验。** 选预备包样例，按每个前缀映像绑定实际对象、映像建立时的版本证据、可复用的连续保护期和释放条件。事件 hFile 支持点时查证。共享区段可能更早建立，证据断开的间隔和缺对象句柄仍须独立处理。只有同一被保护版本与每次实际事件匹配后，才能按原合同省复读。保护的句柄占用、观察者操作与失败清理须计入 R3 和 R8。采用调试观察还须验收创建标志、停止与继续事件、原 R62 唯一 ResumeThread 和 Job 归属的真实次序。该标准 Windows 路径提供时序位置，当前尚缺正式独立宿主及获批启动摘要的交付。纸面复核未修改实现，正式执行为零。

### 预备包十五个早期映像的保护期审定

**启动器本体 1 项，102,400 字节。** 该普通诊断在启动前创建共享拒写守护柄，保持到观察退出。启动前正文摘要与 CREATE_PROCESS 事件 hFile 正文摘要一致，卷、File ID 和长度均匹配，退出后仍查询到原守护身份。两份原文读取在原日志均已支付。若未来由正式受信宿主从受保护的同一柄完整读取，证明保护从读前持续到实际映像事件，并按事件核同一对象与版本，可避免同一启动器的一次 102,400 字节内容复读。这里的旧预检使用额外路径读取，现有限定记录支持普通运行时间窗，后续不能据此直接抵扣。该诊断目录留存过额外构建产物，现轮未使用该目录和启动器。 [同次普通诊断、守护柄及原始显式开销](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_NATIVE_RESOLUTION_AND_PE.json)

**预备包解释器 1 项，6,985,520 字节。** python312.dll 在创建回读、两次普通装载事件中卷、File ID、长度和 SHA 一致。创建记录的文件最终 DACL 有独立读回。已留存 AppContainer 的 107 项实际权限检查中有该 runtime 父目录八项修改相关访问被拒绝，未逐项实测该 DLL 本体。三份记录未覆盖所有时刻的写柄、同一受信所有者的管理行为、其它映射和正式 G4 角色的有效权限。此项已有同物版本候选，正式复用所需的连续区间仍待证明。 [初始物化记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PREPARATION_RESULT.json) · [权限诊断](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_TOKEN_ACCESS_RETEST_RESULT.json) · [另一普通装载事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_RUNTIME_IMPORTS_AND_PE.json)

**System32 13 项，14,138,048 字节。** 相应 hFile 的完整摘要和对象身份覆盖观察时点。当前证据还不能逐项连接区段初建、已知版本和目标受信保护区间。单靠目录名称、当前 KnownDLLs 和证书摘要无法补齐这些起点。最需要实质新证据的是系统区段的实际版本证明，或在明确受信基础下对每个拟复用系统对象建立一次完整读到实际消费的持续证据。任何候选都要与 32 MiB 的同账来源、R3 持有、退出保护与权限相符。三组相加重现 21,225,968 字节。旧有 R2 账可能已经包含首次读，所列各分量不能重复相加或抵扣。 [系统映像证据边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_WINDOWS_IMAGE_VERSION_AND_KERNELBASE_BUDGET.json)

### System32 的 WRP 状态、USN 反例与版本守护条件

**只读现场分类。** Windows Build 26200 的 13 个已见 System32 路径，各执行一次 SfcIsFileProtected。12 项返回受 Windows Resource Protection 保护，对应既有装载样本 **14,013,504 字节**。vcruntime140.dll 返回未受 WRP 保护，对应 **124,544 字节**。分类针对本轮的路径，历史加载记录则以各自的实际 hFile 定位。WRP 约束一般替换权限，Windows Modules Installer 仍有受支持的替换路径。两个时间点均报告 WRP 也无法给出完整字节摘要、同一文件版本或当前加载区段的建立时间。即使给 12 个受保护路径足够的另行版本证明，一次额外全读 vcruntime140.dll 在已为相同前缀计过一遍且余 12,378 字节的条件账中仍超 **112,166 字节**。独立保护后同版本复用可以改变该必要条件。 [分类原始输出和 13 个对象](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SYSTEM32_WRP_AND_VERSION_BOUNDARY.json) · [WRP](https://learn.microsoft.com/en-us/windows/win32/wfp/about-windows-file-protection) · [路径查询](https://learn.microsoft.com/en-us/windows/win32/api/sfc/nf-sfc-sfcisfileprotected)

**USN 的反例。** 仅凭同一文件对象与不变的 last USN 无法证明正文不变。微软记录了同一打开期内的重复同类覆盖会合并。纸面轨迹先发生一次正文覆盖并产生 DATA_OVERWRITE 记录，随后在同一打开期观察并完整验证版本 A，再发生一次同类等长覆盖得到版本 B。在最后关闭之前，两次已观察的 last USN 可以相同，正文已异。即使整个间隔的卷日志均可查询且 JournalID 未变，这段也可能没有新记录。等待最后关闭或核对日志保留区间各有作用，仍必须另证消费前的文件版本与所加载映像。这里的轨迹来自公开接口语义，未对真实系统文件施加写入。 [NTFS 变更记录合并](https://learn.microsoft.com/en-us/windows/win32/fileio/change-journal-records) · [读取最后 USN 的含义](https://learn.microsoft.com/en-us/windows/win32/api/winioctl/ni-winioctl-fsctl_read_file_usn_data) · [日志代际](https://learn.microsoft.com/en-us/windows/win32/fileio/using-the-change-journal-identifier)

**当前标准守护路线。** 对实际本地文件流，以已批准主体在完整正文读取前建立并持续持有 FILE_SHARE_READ 守护柄。CreateFileW 的共享规则包含已有写打开及有写访问的文件映射，拒绝条件也覆盖已有删除访问。读证和后续实际 hFile 应核同卷、File ID、实际流、长度和版本，批准路径的绑定亦单列。期间只在真实保护得到确认时节省复读，若保持状态中断即按既有额度核验或拒绝。系统映像区段存在更早于守护的情况。WDK 将映像区段与文件流关联，说明文件系统在写打开和删除前的刷新责任；接口本身不提供早期区段的历史完整字节承诺。要将这一路线用于早期已存在系统区段，还须覆盖其建立时点，或取得对实际区段的等价可信证明。 [CreateFileW 共享规则](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) · [文件流与映像区段](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/ns-wdm-_section_object_pointers) · [区段刷新责任](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/nf-ntifs-mmflushimagesection)

**Oplock 的边界。** NTFS 的 Read 与 Read-Handle oplock 授予条件可补充核对申请当时没有该流的可写用户映射。新的可写区段请求仍可能中断 oplock，WDK 对这类中断允许不等待确认并继续执行。因此未处理的中断通知不能用来批准继续消费，oplock 也无法单独充当强制守护。若只用于失效通知，需实证从获批读取至消费停止的完整顺序。异步请求需要保存到真的完成，取消请求与完成分别计费。13 个对象逐项使用还要增加各自持有句柄、未决请求、状态或事件，以及拒绝后完整回收。没有理由把它视为无需持有资源的捷径。 [授予条件](https://learn.microsoft.com/en-us/windows-hardware/drivers/ifs/granting-oplocks) · [可写映射的中断边界](https://learn.microsoft.com/en-us/windows-hardware/drivers/ifs/fs-filter-acquire-for-section-synchronization2) · [异步取消](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-cancelioex)

**裁决。** WRP、端点 USN 和单独 oplock 各自只能提供上述局部证据，当前能用于正式 G4 免复读的 System32 映像仍为 0 项。对当前候选，优先检查实际映像事件能否绑定到已核真实区段，并用标准守护把首次完整读与后续加载事件连接起来。vcruntime140.dll 的实际对象是这条路线能否覆盖全部 13 项的直接检查点。正式来源、主体、费用审批仍待绑定。没有修改系统保护、启动目标或运行正式测试。

### vcruntime140.dll 的实际文件流与旧去重键反例

**实际文件流。** 本轮仅以 FILE_READ_ATTRIBUTES 和允许读写删除共享打开 System32 的 vcruntime140.dll。卷、File ID、路径和 **124,544 字节**长度与历史加载 hFile 对应，打开名、规范名和 FileNameInfo 在当前样本都显示默认数据流。显式正文字节读取为 0。查询柄已关闭。证据只提供两个观察时点的对象对应，正式区域的连续版本保护仍待证。 [历史事件记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_NATIVE_RESOLUTION_AND_PE.json) · [原始输出](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_VCRUNTIME_STREAM_ID_AND_GUARD_SCOPE.json)

**合成反例。** 自有 NTFS 文件的两个流长均为 7 字节。卷、File ID、长度、创建时间、写入时间、更改时间、属性全部相同，正文 SHA 不同。GetFinalPathNameByHandleW 的规范名、打开名及 FileNameInfo 可区分样本中的命名流和默认流。默认流持有 FILE_SHARE_READ 时，默认流的写访问打开返回 Win32 32，命名流的写访问打开成功，两处均未写入。两组样本按 File ID 清理，临时目录均已回读确认消失。Windows 的共享模式以流为粒度。 [NTFS 文件流](https://learn.microsoft.com/en-us/windows/win32/fileio/file-streams) · [柄路径](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getfinalpathnamebyhandlew)

**旧去重范围。** 早期普通诊断用卷与 File ID 查找旧摘要，再按完整元组判定 IDENTITY_DUPLICATE。这项元组无法作为一般 NTFS 输入的跨流复用依据。三份历史诊断共两条重复事件，回核确认它们分别与首次读取报告相同打开路径、元组和摘要。相关 vcruntime140.dll 事件由其 hFile 独立完整读取。原早期前缀计数及该次事件回证仍成立。冻结 R62 的 plain_path 拒绝路径分量中的冒号，R63 的批准路径字符集也排除了流后缀。本轮反例针对诊断去重条件，范围不涉及加载器是否执行命名流或冻结驱动是否存在可达问题。 [旧去重源码和事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_COLD_IMAGE_HANDLES.json) · [R62 路径验证](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:76) · [R63 路径合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:475)

**同流复用条件与计费。** 应绑定实际柄上的卷、File ID、数据流和连续受保护版本，并记录实际进程、加载事件与批准路径。信任方须在首次完整读前取得对应流的守护，并凭后续 hFile 验证实际流和所用区段属于同一版本。较早建立的区段、hFile 为空、流名不明或保护中断均需独立等价证据，否则对应复用失败。四角色完整读该对象需至少 **498,176 字节**。若同一流及版本保护获批并验证，一份 **124,544 字节**正文和三次加载复核可省 **373,632 字节**正文。此差额仅含正文。实际元数据、守护柄与事件柄并存、失败退出仍计 R2/R3/R8。正式复用资格待证。 [加载事件柄](https://learn.microsoft.com/en-us/windows/win32/api/minwinbase/ns-minwinbase-load_dll_debug_info) · [前一条件账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SYSTEM32_WRP_AND_VERSION_BOUNDARY.json)

### CC02 V1 权限对象纠正与 V2 当前冻结范围回核

**V1 权限事实纠正。** V1 由外层执行器 PID 20,904 启动挂起子进程 PID 23,040。执行器在线程中模拟实际子进程令牌，调用 OpenProcess(64, False, self.pi.pid)。返回允许的目标是 PID 23,040，即挂起子进程。本轮据已执行源码和原记录纠正前文中把它称为宿主权限的表述。V1 因该返回停在恢复前，子进程恢复次数为 0，实际退出码为 254，唯一获批次数已使用。此结果无法判断相同令牌对于外层 PID 20,904 或 G4 来源持有者的权限。两者各自依赖实际令牌、目标进程对象、已有句柄和其他可达权源。 [冻结已执行源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_EXECUTION_SOURCE.py.txt:435) · [V1 原外层记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_HOST_EXECUTION.json) · [V1 原内层记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_RESULT.jsonl)

**V2 权限义务。** 修正范围在新挂起对象创建时设定并回读其进程描述符，再用该子进程的实际令牌逐项观察六项权限。探测仍指向 self.pi.pid。逐项拒绝、实际恢复、输出 EOF、发布和清理只为该次合成对象提供资格。即使这六项全部通过，另一个宿主、G4 的真实持有者或目标 Worker 树仍各有独立的实际对象与保护期责任。V2 草稿、实际 Scope 规范摘要、外层文本和解释器已静态核对。五个预期新路径当前均不存在，旧空文件只查长度为 0，其余历史状态照原证据引用。未启动复测。 [冻结 V2 代码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:497) · [已冻结范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

**来源锁增长计费。** 按草稿的 checked_bytes 路径，宿主显式读共有十份控制输入加一次 journal 回读。八个已 pin 的固定输入共 867,436 字节。把绑定后执行源和 journal 分别按 65,536 字节预留，每次读取留 1 个哨兵。令 U 为绑定时活动锁长度，则列明的宿主控制请求不超过 U+998,519 字节。回核时 U=472,797，对应 1,471,316。即使增长到冻结上限 1,048,576，也只到 **2,047,095 字节**，仍在 2,321,283 字节中。再加原定宿主运行料及管道上限 10,242,551、外层列明总上限 3,007,290，仍有 **274,188 字节**差额。上述账只覆盖列明的显式来源、读回与管道请求，预算、输入源及真实运行条件仍按原审批。 [V2 控制读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:48) · [原资源范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

**时间边界。** 30 秒子进程观察窗在 CreateProcessW 之前才设定，10 秒恢复窗在 finish 进入时启动。外层 afterExitAt 要等执行器退出才设置，异常分支还调用无参数 WaitForExit。取执行器初次同步写 journal 的 fsync 在 L 秒内尚未完成而执行器仍活跃的纸面轨迹。该操作可位于任何内层计时窗之前。外层等待可覆盖整个 L，且每次短等待与捕获总宽均满足现有条件。因而子观察、恢复和退出后采集的三个窗口无法给出外层全生命周期的硬完成上界。这与现冻结范围明示的 no_hard_OS_completion_claim 一致。G2 正式 R8 继续单独核验，不能由 V2 的窗口外推。 [写日志及运行前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V2_SOURCE_DRAFT.py.txt:63) · [V2 外层冻结文本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

V2 的两项实际决定仍未登记。当前可沿用同一合成诊断的已冻结范围，待取得真实用途及目录职责确认后才绑定现行锁和启动；该诊断无需等待 G4 的正式 System32 复用结论。vcruntime140.dll 的连续版本守护仍是正式来源的独立缺口。本轮只读复核与活动账更正。

### 同一 stderr 文件的 Python 前缀与 UCRT 回退实测

**物理收取。** 用冻结解释器启动一个普通合成进程，创建时将 stderr 直接指向外层独占创建的自有文件。进程内 Win32 的 GetStdHandle、Python fd 2 和 UCRT stderr FILE 对应 fd 2 均指向同一数值柄。对应卷和 File ID 与外侧留置文件一致。进程先将异常组正常渲染至内存作为对照，再由默认 C 异常钩子向实际外层文件渲染同一组。测试替身接收前 35 次文本写入，在最后一次写入主动产生一次 OSError。此时普通前缀已通过原 stderr 文件对象送出并 flush。CPython 继续向 UCRT stderr 输出组对象的 repr 和 lost sys.stderr。原执行器未导入 R62、未访问原件或创建目标 Job。退出码 37 仅为该合成任务的既定退出码。 [诊断源与原始元数据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_DIRECT_STDERR_CPYTHON_FALLBACK.json) · [CPython 默认异常输出](https://github.com/python/cpython/blob/v3.12.14/Python/pythonrun.c#L1472-L1498)

**同一个文件中的两段。** 外侧确认退出，经原有文件描述符同步并回读同一 File ID。前缀为 **382,610 字节**，和内存模型逐字节相容，最后缺失的正常段按 CRLF 投影为 39 字节。紧随其后的 CRT 回退是 **382,450 字节**，其中 382,292 字节为组 repr，剩余为头部和末尾。回退六行使用 LF，本次 Python 已送出的前缀按 CRLF 观察。总计 **765,060 字节**留在同一个目的地。回验了前缀、repr 和完整文件的 SHA。底层真实 I/O 失败、竞争写入和失败恢复的全部行为仍未测。本次故障在 Python 格式化出口替身发生。即使实际交付的所有字节已保留，lost sys.stderr 仍证明普通渲染中断，不能凭完整收取声明原异常全文成功渲染。 [逐字节原件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_DIRECT_STDERR_CPYTHON_FALLBACK.raw) · [回退实现](https://github.com/python/cpython/blob/v3.12.14/Objects/object.c#L470)

**对旧预算的裁决。** 765,060 超过旧正常 stderr 预留 387,989 共 **377,071 字节**。2 MiB 中在保留这一测得的大小后，只余 **1,332,092 字节**给其余写入和共存付费。把这份实际合成大小代入原 F=32,768、其他分项保持的预留模型，R6 为 **2,412,893**，超 **315,741**。R7 为 **2,289,287**，超 **192,135**。即使 F 降到保留十四帧的条件下限 28,851，固定模型 R6 依旧超 **300,073**。因此只调整该 F，无法让这份预留同时覆盖该回退形状与原分项。数值排除的是既有预留组合。现实正式 R62 是否达到同类前缀和回退、各其他预留有多少实际发生，仍需独立证据。R6 累计写入与 R7 最坏共存须分别建界。 [此前正常终端账和 F 参数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DEFAULT_C_LATE_RECEIPT_TERMINAL_AND_R2.json)

单文件直接写入已经有本地组件证据。还有必要核对正式源的合法故障能否触发同目的地的晚期回退，并从真实路径计费找出其余分项可回收的上界，或给出不能满足固定 2 MiB 的正式可达分支。当前不应把完整回退当作不计费的附属日志。有效 G4、CC02 V2 两项复测决定和全局 R8 继续单列。

### 真实 Win32 写拒绝后的同文件回退与缓冲尾部

**真实 Windows 返回。** 在固定 CPython 3.12.14 的单个普通合成进程中，Win32、Python fd 2 和 UCRT stderr 仍落入同一份自有 NTFS 文件。外侧从另一柄对预计末段起点的 1 字节取得独占锁。默认格式器送出 **382,610 字节**前缀后，向原 stderr 的末次正常写入实际失败。UCRT 的 doserrno 为 **33**，Python 映射为 errno 13 的 PermissionError。失败时文件长度仍为 382,610，末段没有偷偷计入该长度。外侧释放自有范围锁，才让监测用的薄包装把实际异常交回默认 C 格式器。包装只用于协调时点，错误来自真实文件写入。 [原始回证与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_NATIVE_FILE_LOCK_STDERR_FALLBACK.json) · [Windows 范围锁](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex) · [UCRT 原始错误](https://learn.microsoft.com/en-us/cpp/c-runtime-library/reference/get-doserrno?view=msvc-170)

**回退之后还有末段。** 解锁后原句柄不变，CRT 写出 **382,450 字节**回退，其中 repr 为 382,292 字节，回退末行标记为 lost sys.stderr。留存文件还在该标记之后收到 **39 字节**，恰为此前未写入的正常收尾分隔线。默认 C 路径在回退后调用 flush，BufferedWriter 的失败回路也允许缓冲未由成功返回推进。本轮收到一次钩子的 flush 调用及最终文件，未独立切分钩子与随后额外 flush 的各自物理返回。总长 **765,099 字节**，三段按实际文件顺序保留。观察者确认子进程退出，再从原对象同步。读回请求 1,000,000 字节，实返 765,099，独立核验前缀和完整文件摘要。仅看到正常收尾分隔线无法排除曾发生渲染失败。 [实际原字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_NATIVE_FILE_LOCK_STDERR_FALLBACK.raw) · [CPython 回退与 flush 次序](https://github.com/python/cpython/blob/v3.12.14/Python/pythonrun.c#L1472-L1498) · [缓冲写失败处理](https://github.com/python/cpython/blob/v3.12.14/Modules/_io/bufferedio.c#L1854-L1905)

**R62 适用前提。** 已观察真实错误后仍可在同一目标成功回退。正式复用此结论要求实际 R62 进入默认格式器、受信独立观察者实际接到同端点，以及该故障及释放时序属于批准模型。当前冻结 R62 没有这段测试协调，也没有本轮的外层运行。Windows 文档允许有读权限的句柄申请 LockFileEx，排除第二个写入者不足以证明正式版本永远无锁冲突。若合法参与方和接线已证明不会发生这种冲突，也只能排除此种触发方式。此结论既未验证正式环境能到达该组合，也未声称所有实际写入失败都会保留回退。读端已关闭的管道和写入暂时被拒绝的同一文件要分别核验。 [Windows 适用权限和范围](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex) · [匿名管道语义](https://learn.microsoft.com/en-us/windows/win32/ipc/anonymous-pipe-operations)

**2 MiB 复算。** 保留 765,099 字节后，其他分项的累计或共存最多可占 **1,332,053 字节**。沿旧十四帧及其余分项预算，用实测形状替代正常 stderr 行，F=32,768 时 R6 为 2,412,932，R7 为 2,289,326，分别超 **315,780** 和 **192,174**。旧 F=28,851 的十四帧条件下限只能把 R6 降到 2,397,264。再假设可将四份全 F 帧预留改用这四条控制消息各自的合计 3,631 字节，仍为 2,285,475，超 **188,323**。当前 R62 代码实际按 4(4+F) 计入准入，该最后一项只是反事实预算。超额结论限定于这些预留组合。正式下界仍须用实际可达的逐项写入或共存量，既不能用上界证明实际溢出，也不能从此样本推出全故障容量上界。 [冻结四条帧的准入保留](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1129) · [此前正常条件账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DEFAULT_C_LATE_RECEIPT_TERMINAL_AND_R2.json)

下一项是从十四帧条件的各实际 Producer 和外部封存顺序逐项核定累计写入、同时存续和可证明互斥的额度。先把其他费用是否能落入 1,332,053 字节与正式故障实际可达性分别裁定。本轮只启动一个普通合成进程，正式 Job、R62 驱动、原件读取和 V2 未运行。

### 十四帧分支的单副本容量、实际调用次数与外部余量

**按同一对象收费。** 保留原始输入、完整 Archive、R62 内联 Hex、所有必需元数据和可恢复的失败前缀。额外采用一个有限调度条件。每份获准原件排他写入一个对象，暂存与发布经同卷无覆盖移动保持 File ID。每份规范元数据也只向一个对象写一次。未知短写整次按请求宽度占额并保留原对象，当前 Attempt 缺证时停止，不另写完整替代对象。则两份输入总长 S 和全部元数据 M 的 CC02 新累计写入至多 **S+M**。原输入 S、Archive 与尚未发布的同物暂存合计至多 S，内联 2S+C，元数据 M，所以 A 共存至多 **4S+C+M**。各角色与阶段实际权限、保管持久化和恢复回证仍须达到 R63 的原合同。R63 的通用包络保留一份额外副本，此处基于所述对象单写调度得条件界。隐式物理 I/O 继续独立计费。 [R63 范围与包络](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json) · [同卷发布组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_SCOPED_WRITER_PUBLICATION.json)

**按冻结 P 调用计数。** 在已列十四帧、三子成功创建、清理完毕、最终 Receipt 同步故障前均符合既定正常条件的支路，令 Q 为 P 的所有 ReadFile 次数，含各读端终止请求。令 U 为清理中 WaitForSingleObject(0) 返回 WAIT_TIMEOUT 且随后发出一次 10 ms 等待的次数。P 自身身份 4、R 创建和排除关系 4、创建 H_s 19、复核 H_s 归属 1、恢复与发 Bootstrap 4，四条接收事件的非读后续分别 11、14、1、16，合计 74。成功清理的一次 TerminateJobObject、三名子最终等待及退出码 6、七个正式保留句柄关闭 7、末态 Job 两查共 16。watchdog 在该正常前缀未另发 Native。故 **N=90+Q+2U**。本式含四次 P WriteFile，并已计属性列表释放。此前的 Q≤32、N≤160 等数字域仍适用。进程终止与真实写关闭的先后关系继续验收。 [P 的各分支](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1089) · [挂起创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [固定清理](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:988)

**逐文件上界。** P 的 context 有七个固定字段。按已经锁定的字符串和数值域，控制器先用占位上下文 410 字节，完成四次身份相关原生调用后使用正式上下文 552 字节。每个 Native Witness 加实际 Native record，上层固定宽度分别 652 或 794 字节。完整原生记录沿用 268+序号十进制位数，本账统一预留三位。四条接收 Witness 的固定部分各 822 字节，另加实际 2R+D。末尾 STOP 使用模板上界 1,283 字节，仍沿用 1,494 留额。Ownership 的两个日志分别计 Native、请求返回、Hex 和分隔符。子报告合计 D≤58,012，P raw R≤92,905，四条 P 控制帧 T≤3,631。逐文件求和只使用一次 STOP 和一次 A 内联。 [全部公式和八文件结构化表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

| P 产物 | 条件上界，Q=32 且 U=0，字节 |
|---|---:|
| SOURCE_AND_PLATFORM_LOCK.json | 256,761 |
| NATIVE_CALL_WITNESS.jsonl | 377,966 |
| stdout.raw | 92,905 |
| stderr.raw | 1 |
| PROCESS_AND_JOB_IDENTITIES.json | 61,869 |
| OWNERSHIP_LEDGER.json | 232,537 |
| EXIT_AND_CLEANUP.json | 2,028 |
| PROBE_RECEIPT.json | 1,533 |
| 合计 | 1,025,600 |

**合账。** 满 S、M 和固定 C 条件下，外部 CC02 单写上界 132,096，R7 的 A 共存上界 516,857。R6 加四角色逐帧实际写入上界 130,556。R7 则把单独算过的 A 内联替换为 A 共存。两者各只加入一次 **765,099 字节**外层 stderr 样例。Q=32、U=0 时 R6 为 **2,053,351**，R7 为 **2,050,795**，给其他实际项目分别留下 **43,801**、**46,357** 字节。该 stderr 大小是已测形状的条件输入，尚非正式全部故障输出的上界。令 J=1,480(32−Q)−2,674U，在上述数字域、固定其他费用和帧前缀条件下，两项余量各增加 J。Q=32 时，这组上界可覆盖 U≤16，超出时本证书不给出适配保证。 [实测终端大小](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G2_NATIVE_FILE_LOCK_STDERR_FALLBACK.json)

**准入和外部费用仍有差。** 维持旧帧证书的 F≥28,851 并按冻结 R62 四次全 F 预留，即使 Q=32、U=0，原本分配的 R6 方案仍超 **67,988 字节**。本轮没有将物理收费结果替作静态批准。当前 A 侧准入仍读取冻结的 655,360 字节包络，调度条件也没有自动使原审批放宽。若外部 G4 沿前一纸面示例，将 23,535 字节各传输和持久化一次，另付四个 32 字节回执，则其 47,198 字节单独入 R6。Q=32、U=0 时光这项已超余量 **3,397 字节**，其他外部费尚未计算。保留同等安全义务时应核该传输是否确有两次收费或可通过已授权同物路径一次完成，同时给出 Q/U 在实际可达域的约束。整个正式故障域、真实恢复、Job、准入和授信仍未跑过。 [冻结准入式](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1129) · [旧外部见证逐项计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json)

### G4 见证的实际传输次数与标准 CBOR 条件账

**先拆两笔费用。** 当前纸面材料的六段分别为 PLAN 878、P 5,602、H/L/W 各 5,604、FINAL 243 字节。一份规范 JSON 持久化共 23,535 字节。其中四角色各自的原段共 22,414 字节。若 PLAN 由有权持有者在本地生成，FINAL 也在同一持有者观察全部事件后本地生成，就无需把这 1,121 字节按归档形状再发一次。独立启动标记、发送给角色的实际来源目录以及授权仍得按实际流向计费。若四个完整角色 JSON 段仍经过独立发送，并保留纸面例四个 32 字节单向回执，则共 **46,077 字节**，仍比 43,801 字节 R6 余量多 **2,276 字节**。一次持久化不等于一次计费，真实管道和文件写入分别收费。 [旧六段与字段含义](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json) · [R6 资源单位](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json)

**保持持久记录，缩短传输。** 可用已发表的 RFC 8949 确定性 CBOR 给旧成功 MATCH 样例做无损传输的标准对照。归档仍是旧规范 JSON。每条观察编码为七项定长数组，顺次为目录序号、读计数、请求、实返、卷号的 8 个字节、File ID 的 16 个字节、状态。两项长度最多 2^25，读计数不超过 10,000，匹配状态为旧值 3。按最短整数与定长 byte string 记，除序号的每行宽度为 41 字节。旧例每角色恰有 0 到 59 各一条，序号合计 96 字节。60 行合计 2,556。八项角色数组包含版本、角色、PID、64 位出生记录、两份实际摘要、阶段和观察列表，头部及前七项合计 88。每角色连一个四字节帧头最多 **2,648 字节**，四角色合计 **10,592 字节**。 [RFC 8949 数据项](https://www.rfc-editor.org/rfc/rfc8949.html#section-3) · [确定性规则](https://www.rfc-editor.org/rfc/rfc8949.html#section-4.2.1) · [旧样例与逐字段算式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_RECEIPT_TRANSPORT_COST_AND_EQUIVALENCE.json)

解码要按已有安全合同确认实际发送与授权角色的进程和 Attempt 对应，经固定版本、枚举、类型、数值域及顺序还原原词元。出生时间恢复为无前导零的十进制串，字节串恢复为固定宽度的小写 Hex，字段名和规范 JSON 格式保持。状态 3 只有可信实测证明该实际流、该版本与已认证目录相符时可接受。持有者在看到这些实际字段后构造原 ROLE 封套，绑定日志对象、顺序和前缀摘要再持久化。原来已有的 MATCH 摘要推导条件仍须成立。HASH_MISMATCH、缺观察、异常原文、实际签发及别名变化要保存真实值或 UNKNOWN，并按其独立路径计费。标准编码既不能授权发送者，也不能用四个摘要替代实际记录或实际打开句柄。 [原读证信任与角色顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_RECEIPT_BINDING_AND_COMPILER_PATHS.json)

| 同一条件账 | G4 的 R6 已列费用，字节 | 其他费用前 R6 余量，字节 |
|---|---:|---:|
| 全文发送一次并落盘一次 | 47,198 | −3,397 |
| PLAN/FINAL 本地生成，四角色 JSON 仍发送 | 46,077 | −2,276 |
| 四角色用确定性 CBOR 传输，还原并留存原 JSON | 34,255 | 9,546 |
| 有权观察者独立取得全部实际字段并直接写入 | 23,663 | 20,138 |

最末行需要持有者真正拥有全部源读、加载和消费证据。仅观察装载或从计划推知字段不满足条件。前一行保留实际卷号、File ID、计数等动态证据的跨边界传输。两行都另计所有实际认证封套、回执额外帧头、文件收尾和失败费用。若知识域只含 60 条正常记录，这个数不能扩展到整个实际源闭包。R7 若仅共存同一份 23,535 字节 JSON 存档，余 **22,822 字节**，额外保存传输副本须扣其真实占用。R2 读回、R5 解码对象、R8 分段确认与故障清理均单列。物理条件账 Q=32、U=0 时，CBOR 后 9,546 字节余量随清理等待每次再减 2,674。仅给已列费用时可覆盖至 3 次追加等待。 [前一物理条件账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

**准入障碍。** 条件账的传输大小已经有一条使用标准工具即可达到的纸面路线，完整传输和归档无需都用 JSON 字面大小。冻结 R62 仍保留四条全 F 预留。将 34,255 字节追加到该静态账，Q=32、U=0 时超过 **102,243 字节**。对同一组 cap 公式，即以四帧各一次头、一次正文的八次读取且无追加等待作最乐观代入，仍超 **66,723 字节**。因此仅减少传输或等待不足以证明当前分配能接受全部已列义务。实际 G4 仍缺独立授权的观察者、完整来源和失败合同。下一项应核四条冻结全帧预留能否在整个需覆盖的故障域采用保真的单独控制额度，同时不放宽允许的子角色帧。本轮只核标准与算式，未实现编码器或接线。 [R62 固定全帧预留](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1129)

### P 四条控制消息的失败前缀上界与身份宽度

**数量可以用现有计数器约束。** 冻结 P 在一个 Attempt 中只从四个语义位置发送。首次经 resume 启动 H_s，之后在主循环处理 L_s 就绪、W_s 就绪和 Worker Ready。Bootstrap 在进入循环前，后续三条的任何先行发送抛错都终止本次循环。L_s 与 W_s 的恢复许可各有真实对象初始化守卫，ws 仅在 ls 已知时赋值。能走到 ARM_BARRIER 时，先前三次发送均已返回。Meter.take 对 control 从零开始单调计数。Bus.send 在编码和 native.bytes_write 前先收 messages 与 control，代码内 control 只在这一位置扣减。若在现有 R1 接口把 P 的 control 批准为 **4**，第五次调用会在编码和管道写入前拒绝。至多四次实际控制发送，也覆盖前一发送返回不明或部分写入并已占额的前缀。四个正常位置可通过该单项计数门，其他计数、故障证据与完整效果还各自验收。批准层尚无这个实际值。 [计数器](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:350) · [发送入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:720) · [P 分支](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1158)

冻结源本身在运行角色、标准流句柄与实际来源都受保护且同一帧不会被额外制造时也给出同样的正常与失败前缀界。W_s 只有一次 WORKER_READY，随后仅接收。H/L 对一次完整收到的下游帧各转发一次，终止或错误走单列控制，不重发原 Ready。同步写入不足或未知会抛错，无用户层重发。Reader 收不齐帧则拒绝。对能向接口给出更广输入的模型，P 的 ARM 分支校验当前身份和序号，但没有针对该语义另设已使用位。序号连续不能替代一次性就绪来源，R1 控制门给这部分一个独立的总量界。此项约束不会消除已有失败日志，异常文本仍另算。 [W_s 与中继](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:903) · [ARM 与序号](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1202) · [Windows 匿名管道](https://learn.microsoft.com/en-us/windows/win32/ipc/anonymous-pipe-operations)

**固定名称模板下的宽度。** 沿用解释器版本、Build 26200、run_id、nonce 和两份摘要各 64 字符的既有公共模板。实际本地进程身份的紧凑 JSON 对象不含 LF，上界 164。正常冻结子角色输出中的 PID 与 FILETIME 均为原生整数，直接使用旧证书的 **1,037、868、868、858 字节**，合计 **3,631**，含四个帧头。路径比较需独立绑定实际 Win32 路径返回的编码宽度。PureWindowsPath 的普通对照中，去掉点组件前后的两个字符串比较相等，原宽度分别为 22、24 字符。该对照只说明比较本身提供的性质，未观测 Win32 为正式角色返回异常拼写。 [四条旧模板](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json) · [原生身份函数](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:609) · [实际路径缓冲区语义](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-queryfullprocessimagenamew)

在保留现有输入比较语义时，L/W 的 identity 与实际观察结果按字典相等比较，再作为响应中的对象原样序列化。冻结解释器实测 uint32 参数拒绝浮点 PID。bool 能通过转换，其 JSON 词元仍至多十字符。FILETIME 可以由数值相等的 float 表示。旧真实时间整数 134394912278889840 转为浮点后比较相等，对应 JSON 词元 22 字节。任何和非负 u64 相等的有限 CPython binary64 数，短往返形式至多 17 位有效数字，科学计数指数至多两位，故此域安全留 22 字节。每个恢复帧和 ARM 各最多传递一份这样经比较的子身份，各加 2 字节。Bootstrap 两个本地角色身份仍取整数。于是保留混合数值比较和固定路径宽度时，分别为 **1,037、870、870、860**，合计 **3,637**。这项复算保留了可比较相等的数值类型，未提出新增拒绝。 [实测与模板](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_P_CONTROL_FRAME_COUNT_AND_BYTE_BOUND.json) · [比较语义](https://docs.python.org/3.12/library/stdtypes.html#comparisons) · [实际读取与比较](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:961)

若实际本地身份上界为 I≥164，令 d=I−164，四条混合值控制帧的总上界为 16+min(F,1033+3d)+2min(F,866+2d)+min(F,856+2d)。三份本地身份出现在 Bootstrap，后续帧各两份且仅一份可能含可比较的浮点。无法绑定较窄的实际路径宽度时，现有普适收费仍为 4(F+4)。原额 28,851 的子角色帧条件下，按固定路径宽度给 P 独立留 3,637 可在该类条件预留中少占 111,783 字节，子角色接收 F 可保持。冻结准入仍按全 F，实际资源证书与允许的接线范围都未修改。下一项须按相同故障合同核 G4 的认证、未完成见证原文及异常尾部能否装入剩余额度。当前只完成调用图、数据域和纯数值复核，正式执行数为零。 [冻结全帧预留](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1129) · [既有 G4 余量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_RECEIPT_TRANSPORT_COST_AND_EQUIVALENCE.json)

### G4 认证和首个失败阶段的预算

**认证载荷。** 用标准 Ed25519 作固定宽度公开验证的纸面对照。现有 23,535 字节规范 JSON 仍保持。PLAN、四份 ROLE 与 FINAL 的六个分离签名各 64 字节，在同一 Attempt 的有序独立签名区单写，计 **384 字节**。签名覆盖域、Attempt、顺序、前缀绑定和规范内容，内容先排除签名引用字段，签后再由引用定位签名字节，避免签名依赖自身。旧样例没有真实签发者。正式使用须事先授权真实独立主体和公钥，把实际运行角色和已验证的源证据交给该主体。签名认证事实的来源。实际完整读证、写入持久化和有效权限还需独立证据。 [Ed25519 规范 §5.1.6](https://www.rfc-editor.org/rfc/rfc8032.html#section-5.1.6) · [既有见证形状](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_RECEIPT_TRANSPORT_COST_AND_EQUIVALENCE.json)

门控回执改按明确字段报价。版本、角色、序号和状态 4 字节，Attempt 32，NTFS 卷及 File ID 24，已提交末偏移 8，前缀摘要 32，Ed25519 64，长度头 4，合计 **168 字节**。有权观察者须先证实实际默认数据流上的规范 JSON 与对应签名槽均完成持久化，再签发本角色有序的提交回执。仅允许已授权路径上的同流，故不靠卷和 File ID 推定流名相同。旧每角色 32 字节的纯摘要报价由 168 字节替换。加四个角色的 10,592 字节 CBOR 传输，已列 G4 合计 **R6 35,183、R7 23,919 字节**，分别余 **8,618、22,438 字节**。R7 的值未假定另在磁盘保存四条控制回执。若必须留档其原始传输，还须分别按实际副本数付费。真实授权分发、独立来源验证、R2 读回和退出未装入这个数。 [原 R6/R7 条件账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

**首次来源失败。** 依旧由前一角色通过准入后才能创建下一角色的因果顺序。若 P/H/L/W 的第 k 个在自己的来源准入前首次失败，最多产生前 k 个角色的范围。已经运行的角色在清理期间还有后续产物，须按各故障分支照计。不能将第 k 个的失败状态和未来角色 第 k+1 个 的成功见证放入同一此前缀。尤其 W 源失败前不能发真实 WORKER_READY，因此该分支不会出现旧十四帧全部成功后才触发的那个 R62 末端样本。早失败后仍可能出现另一种 Receipt 或 stderr 故障，前一正常运行的其余成本不能替它签证。 [角色因果关系](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_TRUSTED_HOLDER_PREFIX_AND_APPEND_BUDGET.json)

在保持每角色至多 60 条旧样例行、一个终止失败回执和一次实际不匹配的纸面对照中，给一条不匹配记录另留其真正摘要。8 字节卷号和 16 字节 File ID仍从实际观察取值。恢复原十六进制串至 JSON 增 67 字节，CBOR 字节串加 34，共 101。缺失一律标记失败或 UNKNOWN，关联原生错误、实际序号、已收回的长度和 SHA。指定字段域的失败 FINAL 为 **584 字节**，已实际按规范 JSON 算长。完整异常文本或被授权纳入证据的其他原文独立置于保真的原始记录，不用摘要代替。表中的角色失败均给最后一个实际角色留一条完整有界的负向回执传输。 [失败字段模板及计算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

| 最先在准入前失败的角色 | 该角色及其前序已列的 G4 累计写入上限 | 同一 G4 分支已列共存上限 |
|---|---:|---:|
| P | 10,173 | 7,323 |
| H_s | 18,657 | 12,991 |
| L_s | 27,141 | 18,659 |
| W_s | 35,625 | 24,327 |

**较晚收尾预留。** 若四角色早已提交，而正常 FINAL 的写入、持久化或回读结果不明，保留已占用的正常文件及签名位。不覆盖不明范围。使用独立失败槽再预留 584+64 字节，则已列 G4 R6 为 35,831，R7 为 24,567。若同一授权分支的其余负载可以由此前命名的十四帧条件账保持，余量为 **7,970** 和 **21,790 字节**。对同一失败原文 X，传输与持久化两次收费时，仅名义余量且没有其他费的上限为 **3,985 字节**。真实受信持有者直接存同一原文一次时为 **7,970 字节**。这个数只约束所列余额。正式实际异常的上界仍待验证。每次追加的 P 清理等待还收 2,674 字节，在 32 次读取条件下，仅第三次额外等待就会让该名义 R6 余量少 **52 字节**，即使 X 为空。实际其它外部项也要在这两个公式内分别核定。 [合账和剩余项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

这个标准对照的签名和回执大小可由纸面确定。至今尚未闭合的主要事实是实际独立观察和角色执行绑定、不同合法故障的全部原始输出边界、收尾写及停机的实际时序。下一项是针对冻结角色中真正可达的来源失败，核其原始输出是否已由已核对象完整取得，并给这条失败分支单独的 R6/R7 界。正式运行仍为零，本轮无编码器、密钥或批准项写入。

### 同版本来源的实际读拒绝与 P 早失败分账

**Windows 实际失败。** 在自有 NTFS 目录创建 37 字节合成来源文件。一个 GENERIC_READ、FILE_SHARE_READ 柄在整个实验期间存续。第二个只获取 GENERIC_READ 的同身份柄持有一字节范围锁。冻结 R62 的 pinned 和 read_input 在加锁前、解锁后均通过原文、摘要和元数据校验。锁持有期间，六次 lstat、一次 stat 和读打开均正常，随后的原 FileIO.read 请求 38 字节，实际出现 UCRT doserrno **33**、Python errno **13** 的 PermissionError。finally 执行 read.close，确认流已关闭，整个失败前缀发生 10 项显式包装操作。程序返回账未增加这笔内容字节，实际请求仍入 R2。卷、File ID、尺寸和用于原 gate 的 mtime 元组保持。实验结束后按身份删除自有夹具，使用的两个保护柄均已释放。 [原始观测与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_LOCK_FAILURE.json) · [Windows 读分享、范围锁边界](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex)

**具体影响。** 旧内容完整读证明和 FILE_SHARE_READ 的同物防改，可以分别保持内容相同和无另一个写者的约束。它们不足以推出该版本在准入时仍能完成原 read_input 的实际读取。同一保护窗口内的只读范围锁已经给出反例。若要求保持原读语义，对没有可靠锁状态观测、只查询该元组和进行位置读取的替代检测，还可构造一般反例。取程序在无锁时成功轨迹上的全部读请求与 [0,n) 的交集。若有一个未覆盖字节，可以仅锁住该字节。其余所见元数据和读值不变，原整段读取却会拒绝。该结论限定于这个观察接口和允许冲突范围锁的条件，排除以短抽样加旧 pin 认证当前全部可读的做法。若实际证明整个窗口内不会出现冲突锁，或批准的合同允许仅以旧受信读证承担内容职责，则是另一组需要独立验证的前提。 [原 FileIO gate](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130) · [此前同次读证的适用合同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_RECEIPT_BINDING_AND_COMPILER_PATHS.json)

**完整早失败诊断。** 普通合成进程只执行固定源码读函数、对应提前失败分支与 main 异常包装的 AST 切片。原入口以前的真实 Policy、Approval 读取和审批检查以合成状态标量代入，项目模块未导入。先前门都成立是分析前提，没有当作实际获批运行。捕获原生读取错误和 CC01_INPUT_EVIDENCE 两个成员。剥离测试外套帧后，用默认 C 钩子输出至独占的真实 stderr 文件，实得 **2,532 字节、30 个 CRLF**。正常渲染完成。读取源的 Win32 错误只出现在观测证据和 CRT 诊断，普通 Python 文本只呈现 errno 13。errno、固定解释器与语言、八个打印位置、标准流和异常结构保持时，原文尺寸字段的十进制总位数在 S≤128,000 下至多 11。样本实用 10 位，因此该正常渲染支路可按 **2,533 字节**预留。第二次渲染错误、CRT 回退或其它先行错误的组合仍须另证。 [实际异常原字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_LOCK_FAILURE.stderr.raw)

**早失败单独合账。** 此逻辑分支为 P 尚未到 controller，WRITE 和 ROLE_BUS 仍为空。R62 的八项文件、Job、子角色和十四帧均未产生。若已按原阶段合法取得并封存获批 Policy/Approval，采用原件和元数据各只写一次的命名调度，则 CC02 新累计写入最多 S+M，保留原件及其封存的共存最多 2S+M。加 G4 首个 P 来源失败的认证、可用前缀和有界终结记录，对 2,533 字节诊断按传输和持久化各一次收费。已列 R6 至多 **147,335**，R7 单份诊断留存时至多 **269,952 字节**。这两个数字包含已列三类工作，正式原件授权、先行 ROOT、其他外部证据、结束同步和 R8 时限仍待闭合。该路径不套用十四帧全成功后的已测晚期 stderr。 [早故障认证账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

**来源复读需要另付。** 此格式器打印两个组根帧和六个主异常帧。在此前已核的默认 C 每行独立重开并从头取源码的具体模型下，八个冻结位置的源码前缀共至少 **319,387 字节**，尚不含短读和 CRT 试探。它是本次实际栈的代入算式，不是本次实际量到的 R2 设备或系统 I/O。真实 G4 能否省正文读须先证明完整读等价边界，之后把故障格式器、普通源及外部收尾费用一起加入。下一项应核实际守护合同能否在整个准入窗口排除额外有权持有的冲突范围锁。在无法排除时，预算需保留能够决定原读结果的检查。普通合成运行已完成，正式 Job、R62、V2 和原件读取仍为零。 [同解释器格式器读费的先前模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DEFAULT_C_LATE_RECEIPT_TERMINAL_AND_R2.json)

### 同流共享范围锁排除冲突锁的条件

已在第二个自有 NTFS 夹具上复核既有 Windows 共享范围锁。两个相同卷及 File ID 的柄都只取得 GENERIC_READ 和 FILE_SHARE_READ。33 字节默认流有一个排他锁先占时，尝试取得从偏移 0 起、长度 34 的共享范围锁立即返回 Win32 33。释放初始排他锁后，同样的共享范围可取得。持有期间，两次冻结 pinned 均成功读取并核验 33 字节。重叠的排他锁返回 Win32 33，范围以外的排他锁仍可取得。释放共享锁后，原重叠排他范围也可取得。试验释放全部锁和句柄，按 File ID 清理自有夹具。 [两读及六次试探原证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SHARED_SOURCE_BYTE_RANGE.json) · [LockFileEx 规则](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex)

在支持该接口的实际默认流上，若可信持有者已按 FILE_SHARE_READ 排除同流写能力，实际取得并持续持有覆盖所需 [0,n+1) 的共享锁，就能排除上一例在该范围内由并发排他范围锁导致的当前读拒绝。共享范围与已绑定 File ID、流、实际请求宽度、失败前缀和保护期同记。标准接口的锁冲突可用不等待选项在已存在排他锁时及时拒绝，应用仍要记录真实调用完成和拒绝，未核完整原生返回不提前放行。此选项也没有提供操作总时限。 [实际 FileIO 上限](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130) · [锁冲突及立即失败](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex)

每个需要保护的独立范围仍需实际取得、持有和释放。每个独立范围至少有锁与解锁两类调用，R2 和 R8 要计失败与实际收尾，R3 要按跨角色 重叠窗口中的现存柄计峰值。可在已有适当保护柄上持有范围，无须凭一次成功推定任意正式源都兼容。共享范围锁不保护映射写入、命名空间、当前权限和其它 I/O 错误。若合同仍要求复现原真实读取的所有拒绝理由，合法排他锁本来可以在早期与实际准入之间出现，主动排除它也是合同明确的环境前提。下一项是核定正式来源列表中真正要跨越准入点保护的范围、持有并发和实际允许的其它读失败。当前为普通组件资格，正式 V2、Job 和原件执行数均为零，冻结项目字节保持。

### 46 份具名来源的保护重叠与 R2/R3 分账

**来源范围。** 拿旧 58 项来源表的可复用投影逐项核对真实编译日志。44 项在准备包中有完整返回及实际卷和 File ID，共 1,104,893 字节且这些身份不同。另两项 shutil.py 和 _compression.py 在普通后备目录有实测内容，投影到准备包需另外绑定实际文件对象，共 61,879 字节。故列明 **46 项、1,166,772 字节**是一个条件范围。两份确实进入编译却不在准入表的 bz2.py 和 lzma.py 继续给实际读取付费，不能抵扣任何准入校验。其余 12 个条目仍按旧模型逐项读取。每项候选共享范围可按 [0,文件长度+1) 计，只涵盖冻结 read_input 允许的完整请求和哨兵。守护对象与数据流仍要逐项核定。 [已观察的加载和真实文件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_NATIVE_RESOLUTION_AND_PE.json) · [两项投影](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_RECEIPT_BINDING_AND_COMPILER_PATHS.json) · [逐条范围及身份](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_SOURCE_GUARD_AND_REREAD_BUDGET.json)

**同时保护与最优范围选择。** 这些来源读均先于该角色逐项准入核验。在只用持续原柄及共享范围证明、且保护中断后须重新全读的受限路线中，要节省一项复读需从本角色已证读时一直持有至该项准入。被选区间均穿过进入 admit 的共同切面。因此 H 个同存柄至多保护 H 个独立流。每角色选择 46 项中最大的 H 个，可达到该抽象模型的最小复读需求。四相同角色省去已有正文后，补读总量的正文下界为四倍未选项之和。若为每项一趟同步 FileIO.read，并按原接口为稳定文件预留一字节哨兵，其请求账是四倍未选项的长度加一之和。该算式不使用其他可能的合法版本证明，也不假设任何四角色实际已获批。 [冻结准入读取次序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:248) · [真实共享锁组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SHARED_SOURCE_BYTE_RANGE.json)

**两项同口径替换。** 在旧十四帧、满 S、迟发 Receipt 的具名 R2 模型中，旧正常 stderr 回读预留 386,821。用普通实测 765,099 字节形状代入，仍给稳定完整读留一个哨兵，增加 378,279。旧 R2 给八项产物回读 1,125,636。将该表换为同一 Q=32、U=0 条件的逐文件上界及八个哨兵，1,025,608 字节，可省 100,028。只作这两项同口径替换，较窄模型原剩 317,335，当前剩 **39,084 字节**。较宽管道模型仍差 **201,980 字节**，即使不再补任何来源正文也无法从此账证明适配。R2 上界不能混用前一不同形状的 H、故障期或授权成本。 [原 R2 列项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json) · [八项产物预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

| 上述较窄模型继续增加的独立读取 | 可给复读和其他项的字节 | 阈值 H |
|---|---:|---:|
| 暂无 | 39,084 | 39 |
| 签名存档及签名单独完整回读一次，23,919 字节 | 15,165 | 41 |
| 加四个 168 字节的实际回执读 | 14,493 | 41 |
| 上项之外另读 16,384 字节对齐目录和 439 字节标记 | −2,330 | 该账无可行 H |

H=38 的稳定正文补读至少 39,576，H=39 的请求留额 29,560。H=40 的稳定正文仍至少 19,552，H=41 的请求留额为 9,836。表的第三行在 H=41 余 **4,657 字节**。最后一行只有在目录和标记确实各由需要的独立调用读取、且尚未包含在已列证书费用中时才能加入。必须按实际来源文书及身份证明重合付费边界，尚无授权据此抵扣。签名档案回读 23,919 也是仅按正文计的最乐观值，真实哨兵与短读另扣。 [签名和回执字段](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

**R3 与尚可达故障。** 若同时要求 19 项 PE 以独立原柄从首次完整读持续保护至 W，W 准入切面此前列明的角色对象、标准流和 P 产物至少 33 柄。新增来源守护会使名义下界达到 33+19+H。H 为 39、41、46 时分别为 **91、93、98**。若 46 项源柄都从最初持续留到 W 创建，旧 37 柄的出生时点重叠，下界为 **102**。按阶段重用可避免把不同切面的最大值直接相加。按每角色独立范围、显式取得与释放，H=41 另有 328 次已列锁类动作，持有和超时回证须独立留额。共享锁取得仍需审查前史。Windows 允许同柄上共享锁叠加已存在的排他锁，这种情况下其他读者仍会受影响。需用新的无排他历史柄，或证明既有柄无此状态。锁只排除旧的冲突范围故障，ReadFile 仍能因取消、额度或其他实际 I/O 失败返回。成立的 G4 必须明确这些拒绝是由真实读保留，还是由独立批准的合同明确处理。目前未对正式源执行锁或新的目标运行。 [旧出生句柄事实](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json) · [LockFileEx 同柄条件](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex) · [ReadFile 其他错误](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile)

### 合并静态来源目录后的实际读取次数

可将纯静态目录放入原 runtime_certificate 的顶层扩展字段，仍保持每项 required pin 精确的 path、bytes、sha256 三项。冻结 R62 对每项检查精确键集，不能直接把额外 File ID 字段放进该列表。运行后才形成的 ROLE/FINAL 继续独立。启动批准在外层绑定合并文件的确切摘要，Policy 也按原门绑定它。合并文件不能记录自身未来摘要作为内部前提。以上只确定了结构和因果条件，现有入口尚无拿到这份已批准内容的预启动通道。 [冻结证书与条目](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:237) · [精确键集](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:154)

上表在独立读取签名存档和四条回执后尚余 14,493 字节。原账已经付四次最低 13,541 字节来源证书。如果合并后每份确切文书长 D，首次预启动完整读取一次，随后冻结的四个 admit 仍逐项完整读该文书，则增量为 **5D−4×13,541+439**，其中 439 是独立标记的读费。只计正文且不考虑其余费用，必须 D≤**13,643**。以旧目录样例的 14,464 作假设尺寸，虽节省一份独立名字表，却因每次扩大的证书再次被读取，总增 **18,595 字节**，比可用数多 **4,102**。14,464 是已列独立目录大小的比照，合并版本实际大小未测。 [原证书下界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json) · [旧目录和标记](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_PLAN_READONLY_INHERITANCE_AND_BUDGET.json)

若受信首次读获准确授权，可承担其中一次后来的内容读取责任，总完整读从五次降为四次，则同样 D=14,464 的增量为 **4,131**。给其余读取余 10,362，H=41 的补读留 9,836 后尚余 **526 字节**。若首次仍按对齐请求 16,384，则在补读前余 8,442，需要至少 H=42。路径、现时可读性、原门的原件批准和签名回读责任继续独立。下一项须核合并文书真实格式大小及至少一次已计完整读的合法等价，不能凭少了一个文件名减计。这是有限输入域的纸面计费。 [复读与锁的条件账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_SOURCE_GUARD_AND_REREAD_BUDGET.json)

### 合并来源证书的实算尺寸与单次读等价边界

**字段与尺寸。** 对照冻结来源入口的 60 条已列路径，56 条来自相同准备包的原始文件回证，4 条为后备目录内容的路径投影。合并时仍保留原 58 条 files 及每条 path、bytes、sha256 精确三键，同时保留原 13 个 frozen_modules。两条实际编译过而未列入原校验证书的 bz2.py、lzma.py 放入独立 extra_sources。固定的排序规则原样恢复 60 条路径。角色表和目录版本以顶层字段扩展，作用域沿用原字段。合并文书的确切原文摘要由独立启动许可和 Policy 外部绑定，运行后产生的逐角色见证仍独立，避免静态文书依赖自身摘要或未来事件。所有布尔验收标志仅作既有尺寸对比；没有创建可用于运行的证书。 [原精确字段与实际读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:237) · [静态目录原先结构](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_PLAN_READONLY_INHERITANCE_AND_BUDGET.json)

旧 58 项样例用无尾 LF 的紧凑 UTF-8 重算为 **13,541 字节**。同字段用 ASCII 转义、尾 LF 为 14,238。差额来自相同中文路径的转义和末 LF。合并样例在相应两种格式下分别为 **14,076** 和 **14,797 字节**。若另要求在静态文书逐一加入 60 项、每项 48 个十六进制字符的卷和 File ID，UTF-8 给出 **17,175 字节**的尺寸例。未观测来源对象不能填作真实值；物理身份、默认流和保护期仍须由实际读证补齐。 [实际序列化和来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_MERGED_SOURCE_CERTIFICATE_SIZING.json)

| 同一具名预算下的合并形式 | 完整读五次余量 | 独立获准只读四次余量 |
|---|---:|---:|
| 紧凑 UTF-8、14,076 字节 | −2,162 | 11,914 |
| ASCII 加 LF、14,797 字节 | −5,767 | 9,030 |
| 另留各源物理身份字段、17,175 字节 | −17,657 | −482 |

这项替换先沿用旧 R2 账中四份 13,541 字节文书和剩余 14,493 字节，再按实际新增文书读和 439 字节独立标记扣费。紧凑 UTF-8 若仅在一笔读取已获批准承担相同时点内容责任时达到四次完整读，H=41 的补读 9,836 字节后才余 **2,078 字节**。若首次保留对齐 16,384 字节请求，H=42 后余 4,066 字节。两者都未充抵其他隐含和失败义务。若同一次正式 Attempt 必须新写整份文书，14,076 字节已比认证后的 R6 剩余 8,618 多 **5,458 字节**，建立费用须实际纳入或由独立批准的既有对象证明。 [R2 持有及回读账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_SOURCE_GUARD_AND_REREAD_BUDGET.json) · [认证后的 R6](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

**可以承担哪一次。** 唯一优先核的是 P 自己的后续完整证书读。P 在受信预初始化阶段读已获准、同一实际流的完整证书。该读须绑定 P 的 PID、创建时间、权限、输入对象及已经支付的真实请求。在原有 Policy/Approval 阶段之后，P 按当次 Policy 中的精确 pin 核对同一原文。外层不同进程的读取可以提供来源关联，但不能证明 P 自己的实际读取权限及当前 I/O 结果。若保持冻结 R62，pinned 仍在准入点执行真实完整读。若正式合同还要求保留这次 ReadFile 所有可发生的拒绝，早期读证不足以推出当前成功。已有共享锁只排除所证冲突类。正式方案需证明同一受信角色早读可承担已批准的内容与错误责任，或保留真实当前读取并采用另一个经验证的 R2 账。 [同版本仍拒绝的实际反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_LOCK_FAILURE.json) · [原读取与关闭语义](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130)

### 当前准入读的权限及保留五读的紧凑尺寸

**有效合同。** R62 在已经核过真实 Policy/Approval 原文和相应权限之后，才对 runtime_certificate 调用 pinned。pinned 先校验确切路径与三字段引用，再实际打开、完整读取、关闭并核摘要。R63 草稿也明确原件路径上的读取与来源守卫保留。正式 CURRENT_SOURCE_CONTRACT 和八类额度尚未定稿。当前仍执行这次真实验证读取。想把来源文书预读作为内容证据，须独立获准对象、阶段、有效令牌及实际 P 身份，并在后续原件门通过后对同一原文做实际授权绑定。不能以启动批准的摘要替代批准事实。倘若仍保留冻结读取结果及其原生拒绝，早读摘要和配置相同不足以证明后来的实际成功。 [R62 原 gate](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:237) · [R63 先行批准与原件顺序](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json) · [当前审批项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json)

**内容锚与权限锚。** CreateFile 打开时根据当前线程令牌、文件安全描述符和请求权限完成判断。此前已得句柄描述已获权利，无法替另一时点的一次全新打开作证。先前自有 NTFS 实验已观察旧写柄在 DACL 收紧后仍持有旧能力。对后续准入，新打开可核当前角色实际访问，ReOpenFile 可复核同物及分享约束，但不自动覆盖原路径解析和 ReadFile 正文错误。共享范围锁能在已说明区间排除冲突，额度、取消或其他读取错误仍有独立路径。R64 以来的实际角色与保管身份尚未完成此次授权。本轮未触碰任何 ACL，也未修改读取规则。 [Windows 真实权限检查](https://learn.microsoft.com/en-us/windows/win32/fileio/file-security-and-access-rights) · [旧柄保留的独立回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_NTFS_RETENTION_ACCESS_BOUNDARY.json) · [ReOpenFile](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-reopenfile) · [同版本读拒绝](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_LOCK_FAILURE.json)

**保留五读的实算对照。** 若启动许可已绑定字面布局、角色次序及两份非准入表内模块的确切名称，旧 58 项不动。两份额外编译源的绝对路径由已绑定的 shutil.py 所在目录加固定 basename 重建。此次在样本上逐字检查均相同。实际字节数 11,847、13,277 各用一份无符号 16 位数表示，加两个 SHA-256 共 **68 字节**，采用指定不填充的 RFC 4648 Base64url 后为 91 字符。JSON 顶层 extra 字段及分隔共加 **102 字节**。这样无需再次发送两份绝对路径、角色列表和模式标签的字面。那些值来自已批准的外部布局绑定，实际新增签发、端点和证据费用仍需单记。保留旧紧凑 UTF-8 的 13,541 字节结构，合并为 **13,643 字节**。这只是现有标准编码的纸面等价样例，未生成任何可运行证书。 [Base64url 与固定数据长度](https://www.rfc-editor.org/rfc/rfc4648.html#section-5) · [样本路径与预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_READ_AUTHORITY_AND_FIVE_READ_BOUNDARY.json)

**四个哨兵的必要性。** 旧具名预算扣过的源证书 floor 只含正文长度。冻结 R62 成功获取 runtime_certificate 后，紧接着还必须正量读取 capacity_certificate。两条读取之间不刷新 pending_bytes，所以在每个希望通过的角色上，来源文书前的剩余额度必然大于其正文长度。read_input 实际请求便为长度加一。四次原位读取至少四个未付哨兵，额外预启动读即使仅请求正文也要另付。合并例五份正文与标记相对旧四份正文费用增加 14,490，从 14,493 中只余 3。四个哨兵追加后已差 **1 字节**。若预启动读取也需一个，差 **2 字节**。即便把站位字段名压至一个字符，扣上述四个哨兵只余 **19 字节**。完整保留 46 个来源、其他验证和读费的事实尚未达到这个级别的证明。 [冻结两次顺序读](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:237) · [哨兵实际请求式](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130)

在保留 14,076 字节完整字段模式、仍五读、且同样另计四个现行哨兵时，另一种纸面见证是重建一个真实更短的获批路径根。若先能核实 60 项的每条 JSON 路径都实减至少 8 字节，才可能覆盖这组独立读取的已列缺口。在只持续锁住 H=41、补读仍付 9,836 字节的模型中，同一替换要求每条至少实减 41 字节。这个结论只比较边界；改合法根或产生别名的实际作用域、原物保护、真实加载路径、新建立成本和授权须分别证明。唯一下一项是审查是否有已经授权且真实可认证的路径投影，可在保持五次完整读取时提供这种字节量。正式 P、V2 与 Job 执行数仍为零。 [原 14,076 字节样例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_MERGED_SOURCE_CERTIFICATE_SIZING.json) · [保护及复读份额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_SOURCE_GUARD_AND_REREAD_BUDGET.json)

### 冻结 C 盘路径的只读投影核对

对已列 D 盘准备包的 60 条绝对路径，保持原相对名，投影到冻结 R62 的 C 盘解释器同级目录。只查常规文件存在性，60 项均可定位，未读取其正文。JSON 中每条确切路径字段少 **19 字节**，文书单份少 1,140，五次读取少 5,700。在其余字段、准备包读取大小及观察账各自保持先前条件的反事实中，扣 2,162 字节原缺口和四个哨兵，余 3,534 字节。按前一组已列复读开销仍至少需 **43 个**守护，余 2,018 字节。H=41 时仍缺 6,302。该数只给出名字变短的独立贡献。 [具名权重](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_SOURCE_GUARD_AND_REREAD_BUDGET.json)

冻结路径比较对实际加载的模块位置按字面匹配，重新投影须证相同路径的真实模块与读取。C 盘的 EOF、源码原文、摘要、卷和 File ID、现有缓存选择、实际 PE 闭包与 D 盘旧样本独立核定。历史 C 盘真实观察已有额外缓存和 PE 费用；既有 options 中 -B 只限定写缓存，不能推出那个闭包不会读取缓存。现在没有一份获批的 C 盘 60 条实际同一来源清单，可以在后续验收中直接替代这个 D 盘样例。下一项要以同一次 C 盘常规加载的现有可核证据重新计 PE、缓存及普通读差额，判断路径短的收益是否仍成立。没有创建路径别名，也没有改动现有来源配置。 [实际模块字段](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:163) · [C 盘普通来源分账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_MODULE_ORIGIN_SPLIT_AND_PE_REPLAY.json)

### C 盘同进程来源清单与当前读取下界

**重新观察同一进程。** 用冻结 C 盘解释器与 -I -S -B -X utf8、原两个环境键启动一次普通诊断，只抽取 runtime 和 parser，并导入其后需要的标准模块。没有执行项目入口、Policy/Approval、Native 调用流程或 Job。该进程记录同次各阶段 module/cache 和 K32 映像清单。当前结果为 **66 个绝对模块路径、50 个已存在缓存路径、33 个映像路径**。观察钩子在解释器基础启动后安装，记录了随后全部 47 次相应文件打开，均为 pyc。包括 shutil、_compression、bz2、lzma 的 pyc。该观察给的是打开事件，缓存路径存在和真实完整读取分别记。当前 hashlib.sha256 来自 _hashlib。 [当前同一进程原始清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SAME_RUN_ORIGIN_CENSUS.json)

**同名目录的实际差异。** 先前核存在的 60 个 C 盘位置均出现在当前 66 个模块路径中。增加的是 ctypes 两份源码路径，以及 _ctypes、_hashlib、_bz2、_lzma 四个 pyd。旧普通记录的 116 个模块及缓存，与当前路径、长度、卷及 File ID 对照均一致。另以旧实际 LOAD_DLL/创建事件 hFile 的完整路径对当前映像清单复核，13 项的对应长度和两项身份字段相符。实际 hFile 来自旧普通进程，当前仅核元数据，不能宣称当前得到相同 SHA 或正式目标的版本保护。_hashlib 相应 C 盘外部 PE 集包括 8,003,376 字节 libcrypto。旧 D 案例的无 OpenSSL 组件或当前缓存策略都需另有实际连续来源和许可。 [旧 hFile 与 SHA](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_MODULE_ORIGIN_SPLIT_AND_PE_REPLAY.json) · [当前和旧对象表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_R2_SAME_RUN_LOWER_BOUND.json)

**复算同一账。** 对冻结 R62 四角色共用同一份 Policy、来源证书且独立逐项完整读的合格支路，以当前模块和缓存清单并集为准。各角色四份固定正文合计 213,461 字节每角色。解释器已在固定项，五个 pyd 已在模块项。只给与二者均不重合的已核外部 PE 一次完整读。仅证书内部 files 数组据三键、当前字面绝对路径、整数长度及 64 个字符的十六进制摘要计算最小紧凑 UTF-8，旧有其它字段、真实批准和额外读继续另计。满 S=128,000 且四角色都实际到达所列 Ready 支路时，两份原件共四次读取、内联 Hex claim 供三个子角色完整读取，另至少 10S。 [冻结来源读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:237) · [完整 claim 被子角色读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:890)

| C 盘算例 | 模块和所选缓存、固定正文及 PE | 再计四次最小 files JSON | 再计满 S 及内联 claim |
|---|---:|---:|---:|
| 已观察缓存保留、只计最小四个外部 hFile | 34,647,924 | 34,748,928 | 36,028,928 |
| 假设缓存全部省去、保留 66 个正文与七个外部 hFile | 33,620,580 | 33,675,072 | 34,955,072 |

第一行仅正文在最有利的外部共享读前提下已超 **1,093,492 字节**。第二行是条件压力对照，完全省掉缓存时仅正文仍超 **66,148 字节**。若分别再计最小 files JSON 与所列满 S，超额为 **2,474,496** 和 **1,400,640 字节**。此前 5,700 字节的字面节省用于同一 60 项名字投影，当前表已经按真实 C 盘名字重算。前两组正文字节项甚至没有包含那些名字。不能再把两个数字视为可抵扣同一费用。-B 只阻止写缓存，当前实际已观察读取的请求序列。此前设置不同缓存前缀的普通结果不等于冻结子角色可延用该变量。 [缓存前缀对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PYCACHE_PREFIX_PROJECTION.json) · [完整机器算式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_R2_SAME_RUN_LOWER_BOUND.json)

因此，**只换较短根路径的 C 盘候选在所列完整复读责任下不能闭合**。下一项应先在同一已批准真实来源合同内确定可消去的大项。包括同角色实际完整读取证据、获准的连续版本证明或真正减少的运行依赖，且仍需保留实际读取拒绝语义。C 盘更短可作诊断证据，G4 和正式测试资格尚待审批。当前只多执行一个普通合成来源清单观测。

### C 盘内置 SHA 回退及完整来源读取必要界

**当前对照。** 以同一冻结 C 盘解释器和运行参数，在一次独立普通进程中模拟 _hashlib 不可用，重走原 runtime、parser、ctypes 和 msvcrt 的观测边界。未修改解释器包、项目源码或正式配置。标准库改用 _sha2，对固定 abc 得到同一已知 SHA-256。相比前一次现机清单，模块从 66 到 65，缓存仍 50，映像从 33 到 30。消失的是 **70,448 字节 _hashlib.pyd、8,003,376 字节 libcrypto-3-x64.dll 与 1,583,032 字节 crypt32.dll**。其余所列路径、卷、File ID、长度在两份观测中相符。这里的映像清单来自本进程模块查询，正式加载的真实 hFile、版本保护和授权仍须独立验证。 [实测回退](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SHA2_CURRENT_ORIGIN_CENSUS.json) · [对照原运行](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SAME_RUN_ORIGIN_CENSUS.json)

**消除重复计价后仍需证明的量。** _hashlib.pyd 原本位于每角色完整模块准入，四份正文可随实际经批准的依赖缩减发生差额。libcrypto 与 crypt32 在外部 PE 栏。其余 30 个映像中剔除已在固定项收费的解释器和已在模块来源中的四份 pyd，余 **25 个外部对象，32,319,752 字节**。按现有名称及元数据身份核算均为不同对象。C 盘若在四角色中仍使用全量冻结来源准入，共同 65 个模块加 50 个缓存每角色为 3,208,896 字节，files 段最小紧凑原文 25,044 字节。满 S 原文和三个完整 claim 的已列下界为 1,280,000。此账只核实际具名的启动前缀，后续新增来源与错误未省略但需要另外付费。 [算式和权限边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_SHA2_DEPENDENCY_AND_R2_BOUNDS.json)

| 条件账 | R2 字节 | 相对 32 MiB 的差额 |
|---|---:|---:|
| 外部 25 项各完整读取一次，加四份共同来源与固定项，先不计证书及业务原件 | 46,009,180 | 超 12,454,748 |
| 上项再计最小 files 字段和满 S 的已列原件/claim | 47,389,356 | 超 13,834,924 |
| 仍计外部 25 项，乐观将共同清单复读和证书均按零费，只加固定项及满 S | 34,453,596 | 超 899,164 |
| 只放入先前七项 hFile 中仍实际出现的六项，其余外部 PE 暂不计，四角色复读与满 S 保持 | 31,896,060 | 余 1,658,372 |

最末行没有提供全映像的准入。未列的 19 个外部对象还有 15,493,296 字节。即便日后实际证明所有共同清单都可以免复读，若同一资源域仍要求外部 25 项逐一付全正文，固定项及满 S 之后也至少差 899,164 字节。这一缺口不随选择哪个目录文件名消失。若保留冻结复读且只改外部授权复用，最乐观也须抵扣 **13,834,924 字节**。两个最大外部对象合计只有 11,273,672，至少三项才有达到所列额度的可能。全部解释器目录内的外部映像仅 7,225,872 字节，因此若限定只使用私有解释器目录内的旧完整证据，连理想满抵扣也差 **6,609,052 字节**。这些极限不授予任何实际抵扣。 [旧 C 路线及 hFile](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_R2_SAME_RUN_LOWER_BOUND.json)

标准回退缩减了已见依赖，仍需实证合法运行环境能维持它，而且来源验证权、读失败语义和依赖闭包要一起验收。当前并没有一项经过正式批准可以从 R2 免费移走。进一步在保留 C 映像的路径上调整读取摘要不会补齐全账。下一项优先核既有 19 映像精简准备包这条真实减少依赖的路线，确认实际冻结功能、原读要求以及启动至退出的完整闭包。C 端本轮多一次普通受控对照，正式执行数为零。

### 精简准备包的角色绑定与原生调用覆盖

**冻结路径的直接阻断。** D 盘准备物 python.exe 的 107,312 字节和 SHA 与冻结 C 盘解释器原文相同，实际绝对路径与文件对象各异。旧 19 映像样本还使用另一个实际嵌入启动器 bootstrap_read.exe 作主映像。冻结 admit 要求 sys.executable 等于 C 盘 PYTHON，并核 Policy 的解释器确切路径与 pin。Native.identity 另以 QueryFullProcessImageNameW 向 Windows 查询实际可执行映像，再比较同一冻结路径。单独改 Python 显示的 sys.executable 无法承担后一项。spawn 将固定 PYTHON 同时用于 CreateProcessW 的 lpApplicationName 和 argv 首项。只有 P 采用精简环境时，冻结派生仍启动 C 盘后继。故同一可运行路线至少须联合绑定 P/H/L/W、实际主映像、解释器源码和每条父子出生路径。不能用仅允许 P 一次的外层例外代替。 [入口与 Policy pin](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:226) · [实际映像验证](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:609) · [后继创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:829)

**混合路线费用。** D 盘样本 19 个不同事件对象、完整正文 22,199,392 字节。C 盘旧实际普通 hFile 中，python312.dll 虽与 D 盘同摘要，却是不同卷及 File ID，6,985,520 字节。C 盘 libcrypto 8,003,376 字节不在 D 观察。若要求分别完整读同一具名混合启动的实际 PE 对象，哪怕只纳入这两个额外 C 项，已需 **37,188,288 字节**，超 32 MiB **3,633,856 字节**。对两份历史普通 hFile 记录逐物理身份去重，共享五项后的具名样本并集仍需 37,791,200 字节。上述计算均不用 C 端业务文件及验证证书。若 C 的三个后继也采用前一模拟无 _hashlib 场景且其 115 个共同模块与缓存仍各完整读，给 libcrypto 零费的反事实下界仍是 **38,811,600**。每项反证只针对给定相同运行集及全读义务，两个原实验没有合称一个真实 Attempt。 [D 的实际事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_NATIVE_RESOLUTION_AND_PE.json) · [C 的实际事件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_MODULE_ORIGIN_SPLIT_AND_PE_REPLAY.json) · [无 OpenSSL 对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_SHA2_DEPENDENCY_AND_R2_BOUNDS.json)

**现有准备包的缺项。** 此次按原准备内容和当前元数据同时核对，运行目录仍没有 shutil.py、_compression.py、bz2.py、lzma.py 及相关 _bz2/_lzma 扩展，也没有 _ctypes.pyd。Python 的 ctypes 源文件入口存在。旧纯 parser 对照已经在 shutil 不可用处真实拒绝。旧内置 SHA 的 19 映像样本未直接运行这份完整冻结控制器，且未构成缺项补齐后仍保持 19 项的证明。已有候选编译记录的两个未驻留 wrapper 仍须按实际读取付费，出错和退出路径也都要计入。 [旧 parser 及四份读入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json) · [当前准备盘状态和核算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_PREPARED_RUNTIME_ROLE_BINDINGS_AND_ABI_COVERAGE.json)

**ABI 和失效覆盖。** 67 项布局断言及静态链接产物证明类型和链接范围，链接 PE 本身入口 RVA 为零。D 盘普通进程的 24 项地址解析与冻结 signatures 集一致，实际仅运行了 GetCurrentProcess、GetProcessId、GetProcessTimes、QueryFullProcessImageNameW、GetExitCodeProcess 五类只读调用。仍需覆盖 **19 类**。管道四类，进程创建、向后继的句柄传递及属性表七类，Job 六类，Wait 和 Close 两类。当前诊断的外侧退出码 37 属于该普通进程的完成，不给冻结 P 的清理发布及全部目标进程退出签发事实。Native.call 在故障包装前记录 pending。在跨同等替代层的错误或 Python 再分配失败路径，应保留实际 API 返回和 LastError，CreatePipe 与 CreateProcessW 的两个实际返回句柄都要有能独立回收的所有权记录。阻塞与返回线程状态需要保持冻结行为；原例中 ctypes 对返回和 LastError 的处理顺序仍是语义基准。现有证据不足以把不明返回、C 侧槽未知或关闭未派发写成成功。 [ABI 原证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ABI_STATIC_LINK_EVIDENCE.json) · [冻结调用包装](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:559)

下一项应在纸面冻结实际四角色候选角色绑定时，把非只读的 19 类调用、失败证据和 cleanup 的所有权原子登记作为同一次完整授权范围的必需条件。实际源、外层角色和额外读取均未获此次替代许可。本轮仅重用证据和只读文件元数据，正式运行数为零。


### D 盘四角色验收与合成描述符的观察边界

确认审签摘要 fa86bf03… 的唯一一次授权已用。V1 对新挂起子进程的 0x40 请求实际获准，故在恢复前停止，退出码 254。未完成样本发布、外层 stdout EOF 和正式保管；V2 未执行。

选定一条全 D 盘、保留标准 ctypes 的纸面方案。四条启动边、进程身份、持柄责任和剩余 19 项原生行为已逐项登记。保留分开编译读、四角色独立 pin 与满 S 内联 claim 时，另付 PE 正文至多 20,998,228 字节是必要条件。若 PE 账达到旧独立组件样本的 22,199,392 字节，所列条件下最少超 1,201,164 字节。该 PE 集合尚待本方案的真实绑定。已补双输出首个登记失败的纸面轨迹。

若把 V2 合成描述符照搬至 L_s 与 W_s，同 SID 的普通非提升 P 在独立 OpenProcess 请求中的 0x40 缺少权源。该组合在冻结观察门停止。V2 对合成对象的六项检查与正式保管者、来源持有者和观察边的权限分别核验。下一项用逐对象请求账检验 R2 并明确每笔读的真实权限与错误责任。 [角色、资源与 19 项原生行为矩阵](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_FOUR_ROLE_D_ACCEPTANCE_MATRIX.md)


逐对象复核 19 个旧 PE。免除旧启动器、apphelp.dll 和 bcrypt.dll，余 16 个完整正文各付一次仍占 21,223,344 字节。在具名独立读取账中已超 225,116 字节。此范围同时将新 D 解释器及新增 PE 费用取零。下一项先核这 16 个是否在真实 D-only 候选闭包中保留。 [逐对象核算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_FOUR_ROLE_D_ACCEPTANCE_MATRIX.md)


### 直接 D 解释器的普通观察与 stock ctypes 的费用门

从准备目录直接启动一次普通 Python，保留 -I -S -B -X utf8 和冻结的两个环境键。启动时 15 个映像路径，标准模块导入和一次普通 os.urandom 后共 17 个。实际 SHA-256 后端为 _sha2，退出码 37，stderr 空。没有构造 parser 或读取授权原件，没有导入正式驱动、使用 AppContainer 或创建 Job。 [原始普通运行](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PREPARED_DIRECT_RUNTIME_PE_PREFIX.json)

15 个映像的实际路径与旧 debug hFile 路径一致，事后的磁盘读也与旧 hFile 的卷、File ID、长度与 SHA 相符，共 21,161,416 字节。现时 D 私有 vcruntime140.dll 与旧 System32 文件等长同 SHA，但文件身份不同。旧启动器、apphelp.dll 与 kernel.appcore.dll 不在两次直接快照内，瞬态装载仍未覆盖。bcrypt.dll 已实际载入且是 D python312.dll 的直接依赖。原有条件固定项 12,556,204 加所列 15 份独立 PE 正文后需 33,717,620 字节，超过 32 MiB 163,188 字节。计算暂免新解释器、私有运行库、其余 PE、证书及尾部开销。

锁定的 stock _ctypes.pyd 还直接导入 ole32.dll、OLEAUT32.dll 与 libffi-8.dll。前两者在既存 C 的 _sha2 诊断中实际出现，本轮核实同磁盘对象与原尺寸，两份正文共 2,636,728 字节。若完整 D 路线仍独立读取这些 PE，所列缺口升至 2,799,916 字节。即使免除四角色全部 693,512 字节的 ctypes 编译与 pin 正文项，仍差 2,106,404 字节。两个 OLE 在完整 D 角色中的映射版本仍须验证。以上是指定独立读合同的边界，运行快照的路径和事后磁盘回读不抵扣待验运行的授权读。 [对象、导入及独立读取账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_DIRECT_D_PE_PATH_AND_CTYPES_READ_BOUND.json)

下一项检查具名双 OLE 情形的等价请求压减，先核真实同读可复用范围及拒绝语义。正式 D、CC02、原件读取、目标 Job 和回归计数未新增。


### 具名正文合并只覆盖三个角色时的反证

保留双 OLE、满 S、每角色固定四份正文及现行成本模型。用当前同摘要的实现授权文本 24,555、冻结源码 72,802、D 解释器 107,312 与 R61 决定 8,792 字节核对，四角色固定项再付 853,844 字节。四份均与已列的 44+2 编译正文、58 项逐条正文与所选 15 个 PE + 两个 OLE 的独立验证请求分开。条件下界超 R2 **3,653,760 字节**。源合同启用前可以用具名大小检验候选，实际变更路径或准入读序后应重新计费。 [具名 PE 和满 S 底账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_DIRECT_D_PE_PATH_AND_CTYPES_READ_BOUND.json)

若候选唯一节省来自 44+2 个旧样本已核编译正文与其 pin 的同读，单角色最多扣 1,166,772 字节。只覆盖三个角色，即便三份均完整替换，仍欠 **153,444 字节**。覆盖全部四角色的理论最大扣减余量为 **1,013,328 字节**，该数在证书、补齐的解释器和 vcruntime PE 账、其它后续加载、哨兵及出错取证之前，仍是上限。它明确排除只在 P 或任意三个角色做这项替换的路线，不扩展到还具有其他实际节省的合同。

许可条件仍须含实际角色、时点、版本和可观察拒绝。旧实验同对象稳定时早读和解锁后的读均通过，中间实际 ReadFile 可由 Win32 33 拒绝。因此缓存早读摘要替换迟读，单靠物理身份与正文版本相等不能保留原错误合同。下一项针对第四角色至少 153,444 字节的候选同读核其权限、保护期、原位失败及所有补费。 [同版本读取拒绝实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_LOCK_FAILURE.json)


### 第四角色的真实晚读与具名布局淘汰

前面 D 盘四角色的普通前缀和逐对象账为实质进展。给第四角色选当前 46 个来源里最大的 argparse.py 与 subprocess.py，两份合计 189,902 字节，单份均小于所欠的 153,444 字节。在两份等长新建合成文件上，早读全文成功，独立句柄随后排他锁住中间一个字节。新鲜打开、首尾抽读、文件身份和元数据检查仍通过，完整 ReadFile 均返回 Win32 33。同一整段非阻塞共享锁在两份样本上也返回 33，说明它能检测已观察的锁冲突。正文遗漏位置的构造推广至自适应抽读。对仅从查询区间和稳定元数据取证的方案，成功轨迹要保留原整读的锁拒绝就必须实际覆盖每个正文字节，故净节省为零。

继续检验成熟 CPython 布局。标准冻结的五个 D 模块仍保留绝对 __file__。仅冻结前六份的编译正文仍差 1,687,140 字节。对具名 46 项做无优化 marshal 尺寸测量，假定继续付原路径 pin、原已计费映像不缩小且新增未压缩正文至少单付一次，择优冻结的最大净额仍差 218,808 字节。纯尺寸测量无执行、无代码产物，未构建新解释器。

普通 zipimport 成功样本证明，原成员名称为非实体的绝对归档成员路径，lstat 返回 Win32 3。只列实际归档会在成员路径比对处失败，列成员路径则在前面的 pinned 处失败。前三次归档相关普通启动分别为缺原始子回执的父断言、importlib.import_module 缺失、换用内置导入后成功。另有一次测现存冻结属性的普通 D 启动。合成对象已回收，正式 CC02、原件、目标 Job、项目回归和源码修改计数无新增。下一项只核档案物理对象与成员来源的可审合同。 [证明、原始记录及适用边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_LATE_READ_COVERAGE_AND_SOURCE_LAYOUT.md)


### 物理归档、成员使用和具名请求账

前轮的晚读反例和标准路径拒绝为实质进展。本轮将真实归档打开、目录成员与编译供给、实际角色和原件授权分离核定。仅晚读 SHA 无法绑定先前成员，zipimport 目录表路径缓存与实际原文的多次 open_code 是独立证据。保留四角色各自实际晚读物理归档，先行正当性须有独立来源领域和连续版本证明。

准备目录中普通 D 解释器的两个无害样本均由标准 zipimport 导入，含三次归档打开和两次编译。zlib 为内置，默认 open_code 的 30 字节逻辑读实际底层推进 8,192 字节。具名 46 项全 Deflate 9 归档为 292,764 字节。普通叶子回放中每角色默认缓冲请求 1,040,384，裸流请求 581,693。两次回放中的库内容仅编译以记录读请求，未执行其中的模块。第一次观察代码误用 _io.RawIOBase 后失败，已保留失败并改用 io.RawIOBase。四次普通子进程，全部自有临时物已回收。

默认缓冲加四次晚读和一次前置整档，在单付 D 的 vcruntime 正文时具名账已差 69,489。非缓冲保留四次前置和四次晚读，再补 D 的 vcruntime 与 libffi，仍有 843,156 供其它支出，未能证明全运行费用。每个角色切回默认缓冲需再付 458,691，所以具名八读方案至多允许一个角色用默认缓冲。父进程单独安装钩子无法覆盖子应用程序。下一项核真实角色首次导入前的原生接口和同版保护，随后计证书、句柄、失败与收尾。G2 原件、目标 Job、回归及授权均无变化。 [档案来源纸面合同及逐次请求证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ARCHIVE_MEMBER_PROVENANCE_AND_R2.md)


### 四角色归档接口、真实保护与收尾证据

上一轮形成具名实际归档读账，属实质进展。本轮核定现有冻结应用程序路径、映像 SHA 与 Windows 实际映像定位三处。父进程的 pre-init 回调不传播到以明确应用程序参数新建的独立子解释器。具名八次全文条件至少三个角色需实际在首个代码打开前选择非缓冲。

在持有者新建的本地 NTFS 归档上，已有可写视图即使关闭文件与区段柄，仍令新只读分享保护打开返回 32。撤销视图且保护打开成功后，普通 Python 的真实导入和新鲜打开通过，冲突写打开返回 32。独立只读柄可以持有排他单字节锁，晚读在新鲜打开成功后返回 PermissionError。整段共享锁保持时独立排他申请返回 33，同一归档新鲜读再次成功。同一具名普通改名对被改名目录仅属性打开时成功，目录列表打开后返回 32。后代文件和目录的结果另列。所有对象、句柄和映射均已回收，仅计三个普通 D 子进程。

四角色以单次原生定位、打开、读、关闭、流身份查询为计费单位时，具名正常归档层已需 3,160 次；整体时限与失败仍无上界。未压缩每打开完整卷与 File ID，8,928 字节足以超过具名 R6 余量。相同观察轨迹的四份静态标准压缩比较，按每打开同步刷新共 5,574 字节。单次权威累计写在 7,970 字节格内名义剩 2,396，双写已超 3,178。四份是重复同一普通轨迹用于计费，完整角色鉴权、故障证据和实时持久化尚待证。 [角色边、物理保护与证据费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ARCHIVE_ROLE_BOOT_AND_CONTINUITY.md)


### 现有宿主的单写、可读尾部与 W_s 故障截点

前轮实际归档保护、目录与压缩费用属实质进展。R56 证据写者逐条 write/flush/fsync 然后推进内存前缀，当前实际接线只覆盖 R53 本地宿主，不接收四角色准入前逐打开的事实。即把 372 条都降为原格式 22 字节的最短 JSONL 外壳，仍超具名 R6 214 字节。R47 沿旧标准流发送再 Base64 落盘，具名 5,574 字节即产生至少 13,006 累计字节，超 5,036。R62 P 的写者在 admit 后产生，保留八文件和早期归档事实的真实先后。

两件自有临时文件中，一件二次写入直接以 os._exit(37) 退出，一件确认第二次 fsync 回来再同样退出。各自命令和执行证据完好，文件退后都读到相同两条共 59 字节及相同 SHA。可读尾部、有效压缩边界及退出码自身无法证明先前同步实际返回。可归因后继记录可证明前一段，最终段仍由独立观察者确认或留 UNKNOWN。两次普通子进程，无掉电推论，临时物已清理。

若对新的每打开刷新体另计 744 字节长度、672 字节既有模板确认，具名单写余 980 字节。若还需一份独立旧形状终态及签名，仅余 332。失败原始 bytes 和真实 Throwable 仍按各阶段另计，旧前置 2,532 字节样本不与晚尾盲加。选定 W_s 源失败时，正常前九条可保留，后五条不可达，旧相应发送预留 62,632 字节。stdout EOF 先到与 stderr 块先到决定是否发送 DESCENDANT_CHANNEL_FAILURE，需用两分支分别计观察到的原文及真实后续。正式原件、CC02、Job、回归和既有授权均无变化。 [既有宿主边界、单写及分支预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ARCHIVE_ONE_WRITE_PREFIX_ADMISSION.md)


### W_s 归档末段故障的 EOF 首到支路

上一阶段的既有宿主否决及同字节退出回读证据属实质进展。本轮区分实际 W_s stdout EOF、L_s 已捕获但未转发的 W stderr、H_s 的第一个 L 终端块、P 的确定失败和外侧真实收尾。普通子进程在 stdout 已达原生 109 且 stderr 暂无数据时仍可运行，放行后确有新的 stderr。另两次默认 C 终端普通合成验证中，W 原始 2,532 字节不同，L 模型的全诊断各 49,028，首 4,096 字节相同，实际首块都是 56；第一份原文 Hex 从偏移 4,448 起。H 只转发这首块，P 在 H 终端之前停止时，已捕获原文可以留在进程内。这一具名因果反例独立于可用预算。

重算选择的 H 首块 986 字节和九条可达正常发送 67,924，五条正常后缀与原晚 Receipt 独立外侧样例分开。Q=32、U=0 的具名基础账在未补正 STOP、EXIT、emergency、实际原文来源、外侧及未知尾的条件下为 R6 987,816、R7 995,346。相应 1,109,336 / 1,101,806 字节差额不能代替原文保全保证。常规文件试验亲见同一写端仍打开时读为 0，之后同柄读到 45 字节。若直接替换 stderr 端点而沿用原零长 EOF 语义会产生错误判断。下一项要求独立确认 W_s 真实原文写端、物理对象、尾部退出与阶段许可。正式原件、CC02、目标 Job、回归与工程源码均无变更。 [失败原文、终止顺序及 R6/R7 账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_CAPTURE_AND_BUDGET.md)


### W_s stderr 独立物理留存与写端终结

上一轮具名 EOF、首块不可辨及直连文件读零语义均属实质进展。普通外侧预建文件，留读锚，独立子进程标准继承追加权限 stderr，stdout 保持管道且先 EOF。真正原文在这个时点为 0，之后实际被接受 2,532 字节。进程退出后存活的已知父侧追加句柄确使带写最终围栏返回 Win32 32。最后冲突写柄关闭后，只读围栏 flush 返回 5；同物含写资格的最终围栏 flush 与完整读返回成功，2533 请求确认 2532 字节。

第二个自有测试中，原 RW 围栏保持时独立打开只读无写共享返回 32。取同对象不可继承的只读子集别名后关闭原 RW 柄，仍观察冲突写打开返回 32；读出同物原文。最后别名关闭后才可重新打开写者。两处-持有桥需另验真实命名空间、授权、所有写柄和收尾；普通试验不自动转作正式 W_s。自有临时对象已清。R62 现有 L_s 真实出生端没有获签直接 stderr 对象，旧管道 EOF 语义继续独立。成熟基线同样具备标准直选和最后写者收尾，机制分离未成立，未写实现。

前账 R6 已含旧 W 原始写 2532，独立物理原文只写一次时账仍为 987,816 加实际差分。R7 多付一份实际存在的原文后为 997,878 加真实差分。按被冻结 R59 计接受量和未知保守留额，读回哨兵无先强制写限能力。下一步核 W 前置来源拒绝的 C 全终端、CRT 回退及真正尾部的累计字节。工程源码、批准包、正式原件、CC02、目标 Job 和回归无变化。 [W_s 独立原文、实际写端和预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)


### W_s 前置来源失败的终端界及实际异常链

前轮原件物理信道的正常组件属实质进展。本轮对固定 pinned 读拒绝的原 AST 早期分支，以 p=110000、a=18000 占满获批整数位宽，叠加一次真实 stderr 原生拒绝。Win32/Python/CRT 端都在同一自有文件，追加柄实接。最后一段 WriteFile 拒绝给出 2,494 字节正常前缀、747 CRT、39 已恢复尾部，共 3,280。正常上界 2,533，稳定 repr 589，加保守 CRT 标题 187。具名末段拒绝上界 3,309；只一趟同编码正常恢复缓冲条件下取 5,842。在旧 EOF 分支对应基础为 R6 991,126 和 R7 1,001,188，其它源与收尾差分仍要补。

普通缺失路径链的正常终端是 3,892 字节。独立普通首行拒绝样本中原 MissingPath 上下文真实存在，真实输出只有 4 + 730 + 52 = 786，原生错误路径从整个同物终端输出消失。原文文件全到达只确认实际物理输出，不能补出格式化中已省略的 Throwable。验证了普通标准 sys.excepthook 审计事件。在同一真实 stderr 尚为 0 时取得 WinError 2 和原文件名等字段，普通见证 stdout 2,639 字节，后续默认 C 正常打印。这个额外 stdout 不在正式 R62 允许协议内，正式前置落盘和预算仍要独立核查。本轮四个普通子进程，无项目代码实现、正式原件、CC02、目标 Job 或回归。 [W 型终端、真实回退与异常上下文证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_PREADMISSION_TERMINAL_CAPACITY_AND_CONTEXT.md)


### 独立确认发生在默认 C 之前及审计失败反例

前一轮 W 条件终端额度和丢失路径上下文是实质进展。本轮三个自有普通 W 形状 AST 子进程使用同一标准 sys.excepthook 审计。外侧先收真实缺失路径和 WinError 2。真正观察子仍存活且 stderr 文件在收到消息以及外侧提交前后都是零。成功情况 2,600 字节经独立原生 write + FlushFileBuffers + 关闭后同物完整读回，随后才发 7 字节许可，默认 C 写出 3,909。

两个负例实际原生写因一字节锁返回 33，文件关闭后实读零。已收的 2,602 或 2,606 字节观测仍有普通内存回证，不能算已提交。否定应答后回调正常返回，实际默认 C 写 3,912；同样首次写拒绝后若 audit 抛 RuntimeError，实际默认 C 完全没有写。三次子退出均为 1，已清理。强通用标准审计能完成相应普通组件，没有给出独立机制分离。

原 W 角色 stdout 以长度和 nonce 约束，具名消息前四字节的长度值为 1,986,339,451，大于 65,536，原信道直接拒绝。stdin 阶段原有 BOOTSTRAP，无前置可信回执；相应对象受实际出生边与外侧职责约束。成功具名总计 9,116 累计写与 6,509 共存字节。旧 EOF 条件账下基数 R6/R7 为 994,400 / 1,001,855，其余期限、身份和失败差分未证。下一项仅查真实出生边可授权的独立接口与等待/退出责任。正式原件、CC02、目标 Job、回归及批准均无变更。 [前置异常外侧确认、写失败及冻结接口边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_PRE_C_EXTERNAL_AUTHORITY_AND_FAILURE_BOUNDARY.md)


### 四层普通出生边、ACK 与同步写中止后的已见字节

前轮前置独立同步和 RTE 抑制是真实进展。本轮两条四层普通进程链在三根常规测试标准流外只转交证据写端与 SYNCHRONIZE 事件句柄。根不继承其证据读端和设置信号权，末级直接 SetEvent 均得 5。外侧确认 21 字节和 109，真正同步、关闭和回读后，设置事件一条实际 wait=0。另一条无持久化也无信号，末级 wait=258，1,500 ms 请求的样本观察约 1,516 ms。两条各四普通子进程均完成，正式未变化。

另一个普通试验中，匿名管道容量字段 4,096，65536 同步写待完成而 Peek 已报 65,536。预信号后 130 ms 的进程等待仍返回 258，未发 WriteFile 返回标记。排空后确认真正写返回、ACK 和 109。初版误把可读量限于小于请求，保留该未完成样本，修正后的实测裁定两种指标独立。前置写不闭合，定时等待 ACK 无法覆盖全路径。

同一普通进程的 65,536 字节同步写取消在未接收与已接收 4,096 两种条件均返回 Native 995、输出槽 0。后者此前确有实际正量抵达和可核 SHA。两次真实写柄关闭、末端 109 和线程回收均已核。设备权限首轮仅拿取消权时用于 GetThreadId 断言失败，查询与取消权限独立后复核成功。冻结正式源、批准包、目标 Job、原件、CC02 和回归均无改动。下一项核真正异步或受信同步发送端点何时完成以及原生中止与实际已收的完整截止责任。 [独立出生边、ACK 等待与实际取消字节](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_INDEPENDENT_ENDPOINT_BIRTH_AND_ACK_CUTOFF.md)


### 本机异步发送与真实客户端身份

普通本机单实例管道启用远端拒绝及重叠写。2,600 写确证完成后取消返回 1168；两次 65,536 待定写在取消后实际为 995、槽零，接收端分别为 0 和已读 4,096。终止、关闭与 109 独立取证。两个普通本机身份样本中，继承端点的服务器 PID 是打开者而非真实写子进程；子进程自行打开时与其 PID 相同。正式 W_s 及严格 120 秒不由这些组件给出。 [本机异步完成与客户端身份](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_LOCAL_OVERLAPPED_EVIDENCE_COMPLETION_AND_PEER_ID.md)


### 一次真实授权 V2 已执行，停于退出后映像复查

收到 exact review a37bbd05… 的两项实际确认后按冻结脚本启动一次。外侧 PID 43396，内层 PID 34824。创建 DACL 真读回，实际受限六项均返回 5。恢复一次，实际子退出 37，两个层级的 stdout/stderr 均见真实 EOF，资源收尾已核。新失败是 collect 中调用 QueryFullProcessImageNameW 复核已退出对象，Win32 31。在独立正文读取、发布或删除之前停止。V2 只保留同卷 File ID 的 7 字节暂存物，不读正文。子已输出预期 SHA 字段，保持与独立正文验证的边界。原 V1 File ID/长度及三份原证据保持。已列读的保守上界 14,698,450，载荷及三件证据写上界 50,637。真实原件、正式 Job 与 Grant 都未进入本次范围。唯一执行额度已消费，无重跑。 [V2 真实复测及预算裁决](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V2_ACTUAL_DECISION.md)


V2 实际停机后的同对象义务已纸面核定。持有同一真正出生句柄，从活体映像确认持续到 Wait 与 Exit，可把真实退出归给已验证对象，PID 不能单用。正式若再要求已退出对象的映像查询成功，该项未被代替。同柄 GetProcessTimes 未在实际失败点执行，同对象条件不回改当前停止。 [同对象终点归属的纸面界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V2_ACTUAL_DECISION.md)


### V2 末态 API 分界与下一版命名空间

前轮的真实 V2 消费、六项拒绝和新 Win32 31 是实质进展。普通独立进程也在同一个连续保留的进程柄上出现末态 QueryFullProcessImageNameW 的 31。末态时间查询在路径失败前后均实际成功，64 位出生时间相同，实际退出为 37。仅一个普通子进程，无 AppContainer/V2 新增。待审替换局限于终点再次查路径这一处，之前的活体身份、授权、证据及保管职责保持。

旧 prepare 只容许 staging 有 V1，且检查硬编码零长度；V2 真实停止留有另一件 7 字节物。新规格同时逐件属性绑定两件旧物，不读取正文，延续两件元数据保护、待审 V3 新命名空间。具名命名柄最大 17，终点及第二旧物证据局部增长 491 字节，原已列 15,571,124 / 196,615 不扩大。待审动作只有新源码草案的生成与静态核验，正式运行、文件处置和实际保管仍各自等待。 [精确待审范围及历史留存条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_TERMINAL_AND_RETENTION_SPEC.md)


**独立源码核对。** R62 的末态 observe_exit 与 R56 H 宿主的同名函数均使用已有进程柄等待、读取实际退出码并记录结果。两处没有退出后重问映像路径。V2 的 Win32 31 不阻塞这两个既有末态调用顺序。R62 的运行中 Barrier 仍实际查映像并要求 Wait 返回 258，活体职责继续保持。 [R62 终点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:976) · [R62 活体门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1206) · [R56 终点](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:777)


### V3 实际批准源稿和仅静态验收

用户答复“批准生成并静态核验 V3 草案”，精确绑定已核 ec2ce47c… 规格的源稿范围。仅新增 46,176 字节的 V3 研究源稿，sha256 81233d68b15593142c7ed090cfcc0de3af80c74fdf2235e983013b9164e0daff。内存编译、AST 允许差分通过。活体 launch 及原成功 publish、清理、finish 均不变；collect 在原保持句柄上要求真实等待、退出码 37、GetProcessTimes 成功并与出生创建时刻相同。原 V1/V2 只用属性权限与 DACL 核对，保留一对保护柄，发布后清理新样本前重核两件。字段分别保留前、后元数据及终点状态。绑定复核将未来决定输入定位至独立 V3 文件，以保住原 V2 冻结审批文件。该未来输入和作用域 SHA 尚不存在；源稿不会误被当成复测批准。

具名静态编码模型含两组旧元数据和终点字段相对旧结果多 1,212 字节，典型输入意向 1,002、成功清理前 6,744、典型终态 6,732。同一保守命名句柄 17，原直接读取和三件证据 cap 不扩大，任意错误与未知尾不以该尺寸模型为上界。未执行源稿模块、真实子进程或 AppContainer。V2 单次仍已消费，暂存原件、现有工程、旧批准和全部真实执行状态保持原样。 [已准静态 V3 新源稿](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_SOURCE_DRAFT.py.txt)


### V3 精确作用域、独立决定文件及外层模板

前一轮按真实批准产出新草案并静态核验，此轮按该已准草案范围仅固化范围散列。新作用域 0ad4b90179550bb5bfceee9a927a4559b10652c04d1e6f33d1e4f723d61acbd2，审签摘要 4bfc06b3271eb0909acb3fa2ea12c0d395d9658bec2b75bbf4a268c92b0a57a3，新冻结源 264285ab213ad6324e1c619f34dc39f1d33d25cb2d733cadcfe39dab2e3d9919。独立决定文件初始无审批事件、UNDECIDED/NOT_RUN，原 HUMAN_APPROVAL_BUNDLE 和 V2 份数保持。外层针对活动锁中准确的独立决定文件证据进行一次受宽度限制的读取与 SHA 核对，随后才解析实际命令；静态解析通过。原列直读 15,571,124、样本及证据写 196,615，不增一次；既有 V1 和 V2 只在具名范围内核元数据。新的真实复测需两项独立回答。未执行新旧诊断、未操作历史暂存对象或原件。 [V3 精确复测审签包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_EXACT_EXECUTION_REVIEW.md)


V3 审签复核重新从独立决定文件计算作用域和组合摘要，两者与冻结值一致。外层语法独立解析，并只提取控制输入函数验证相同 23,441 字节和真 SHA。人为缩小宽度时在任何读取正文前拒绝。此检查没有调用实际包装、宿主或样本路径。


**独立 G4 身份反例。** 普通本机测试先确认直接打开者 14676。它把测试写端明确传给普通写进程 42464 并关闭本地别名。外侧实际持有后者进程柄、创建时刻和活体状态。打开者真实退出 37 后，服务端仍返回 14676；后者继续写出 35 字节，退出 38，外侧真实 109。打开身份绑定与持续写者之间需要单列历史及权限。检查打开者是否仍活着可以拦截这条迹，但不能取代对它仍活着而其它别名可能写入的证据。V3 审签包完全未改变。 [真实逐阶段回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_LOCAL_PIPE_DEPARTED_OPENER_AND_LIVE_WRITER.json)


### 按双确认通过唯一 V3 合成诊断

收到精确 V3 单次及目录职责两个答复后，使用唯一封存命令执行。AppContainer 实际出生同柄确认，6 项受限 API 拒绝，子退出 37，同柄末态创建时刻与出生一致。新 7 字节对象两次实际正文查同物、同卷发布、两目录同步和 8 项已发布物拒绝均完成。仅已核新 File ID 清理一次。V1/V2 元数据前后相同，原件无读取。内外各证 stdout/stderr EOF，所有权关闭，执行器退出 0。具名已列读取 14,489,770 的保守上界及 61,645 证据与载荷写入在原额度内。正式原件、Grant、目标 Job 与回归仍待证。 [V3 真实通过、费用与正式范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SCOPED_WRITER_V3_ACTUAL_DECISION.md)


**独立正式角色与容量接口。** R62 的 entered_main 在角色分派前总是 admit，spawn 向实际子角色交付原共同的 Policy/Approval 路径。每角色的 Approval 读取阶段须保持并独立授权；若禁止对提供路径的读取，不能仍宣称冻结输入准入成功。目标是隔离归档物写/删/替换能力与明确的阶段只读输入权限。V3 仅证实际保留 AppContainer 受限令牌对该新文件，两属性的 R62 默认 spawn 路线仍另需真实隔离。按 R63 S=128000、C=4096、M=3969，旧 A 账 652,034 已包含一件同窗额外暂存；若新增只读输入整副本且与其同窗，达 780,034，超 A 包络 124,674。若证明投影只在原暂存彻底退出后出现，具名仅正文与原 M 的合计形状可到 648,065，实际新读取、写入、身份和时序仍另证。继续优先核实际只读身份与按阶段绑定的同对象路径。 [R62 实际分派](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [R62 传入原路径](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:826) · [R63 共存账](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json)


### CC02 正式读取时序与 P 单角色早拒绝范围

静态核对冻结 R62 的分派、参数读取、锁写入和子角色收包顺序。旧 BOOTSTRAP 在子角色读 Approval 后验证，无法直接承担同一角色的前置放行。P 在子角色创建前已落盘 Approval 的完整 Hex 表示。若要核证过门前的 OS 层访问限制，必须覆盖原件、锁文件和既有句柄。源码按原顺序读取，本轮未观察到越门。

路线优先级定为两个独立 P 早拒绝案例。沿用实际已观察到的同一对象只读交接，候选新 Attempt 选用单一 policy.json 槽以满足原路径守卫。根据已封存的见证描述，资源行数检查在 Approval 和解释器路径准入之前拒绝，两个案例均无可交付 Approval。原件、交接、读回和受信退出分别验收。候选名称尚未物化。未启动解释器目标、Job、正式原件读取或新的 V3。 [证明、条件及份额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_INPUT_AND_STAGE_BOUNDARY.md)


### 两案早拒绝的来源冻结和 Handoff 容量重算

已复核两个 seed 的封存定位及 Archive 两个物理根、两个拟新增源文件、各自独立的原件和发起约束。逐字段序列化确认三帧 1,599 字节及两哨兵上界。Policy-only Grant 与原读取回执和失败回执合计需预留 4,209；读取回执若可由可信外层的耐久解析许可唯一重建，含上述原始证据可取 3,925。加 130 字节紧凑批准和 17 字节按受保护 Attempt 槽撤销记录得 4,072，余 24 字节。若撤销记录另带 Attempt ID，原布局的同账预留为 4,120。完整实际共同合同引用、真实权源、源码和 R1–R8 尚待核。未读取原件、创建正式对象或启动目标。 [纸面接线与计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_ATTEMPT_REVIEW.md)


### 两案审批依赖与真实决定的容量

R63 允许的 run_id 空值适用于两案早拒绝，可节省 62 字节。复用此前范围计费并增加真实决定摘要时为 4,092 字节，仍须计原件和其余费用。用 Handoff 既有批准摘要直接绑定实际批准，去掉重复投影，具名预留为 3,880，留 216 给所有尚未计的每案元数据。V3 实际两项答复的四字段紧凑表示为 ASCII 386 或 UTF-8 311，原样复制超出该余量。源对象与真实复核条件另行判定。未启动目标和新 V3。 [完整依赖与计算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md)


### CC02 真实批准权源的独立回核

用桌面会话来源取得实际 V3 用户消息，共 988 UTF-8 字节。真实问项组和两项回复与本地已锁回执一致。相同审批摘要可在决定前已存在，须由独立的真实消息证据完成授权。相同目标原文在 10 轮读取及两页路径均实际取回，具名文本成本分别 239,088 和 128,220 字节。已共享会话 ID 时，两份逻辑定位可计 179，在现行 M 条件算式下共 4,059，余 37；路径仍未获正式有界取回资格。没有真实两案批准事件，R1–R8 批准量均为空。未启动任何目标。 [独立回核与范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGIN_RECHECK.md)


### V3 历史原文的本地有界读回与 authority 实物

保存原用户消息 988 字节，哈希与桌面回核一致。用冻结 V3 五个相关函数单独复核，一次正文请求 989，实回 988，超限零打开，摘要不符拒绝。以属性柄实核空 authority 目录卷号和 File ID，回读 DACL；未修改归档。实际独立用途、目录责任及执行批准须分别留证。若每案三个 105 字节正向批准原件都需保留，具名合计 4,195，超过 CC01 M。两个 105 字节对象合计 4,090 的条件算式尚不能递推真实三类责任。未运行目标。 [本地读回、卷身份与费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOCAL_APPROVAL_READBACK.md)


### CC02 两案的联合与逐案 R2

184 项准备包、19 项旧普通 PE 按卷号、File ID、长度和 SHA 合账，有 3 个重合、7,093,648 字节。三项当前只读属性身份也一致。两案各全量读包并仅一次读包外 PE 需要 35,571,354 字节，超一份联合 32 MiB 2,016,922。即使去除探测和旧临时启动器，正文超 1,917,226。合法共享一次时具名 30,143,019，逐案时 27,789,680 每案。两种余量均仍须填实际角色与异常。没有修改任何资源批准。 [两案账与权源范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_R2_SCOPE_AND_SOURCE_ACCOUNT.md)


### CC02 两类角色的来源与主 DLL 连续性

以同一只读柄请求 6,985,521 字节，全文实收 6,985,520。物理身份和 SHA 与旧 python312.dll 相符。D 盘 python.exe 导入该库。历史 V3 写端执行已锁 -c 的内嵌合成输入代码，准备旧驱动源码则为另一确切物理对象；派生 P 与外层路径仍没有文件。共同 R2 样本保留四轮编译时必须减 6,822,928；除 python312.dll 外的运行包费只有 3,248,820。只复用该库时名义余 162,593，实际跨加载证据、独立源和余项仍待证。冻结 V3 关闭该 DLL 的柄，不能把其旧执行结果作为连续性证明。 [当前源码与同柄读回](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ROLE_SOURCE_CONTINUITY.md)


### CC02 实读来源锁与完整分派前控制费用

冻结读取函数一次请求 594,594、实回 594,593 字节旧活动锁。只共享 DLL 后余 162,593，整锁即超 432,001。核对 V3 原 main 十个读取点，具名满形合计 1,262,357，导致联合超 1,099,764。若其余不变且只扣第二案运行包，须在主 DLL 外再省至少十五项。逐案具名含十项为 29,052,037，余 4,502,395。旧作用域和正式来源条件继续独立。未运行目标。 [实测与费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SOURCE_CONTROL_READ_BUDGET.md)


### CC02 逐案八类资源和受控前缀

按旧 V3 全额内外层对照并加 P 两流，具名 R2 逐案共 33,134,657，余 419,775；另回读 P 两流余 411,581。原 drain 在实际 ReadFile 前扣全部请求，失败同计。两阶段各复制一份同形旧前置则超额。串行保管和 P 出生切面给出已列宿主 10 与 11 个柄，四流在生产方实际限额成立时可分别量化传输、Base64 留存及 R7 跨案保留峰值。R5、R8、真实权源和实际阶段源继续待核。 [逐案资源矩阵](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PER_ATTEMPT_RESOURCE_LEDGER.md)


### CC02 单外层两阶段的待批恢复边界

重核旧两案各一写端一读端、写端退出并封存后再创建独立读端。既有同一消费标记的两实际对照分别出生0/1次，确认消费后缺出生回证不能恢复同一名额。正式 Commit 后须有独立决定，人工等待不能提供无条件120秒成功保证。R62 预期拒绝处早于 Meter。若等待时退出并按旧方式在同案额外读一遍实物603834字节锁，具名超184060字节。前段真实已占额度应耐久保存或按经批准的完整预留继承。未运行正式目标。 [阶段证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_APPROVAL_BOUNDARY.md)


### CC02 两阶段实际时钟来源与旧 Commit 展期

现机 Kernel-General 与 WMI 启动时点差 1.603600 秒，tick 与 UTC 联测值亦明确，不能当相同启动标记。锁定阶段观察点。用原 canonical 形状演示只改 until_ns 即改变 G 摘要和关联 C，不能续用旧归档绑定。具名 Grant、Manifest、Commit、7 字节归档四次首读取合计1332 B；若额外存32或36字符时钟字段则 M 增49或53。真实时钟域权源、执行许可仍待判定，未运行目标。 [时钟实测与恢复费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_CLOCK_AND_COMMIT_RECOVERY.md)


### CC02 实际进程同对象证据与时钟元数据

只读检查两次实际打开自身 PID 52324。比较两柄指向同一内核对象，零等待均 258，创建 FILETIME 精确值 134395348457852369；GetTickCount64 前进31毫秒，关闭两柄。具名 Win32 调用15次，实柄峰值2。说明连续实际观察者可作为同域前提；正式授权仍需绑定且失去旧活进程不得凭数值重建。另取得 JSON binary64 回写精度差异，保留两轮原始FILETIME十进制文档。M 新增精确兼容字段的最大52字节须计入。未运行目标。 [同对象与精度](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LIVE_CLOCK_OBSERVER.md)


### CC02 正式 Grant 对象与源码可用性

六个实物四目录两种子经同柄核 ID 与防护 DACL，十二个路径组成无重解析；authority/published 为零条目，现实际主账号 SID 和源大小相合。原 V3 只对固定字面样本运行，封存后实际清理。原 R62 的证据引用字段唯一赋值 UNAVAILABLE；拟两条正式路径均不存在，七项实际审签条目仍 UNDECIDED/NOT_RUN。物理对象可进入 A3 审签材料，尚无可签署的操作版 Grant。未读取种子或运行目标。 [A3 绑定与源码差口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_GRANT_SOURCE_READINESS.md)


### CC02 两个候选文件的最小静态审查

从原 R62 单独抽取 Refusal、need、admit、main，替换所有入口与读取为纯内存输入。两项合成样本均只读一次Policy替身，得到原拒绝和逐字段相同的UNAVAILABLE/INCOMPLETE。四种异常输入精确表明，在已知读取分支原main能保留从上游给出的引用，未知或已报writer仍把recovery设为UNKNOWN但保留引用字段。故验收必须独立核实状态与真实外侧回证。机读规范钉住原52个非候选顶层节点和29个函数类，保留原admit的3加40条原语句，拟只审核parser、admit、一个只读辅助和独立外层。实际源码、Grant与正式执行均未创建或启用。 [双文件机读审查规范](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_STATIC_REVIEW.json)


### 完整 R62 的时钟权源与内部阶段比较

实际 R62 AST 复核时间字段、Meter 三种比较和 watchdog 时间条件。有限且早于当前但晚于实际起点的值也会推迟截止，正非有限也通过类型门；负非有限和NaN实际行为分别保全。只观测纯比较，无真实授权或目标启动。R56 旧票据及实际内层采样方法可参考，当前范围内未见为此R62字段正式签发的外层程序。 [完整 R8 条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R8_EPOCH_BINDING_AUDIT.md)


### R62 实际时点与审批原文的先后

R62 独立 Approval 绑定 Policy 全体原字节。若坚持在真实起点后生成最终文本，再待人工批准，全部成本进入原20秒工作窗；若还要求最终批准先于真实起点，信息依赖闭环。内存0/19秒可入，20及以后工作门拒，未运行目标。原R56仅允许 host_guard、approval_record 两字段后派生，先挂起创建再物化，不能替代拟R62先真执行许可再创建的合同。保留真实授权、阶段及停止条件。 [原文与启发顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EPOCH_APPROVAL_DEPENDENCY.md)


### R62 外层现代运行时与目标时钟的同机对照

当前 CPython3.14 的 monotonic 为 QPC，目标固定解释器的原普通实测为 GetTickCount64，现复核原exe完整SHA一致。当前12条QPC夹持tick对照，报告量值差20.5109至35.1102ms，两个样本区间不交。用原纯门在合成20秒边界比较，目标式tick起点拒绝12次，照搬外层起点准入12次。现象不推定跨未来样本的漂移界。未启动正式P及Job。 [时钟来源与期限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_HOST_TARGET_CLOCK_DOMAINS.md)


### 同域的 R62 整数 tick 与浮点截止

公开CPython3.12.14明确毫秒乘1e6进入签名64位ns，分支转浮点秒。原 R62 加阶段长度仍有同域舍入差。65516002ms起点的真实整数20秒等号处，目标模型报告65536.002而原式截止65536.00200000001，原纯比较仍准入。典型格的假定也能构造同类值。已证利用严格递增换算只核截止前一毫秒和截止毫秒即可判定；原12条采样×20/25/30共36项全部满足。无正式来源授权或目标。 [转换与边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_TICK_SECONDS_AND_CUTOFF_PROOF.md)


### R62 原收据和本地返回的终点不可区分性

原AST内存见证：截止前入的抽象Native调用可在其工作截止后真值返回，原记录取到晚实际数值。原最后收据同字节同0，可分别在清理窗前后完成关闭。fsync到点返回时，关闭登记为已尝试但没有下发且协议仍UNKNOWN。结论限定于纯替身；实际必须按独立观察的完成上界/未发生下界，记录共同所有终点。正式来源、资源和目标未启用。 [R8 终点见证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R8_TERMINAL_WITNESS.md)


### R62 W 出生及 I 加入前后的失败

当前只读普通工具进程最内层Job元数据实回0x2800、无活动/提交限额、UI=0、活动数3，未查祖先和其他成员。冻结spawn和cleanup的五个纯投影均先创建并登记W。身份/加入失败且模拟W仍活时，I空和I停止正常也仍是EXIT_UNKNOWN。加入失败且进程已止、加入后查询失败另经真实盖柄观察才能区别；无CHILD_SUSPENDED不能推零出生。I不追溯加入前内存费用。未创建任何实际Job或目标。 [完整边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_BIRTH_AND_JOB_ATTACHMENT_BOUNDARY.md)


### R62 嵌套 Job 的逐角色提交上限

原 job 对 64/32/16/16 角色、128 MiB tree 的替身请求均写进程64、Job128。verify_job可放过缺实际启用位、不同内存值或替身长度不符。按真实R/O/I嵌套的已计成员上限，逐角色精确向量只能h>=l>=w（小域20/64），W出生未入I收敛前与L同链仍需独立资格。P在R外；在现R/O/I约束和独立P64的数学模型下64/48/32/16可存在，合160。没有调用系统启动Job。 [R5与实效回读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_NESTED_JOB_MEMORY_LIMIT_PROOF.md)


### R5 原值的实际 Win64 字段及 ROOT 读回

从冻结原EXT实际144字节测试SIZE_T，偏移112/120。2^64过正整数门后实际变0；64/128MiB与加2^64的两份配置形成相同结构摘要。2^53+1可进SIZE_T，但binary64 JSON桥实降1。举例改变working set结构不变。R56原ROOT纯比较对缺JOB_MEMORY标志但相同内存数值仍通过，前置票据没有被当成已测。全程零真实系统执行和源码修改。 [完整数值绑定证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R5_NATIVE_WIDTH_AND_ROOT_READBACK.md)


### R5 真生命周期字段与 W 入 I 前的聚合盲区

普通本进程同柄实两读EX，工作集/峰值17137664，当前和生命周期提交9265152，未运行目标。旧映射实证退出后PeakWS27590656而当前32768，旧无PeakPagefileUsage。模型中W入I前把L32/W8换L8/W32，R/O所有时间点无序量及任意聚合仍相同，不能归属W峰。独立峰值和不能当作整树实峰，真实每进程生命周期取证与硬限额仍分开。 [数据和证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R5_LIFETIME_AND_PREJOIN_PEAK_EVIDENCE.md)


### R62 Job 累计与实际进程终点

当前普通Job只读两次为Total/Active/limit-term=3/3/0。Windows文档明确某类限额失败也进Total，Activity可待退出且引用释放。纯模型3/0/1对应成功加入后终止和加入失败两种；原snapshot两次查询亦有同返回但末态计账不同的非原子见证。真终点需含已证同柄生存/退出、R5峰值、引用释放后稳定计账与封后继职责。函数没有运行系统Job。 [计账和出生证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_JOB_ACCOUNTING_AND_PROCESS_EVIDENCE.md)


### R62 进程观察与复制权限的角色差

同一当前PID的三个真实柄，0x1000可查创建、映像、内存、退出码而等待拒，0x100000正反，0x101000两类都通过。真实NULL Job测试也支持0x101000。冻结P对L与W均请求0x101040，但复制Job查询柄的实际源仅H/L。受限W若只准窄观察，原导入的纯访问替身拒绝，不能静默扩大。目标Job及源码未启动改动。 [观察和复制范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OBSERVER_HANDLE_RIGHTS_BOUNDARY.md)


### R62 窄观察副柄与 Job 最后柄

本机0x121000自身进程柄窄复制为0x101000，实际同内核对象且不继承。READ_CONTROL观察由成功变5，关原柄后仍以相同PID/FILETIME等待258并读峰值。未测试跨角色。KILL_ON_JOB_CLOSE按Job末柄，不可保有I/O查询副柄再验其原关闭场景；R62确实在恢复W前关闭，仍分别证明R终止及实际退出。 [复制保持与作业寿命](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PROCESS_REFERENCE_TRANSFER_AND_JOB_CLOSE.md)


### R62 复制失败后的原柄可用

普通本进程两次复制均5且无副本，选项0仍能查询原，选项1使原立刻查询失败6。冻结原查询纯投影确使用JOB_QUERY 0x4非继承opts0，只成功才登记。正式跨角色必须依据同对象副柄的真确认安排原引用释放，不能仅凭失败返回或无回证断言资源状态。无目标或Job执行。 [实证及顺序](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DUPLICATE_FAILURE_SOURCE_LIFETIME.md)


### R62 创建侧交付与外层终结分工

冻结源码核实 L 持有 W 原柄，P 已有用于 I 查询的 L 复制权，S 可直接观察 P。正常候选复用现有报告及恢复许可，具名正常上下行与 P 持久字段增量至多 528 字节。L 在报告前结束时，根清理结论和 W 逐对象证据须分开验收。两案早拒绝位于 controller 之前，先锁定两文件申请和 S 权源。V3 额度已消费，正式执行仍为零。 [创建侧范围和计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_CREATOR_TO_P_OBSERVATION_CONTRACT.md)


### CC02 两案的 S 监督、准备版入口与两文件实施范围

已只读复核 S 的候选普通账户、准备目录和实际受保护读／执行范围、三处拟新增路径及准备版 argparse。旧原 parser 实测早于 Policy 读取缺 shutil。指定 D 运行形态的标准宽度 78 条件可消除此依赖，工程两文件及未来精确发布副本分开审签。已列 S 直接创建引用、受信发布、读取和终结责任。真实批准原件、每案 M 账和 R1–R8 仍待核定。 [两文件实施申请及证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md)


### CC02 三项正式决定的保真容量与权源

核得给定条件下三份原件 204 字节、Commit 见证 8 字节，与既定预留合计 4,092。历史 988 字节 V3 原文的四种无损往返最短 635 字节，超 216 字节余量。实际两保护目录为空，正式批准原件和原生发送者待核，未改工程或运行目标。 [批准原件容量和权源证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md)


### CC02 桌面审批的实际定位与权源

复核实际普通和 V3 用户消息，已知同柄两索引共 2,024 字节。旧日志继承 DACL、无已核发送角色字段。四页具名结果 551,833 字节均未到用户条目。已计直接两项答复加来源及时点的 182 字节前提和完整提醒回证 223 字节的超额。正式发布、工程和运行仍待实际决定。 [桌面决定来源、定位与费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESKTOP_ACTUAL_ORIGIN_AND_LOCATOR_BOUNDARY.md)


### CC02 两案角色与用途正式审签请求 V1

本轮核回四目录和两个不同种子身份，冻结可表决的 RESEARCHER_USE 与 DIRECTORY_OWNER_ROLE。当前两项均待实际回复。文档层基线签审和最终运行时源授权按 R64 分开。未签发正式 Grant、修改源码或运行。 [角色用途审签 V1](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)


### R62 停止与 P 后缀原源码内存核验

停止登记可在时钟门拒绝且从未调用时成立。两种不同原生替身回值在短写见证时得到相同失败前缀。原 P 两组正常尾部实得 114/76/16/3 和 136/88/20/5（clock/io/native/polls），冻结管道新读沿 20 秒工作门。角色 V1 仍待实际答复，真实目标及源码不受本样本动作影响。 [停止回值、尾部计数及证据边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_DISPATCH_WITNESS_AND_RESERVE.md)


### R62 外部取流和 R47 基线复核

R47 原私有 Job 限 1 与 R62 的 P/H 同时活跃不兼容。局部源码内存实证读后 cap／截止反例，并核 765,099 字节旧样本改 Base64 Witness 最少 1,023,324 新存量。P 外部两根直接流从出生起分别绑定，内部原文不能用无前缀的晚接管补足。 [R47 基线、外部原文及领取成本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXTERNAL_CAPTURE_AND_R47_BASELINE.md)


### R62 六路输出兼容与三路常规前缀原文

已按父子和输出划定六路，内存同原文反例核 P 跨流顺序门、L/H 错误帧分块。旧 14 帧模板由四条 H→P 原 wire 还原三路 4/2/1 帧，故常规前缀可复用已确认 P 持久原件。普遍转发和新增正本在旧计划超预算，失败原文仍待保全。 [六路原文与协议兼容](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SIX_OUTPUT_STREAMS_COMPATIBILITY.md)


### R62 W 失败时的 L 双写端阻碍与具名留存费用

原 down 和 down.err EOF 产生不同错误、不同上行帧。四组内存核了 I 空而 L 的 up 或 stderr 仍未收尾；109 入队 EOF，995 单独保留错误。三条具名捕获路线已计，不更改原源码或实际运行预算。 [EOF 先到、W 原件与读者终结](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_EOF_FIRST_WRITER_LIFETIME_AND_CAPTURE_COST.md)


### R62 H/L 控制所有权与 H 故障帧条件

提前上游 EOF 在 H/L 进入其它错误。原 H 两种不同时钟返回使 P 可收内容相同，H 主错误和 pending 不同。独立四进程末态确认的具名 16 项 API 和至少四柄已与 prior W 费用合账。真实运行仍待许可及全量证据。 [H/L 控制关闭、故障帧和终点资源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_HL_CONTROL_CLOSE_AND_EXTERNAL_TERMINAL_SCOPE.md)


### R62 W 晚来源故障与统一费用

按来源末项拒绝扣 W 的末项、R61 和 Claim。冻结资源与批准最小 S 为 3,258，仍分别超原 C、反事实无缓存 C 的 R2 1,079,880、6,024 字节。八行前缀及同轨迹其它费用另列。V1 待实际答复，未运行。 [W 晚故障的同轨迹资源账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md)


### R62 同读下界和 C parser 具名候选

同角色读合并不改变已计正文下界。实证相同 argparse 正文由物理不同对象提供，原 read_input 同正文在 close 和后一 stat 各有真实门。复算跨角色需要对象数及 parser 6/10 项依赖去除后的剩余差额。 [同读边界、必要改动及 parser 依赖账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_SOURCE_SAME_READ_REUSE_FRONTIER.md)


### R62 SHA-256 与 C parser 合账及实际外部组

普通 C 解释器对 12 个输入核两个标准 SHA-256 接口相同，原只用六处十六进制摘要。两项减费物理独立，25 个已观察 PE 独立一次仍超原缓存和无缓存具名规划。[SHA2、parser 和 PE 的合账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SHA2_PARSER_AND_EXTERNAL_PE_COMBINED_LEDGER.md)


### R62 联合导入的独立模块测量

普通 CPython 两进程观察 parser 前后、ctypes、msvcrt 与被动导出解析。联合候选 ctypes 前外部 15 项 21,249,816，导入后新增 10 项 11,069,936。标准空缓存根另以两个普通进程核 45 个缓存路径变为全部无对应对象。没有目标引擎、Job 或实际 Policy/Approval 读取。 [实际 C 联合导入及缓存路径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_C_IMPORT_PHASES_AND_CACHE_SCOPE.md)


### R62 自带 _winapi、安装的 CFFI 与 ABI 对照

已核 _winapi 不足 24 项。CFFI 普通绑定定位 24 个未计模块源，独立导入 backend 仍实际新增六 PE 4,497,304 B，采包装前的最有利具名余量也超 977,027。当前无根 Job 或实际源权限批准。 [自带绑定和 CFFI 的实际边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WINAPI_CFFI_BINDING_ADMISSION.md)


### R62 直接 ABI 可审源范围与冻结回值

原 24 入口逐项匹配。78 个 ctypes 去重位置含 18 处类外。隔离测试验证 0/122 探测、void、原 BOOL、伪柄、Wait 和 Resume 的实际源码分派。新增路径未产生，角色和实际准入均未批准。 [直接 ABI 验收范围草案](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_ACCEPTANCE_SCOPE_V1.md)


### R62 绝对路径 ABI 读取的首次生效时点

普通正版和错 PyInit 进程均在 sys.modules 登记前映射同一 _bz2。原 P writer 已创建时与子角色未建 writer 的异常前缀不同。四角色标准 loader 新源 300,180 字节。正式 ABI 源、审批、运行未动。 [首次实际加载、副作用及 P/H 故障](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ABSOLUTE_ABI_LOAD_AND_FAILURE_ADMISSION.md)


### R62 直接 ABI 的仅源码工程审签

重读的旧 ABI 工具与头 250 个物理对象均同封存。三源与拟构建树不存在。将新源、静态比对与实际编译、首次映射、Job 和回归分开。真实决定尚未收到。 [仅源码直接 ABI 审签 V1](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_SOURCE_AUTHORIZATION_REQUEST_V1.md)


### R56/R55 定向回归的独立 Oracle 和终点

已核 14 模板扩为一批 20 变体，Oracle 具名保留 76 个原文件。冻结函数内存验证 H 在 L 退出码 1 时只保留已读前缀，L 末次原管道读在 20 秒工作门拒绝。R56 读取原账在 close 后按返回正文计，复核时须另外按请求结算。正式运行、源码与权限均无变更。 [R56 批次、Oracle 与留存](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_14X20_ORACLE_AND_RETAINED_OUTPUT_AUDIT.md) · [R56 外部终点与请求账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_ORACLE_AND_TERMINAL_ADMISSION.md)


### R56/R55 末轮接线和原生预留

R47 原命令与一槽 Job 排除直接充当 R56 ROOT。EOF 与读请求登记可复用，QPC 运行额度须另建硬门。已确认退出分支 H/L 条件预留 76/72 次，旧门各自只保证 64 次。R55 具名分支在 320 轮下两角色明示 Native 合计上界 1710。四条原流的完全失败证据及实际 ROOT 仍待条件闭合。 [R56 收尾所有权、费用与 R47 组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_TERMINAL_OWNER_AND_NATIVE_RESERVE.md)

补核 R57 F13/F14/F18/F19 后，定向回归优先保持 H/L 各自的唯一读端，异常时明确保留真实末次前缀和未知字段。继续覆盖原冻结全部分支。


### R56 ROOT 票据与 H 的实际出生顺序

冻结 argv 须先固定整票 SHA，而正式票据须在取得实际 H 进程柄后填身份。用真实源码哈希和身份门作四组内存对照，证得原直接启动不可满足，优先审定创建后、恢复前传入最终摘要的标准引导通道。实际 Win32 和目标运行均为 0。 [R56 出生身份与整票哈希](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_TICKET_BIRTH_CAUSALITY.md)


### R56 真实后绑定摘要的封包与预算顺序

冻结 R55 原接收门在内存接纳同一有效帧加一尾字节。固定普通解释器对照只检查明确封包时，缓冲结清请求 16384 字节，无缓冲请求 65。原 H 正式预算依赖尚待这个摘要核验的票据。独立前置授权、完成/取消和计费继续待核。未启动目标。 [R56 前置引导封包与预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_BOOTSTRAP_FRAMING_AND_PREBUDGET.md)


### R56 摘要的恢复前受保护文件交付

普通固定解释器对照确认原写柄和复制柄共享位置。相同 64 字节原件，写后无复位读出 0，复位后读出 64 并确认终点。优先同物只读文件，具名文件 18 次明示调用及 4 句柄，实际权限、全量资源及运行仍未进入。 [R56 同物文件与预恢复交付](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_PRE_RESUME_DELIVERY_CHOICE.md)


### R56 真实保护目录与角色路径

已核父目录 File ID、DACL 与当前普通令牌。研究根内的独立候选通过词法门，新增工程 scripts 源路径被原门拒绝。原 H/L 拒绝预建保护输出；现成 CC02 解释器虽然同 SHA，原路径门拒绝。运行仍需具名 ROOT 和创建时输出保护。 [R56 ROOT 目录和角色准入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_NAMESPACE_AND_ROLE_ADMISSION.md)


### R56 三份后继源的限定静态授权

R56 H 与 R55 L/W 为活的历史保护项；原路径/摘要门排除直接复制或原地改。已锁定一个草拟目录及三份确切后继源，按 L/W、H、独立发行清单顺序固定摘要。待真实决定。 [R56 三份后继源静态编写范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_SUCCESSOR_SOURCE_AUTHORIZATION_REQUEST_V1.json)


### R62 Barrier 后根 Job 终止的因果归属

两个冻结源码内存投影给同样三条退出码 1 与完全相同的本地清理记录，其中一条 W_s 早已自行退出。普通固定解释器确有未处理异常退出 1，也实测用保留原柄在等待后取得 ExitTime。待补受信时间域或等价归属证据；没有运行原生资格。 [R62 终止因果和退出码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_TERMINATION_ATTRIBUTION_AND_EXIT_CODE.md)


### R62 同柄退出与停止下发的区间证明

按原 R58 区分分项 OS 观察与较强退出归属。普通自有两进程在观察点前后均自行退出为码 1，已取 QPC/FILETIME 原对照。给出有界误差的严格早退谓词及有限时钟锚点反例。 [R62 原合同与停止时钟区间](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_STOP_ORDER_CLOCK_INTERVAL.md)


### R62 Witness 的失败预留与到达顺序

冻结内存对照中清理可使用失败预留，末记录差一字节即拒绝。第二对照中两条同正文只换次序，晚读普通门拒绝，而文件总容量原本足够。已核 Q32/U0 计划需要独立前缀约束。未启动目标。 [R62 Witness 预留及交错](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_RESERVE_INTERLEAVING.md)


### R62 最终七阶段的首失败与外层错误

原函数内存复核覆盖 42 个单故障和 2 个组合故障。首个失败阻断后续正文，仍关闭预开的七个流。STOP 同步错误可叠七条关闭错误，原写入错误可留在 finally 异常上下文中。 [R62 首失败前缀与关闭链](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_TAIL_FIRST_FAILURE_PREFIX_BUDGET.md)


### R62 尾部故障的默认 CPython 输出费用

44 个具名尾部投影使用固定解释器渲染。最高 stderr 5786 和最高本地 4570 源于不同分支。同次直接累计 6500，管道再写 12286，分别取最大会多留 3856。已存逐项和复现命令。 [R62 外层 stderr 同分支费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_POST_STOP_STDERR_BRANCH_COST.md)


### R62 晚回执具名 stderr 的外层留存

原 765099 字节用标准 zlib 实测单文件 1893，解码相等仍需区分实际 EOF 和剩余字节。同长 Hex 对照 436183，表示域最坏下界 382550。原件实体重写的额外支出按同轨迹核对。 [R62 大 stderr 的留存费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_STDERR_LOSSLESS_CAPTURE_FRONTIER.md)


### R62 实际追加专用 stderr 与累计接受量

普通实测复核原 382610/382450/39 三段；跨进程差异仅两个地址位置。旧与新摘要分别保留，两次核对程序问题均登记。宽柄 64/128 累计接受可出现相同最终 64 字节。目标未运行。 [R62 追加专用原件与累计写入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPEND_ONLY_STDERR_ACCOUNTABILITY.md)


### R62 同物外层 stderr 接受量的 NTFS 条件界

原域追加窄柄配以持续有效的越 EOF 排他字节锁，使同对象实际接受和实体正文均不越 B。旧早释放对照新增 382489 字节，能复核保护寿命必要性。具名联合 R6/R7 可用 766262/780082；完整原文和外侧权源未获准。 [R62 直接追加接受量上界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPEND_SINK_ACCEPTANCE_CEILING.md)


### R62 外层终态十对象的具名价格

冻结 P 收据对同长不同原文仍给相同协议字段。纸面十对象 CBOR 用已核 FILES 顺序与一个真实前置引用，正文 1003、签名 64，R6 余 96；逐文件名标准表示或追加实际数据另付。没有实际写签名或启动。 [R62 外层回执的余量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_TERMINAL_RECEIPT_HEADROOM.md)


### R62 外层终态引用的实际启动时钟费用

原占位 PLAN 确切 878，缺当前时钟等实际权源。复测固定解释器 Tick 和 QPC。未来同 PLAN 安排 10 MHz 增 82，R6 余 14。另签四项至少 97，超过余 96。正式签发与回归保持待决。 [R62 PLAN 与外层回执时钟](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_RECEIPT_LAUNCH_CONTEXT.md)


### 既有 R22 一次性状态与 R62 物化权限

原 R22 一次性消费模式有 54 项旧证据中的专项通过。原正文/外壳均在 R62 原 APPROVAL_SCOPE 拒绝。R22 初始持久化行 391，大于该具名晚回执的 96 或 14。当前正式权源仍独立待决。 [R22 启动授权与 R62 原门](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R22_START_APPROVAL_REUSE_BOUNDARY.md)


### R62 唯一许可的正式消费时点

P 输出占用发生在原准入与时钟之后。相同外层许可下不同最终起点会产生不同内部 Approval SHA。独占发布用稳定外部身份且必须早于真正启动；新增消费位 16 字节已超过具名余 14。实际签发、源及正式启动继续待决。 [R62 消费身份与独占 PLAN](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PLAN_EXCLUSIVE_PUBLICATION_AND_ONE_SHOT_BOUNDARY.md)


### R62 稳定消费槽的实际令牌条件

在现有同一卷和同一 File ID 上，当前普通令牌 AccessCheck 六项允许，历史受限实际打开六项拒绝。同令牌的进程名或 Job 不能给槽提供持久隔离，读到缺失仍须核真实旧消费。本轮无写权限打开和 ACL 改动。 [R62 消费槽的实际权限与恢复](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ONE_SHOT_SLOT_CUSTODY_AFTER_RESTART.md)


### R62 写受限令牌在真实路径上的限制

同一实际 C 解释器可读/执行，但缺 R62 首层目录的创建权。旧保护对象的父级 DELETE_CHILD 仍获准，旧普通合成 DELETE 打开与两次 DLL 初始化失败分别核定。本轮未以派生令牌启动。 [写受限令牌与 R62 真实路径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WRITE_RESTRICTED_PATH_ADMISSION.md)


### R62 写受限分类对精确源清单的覆盖

144 具名实际文件全读允许，33 映像执行均获准，四种元数据一致。旧受限失败的 Application Error 1000 有界窗口为空，初始化精确位置未得。未以派生令牌启动。 [R62 写受限 C 盘 census](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WR_STOCK_C_CENSUS_ADMISSION.md)


### R62 稳定 C 路径以外的当前窗口权限

WinSta0/Default 的原借用柄读描述符，普通、全限制和写受限均在 10 个已测访问上通过。历史 0xc0000142 材料没有实际 lpDesktop 或相关上下文，未将其归因。无派生角色进程。 [受限令牌的当前窗口站和桌面](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WR_WINDOW_CONTEXT_AND_LOADER_BOUNDARY.md)


### R62 普通加载诊断的真实执行准备

未用 CDB 或启用日志追踪。核现有 provider 只证明 ImageLoad。固定一次自有受限 CPython 和原始窗口/退出观察的精确申请，布局、AST 和五内存分支通过；未实际运行。 [R62 普通初始化诊断申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_DIAGNOSTIC_REQUEST_V1.json)


### CC02 丢启动回执后的保管与消费读取

保管读回 1332；同次另核真实 Handoff 已消费需要 1714。正文字节恢复与实际 P 读取/退出证据分列。本轮入口活动锁 808641，若多计一次整锁读及消费判断共超具名余量 390581。未读取正式原件或启动目标。 [CC02 丢启动回执的前缀与恢复](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)


### CC02 故障恢复的定点来源及读取费用

入口整锁 811,793 字节。重读及核保管和消费会超出具名余额 393,733 字节。逐项验证八份正文及两案实际 1,260 字节历史记录段。全文与定点两种账的该分支分别余 23,142 和 275,826 字节。已核 3,121 项历史摘要，五项延续缺失，R59 两个见证仅核大小。本轮没有读取种子或正式 Approval 正文，也无正式运行。 [定点读与资源账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_NARROW_RECOVERY_SOURCE_AUDIT.md)


### CC02 复用两案共用的历史来源表

实测已有 T 请求 19,578、返回 19,577，旧历史原件正文留在范围外。将原 2,832 清单请求换为 T 后，核保管及消费的 R2 具名余量为 259,080。复用原 U/O/L 范围绑定须以独立、可恢复的 D 为前提。 [来源表与原批准范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RECOVERY_SOURCE_TABLE_SCOPE_BINDING.md)


### 当前审签入口与已消费范围复核

逐项核冻结范围、两项真实答复、执行器回执和内层终态。V2 停在退出后映像查询，V3 单样本验证通过，两次各消费一名额。原执行输入继续保持原字节。五项独立原请求汇入当前入口，无新增批准或运行。 [当前集中审批入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)


### R62 晚回执与 CC02 原件物化的联合计费

重核原 R6/R7 按一份归档写入已付的内容。若独立新写两份最终原件，旧 R6 预留会超 127,986。若单独再写完整归档临时副本，超 132,082。早期释放只改变 R7，共存时还需逐段核真实外部费用。 [原件物化和归档的合账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_RECEIPT_INPUT_ARCHIVE_JOINT_BUDGET.md)


### R62 同物原件的阶段发布边界

四个内存路径判定和冻结 AST 已核。原 Approval 读取前无已认证的外部提交屏障。仅省一个原件写入时，另一个全文最低超出现有具名余量 165 或 3,065 字节。 [冻结阶段门与同物费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ORIGINAL_APPROVAL_GATE_BOUNDARY.md)


### R62 Approval 放行的两个方向

复核冻结三个继承标准柄和实际 CreateProcessW。单双向事件具反例。现成只等待事件支持无正文通知。具名两个 JSON 帧仅传输 71 字节，四角色 284，均超过 14 具名余量。 [逐角色放行和读回证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ROLE_APPROVAL_RELEASE_AND_READ_EVIDENCE.md)


### R62 既有产物的 Approval 成功及失败范围

冻结 read_input 的内存对照中，路径前后身份相同时，不同模拟开柄对象仍返回相同正文。两种返回量不同的失败均产生 SOURCE_IDENTITY_UNKNOWN。逐帧一项身份字段的具名 R6 新增 456、836、1596。 [Approval 既有证据复核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXISTING_APPROVAL_READ_WITNESS_REUSE.md)


### R62 同一文件物理身份与读取位置

已核 Microsoft ReadFile 同步显式 Offset。复核冻结包装传 None、只认管道 109、前置时无 Meter 且复制 payload_hex。具名四角色 Approval 正文请求上界为 499,688，一份最短额外 Hex 正文至少超旧 R6 余量 344。 [同物、显式偏移与费用核对](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPROVAL_SAME_FILE_EXPLICIT_OFFSET.md)


### R62 四角色的准入边界与一次前置读取记录

冻结出生关系给出 c≤b≤min(4,c+1)。已经锁住出生轨迹时，最多一名角色出生而准入未完成。原 CBOR map 宽度复算 1,003；单值 read 增 13，双值增 18，late 分支 14 余量不能转给前置失败。 [准入前缀与单条读取记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPROVAL_ADMISSION_PREFIX_AND_READ_RECEIPT.md)


### R62 挂起未恢复与 Approval 未读

已核完整 Native_P、pending 与 explicit_IO_P 对独立否定恢复的适用条件。两条内存模拟均许可标志为假，但原生替身分别接收零或一帧；直接 H 恢复也可先于本地布尔。 [未恢复与 Approval 未读的证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPROVAL_UNREAD_WITHOUT_RESUME.md)


### R62 末态前可用的恢复许可前置证据

复核冻结 Witness 的 write/flush/fsync 前置顺序。可见的完整 173 字节内存记录在 fsync 拒绝时仍未回到许可分支。经外界独立认证完整的原 Witness 缺行时，能按原代码推导后续许可未发生。 [恢复前持久 Witness 与未读证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PRERESUME_WITNESS_AND_UNREAD_PROOF.md)


### R62 Witness 创建原物和外层读回

复核固定输出目标尚无物理对象；父目录八条继承 ACE，DACL 未保护。冻结 xb 与旧读写 FileID 实测的起点不同，需通过从创建前的独立保护或实际创建交接闭合。 [原 Witness 的创建和回读围栏](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_INCEPTION_AND_POSTEXIT_READ_FENCE.md)


### R62 Witness 的 Windows 独占创建与分享规则

核固定 PE 的 _wopen 入参、UCRT 两项访问转换及 CreateFileW 导入。冻结 xb 具名路径给出 GENERIC_WRITE、读写共享及 CREATE_NEW。未执行正式打开。 [Witness 创建与实际 UCRT 分享模式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_XB_AND_UCRT_SHARING.md)


### R62 Witness 逐行同步的实际本机调用

冻结 CPython 的 os.fsync 由 _commit 调用 FlushFileBuffers。旧实测追加句柄只覆盖正文写入。准确继承逐条确认的具名外层双向字节方案增 254，原余 14 时超 240。 [Witness 追加和同步权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_APPEND_ONLY_AND_SYNC_CONTRACT.md)


### R62 共享别名读取与原 Witness 写位置

复用实际 Evidence.event 的两组内存对照，观察同指针只读导致第 2 条规范行被覆盖，三次均完整写入和模拟同步。最终 162 字节而计数 243；独立位置对照完整 243。 [同物只读别名的写位置影响](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_OBSERVER_CURSOR_AND_APPEND_BOUNDARY.md)


### R62 Witness 的一次覆盖和短读计费

旧已付 377,967。一遍新上界再付 7,455，两遍再付 392,877。具名一遍余 30,478 或 29,534。已复算不可变前缀、等长改写和实际短读的差额。 [Witness 分段和末态回读的合账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_INCREMENTAL_AND_TERMINAL_R2.md)


### R62 原 Witness 默认 DACL 的内存推演

只读核实际 BASE 与已保护对照根。内存中默认继承到两层目录及叶文件，两模型均准许普通令牌写、追加和改 DACL，未建立实际目录与文件。 [默认继承的实际权限模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DEFAULT_INHERITED_WITNESS_ACCESS.md)


### R62 保护描述符与同用户写受限令牌

AccessCheck 实际内存对照获普通完整读写及写受限拒写，读取仍被允许。OWNER RIGHTS 条款去掉模型中普通 owner 的隐含改 DACL。给限制 SID 写许可会使写分离不成立。 [Witness 写受限模型的实际对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_WRITE_RESTRICTED_ROLE_ACCESS.md)


### R62 全限制令牌的阶段读门与现行运行时

读取具名运行时描述符和纯内存对照。全限制可在模型读取 Policy、拒绝 Approval；同一形状在实际 144 项正文及 33 项执行均拒绝。固定解释器包含在内，未启动目标。 [全限制读门及当前运行时权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_APPROVAL_AND_STOCK_RUNTIME.md)


### R62 全限制 SID 的现行兼容候选

当前普通组仍仅拒绝，管理员组 SID 只进入限制列表时。实际 144 项读、33 个映像执行、26 祖先及 3 个额外控制来源都获描述符准入；原两份种子仍拒读，未启动进程。 [限制组选择与实际来源权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LIMITING_GROUP_STOCK_C_AND_APPROVAL_BOUNDARY.md)


### R62 全限制候选的独立启动核验范围

新请求固定旧 C 解释器、单次普通子命令及 0x1/仅 Admin 限制列表。源、派生及实际子主令牌记录同用户、非提升和普通组仅拒绝；七项纯谓词均过。旧请求及五项集中审批原字节。 [全限制普通加载的独立请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_LOADER_DIAGNOSTIC_REQUEST_V1.json)


### R62 全限制启动前的真实令牌预检

隔离运行新申请中 Create 以前的当前账户和派生令牌读取。当前 Windows 对过宽的 TokenElevation 缓冲返回 24，精确 4 字节后两次令牌事实均符合。将修正限于尚未获批的本轮草案。实际进程创建、恢复均为 0。 [已精确核定并待决定的请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_LOADER_DIAGNOSTIC_REQUEST_V1.json)


### R62 默认进程描述符和限制令牌的导入

始终只读。当前自进程和三套默认推演，均在全限制条件下拒绝 0x101040。显式窄 0x101000 模型允许观察且拒绝复制，宽掩码重新允许。 [进程导入与句柄表边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_PROCESS_IMPORT_AND_HANDLE_ISOLATION.md)


### R62 父子限制列表与 Job 权利的只读分离

实际核回 P 两项、子角色一项及再派生仍一项。内存 H/L 模型只给计划 P 的复制能力，W 为窄观察；保留同普通用户仍可获 H/L 原权限的限定。现有运行时 DACL 已复核。 [父子限制 SID 与 Job 观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PARENT_CHILD_LIMITING_SIDS_AND_JOB_OBSERVATION.md)


### R62 创建者宽柄与后继观察的阶段范围

冻结 spawn 保存原创建返回宽柄，后续进程 DACL 拒绝再打开不能替代实际收回。原 W 分配期间需要 0x101101 具名分项，加入后窄观察为 0x101000。 [创建与按 PID 导入的句柄权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_CREATION_RETURN_HANDLE_AND_PHASE_SCOPE.md)


### R62 旧宽柄关闭与见证失败的分界

冻结函数的五组内存替身中，真实效果关闭后计时或见证失败使 owned 仍含旧编号，cleanup 仍尝试等待。同数值合规证据不可由通用成功行代替。 [窄柄交付的关闭效应与耐久绑定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_NARROW_HANDOFF_CLOSE_EFFECT_AND_DURABLE_BINDING.md)


### R62 创建者退出用于原柄收尾的边界

真正退出仅覆盖其自身柄表。冻结 P/H/L 三边加提前退出前置均有环，无法保留完整屏障与根停止。原 O/I 最后关闭另按实际引用判断。 [创建者退出的权能边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_CREATOR_EXIT_AND_WIDE_HANDLE_REVOCATION.md)

### R62 同一进程的精确句柄权限回读

2026-11-20 00:52（上海时间）。第一轮自诊断在 `kernel32.dll` 查找 `CompareObjectHandles` 时退出，尚未打开进程柄。按 SDK 及既有本机记录改用 `KernelBase.dll` 后，第二轮仅打开自己的 PID 52168。两个柄同时存活、数值不同、指向同一内核对象，标志均为零。两次 `NtQueryObject(ObjectBasicInformation)` 均返回状态 0 和 56 字节，访问掩码精确为 `0x101000` 与 `0x1000`。零等待分别返回 258 与 `WAIT_FAILED / 5`；两柄均显式关闭。系统登记 Build 为 26200.9974，Python 报出的平台版本为 10.0.26100，System32 两个具名模块文件版本为 10.0.26100.9974；此处没有把文件库存视作同次映像来源闭包。合计两次自诊断启动，一次到达句柄采集，R62、Job、AppContainer 和 G2 项目回归的启动计数均为零。 [可复现输入、首次失败及实测结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_SELF_PROCESS_GRANTED_ACCESS.json) · [SDK 接口](https://learn.microsoft.com/en-us/windows/win32/api/winternl/nf-winternl-ntqueryobject) · [对象比较](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-compareobjecthandles)

审计时分开记录三个事实：两个活柄是否同物、候选活柄的完整权限掩码、旧宽柄及所有可达宽别名是否均已收回。同物与掩码读回在有无第三个独立宽引用的两条轨迹上可以完全一样，因而仍需实际创建、继承与复制来源闭包。关闭证据须绑定持有者、创建事件和所处理的活柄，日志缺失的物理关闭与仍未关闭分开处置。若要求在关闭原柄以前同物核对，交接瞬间至少占用原柄和窄柄两个位置，正式 R3 仍须与其他同案持有量合并计算。接口文档保留版本变化边界，正式使用须核当次 ABI、来源与失败停止；不可用 PID 或句柄标志替代掩码。 [关闭顺序独立证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_NARROW_HANDOFF_CLOSE_EFFECT_AND_DURABLE_BINDING.md)

### R62 主线程原始权限与开始执行的边界

对冻结 AST 的三个创建边复核。直接返回的主线程柄用于恢复，成功返回旧挂起计数 1 后才在父角色显式关闭，随后发 `BOOTSTRAP`。一个合法调度允许子角色在关闭前开始执行甚至进入 `admit`；原 Policy 与条件 Approval 读口早于 BOOTSTRAP 验收。实例证明冻结路线无法承诺在首次可执行或进入 `admit` 前已收回原主线程宽权限。实际恢复后若见证失败，未写本地 resumed 和未发 BOOTSTRAP 的观测仍与子角色已经运行相容。正式应独立绑定线程和进程的权限、关闭效果、持久见证及资源。这里只分析原源码及公开 API，未创建进程、运行项目目标或接入新机制。 [静态反例及验收条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PRIMARY_THREAD_RESUME_AND_CLOSE_BOUNDARY.md)

### CC02 两案的同名拒绝与精确验收

冻结 AST 的四个同名检查为第 183、191、193、200 行。两个等长 39 字节的纸面输入分别在 191 和 193 拒绝，错误名和原 CC01 状态投影相同。原标准 JSON 解析已核二者的行数和宽度。派生验收需区分真实已读对象、确切原谓词和同案实际退出。P 的局部 INCOMPLETE 与外层完整恢复分别判定。已联系研究者和实际目录责任人确认冻结 V1 的两项角色事实，发出请求本身未形成审批事件。 [证明和验收表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EXACT_PRE_WRITER_REFUSAL_ACCEPTANCE.md)

### CC02 四路诊断流的 R2 联合计次

V3 封存外层每次只读 1 字节，另以一次 EOF 请求确认每路完成。若四路独立允许 4,096 字节且归同一 10,000 次显式 I/O 帐，这条路线需 16,388 次，超 6,388。V3 本身的双路实际回执继续有效。原内层 Peek 批读的字节前扣额度仍有效，但次数必须联合计入数据读取、空轮询、实际 EOF 和等待。正式逐案的共同计费及生产者上界仍须证明。 [四流的字节与调用联合证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_STREAM_R2_CALL_BOUND.md)

### CC02 批量读门槛与小尾部收尾

在四路同案各 4,096 字节的条件下，至少取得 4 字节的非尾读和每路一次尾读，给出取数据、对应 Peek、独立终结的 8,196 次上界，剩 1,804 次给非取数 Peek 和其他调用。每路字节账独立要求满长时累计短读差额至多 1。另排除直接按全部剩余量发读且允许逐字实返的具名改法，其四路完整请求超过 32 MiB 24,580 字节。原 collect 若仅加门槛并把小尾部读依赖于进程退出，将形成小尾部／EOF／退出观测闭环。正式须先用独立进程终点和全部写端结清打破循环，再验字节、调用、失败和时限。无新的正式执行。 [联合上界及收尾反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_BATCHED_PIPE_COMPLETION_AND_R2_BOUND.md)

### CC02 独立退出观察与来源盘点的 R2 合账

已用 V3 保留句柄及两阶段草案核验可在 EOF 之前独立查真实进程终点。若全部实际写端终结且单读能完整返回已知待取量，四流末态最多 12 次，含每路一个终结哨兵；正文仍应满足每路 4,097 请求字节界。两个 30 秒窗及一次 10 秒补收、50 毫秒绝对时槽的独立预留为 7,012 次，只余 2,988。旧盘点的 184 文件、10 目录及各四 ACE，对同账已选原生动作与 lstat 至少收费 3,094 次，当前预留差 106。较慢时槽的名义余量和同账未计责任已列。正式两案及原生回归保持未运行。 [收尾引理及调用账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_INDEPENDENT_TERMINAL_AND_R2_ALLOCATION.md)

### CC02 盘点剩余接口、回执及外层调用合账

用冻结主体、安全描述符实现及上游 Windows 枚举代码，补齐 194 个对象的 582 次 SID/释放和 213–233 次运行包 Find 调用。完整成功盘点所列小计 3,889–3,909；十项控制读、三帧写及回读后为 3,948–3,968。60 毫秒时槽只余 185–205；加 V3 旧外层具名 332 次会超 127–147。若同案两个阶段都完整盘点运行包，现有 100 毫秒样例的独立预算也至少超 1,290。正式需冻结共享盘点、连续保护、其他 I/O 与 R8。 [具名计费表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SUPERVISOR_R2_NAMED_OVERHEAD.md)

### CC02 同一案盘点的跨阶段复用下界

184 个唯一卷与 File ID 对的旧正文总请求 10,234,341。按旧逐案字节余额 419,775，并只允许逐物连续读柄或不复用时全文重读，以准备清单降序前缀和得到至少 93 个跨阶段文件柄。即使用足 V3 的旧 18 柄，仍超名义读余量 1,613,161 字节。对旧 60/75/100 毫秒样例，文件调用与字节须同时满足时，即使盘点目录已连续且免费现场复用，分别需至少 174/112/93 柄。进一步验证目录级写者与物理加载控制，正式源码及运行继续待审。 [联合下界及保护要求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SAME_ATTEMPT_CENSUS_REUSE_FRONTIER.md)


当前另只读复核准备根、运行包根及两个核心映像的实际 DACL。四对象全部由当前 SID 持有、DACL 受保护，且同一 SID 有显式非继承 `Allow FullControl`。这限定了目录级复用的现有证据。未测试写入权限，目录 ACL 和对象正文均保持。 [实际核对范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SAME_ATTEMPT_CENSUS_REUSE_FRONTIER.md)

### CC02 运行包及祖先的实际访问判断

对 184 个文件、10 个包目录、5 个祖先只读安全描述符，当前普通令牌副本做 2,204 项 AccessCheck。包文件均获正文写入与改 DACL，包目录及直接父目录均获删除子项。内存对照两组 24 项，显式只读仍保留隐含改 DACL，添加 OWNER RIGHTS 读控制后该位拒绝。现有 ACL 无法单独承担目录级连续性；实际发布职责、只读保护与两次真实加载须合案验收。无正文读取或正式执行。 [报告与回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RUNTIME_SOURCE_ACL_CONTINUITY.md)

### CC02 已有只读介质及映像预算

只读枚举未见可直接承接运行包的已挂载只读卷，C、D 为可写 NTFS 分区，同一普通账户无 SeManageVolumePrivilege。官方 ISO 只读能力保留为部署备选。若把整映像读取加在旧逐物正文盘点之外，未压缩内容至少超 9,814,382 字节；若真实证明整映像读可承担旧内容认证，追加 1 字节哨兵时映像物理长度至多 10,654,115。已核数据区对齐 10,409,984，真实结构和所有加载、挂载、权源另核。完整 Native 原路径门保持。未挂载或运行目标。 [介质资格与计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_READ_ONLY_RELEASE_MEDIA_FEASIBILITY.md)

### CC02 暂存改名与已提交原件的删除权

四个既定 Archive 目录复核卷及 File ID 正合。48 项实际描述符判断显示，当前普通账户在四处均有 DELETE、FILE_DELETE_CHILD 和 WRITE_DAC。另有 35 项内存判断证实暂存父目录可单独提供改名所需删除侧权限，发布父目录可以只许新增而拒绝删除子项。若 R64 普通角色的无删除权覆盖暂存，原 R63 同卷改名需要不同有效权源。范围与真实发布、留存处置须分别审定，未实际改名、删除或改 ACL。 [证明及逐物回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_STAGING_AND_RETENTION_DELETE_BOUNDARY.md)

### CC02 无覆盖发布及职责绑定计费

比较按柄 FileRenameInfo、路径同卷改名、硬链接及直接最终排他创建。按柄方式保留无覆盖对照但仍需 DELETE，原 DELETE 柄在场时另开不分享删除的保护读柄会冲突。硬链接与直接创建各有可见的未完成中间状态。原 Grant 实例复算为 1,066 字节，独立发布及留存标识附加 102，使已具名两案 M 超 98。正式可试用原共同合同 D 认证角色，但实际操作及新原件仍计费。未运行实际发布。 [平台合同与容量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_NO_REPLACE_PUBLICATION_AUTHORITY_AND_COST.md)

### CC02 实际发布见证及 Commit 容量

原 Policy Commit 最大实例为 258 字节；设对象与 G/N 相同，单改真实发布者的两条假想轨迹在该投影逐字相等。若独立合格提交者有排他 Commit 槽并在写入前核真实发布，可保留旧记录；现有普通所有者 ACL 尚不足以证此。追加完整发布见证摘要的具名费用为 88、67 或裸 32，均超旧两案 4 字节余。L 可后置绑定事件，原件成本与前置失败仍独立。未运行正式目标。 [完整推导](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PUBLICATION_WITNESS_COMMIT_BINDING.md)

### CC02 同账户派生令牌无法独占普通基线已有的 Commit 权限

实际 authority 卷及身份回核。普通同权令牌 12/12 允许；派生单限制 SID 的内存检查 0/12。四份内存描述符横跨是否给普通与限制 SID 新建权，实际二者结果为拒绝/拒绝、拒绝/拒绝、允许/拒绝、允许/允许，96 项对照加实际读回 24 项。Windows 官方两轮交集也用于 AppContainer 的同普通授权组件比较。正式排他提交权源仍需说明真实基础身份或独立能力。无工程目标运行。 [授权边界和原始结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_COMMIT_WRITER_TOKEN_BOUNDARY.md)

### CC02 签名来源、二进制容量与冷恢复

以现有具名可批准的 134 字节二进制原件对照，发布结果、实际时点及 Ed25519 原始签名共 73，结合 3,880 后总计 4,087，余 9。保留 212 则总计 4,165。真实原生签发与独立来源未有。两条冷恢复模型表明若签名原件及消费记录一并缺失，验签不能从空槽推回未消费。只读服务注册查询三个已知项目命名模式无匹配，范围不外推。本轮无密钥或正式执行。 [容量和持久化边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SIGNED_PUBLICATION_AND_DURABLE_PREFIX.md)

### CC02 独立两案的耐久位及硬件备选

只保留一个总次数无法区分 A 单独已占用或 B 单独已占用。逐案位图可区分；TCG 标准的按位合并没有旧值返回，两次成功不能作为独占认领。需受信串行化或真正原子认领、已确认持久及原 Handoff，仍不证明 P 出生。上轮 4,087 加 8 字节位图后为 4,095，再加索引 4 超 3。普通 Win32_Tpm 元数据查询 0x80041003，当前未取得 NV 资格；未定义或读写索引。优先保留既有真实受保护 Handoff。 [纸面反例和费用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DURABLE_CONSUMPTION_COUNTER_AND_BITMAP.md)

### 当前审签清单补入已冻结的全限制诊断

复核旧五项决策清单与活动目标账。全限制 R62 加载诊断已在目标账独立列为可表决，原清单漏列该第六项。现建立 V2 集中清单，六项逐件核对原始请求与 SHA，保留原五项和各自范围。两条加载诊断的令牌、摘要及单次额度不互通。全部六项仍 UNDECIDED。实际 authority 和 published 目录均为空，两个 CC02 派生源未出现，八类批准额度均为 null，无正式运行。 [当前集中清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V2.json)

### 两项 R62 普通加载诊断的退出判据

核两份冻结 parent_stdin。均可能在最后等待仍未确认终结时关闭拥有引用并正常打印，所以宿主退出 0 不作孩子正常退出证据。按实际 Create、绑定、一次恢复、同柄等待、退出查询和清理分开验。两项原最多四次等待只合计 12,000 ms 请求；令牌限制方式与 SID 同时改变，两项结果无法作单因归属。未运行及未扩大任何请求。 [原源码与裁定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_RESULT_ACCEPTANCE.md)

### 全限制普通诊断的 13 次查询与解释器绑定

明确 13 次 GetTokenInformation、40,972 请求缓冲字节及 AMD64 源码静态 EqualSid 上界 1,533。当前固定解释器 SHA 正合，解释器及父目录均由普通账户持有，其获继承 FullControl；现有源码预读的句柄在创建前关闭，孩子仅回读映像路径。因此普通结果按确切限定的实验范围验收，完整 G4 的实际加载对象版本还需独立连续证据。本轮现机 ACL 与结构只读，无实际诊断启动。 [费用及来源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_PREFLIGHT_COST_AND_IMAGE_BINDING.md)

### G2 阻塞状态核验

同一外部授权缺口连续三次成立，线程目标已登记阻塞。六项仍待真实决定，未生成新批准。正式 Grant、恢复、Native Job 和动态回归继续待验收。 [当前审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V2.json)

### 2026-11-21 CC02 两项角色确认与恢复推进

按用户恢复指令，已从本会话取回同一条实际用户消息，分别登记 RESEARCHER_USE=APPROVE 和 DIRECTORY_OWNER_ROLE=APPROVE。原审签 SHA、四目录所有者及 ID、两种子物理属性均匹配。已保留消息的确切 UTF-8 和定位；两项批准只适用于角色确认。已起草两案 Bootstrap Grant 范围及两文件源编写和静态验收申请，派生 SHA 为 null。正式 Grant、源码操作、ACL、原件读取、实际运行及八类额度尚无新增批准。V3 原证据及额度不变。 [决定证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_V1_DECISIONS.json) · [Grant 范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_CASE_BOOTSTRAP_GRANT_SCOPE_DRAFT_V1.md) · [独立源码申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_REQUEST_V1.md)

### 2026-11-21 CC02 两案两文件源编写与静态核验

从本会话原消息登记 CC02_IMPLEMENTATION_SCOPE=APPROVE，并核申请及 R62 基线的实际 SHA。按范围新建两工程文件。P 保留 52 个未授权顶层节点、原 admit 第 192 行起的 40 个语句及三条原资源前置核心，原资源拒绝派生位置 316。S 具逐案状态顺序和缺权限拒绝入口，真实 Windows 宿主接入和实际权源仍待资格。本轮只做静态源码、AST、差异和哈希。无候选导入、执行、测试、原件读取、Grant 生效、ACL 或保护副本操作。V3 原证据与 R62 基线哈希保持。线程自动目标仍为 paused。 [原决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_DECISION.json) · [静态验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_TWO_FILE_IMPLEMENTATION_V1_STATIC_ACCEPTANCE.json)


### 2026-11-21 CC02 Windows 宿主边界确认与资格核对

按本会话原消息登记 CC02_WINDOWS_HOST_INTEGRATION_SCOPE=APPROVE，SHA-256 与申请实物一致。只读核对确认当前普通核对 SID、两个空保护目录及 P/S/R62/V3 版本，依现有普通令牌权限排除当前 DACL 可隔离同账户普通写者的结论。正式宿主、受信槽和八类资源为 UNKNOWN，实施申请尚不可表决。独立的四个既有决定仍在集中包待审。用户恢复意图已登记，目标服务仍报 paused。源码实施、候选运行、原件读取、ACL 变更、Grant 生效、保护副本发布、测试及 V3 重跑各为零。 [真实决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_INTEGRATION_SCOPE_V1_DECISION.json) · [资格核对](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_REVIEW_V1.md) · [集中审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V5.json)


### 2026-11-21 CC02 独立保管与持久槽联合审签

普通消息推进，自动调度服务仍报 paused。只读核验未找到已受托的独立保管账户和保护槽。C 盘候选父链与磁盘元数据已核，具名独立账户和单一新根均未创建。P/S/R62 与 V3 原指纹一致。已集中提交合成环境准备、静态验证稿两项独立决定，并登记正式授权入口、加载及 R1–R8 候选限和失败预留。正式宿主与重启状态仍 UNKNOWN。未进行账户、ACL、源码、夹具、授权或运行操作。 [联合审签包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V1.md)


### 2026-11-21 CC02 保护副本实际发布与启动入场

自动调度状态 active。一次获批 CREATE_NEW 发布 V3，同句柄字节回读和保护 DACL 验收通过。实际普通令牌可打开，提升入口缺 SeAssignPrimaryTokenPrivilege，已观察短生命周期宿主已退出。实际三个描述符参数未冻结。合成阶段启动次数为零。 [发布回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PROTECTED_COPY_ACTUAL_V1.json) · [入口申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_LAUNCH_ENTRY_DECISION_V1.md)


### 2026-11-21 合成 Runner 失败回报容量核对

原目标运行门仍关闭。新增条件性 R3 反例：在许可接收域内，65536 字节 stderr 经现有失败回报，具名 UTF-16 pending 和 UTF-8 report 字段正文至少 262152 字节。明示 R6 局部分解为 285496 字节，既有 R2 计量不变。未声称实际故障生产端已达到该长度。运行附件须补无损缓冲与真实外层入口证据。未改源码、复发发布、启动角色或读取正式原件。 [完整条件证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md)


### 2026-11-21 合成失败前缀的有界编码条件

在已有 R3 反例后核定可审的增量 Base64 和单 UTF-8 工作区布局。含列明的探针热路径，具名缓冲条件合计 253420 字节，余 8724 供其它同窗具名缓冲，后者仍需源码生命周期证明。允许运行作用域和显式写次数保持原合同。实际入口授权仍无新增。本轮未改源码或运行。 [完整布局和范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md)


### 2026-11-21 合成工具读取热区的具名数据复算

据首封存形状与实际准备回证，新列 7512 字节热区同窗预留。R3 已列合计为 260932，尚有 1212 字节应用到其余同窗对象。未引入源码、角色启动或运行授权。 [复算证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md)


### 2026-11-21 Runner V3 单文件合并审签

保持已发布 Probe。stdout 原文与原生直读合用 8193 字节同一分配，相比单列暂存省 4095 字节，合计余 5307 给未列同窗缓冲。原入口和新增回报改动合并为 V2 源码票，V1 原字节保留。无新批准、源码或运行。 [合并范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_LAUNCH_ENTRY_DECISION_V2.md)


### 2026-11-21 合成验证源码授权阻塞

连续三轮核对同一缺项，Runner V3 的合并源码决定无新授权。目标执行态已登记 blocked。本地无可运行的合成角色或独立已授权待办。保护副本、实际回证与条件性容量证明继续有效。全量 G2 正式验收仍缺证。 [唯一当前源码决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_LAUNCH_ENTRY_DECISION_V2.md)


### 2026-11-21 Runner V3 源码与静态验收

真实批准仅及单文件静态。源码 68041 字节，SHA-256 a7a13e40f50fa8544ae3c1195d1c98e8897c8e057e6e848f9d8d787b334e9d09。普通角色的无 profile 启动入口、互斥的只读取证分支、原始 stdout 封存与有界 UTF-8 回报已接线。明示 R2 780／896、127／128，读取 3389187。已列 R3 为 260516，余 1628 给未列的真实同窗缓冲。取证申请摘要 a807be06e6c9dba04c07a067389b7d30e547050bb9f06495cb0fdef916b91a22，UNDECIDED。自动调度仍 blocked。无真实登录、角色运行、发布或 ACL 改动。 [Runner V3](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V3.ps1)


### 2026-11-21 准入互认在登录前停止

取证决定已据用户批准登记。包装把流对象传给只接受 SafePipeHandle 的接口，ACK 未发，两进程已退出。LogonUserW 实际 0 次，余 1，无重试。R3 输出前上界仍缺，外层释放 argv 和口令后失败同窗余 4,854，尚缺独立原句柄和接收验证。未执行合成或改变实物。 [停点与容量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md)


### 2026-11-21 准入补执行无正文

两个 SafePipeHandle 修订实际通过互认且 ACK 已发。包装退出 2、正文 0，定向审计无事件。调用次数 UNKNOWN（0–1），禁止重发。R3 固定 JSON 4,903 字节，需证失败类型至多 548 UTF-16 单元；独立原柄持有和外层缓冲仍待证。未启动验证角色。 [具体界和回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md)


### 2026-11-21 ACK 后证据定位与合并源码审签

围绕已退出的 PID 和既有时间窗核对 PowerShell 事件，未见能补前缀的新增证据。原 FILETIME 精确为 134397353627717821，旧 JSON 数字舍入记录保留。LogonUserW 次数仍 UNKNOWN，不恢复额度。合并独立回证、失败限宽、原柄观察和同窗计费供源码表决。本轮仅只读及审签，无实物变动。 [可表决范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_EVIDENCE_R3_REVISION_REQUEST_V1.md)

### CC02 三份独立回证源码已冻结

普通消息授权已登记。新稿语法、两份内嵌 C# 无调用编译和关键次序通过。R2 收尾证明差 26 次，R3 工具热区保守账差 7,123 字节，执行门关闭。历史 UNKNOWN（0–1）及零可补发额度保留。无登录、候选执行、发布或 ACL 操作。G2 调度仍为 blocked。 [静态裁决](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md) · [来源锁](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

### CC02 R2 首次失败与 R3 同柄散列后继稿

三份新稿已冻结。静态 R2 为 892／896 正常、128／128 收尾，R3 具名窗口最大 247,027／262,144 字节。既有历史登录 UNKNOWN（0–1）保持。无活动自动目标，普通消息已完成授权范围。登录、源码执行、发布和 ACL 均未发生。 [静态裁决](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md) · [入口绑定票](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_DESCRIPTOR_ADMISSION_REQUEST_V2.md)

### CC02 描述符取证 V2 只读预绑定

用户批准范围摘要 `17362a6b1f00acc7cb68aa58329e03077f21c5167c011ba108089a12337f513e` 已核并登记。Runner V5 与 Supervisor V2 源码相符。现有 V3 保护稿在同句柄完整读回 43,764 字节并核准 SHA-256、目录与文件物理身份和保护 DACL。观测者普通令牌仅可穿越目录、读取该稿。未见具名活体宿主；历史 55220 的实柄已经发出终止信号，其余两个历史 PID 打开返回 87。实际身份、命令动态值和外层增量账保留待定。登录执行票未形成，历史 UNKNOWN（0–1）保留，目标和收集进程启动及登录均为零。 [只读回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_PREBIND_RESULT_V1.json) · [最小入口申请](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_SOURCE_REQUEST_V1.md)

### CC02 描述符 V2 入口源码与启动表决

单文件入口已冻结并通过必要静态检查。合并入口后描述符 R2 正常 612、收尾 127 次。真实启动回证待独立 BindOnly 票，登录票仍缺实际驻留宿主及互动控制台。无活动自动目标，原账本继续使用。启动、候选执行及登录均为零。 [入口执行包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_EXECUTION_PACKAGE_V1.md)

### G2 恢复活动目标后的 BindOnly 本机交接

代理当前普通输入已重定向。已重新核对本机 SID、冻结入口和执行包源摘要及四份具名回证路径。没有现场运行回证。按目标交付无占位符的冻结本机命令。原包旧审批记录保留 UNDECIDED，未推断新权限。四份独立原审批的摘要、解释器和目标路径均已重核。正式两案 P、S 和 R62 静态 pin 匹配，适配器和正式保护副本仍缺。已按五里程碑索引实测、静态、条件证明及未证事实。线程目标 active，正式验收仍开放。 [本机命令与证据索引](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ACTIVE_MILESTONE_EVIDENCE_INDEX_V1.md)

### 一次 BindOnly 批准及论文工程证据

用户明确批准与执行包原文 SHA-256 `2122f0620f07ac9cbb2c0ab420593ecebf96a183b856b48cc8a710f801434eab` 一致，已登记真实决定。当前入口仍是非提升重定向会话，已交付本机精确命令。后续只读观测未见四份回证和对应活体 PID。G2 保持 active。论文工程方法材料增加架构、威胁模型、正式尝试状态、资源边界和复现要求。纯内存再次核到 39 字节政策的 0／8 资源行及两案累计计数反例，未启动工程源。正式结论和历史 UNKNOWN 保持。 [论文工程证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_THESIS_ENGINEERING_EVIDENCE_V1.md)

### G2 一次 BindOnly 实际失败、受限加载对照和最小修复

已现场确认非提升交互 PTY，并按旧冻结命令启动一次 Coordinator。原命令退出 2，四份具名回证均缺。只读同端子复现原 BindPid 的普通令牌权限问题。0x0008 打开和 SID 查询通过，`WindowsPrincipal.IsInRole` 抛 `SecurityException`；0x000A 的同一检查返回普通非管理员。只有隔离复现回证，原调用的 catch 没有留下直接异常。原源码在创建句柄回证和启动 worker 之前调用此检查。目录和五份源 pin 通过。旧额度已消耗。 [实际执行和只读对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_BINDONLY_FAILURE_AND_R62_LOADER_DIAGNOSTICS_V1.json)

按用户扩大明确授权，执行两份原冻结普通诊断各一次。两组实际 Create 成功、真实主令牌受限、恢复一次、同柄 Exit 与关闭均有回证。普通诊断 PID 1832、全限制诊断 PID 10592 均实际退出 `0xC0000142`。没到 Python 内置脚本的预期退出 37。本次有限 Application 事件窗无记录可定位失败 DLL。两诊断不得据此登记为正式 G4 或 Native Job。R56 六份基线及所列证明 pin 在静态只读核验中匹配。 [原始两路与清理](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_BINDONLY_FAILURE_AND_R62_LOADER_DIAGNOSTICS_V1.json)

Coordinator V2 与 Supervisor V3 保留原受信角色条件，改用 API 成员检查所需句柄访问。协调者仅新增一次可达的早期错误保全。原稿保留原字节。新源 AST、内嵌 C#、BindOnly 停止门与同普通主令牌的只读前置均通过。完整 V2 启动和跨角色读取仍无实际结果。新 ID 和冻结票已准备，旧 ID 禁止重跑。历史 UNKNOWN（0–1）保留。 [新一次执行票](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_EXECUTION_PACKAGE_V2.md)

### BindOnly V2 实际单次验收

按用户继续指示与已给权限，将仅一次 V2 执行绑定到新票 SHA 和新 ID。实际以未提升、非重定向的普通控制台启动，Coordinator 退出 0。四份回证同次、同源、原字节 SHA 匹配。普通 Supervisor PID 22612、提升 worker PID 57172 的出生时间与同柄等待及退出 0 相符。两路实际 EOF，原文件均为空且摘要对应。保留 `BOUND_ONLY`、`NO_LOGIN_GATE` 和零 LogonUserW。计量实际工作调用 118、明示读 497,012 字节，终态文件写入前尾调用 27、尾读 25,466 字节。对原成功分支，终态写、同步与关闭三项后为 30 次已计尾部操作。此证据覆盖本次启动绑定和退出门。 [独立校验回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_4532e6ed303544efa3f172811f00533f.final.json)

两端已经按本票终止。真实描述符取证范围已冻结下一轮活体 ID、精确命令和预算。提升窗口的安全输入仍须本机用户提供，后续绑定决定绑定到该轮真实身份和摘要。历史 UNKNOWN（0–1）不变，正式 G2 验收继续开放。 [新驻留范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_LIVE_EXECUTION_SCOPE_V1.md)

### CC02 描述符实际驻留的绑定窗口终态

按本机就绪回执启动一次已验证身份的普通控制台驻留。PID 32024 和 40584 均由原句柄确认终止，退出 2。确认窗口到期，未发送放行，LogonUserW 为 0。双路 EOF、四份原件及哈希均已核。保留 UNKNOWN 和已确认前缀，旧绑定失效。新条件授权范围已冻结，仍未发起。 [本轮终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_403761a135bb4b50adae574d6d651c11.final.json) · [新范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_CONDITIONAL_EXECUTION_SCOPE_V2.md)

### CC02 Windows Credential Manager 专用目标接线

按真实用户授权派生 Runner V6 和 Coordinator V3，并冻结唯一 WinCred 目标、派生版本、原始源码摘要、新执行 ID 与预算。普通账户对固定目标只做元数据查询，显示空项。旧票及原源码保留。PowerShell AST、C# 编译、Win64 CREDENTIALW 布局与七组 UTF-16 合成输入均已核。源比较确认原四阶段入口与原 LogonUserW 函数一致。新增读取和清理计入 R2，正常硬限合账 613、收尾 128。R3/R5 的实际提供端与运行上下文仍待核。真实秘密读取、口令或权限修改、驻留和实际登录均为零。下一步依赖受权的专用条目实际配置及提升上下文验真。 [专用执行范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V1.md)

### WinCred V1 的 90 秒窗口终态及调度修复

本次确切批准的 Coordinator 已启动一次并真实退出 2。绑定 SHA 已形成，两个原句柄确认终止，两路实际 EOF，分别为 0 字节。终态为 INDEPENDENT_DECISION_PENDING / UNKNOWN，releaseAttempted=false。真实凭据读取、公开放行与 LogonUserW 均为 0。原驻留已消耗。准备独立校验代码晚于实际调度，完成前 90 秒窗口到期。旧源、旧票与原始文件保留。 [原终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_7fc651d31eb743d28d9b52cfa74990ec.final.json)

已先对实际 PTY 用公开合成确认串验证 CR 送入。冻结新的活体验真器和一次调度器。两个来源摘要、PowerShell AST，以及正向、预检拒绝、子退出、超时、角色回证不匹配和送信不明的六种脚本替身均核定。下一次把带截止点的活体验真与一次放行预排在同一工具，不启动任何真实 worker 来验证调度替身。V2 新 ID 未使用，候选程序和权限保持原形。 [新的单次范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V2.md)

### WinCred V2 实际放行后首帧预算失败与 V3 最小修正

V2 独立活体验真在新绑定形成约 7.8 秒完成。公开放行一次。监督者核同次 worker 的两管身份后记录 0 个帧、0 字节 payload、两路 EOF。两端均已退出 2。原上层 UNKNOWN 保留，首帧 ACK 未发的独立证据确认 WinCred 和真实登录未到达。V6 同模式禁止非尾部写入，公开 48 字节帧计费复现 OUTER_WORK_BUDGET。 [V2 终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_5dc139638f9f46b8a46948ce8104bf06.final.json)

V7 把最多五次 48 字节 Evidence 控制帧单列。普通写仍被拒绝，不改变真实 LogonUserW、凭据读取或四阶段路径。已实际通过同一普通进程的双命名管道成功、失败、上界拒绝回归。八个现有目录的只读 pin、协调者和验真器 AST、内嵌 C#、六种替身调度均通过。V3 新票和源摘要冻结，真实阶段尚未启动，旧路径不允许重跑。 [公开回归](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_PUBLIC_PIPE_REGRESSION_V1.ps1) · [V3 执行范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V3.md)

### WinCred V3 凭据阶段终态、V4 定位回证与精确持久范围

V3 按时完成实际验真及一次公开放行。独立回证匹配原六件 SHA，确认协议 1、10、12、15、40 的完整前缀，凭据阶段未成功，未到 13 号真实登录提交。两个原句柄进程退出为 2，双路 EOF。冻结原回证状态 UNKNOWN，依独立协议判据本轮未到达 LogonUserW。原综合诊断无法区分确切元数据或编码条款。 [实际终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_f18d5007df624ff59f0b5d4838d867da.final.json)

V4 改为同次验真 worker 可接受 WinCred 会话或本机级持久范围，企业／漫游或未知拒绝。目标、账户与其它元数据仍精确核验。失败只记录安全的分项类别及非秘密数字 Win32 或持久范围。八组公开元数据实测、源差异、PowerShell AST、嵌入 C# 与七种公开调度模拟全部通过。真实 V4 仍零启动，须本文件按独立一次范围批准。 [新范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V4.md)

### WinCred V4 真实持久范围不符与本机化准备

V4 实际确认并只发一次公开放行。目标读取的真实返回显示 Persist=3，分项为 CREDENTIAL_PERSISTENCE_UNSUPPORTED。原回证 UNKNOWN 保留，独立控制帧证实未进入 LogonUserW；两路 EOF、进程退出与原六件 SHA 已核。旧执行已耗。 [真实终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_aced7346990f48fda49384ea3f68c1a5.final.json)

Microsoft CredWriteW 支持通过 CRED_PRESERVE_CREDENTIAL_BLOB 保留既有 blob，CREDENTIALW 官方明确 Persist 可读写。准备的 V5 在当前普通授权主体中，只检查固定 WinCred 目标和本机账号的元数据。仅准把现有字段 3 改为 2。真实回读确认后才启动后续一次取证。公开结构测试、六种调度替身、PowerShell AST 和原字节 pin 均核验。准备阶段未实际读取或写入凭据。 [V5 新范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V5.md) · [原生接口](https://learn.microsoft.com/en-us/windows/win32/api/wincred/nf-wincred-credwritew)

### V5 本机凭据已修正，V6 目录表真实只读回归

V5 实际一次 CredWriteW 保留 blob、持久 3→2，复读通过。提升 worker 实际读回仍为 2，凭据状态 READY。进入登录之前的目录检查阶段发生 0x80131508。原 UNKNOWN 不覆盖，控制帧只有 1,10,11,15,40，未到 LogonUserW 提交。两路均 EOF，进程终态留原件。 [V5 原终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_7629af77436e45e0a9abb85209b9970a.final.json)

从 V8 实际 AST 求值发现五项是一个元素，取第二项复现 IndexOutOfRangeException。V9 只包裹原五处路径拼接，静态逐字差异核定。在同一普通只读上下文用新真实表依次通过八目录及受保护 Probe，工作调用 46、请求读取 86060 字节、尾部 9，零凭据读取、零登录、零目标启动。普通侧 WinCred 元数据同时保留本机持久证据。V6 新票不含凭据写入，待独立批准一次。 [只读回归夹具](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINCRED_FOLDER_INITIALIZER_READONLY_REGRESSION_V1.ps1) · [V6 范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_WINCRED_EXECUTION_SCOPE_V6.md)

### WinCred V6 实际单轮取证验收

按批准 SHA 固定 V6 范围执行一次，外层实际成功重验本次活体并只公开放行一次。绑定 SHA、批准回证 SHA 和六份原始文件 SHA 交叉核定。提升 worker 对固定目标读取一次，实际本机持久范围 2，LogonUserW 成功一次。管道原始事件顺序 1、10、11、13、14、40，14 帧成功且 Win32 状态 0。普通 Supervisor 与提升 worker 均由原进程句柄确认退出 0，两路均 EOF。 [原始终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_e8f79fe7e5c14e968fd6831225cb3eea.final.json)

取得 `CANDIDATE_ONLY`，三项为 Staging（184 字节）、Published（220 字节）、Claim（220 字节）。原完整候选报告封存在二进制 stdout 中，哈希和结构锁同步记录。工作与尾调用、明示读数单列。同次实际叶描述符验证为 false，阶段启动 0，凭据写为 0，旧 UNKNOWN（0–1）不变。正式 G2 保持开放，V6 额度已用。 [原始双路复核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_e8f79fe7e5c14e968fd6831225cb3eea.stdout.bin)

### Probe V5 单次保护发布预检与四阶段入口差口

原 WinCred V6 候选三描述符回证继续有效。新 Probe V5 原稿为 49144 字节，冻结哈希实测匹配。旧受保护 V3 仍匹配原摘要。V5 目标及九个拟用案槽与 verifier 活动名均不存在，Secondary Logon 处于 Running。独立发布器已完成实际四级目录原柄、DACL、源原柄和全量 SHA 的只读检查，正常 27 次、读取 70833 字节、收尾 5。内存安全描述符检查接受旧 V3 的直接四 ACE 形状并拒绝普通主体可写变体。发布命令与新一份实际证据范围冻结，仍待真实单次批准。无目标创建、处置和登录。 [独立发布范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_SCOPE_V1.md)

现有活体协调者只交付 Admission / DescribeAdmission，Runner 的四阶段入口仍要求安全提示。用它的原生 Lane 类型在普通进程中接公开数据，17200 字节完整 EOF，17201 和 99984 字节均溢出。四阶段 Supervisor 自身允许的 (816+99168) 输出形状可能超过此 cap。上述是合成输入条件反例，不是四阶段真实进程输出。旧四阶段 R2 合账正常 892/896、尾部 128/128。把 CredFree 按现有取证代码的尾预算直接叠加会成为 129，外部控制和留存尚未并入。直接叠加 25394 常驻外层接收字节时，保守同窗包络从 247027 到 272421，超过 256 KiB 10277 字节。此为同窗假设下的条件预算，非实测工作集。独立接入方案须保留真实终点及管道 EOF，并划开实际会重叠的读、编码和暂存窗口。四阶段及正式任务仍未运行。 [原 R2/R3 证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:968)

### Probe V5 保护副本实际发布与普通回读

本次按独立批准 SHA 和固定入口一次提升启动，保有同一进程对象确认实际退出 0。目标用一次 CREATE_NEW，写入 49,144 字节并同步，同一原生文件对象核全量 SHA、同卷 File ID、DACL 和单硬链。实际对象 ID 为 `b15eeaec8deaec5e167b23000000e0000000000000000000`，描述符摘要 `1bb4931a8c75733b4ac5bf2c1de6a2c62710e494bbe250af7443aa05356ec571`。发布 R2 实账工作 41、读取 126,234 字节、收尾 6。回证以实际文件原字节封存。 [提升发布回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V5_PROTECTED_PUBLICATION_ACTUAL_V1.json)

之后实际普通上下文独立只读重开一次，同一物理身份、DACL 及全量 SHA 均匹配。工作 31、读取 76,009 字节、收尾 5，写入与创建均为 0。V5 保护副本阶段通过。cred、LogonUserW、四阶段角色均为零。合成保管者的直接只读 ACE 已实际核，完整有效令牌访问继续依独立运行取证。 [批准和原始回读锁](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/SOURCE_LOCK.json)

### 四阶段公开管道实测与联合资源守卫

原固定 99,168 字节单写公开样例在 BYTE 与 MESSAGE 各为一次正文读、字节吻合和独立 EOF。MESSAGE 有完整消息标志；1+31 双写被长度检查拒绝，声明 96、实写 97 的前缀即使满长仍因消息不完整拒绝。初步更大双写公开样本因拒收和 48 字节缓冲引发发送侧超时，保留其边界。没有动实际工程脚本或正式源、凭据、发布物及角色。未发现同能力单写中的实测读次数优势。 [公开夹具](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PUBLIC_PIPE_MODE_CHECK_V1.ps1)

按一次已认定消息的条件性上界，阶段对端正文读预留 4→1；再支付一次现有 CredFree 后，内侧尾预算为 126／128。现有外层直接相加仍为 190／128，完整性不能因此成立。对既有源码的已知 Runner 终止与未知两条窗口分别列出候选接收内存账和逐块 I/O 的最小请求数。准备继续审核同角色预绑定的耐久回证通路，先证拥有者、EOF 和资源闭合。四阶段尚无运行票。 [资源联合复核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_TRANSPORT_AND_RESOURCE_STUDY_V1.md)

### 四阶段直接封存路径的公开验证和具名计数

公开夹具用单个 99,985 字节工作区封存 99,984 字节包络。写、同步、回零、同柄读取、关闭各一次，取得相同摘要，CREATE_NEW 占用拒绝，受控临时文件关闭后消失。对于需要独立中转的同一五步保存范围，可去掉至少一发一收；最强成熟的直接文件实现采用相同通路。本轮为公开原语证据。 [实际夹具](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PUBLIC_DURABLE_REPORT_CHECK_V1.ps1)

源中具名计数收紧 Runner 到 301，验同一初始 worker 原柄一次并复用身份可给 Supervisor 上界 56。加 Probe 519 和 WinCred 读取 1 后为 877，留 19 个工作调用给实际引导权限、原柄和初始批准及文件。条件性单消息读取和直接封存后，尾部含同柄回读为 128、读请求 331057；条件名义 Probe 后同窗 232481。原本地 Supervisor 读取守卫须在新实现中依法重分配。真实启动和错误生命期仍须闭合，不启动真实四阶段。 [资源复核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_DIRECT_DURABLE_ENVELOPE_STUDY_V1.md)


2026-11-29T18:18:16.447541+08:00 G2 RAW CAP / OUTER STOP AUDIT
One ordinary primitive helper ended with PROCESS_IMAGE:WIN32_31; result UNKNOWN, retry0. Readonly same-ID raw file:64 bytes, expected QR+62F; original operation rows/exit unavailable. S22 local finalization order preserved; Root19 S-stop and Authority7 Y-stop lack full lock-keeper continuity evidence through writer terminal. Actual excess UNKNOWN. Formal Native/R56/original28-54:0; quota remaining1. G2_CURRENT_MASTER_STATUS_V74.md; full G4/B-H/R1-R8 false; goal active/incomplete.


2026-11-29T18:27:17.371577+08:00 G2 STOP CAPABILITIES / CURRENT RESULTS
Actual Root19 embedded S17 sink bodies equal S22. Three actors/seven branches audited. R57 requires independent tree termination: removal-only stop repair rejected; external lock custody or ordered original-capability handoff remain design-only. Core FINAL_ACCEPTANCE stale PAUSED front status corrected without shifting old lines; exact old bytes snapshotted. Thesis evidence V2 separates formal CC02156PASS, syntheticAttempt10PASS, Origin15 component244/23PASS from Native/R56/28-54 NOT_RUN. No experimental role/Job/ACL/candidate source implementation; formal quota remaining1. AGENTS scope pending; full G4/B-H/R1-R8 false; goal active/incomplete.


2026-11-29T18:30:58.569284+08:00 G2 SCHEDULER BLOCKED / INSTRUCTION SCOPE
Goal update tool returned blocked after the same genuine instruction-scope condition in three consecutive goal turns. Previous turn=PROGRESS. Pending researcher answer remains null; no source implementation or formal dispatch. All original goal requirements and history retained. Formal Native/R56/original28-54 starts0; remaining formal quota1. See G2_INSTRUCTION_SCOPE_BLOCKED_AUDIT_V1.json. Standing operational authority unchanged.


2026-11-29T18:56:48.223978+08:00 USER INSTRUCTION SCOPE RESOLVED / SEPARATION RESEARCH
Researcher's exact reply: 覆盖. The separation precondition covers generic Win32 migration. Scope answer recorded without a fabricated APPROVE. User resumed Goal=active; blocked audit resets. Existing fixed input point/source metric/general native comparator reviewed; no strict positive separation established. CLR full-read route gap stays conditional. New candidate implementation0. Formal Native/R56/original28-54 starts0; remaining formal quota1. Current record: G2_NATIVE_CREATOR_INSTRUCTION_SCOPE_DECISION_V1.json; G2_NATIVE_CREATOR_SEPARATION_GATE_REVIEW_V1.md.


2026-11-29T19:01:56.255507+08:00 COMPARATOR ADMISSIBILITY / NO CANDIDATE IMPLEMENTATION
Class-inclusion result proved only under M in G and pointwise-best class cost. A named pre-existing strongest complete baseline is a different quantifier model; no weaker baseline selected and no global impossibility claim made. Pure language migration lacks implementation admission under the user's confirmed scope. Formal Native/R56/original28-54 starts0; quota remaining1; goal active/incomplete. See G2_NATIVE_MIGRATION_COMPARATOR_ADMISSIBILITY_V1.md.


2026-11-29T19:07:55.193827+08:00 GOAL BLOCKED / RESEARCH COMPARATOR MODEL
Actual scheduler status=blocked after three resumed turns with unmet strict separation gate. User scope reply 覆盖 remains resolved; exact general comparator/model answer still null. Previous turn=PROGRESS; current blocker revalidated. No candidate implementation or experimental role starts. Formal Native/R56/original28-54 starts0; formal quota remaining1. See G2_SEPARATION_MODEL_BLOCKED_AUDIT_V1.json. Original goal and historical bytes retained.


2026-11-29T20:39:14.596461+08:00 研究者将分离前置限定为新研究机制。按普通消息推进标准 Win32 工程。Origin15 同物配对命中 8 件，额外复读条件差额 11,390,144 字节。正式 Native 启动 0 次，剩余 1 次。见 G2_NATIVE_ENTRY_SOURCE_REUSE_ACCOUNTING_V1.md。


2026-11-29T20:48:12.668734+08:00 标准 Win32 来源保管 V3 实测：8 个原件，11,814,144 字节，103 次读取；窄权句柄跨进程明确继承，原查询进程退出 0，全部保管柄关闭。正式 Native 启动 0 次，剩余 1 次。详见 G2_SHARED_SOURCE_LEASE_ACTUAL_V1.md。


2026-11-29T20:54:33.157322+08:00 实测当前 Windows 已加载映像与保管原件的后备对象。V4 3 个自然加载项同物，V5 补齐 8 项同物，错误配对拒绝。正文请求 11,814,144 字节，额外正文请求 0。正式 Native 0 次，剩余 1 次。详见 G2_SHARED_SOURCE_IMAGE_BINDING_ACTUAL_V1.md。


2026-11-29T21:02:43.689379+08:00 Root20/S23 自然加载实际同物：自身外分别匹配 8/9 DLL，交换映射节对照拒绝。共同保管方读 12,519,739 字节，113 次。正式 Native 0 次，余 1 次。见 G2_NATIVE_ROLE_SOURCE_INSPECT_ACTUAL_V1.md。


2026-11-29T21:09:29.359659+08:00 实测来源保管方→Root21→S24。正常、S自映像节置换拒绝、Root父进程出生偏差拒绝均按预期。113 次正文请求，12,535,099 字节。三个回证均核到EOF，外层末态自持句柄0。正式Native启动0次、余1次。详见 G2_NATIVE_ROLE_SOURCE_CHAIN_ACTUAL_V1.md。


2026-11-29T21:19:02.488834+08:00 停止域外保管六路上限锁通过同物收尾实测。CREATE_NO_WINDOW 实见 3 写者和 3 conhost，DETACHED_PROCESS 仅 3 写者。两组停止后原锁 6/6、回读 6/6。正式 Native 0 次、余 1 次。见 G2_EXTERNAL_RAW_KEEPER_ACTUAL_V1.md。


2026-11-29T21:29:01.751825+08:00 TokenHasRestrictions实测返回1字节，S25修复两点宽度约束。初级受限主令牌启动返回Win32 5、0写者。实际线程文件/父目录探针中，WRITE_RESTRICTED留下7项删除许可，全限制SID保留7读并拒绝48项。正式Native 0次、余1次。详见 G2_RAW_KEEPER_RESTRICTED_BOUNDARY_ACTUAL_V1.md。


2026-11-29T21:34:30.217317+08:00 同一普通调用者派生令牌句柄0xA/0xB实测，补齐所需赋主权。三个全限制SID原主令牌挂起启动通过，60个路径写类访问拒绝，6路继承写接受384字节，外侧停止后6锁有效且同物回读通过。正式Native 0次、余1次。详见 G2_EXTERNAL_RAW_FULL_RESTRICTED_ACTUAL_V1.md。


2026-11-29T21:41:55.052702+08:00 满上限及零上限的持锁EOF实际Win32 33。源自同物的内层快照0正文，外层终态后6路封存与关联通过、30项错配拒绝。V6尾部拒绝保留，V7尾部245/250。正式Native0次、余1次。详见 G2_EXTERNAL_RAW_SNAPSHOT_AND_SEAL_ACTUAL_V1.md。


2026-11-29T21:51:45.511593+08:00 Root22/S26正式源码接入外部窄权原始流；新授权组件四分支实测0/3/4/3，两个旧参数入口拒绝。候选来源余量121,912字节；外层六路发行封存和全文准入仍待。正式Native0次、余1次。见G2_NATIVE_EXTERNAL_RAW_ROLES_SOURCE_ACTUAL_V1.md。


2026-11-29T21:59:40.345550+08:00 外侧Native六路保管模块实测：四路授权往返，Job活跃时拒绝封存，终态后6路物理封存、4路内层合入，正文请求269字节。正式Native启动0次、余1次。见G2_NATIVE_EXTERNAL_RAW_KEEPER_ISSUER_ACTUAL_V1.md。


2026-11-29T22:07:09.117194+08:00 Native Root/S 回证解析实测：2个长样本通过、20个错配拒绝，实物原件0额外正文读。受保护包装已编译待实际接线；两回证满上限请求369,665字节。正式Native0次、余1次。详见 G2_NATIVE_KEEPER_RECEIPT_JOIN_ACTUAL_V1.md。


2026-11-29T22:15:35.336746+08:00 Root23/S27成功回证完整读回移交外层。73,714字节同正文合成对照减少73,143字节，4项错配拒绝；双确认对象条件联合读增1,148字节，候选R2余116,156。正式Native0次、余1次。详见G2_DEFERRED_RECEIPT_READBACK_ACTUAL_V1.md。


2026-11-29T22:25:25.427220+08:00 独立原生受保护准入源码编译。Root24起始权源绑定Native，S28随之。形状及帧自检通过，非保护副本拒绝。A单正文202753，Root双读条件差75334。接线及证书待完成，正式Native 0次、余1次。见 G2_NATIVE_ENTRY_ADMISSION_SOURCE_ACTUAL_V1.md。


2026-11-29T22:33:49.147054+08:00 Root25/S29及入口v2来源转交编译。实际同物/同字节异物组件0/3，完整发行读一次，接收读0，两个终态后原柄仍同物。条件R2余171451，正式Native 0次、余1次。见G2_NATIVE_ROOT_SOURCE_GRANT_ACTUAL_V1.md。


2026-11-29T22:48:54.711+08:00 Native 入口V3加入计划、清单与六路上限绑定，匹配1例、拒绝10例。Root25渲染器具名上界107135/107520，R2条件余量168379。正式Native启动0次、余1次。见G2_NATIVE_ENTRY_MANIFEST_LAYOUT_AND_ROOT25_WIDTH_ACTUAL_V1.md。


2026-11-29T22:58:22.600+08:00 Native Root挂起创建夹具实测15柄白名单、真终态及6路封存，原子Job实际成员1→0，工作／收尾169／120。正式Native启动0次、余1次。见G2_NATIVE_ROOT_BIRTH_CUSTODY_ACTUAL_V1.md。


2026-11-29T23:05:16.303+08:00 持久消费合成实测：文件与目录同步、同柄读回在单次创建之前；新进程重开完整及空标记均Win32 80、0启动。正式Native 0次、余1次。见G2_NATIVE_ENTRY_CONSUME_BEFORE_BIRTH_ACTUAL_V1.md。


2026-11-29T23:18:19.638+08:00 Native入口V4连接受保护持久消费、出生检查、停止保管、六流封存及双回证合入。严格编译与工作区拒绝实测通过，R2条件余114107。正式Native启动0次、余1次。见G2_NATIVE_ENTRY_DISPATCH_SOURCE_ACTUAL_V1.md。


2026-11-29T23:25:17.138+08:00 Native V4入口非阻塞消息8组通过，拒绝组0正文读取，空管道实测13.012718秒，双路EOF与同原柄终态齐备。R2条件余110011，正式Native 0次、余1次。见G2_NATIVE_ENTRY_V4_MESSAGE_TRANSPORT_ACTUAL_V1.md。


2026-11-29T23:33:36.263+08:00 冻结V4加载观测：原EXE及8 DLL，7 DLL与Origin15同物，kernel.appcore与早期G4同物但当次未归属；条件缺22502字节。正式Native 0次、余1次。见G2_NATIVE_ENTRY_V4_LOAD_CENSUS_ACTUAL_V1.md。


2026-11-29T23:40:44.609+08:00 V4 /O1同源缩减24576字节，8 DLL和原拒绝保持，计最短独立计划后条件缺292字节。14132同原柄、提升主令牌、在Job外；保护执行未开。正式Native 0次、余1次。见G2_NATIVE_ENTRY_V4_SIZE_REPRICE_AND_HOST_ACTUAL_V1.md。


2026-11-29T23:46:48.363+08:00 V5发布同源分离自检，实物少6144，8 DLL和原拒绝相符，紧凑计划及EOF条件上界2527，合计余5691。正式Native 0次、余1次。见G2_NATIVE_ENTRY_V5_RELEASE_AND_R2_PLAN_BOUND_ACTUAL_V1.md。


2026-11-29T23:53:40.038+08:00 V5挂起出生绑定单发夹具正反两组，已写未关闭拒绝恢复，关写端后一次恢复，原终态与双路EOF，外部读144/151。正式Native 0次、余1次。见G2_NATIVE_ENTRY_V5_PREBOUND_TRANSPORT_ACTUAL_V1.md。


2026-11-30T00:42:13.121+08:00 V5回报宽度夹具两段2551字节，按源码回报上限与双路EOF条件收费4216字节，条件余1475，其他失败成本待证。正式Native 0次、余1次。见G2_NATIVE_ENTRY_V5_AUTHORED_OUTPUT_BOUND_ACTUAL_V1.md。


2026-11-30T00:46:29.390+08:00 V6入口在计划读取前绑定120秒截止，31秒合成对照旧拒绝新接受，超过120秒拒绝。正式Native 0次、余1次。见G2_ENTRY_BOOTSTRAP_DEADLINE_ACTUAL_V1.md。


2026-11-30T00:51:26.118+08:00 V6工作区加载8 DLL与V5同物，原终态与双路EOF通过；输出字段宽度上界含双EOF为2564，条件余额3127。正式Native 0次、余1次。见G2_NATIVE_ENTRY_V6_LOAD_AND_OUTPUT_BOUND_ACTUAL_V1.md。


2026-11-30T01:00:16.763+08:00 Entry6、Root25和S29已CREATE_NEW保护发布，普通账户同物全文/DACL独立读回，3次写打开拒绝。正式Native 0次、余1次。见G2_ENTRY6_ROOT25_S29_PROTECTED_PUBLICATION_ACTUAL_V1.md。


2026-11-30T01:07:09.072+08:00 保护Entry6实际预检两次，原进程提升且继承Job，均拒绝于计划读取前；派发原因ENTRY_EXPECTED_HOST_AUTHORITY。正式Native 0次、余1次。见G2_ENTRY6_PROTECTED_HOST_GATE_ACTUAL_V1.md。


2026-11-30T01:11:40.543+08:00 九对象来源含kernel.appcore同物映射和异物拒绝，原柄终态0，增量正文132513字节、工作/收尾19/5。正式Native 0次、余1次。见G2_SHARED_SOURCE_NINE_PROVIDER_ACTUAL_V1.md。


2026-11-30T01:15:19.626+08:00 提升且Job内的保护Entry6实际加载8 DLL与V6工作区同物，原进程宿主门拒绝、双路EOF；观察器原柄终态0。正式Native 0次、余1次。见G2_PROTECTED_ENTRY6_LOAD_CENSUS_ACTUAL_V1.md。


2026-11-30T01:30:26.848+08:00 V6摘要无法区分两组调用，Entry8保留逐条trace并预留容量，Root26/S30链严格编译；千行条件R2上界缺157039。正式Native 0次、余1次。见G2_ENTRY_TRACE_RETENTION_AND_REBIND_ACTUAL_V1.md。


2026-11-30T01:35:40.333+08:00 Entry8千行记录及四角色具名正常来源上界条件合账余134885；P/H历史具名失败分支仍超候选，实际超额UNKNOWN。正式Native 0次、余1次。见G2_ENTRY8_NAMED_NORMAL_TRACE_R2_ACTUAL_V1.md。


2026-11-30T01:39:31.121+08:00 P13 W_s回溯八帧源码映射，条件C请求614400；联名正常上界替换后条件缺478593，实际超额UNKNOWN。正式Native 0次、余1次。见G2_P13_W_TRACEBACK_SOURCE_R2_ACTUAL_V1.md。


2026-11-30T01:42:48.694+08:00 更正V123/V124：已准备来源视图的W回溯581632正文由内存提供，保留编码32768；具名条件联合余103039，完整故障待证。正式Native 0次、余1次。见G2_P13_W_CACHED_TRACEBACK_R2_CORRECTION_ACTUAL_V1.md。


2026-11-30T01:51:08.869+08:00 P13保护源真实无Policy拒绝一次，205次读取请求1638423字节；策略/批准UNREAD，Native构造和Job0。正式Native 0次、余1次。见G2_P13_ORIGINAL_REJECT_NATIVE_ACTUAL_V1.md。


2026-11-30T01:55:37.592+08:00 P13原文已缓存而视图未准备的同进程C回溯同字节1702，Python层正文319488→0，原生编码仍待计。正式Native 0次、余1次。见G2_P13_PREPARED_RAW_BEFORE_VIEW_ACTUAL_V1.md。


2026-11-30T02:03:18.089+08:00 P13缓存源码、视图未准备的C渲染实际原生编码5×4096，正文0；首次V1终态UNKNOWN，V2原柄退出0。正式Native 0次、余1次。见G2_P13_PREVIEW_NATIVE_RECONCILE_ACTUAL_V1.md。


## V129 - Entry8 / Root26 / S30 protected publication

PASS: three CREATE_NEW protected objects and independent ordinary readback; three ordinary write opens denied with Win32 5. Publisher was inside a Job. Formal custody, B-H and R1-R8 remain open; formal Native starts 0, quota 1. See G2_ENTRY8_ROOT26_S30_PROTECTED_PUBLICATION_ACTUAL_V1.md.


## V130 - Current console read-only prebind

PID 14132: recorded original creation FILETIME, PowerShell image, elevated primary token and no Job at observation time. This does not establish the executable handoff or full formal admission. Native starts 0; quota 1.


## V131 - P13 named W child control flow

Static original-path evidence links child_role to successful admit and READY source view, under intact globals; previous conditional 103039-byte room is unchanged. V1 audit assertion and V2 malformed JSON retained; V3 audit and V2 JSON pass. Full failure budget remains open; Native starts 0, quota 1.


## V132 - Protected Entry8 actual load census

One inherited-Job diagnostic observed nine actual DLLs; all matched the previously qualified nine-provider fixture by path, identity, length and SHA. Apphelp appears here and was absent from the one earlier Entry6 observation; prior conditional charges are retained. Formal same-attempt custody and budgets remain open; Native starts 0, quota 1.


## V133 - Ten-provider mask and fixture attempt

Entry8 and role catalog differ by appcore/bcrypt; union ten makes old 10-bit packing invalid. Candidate strict build passed; first component holder exited 2 with broken receipt, Root exit 2 and S original terminal UNKNOWN. No auto retry; no formal Native starts; quota 1. Full custody and R1-R8 remain open.


## V134 - Ten-provider independent chain fixture

Separate fixture passed normal handoff, mismatched section and wrong parent birth cases. Holder retained ten provider sources; appcore was not naturally loaded in either receiver. Previous V2 S terminal stays UNKNOWN. Full formal source custody and R1-R8 remain open; Native starts 0, quota 1.


## V135 - Current-source Root26/S30 ten-provider fixture

Source-derived diagnostic modes passed three handoff cases; holder read requests 12687580 and peak 42. Appcore was pinned but not naturally loaded. Protected production sources and formal dispatch remained unchanged; full custody and R1-R8 remain open, Native quota 1.


## V136 - Entry8-derived ten-provider receiver fixture

A source-derived diagnostic receiver matched its own mapped source and rejected a wrong section. Appcore and bcrypt were pinned but not naturally loaded. Holder original terminal and both EOFs are recorded; actual formal entry and full source lifetime remain unqualified. Native starts 0, quota 1.


## V137 - Single Entry/Root/S source fixture

Ten-provider diagnostic chain passed normal and wrong Entry backing cases, with nested original process lifetimes and two EOF receipts. Holder source requests 12936925, peak 47. Actual protected formal custody, failure paths and R1-R8 remain unqualified; formal Native starts 0, quota 1.


## V138 - Five Entry/Root/S handoff cases

Normal transfer plus Entry, Root and S wrong backing and wrong parent birth all passed in one diagnostic fixture; all ten receipt EOFs observed. Source requests unchanged versus two-case fixture, work calls +91. Formal custody and full R1-R8 remain open, Native starts 0, quota 1.


## V139 - Current Entry8/Root26/S30 data draft

V15 data draft and V8 plan rebind current published roles, add appcore and correct two stale S22 nested digests. Entry original identity and technical approvals remain pending; old V14 and V7 retained. Formal Native starts 0, quota 1.


## V140 - Formal Root provider candidate

Root26-derived candidate accepts ten provider pairs and matches loaded image backing. Correct, wrong-self and wrong-provider metadata component cases passed; formal path stops before S forwarding. Whole storage and partial-grant failure custody remain open. Native starts 0, quota 1.


## V141 - Root provider ownership and named storage

Successor registers a fully parsed 20-handle vector before rights checks and adds 488 measured named bytes to the storage expression. Correct, self-section, metadata and alias component cases passed; malformed early terminal proof, full memory and S forwarding remain open. Native starts 0, quota 1.


## V142 - Root/S provider forwarding candidates

Separate Root forward and S receive components passed fixed cases; a bound Root build references the actual workspace S candidate SHA. Formal stop gates remain, protected S31 absent, actual --run and whole budget unqualified. Native starts 0, quota 1.


## V143 - S formal provider wrapper component

Diagnostic clone hashes its own image then calls the unchanged S provider wrapper; positive and wrong metadata cases passed. Formal --run, protected ACL, issuer authority and full resource proof remain open. Native starts 0, quota 1.


## V144 - Root forward / S wrapper chain fixture

Independent diagnostic chain passed normal, wrong S self section and wrong parent birth cases. Earlier diagnostic version had a 25-versus-27 argument guard; its S terminals and EOFs are known and preserved. Formal protected chain and budget remain unqualified; Native starts 0, quota 1.


## V145 - Entry provider-vector candidate

Entry candidate adds twenty provider grants to Root birth and retains a false issuer gate. Diagnostic receive/forward cases and original selftests passed. Named storage delta 652 bytes; total memory and actual protected issuer remain unqualified. Native starts 0, quota 1.


## V146 - Synthetic 35-handle Root birth

One fixture Job and stand-in passed 35-handle inheritance, alias and preclose gates; holder peak 67, source requests 210993, originals released. This is not formal Native; V8/V15 lack entry_limits, formal peak remains unknown. Native starts 0, quota 1.


## V147 - Entry provider move candidate

Separate 35-handle fixture passed with peak 47 versus 67; work +20 and tail -20 compared to old fixture. One partial-vector failure stopped after ten moves and released known handles. Actual issuer and full budgets remain unqualified; Native starts 0, quota 1.


## V148 - Provider move budget failure fixture

After ten complete moves, selected-call budget stopped the next operation; original and duplicated handles remained tracked, known handles reached zero and uncertainty remained. No child or Job. Formal issuer and full R1-R8 remain open; Native starts 0, quota 1.


## V149 - Conditional S catalog reuse candidate

A fixed same-process fixture hashed ten guarded system files then reused verified metadata with zero further source-body requests; 62560 metadata buffer requests and 100 selected work calls were recorded. Actual issuer remains unqualified, S/Root/Entry candidates bound and unexecuted formally; Native starts 0, quota 1.


## V150 - Cross-process Root/S catalog reuse fixture

Independent holder retained ten source files while Root forwarded and S checked ten catalog references with zero added source-body requests by an internal condition. Synthetic issuer flag, not formal authority. Holder/S/receipt named subtotal 12993808 bytes; other costs excluded. Native starts 0, quota 1.


## V151 - Conditional provider-transfer source accounting

Ten guarded bodies total 12141786 requested bytes / 109 calls. Under explicitly conditional one-read migration and one read per candidate image, 32 MiB room 84095; duplicate-reading comparison exceeds by 12038747. Actual issuer, full cost and failures unqualified; Native starts 0, quota 1.


## V152 - Entry issuer process identity candidate

Read-only component checked the live elevated no-Job console and rejected wrong birth time; this is only a test target. Issuer loaded backing and custody remain UNKNOWN; named memory delta 152 and synthetic output bounds recorded. Formal Native starts 0, quota 1.


## V153 - Source keeper candidate and conditional cost

Workspace keeper component matched self backing and held ten source guards, but cannot issue Entry and its authority is unqualified. A 176128-byte release candidate implies two unreserved body reads of 352258 bytes; conditional old-account gap 271235 if no offset. Formal Native starts 0, quota 1.


## V154 - Dynamic keeper and physical runtime cost

Workspace dynamic release 32768 bytes; debug load census observed a system VCRUNTIME equal in bytes but distinct in volume/file ID from Python runtime copy. Under stated baseline and one-read assumptions the additional source yields conditional gap 109060 bytes. Actual formal overrun UNKNOWN; Native starts 0, quota 1.


## V155 - Process-local DLL search observation

One inherited-Job observer set/read/restored its DLL directory; child loaded the same protected Python VCRUNTIME object, with original process terminals and EOF. Runtime directory remained unchanged. S ten-provider catalog omits this object; eleven-provider transfer and full cost remain open. Formal Native starts 0, quota 1.


## V156 - Eleven-provider source candidates

Candidate chain adds protected Python VCRUNTIME; fixed same-process and cross-process reuse and 37-handle synthetic Job cases passed. Named conditional source room 14461 bytes excludes other costs. Issuer and full B-H/R1-R8 remain unqualified; formal Native starts 0, quota 1.


## V157 - Keeper VCRUNTIME backing and search reset

Default runtime backing rejected; selected protected runtime matched, and parent and child search settings were restored. Component only; source issuer and full costs remain unqualified. Conditional source room 10365; Native starts 0, quota 1.


## V158 - Keeper to Entry eleven-source component

Separate good and wrong-section fixtures passed with source guards held through Entry original terminal. Entry child streams were not captured; release excludes component launch. Issuer and full costs remain open; formal Native starts 0, quota 1.


## V159 - Keeper to Entry diagnostic streams

Two independent component fixtures captured Entry stdout and stderr, each zero bytes with EOF after original terminal; wrong section exited 3. Same-ID reopen follows guard close and ordinary workspace has no same-account exclusion proof. Full formal issuer and budget remain open; Native starts 0, quota 1.


## V160 - Inherited issuer query-handle identity diagnostic

One live no-Job elevated console passed actual inherited-handle identity checks; weak rights and wrong birth were rejected. Launcher opened the test handles, and issuer backing, custody and authority remain unproved. Formal Native starts 0, quota 1.


## V161 - Entry issuer parent guard candidate

Actual parent accepted, other PID and future birth rejected by ordinary fixture; release diagnostic gate rejected. Parent selection can be spoofed by a permitted creator, so issuer authority remains unproved. Native starts 0, quota 1.


## V162 - Entry issuer parent witness and trace mapping

Actual component parent fields matched original process observations; opcode 150 mapped in serialized trace. Named witness grew 40 bytes and selected output stress grew 227 bytes; all-path budgets and issuer authority remain open. Native starts 0, quota 1.


## V163 - Joint issuer and provider diagnostic handoff

Live Keeper identity and eleven source grants were checked by the same Entry diagnostic process; a mismatched image section was rejected. The release rejects diagnostic mode and formal plan transport/issuer authority remain open. Native starts 0, quota 1.


## V164 - Joint synthetic plan, issuer and provider handoff

A one-write birth-bound message frame was delivered before Entry resume; the wrong digest was rejected. Entry charged a 4096-byte pipe read request. Twenty-five rejected-case inherited grants were not individually adopted before terminal. Formal authority, protected plan and full budgets remain open; Native starts 0, quota 1.


## V165 - Entry early inherited-grant custody

An exact 23-handle synthetic formal-shape vector was tracked and closed; a valid 25-handle provider fixture passed at cap 25. Wrong-frame closes were recorded, aliased vector remained UNKNOWN. Minimum cleanup floor tested; shared clock and full failure budgets remain open. Native starts 0, quota 1.


## V166 - Entry selected-clock cleanup reserve

Separate actual 23-handle fixtures rejected a counted call and a direct tick at the floor and then closed 23 handles. Pre-capture exhaustion remains UNKNOWN. Full deadlines, source authority and role budgets remain open; Native starts 0, quota 1.


## V167 - Entry work and tail window

Injected work-cutoff fixtures stopped further work and closed 23 tracked handles; injected total-deadline expiry retained 23 unresolved slots. Pre-epoch time, blocking operations and full authority/budget remain open; Native starts 0, quota 1.


## V168 - Six-lane terminal lower bound and reserve gate

Six empty lanes each required 16 selected tail calls in an ordinary fixture. The named successful terminal path has a conditional L+110 lower bound; a conservative pre-dispatch L+118 gate was added. Full receipts, errors, authority and resource proofs remain open; Native starts 0, quota 1.


## V169 - V23 conditional R2 and manifest reconciliation

Replacing the one named Entry read leaves 4733 bytes under inherited assumptions. Additional frame, EOF and compact manifest increments can exceed that amount if all are unreserved; overlap and actual formal excess remain UNKNOWN. The old manifest lacks three required references. Native starts 0, quota 1.

V169 table header clarified: additions are unreserved in the old account; available margin remains in the calculation. Numbers unchanged.


## V170 - Entry frame and manifest overlap

The 4096-byte Entry frame request is already included through the V110-derived conditional chain; V169 no-overlap frame scenarios are withdrawn. A fixed unapproved manifest model fits Root 5000, and an isolated S profile shape fits its prior cap. Entry manifest attribution remains unresolved; actual formal excess UNKNOWN; Native starts 0, quota 1.


## V171 - Conditional Root/Entry manifest reallocation and duplicate image read

An isolated adjusted Root-work model leaves 1395 bytes after Entry manifest if all stated inputs and transfer assumptions hold. Keeper diagnostic and Root29 both hash Entry; a second unreserved V23 image read would exceed the prior conditional margin by 240004 bytes. Formal issuer, actual profile and complete budgets remain unproved; Native starts 0, quota 1.


## V172 - SEC_IMAGE and data-view source discrimination

Two ordinary data views returned the same failure status for same and different files. A separate SEC_IMAGE/data-view pair discriminated same object from a same-byte different File ID. Remote parent backing, qualified issuer and mapped-I/O/memory costs remain open; Native starts 0, quota 1.


## V173 - Actual parent image cross-process component

An ordinary Python parent self-bound its image and retained the original while two native children checked inherited metadata and data sections against a SEC_IMAGE view. Same object passed, same-byte different File ID was rejected; child selected source ReadFile requests were zero. Protected issuer, suspended ordering and mapped I/O/memory remain open; Native starts 0, quota 1.


## V174 - Entry Root S fixed-path reconciliation

Entry23/Root29/S33 had two fixed parent-path conflicts. Isolated S34, Root30 and Entry24 builds now bind consistent paths and hashes; eight component checks returned their expected terminal outcomes. Protected publication, issuer authority, duplicate Entry hashing and full budgets remain open; Native starts 0, quota 1.


## V175 - Entry24 SEC_IMAGE lifetime observation

An ordinary Python component mapped the actual Entry24 candidate: 1449984 image-region bytes, observed private-usage delta 1212416 and working-set delta 12288. Process I/O counters were unchanged during the observed mapping interval and do not prove absence of paging I/O. Root R3/R5 and formal issuer remain unqualified; Native starts 0, quota 1.


## V176 - Parent source transfer helper component

Seven ordinary diagnostic cases covered same/different backing, issuer and memory denial, extent denial, production ACL denial and alias UNKNOWN. The revised helper retains verified handles before parameter refusal; actual issuer, protected ACL positive, mapping cost and formal integration remain open. Native starts 0, quota 1.


## V177 - Issuer single-read PE extent extraction

A fixed-x64 PE header extent was extracted during the existing full hash without extra body read requests; bad digest, invalid header and small cap were rejected. The helper was exercised in the Keeper diagnostic chain. Qualified issuer, mapped memory/I-O and formal source transfer remain open; Native starts 0, quota 1.

## V178 - Root parent transfer report width audit

Static audit found six transfer operation summaries missing from Root30 and a conditional 307-byte report-width proof gap under the prior 704-row model. NTSTATUS zero requires operation-aware interpretation. Formal issuer and joint resources remain unproved; Native starts 0, quota 1.

## V179 - Conditional parent transfer width refinement

An explicitly mapped six-name candidate yields 107519 of 107520 bytes under the inherited 704-row and 32-slot model and strict one-call assumptions. One byte remains, so actual integration and full budget qualification stay open. Native starts 0, quota 1.

## V180 - Root parent operation report fixture

An isolated Root30 renderer adapter compiled and passed six named operation rows, NTSTATUS-shaped output, and two synthetic stress cases. Conditional generic width remains above the reservation; real source custody, resources and formal entry gates remain unproved. Native starts 0, quota 1.

## V181 - Root inherited vector component

A 39-slot synthetic shape validator passed nine cases and all 741 numeric alias pairs. Live authority, rights, ownership, integration and joint resource costs remain open. Native starts 0, quota 1.

## V182 - Root pending custody fixture and held-slot correction

A 39-event live component passed positive capture and retained UNKNOWN on alias and flag failures. A renderer fixture measured 1001 added bytes for seven maximum-width held slots; the 32-slot V179 bound is inapplicable to 39-slot early capture. Native starts 0, quota 1.

## V183 - Root pending close reserve component

Tight-clock fixtures exposed unguarded work and tail exhaustion. Diagnostic work and tail start-call guards each preserved 39 explicit closes in their respective case; direct tail ticks and complete custody remain unproved. Native starts 0, quota 1.

## V184 - Root direct tail clock reserve component

A six-read counterexample exhausted closure headroom. A diagnostic in-flight call guard passed work, tail, direct-tick and one-spare-read synthetic comparisons with all 39 closes; reentrancy, real handle types and complete budgets remain open. Native starts 0, quota 1.

## V185 - Root pending integration diagnostic

A Root30-derived isolated candidate registered 39 synthetic inherited handles and reused the original parent and job claim sites without duplicate hold. Formal continuation remains explicitly closed; source authority, resource tightening and other claim sites remain open. Native starts 0, quota 1.

## V186 - Root configuration close-reserve transaction

Seven synthetic event-handle cases exercised accepted configuration, exact closure boundary and rollback for insufficient clock, tail, native, handle and invalid write quotas. All 39 component handles closed per case; full Root authority and budgets remain open. Native starts 0, quota 1.

## V187 - Root preheld provider acceptance component

An isolated Root derivative accepted 11 real metadata/section pairs through 22 preheld slots; wrong rights, wrong object and post-capture positional mismatch were rejected with original process terminals. Issuer authority and all-role costs remain open. Native starts 0, quota 1.

## V188 - Root preheld raw grant component

Four empty raw lanes were attached through eight preheld slots in an isolated fixture; wrong access, identity and post-capture binding were rejected. All 39 child slots recorded close returns, with binding mismatch remaining UNKNOWN. Formal Native starts 0, quota 1.

## V189 - Root combined custody component

One isolated child combined preheld configuration, 11 provider pairs, four empty raw lanes and parent image mapping. Matching and wrong-backing cases reached original terminal; 41 slots recorded close returns. Formal issuer, protected ACL and joint resources remain unproved. Native starts 0, quota 1.

## V190 - Root combined report and native backing status

Combined fixture reports exposed missing nonzero NTSTATUS operation rows. A diagnostic added explicit backing-return records and passed same/different source comparisons; full report capacity and all-role evidence remain unproved. Native starts 0, quota 1.

## V191 - Current Root report conditional width bounds

The current renderer was exercised with 18 synthetic status rows and varying trace/slot widths. A 131072-byte candidate covers the 704-row/160-slot conditional bound only; allocation, higher row counts and complete budgets remain open. Native starts 0, quota 1.

## V192 - Entry parent source birth and wiring

A synthetic 39-handle Job birth passed parent-source identity, alias and close-before-resume checks; an unpublished Entry candidate compiled and passed selftests with its successor binding gate closed. Actual issuer, production Root and all-role resources remain open. Native starts 0, quota 1.

## V193 - Entry Root S parent-source binding rebuild

An unpublished S35/Root31/Entry25 triplet passed path/hash and component checks with formal gates closed. Root grows 9728 bytes, exceeding prior conditional source headroom unless separately covered. Native starts 0, quota 1.

## V194 - Root size optimization and Entry rebind

Root31 compiled at O1 is 239104 bytes; report samples matched O2 and Entry was rebound to its new digest. Conditional source headroom improves, while report capacity and formal authority remain unproved. Native starts 0, quota 1.

## V195 - Root kind width and joint read frontier

Current Root include closure shows 33-byte maximum literal kinds; the 704-row/160-slot conditional report bound is 125540 bytes. A 125952-byte aligned candidate leaves 2685 source bytes under one-read assumptions; full paths and budget remain open. Native starts 0, quota 1.

## V196 - Root image capture failure bound

A synthetic long-image profile exceeded the original report buffer. An isolated early width-check successor retained the complete UTF-16 buffer and passed six encoding cases; 704-row conditional bound is 130916 bytes. Actual reachability, trace cap and full budgets remain open. Native starts 0, quota 1.

## V197 - Root pre-report trace reserve component

A diagnostic 704-trace/18-backing guard preserved close slots in synthetic cases and recorded bounded refusal data. Conditional report bound equals 131072 bytes; full refusal detail, production budget and termination paths remain open. Native starts 0, quota 1.

## V198 - S O1 and Root trace Entry rebind

S O1 reduced the file by 38912 bytes; Root trace and Entry candidates were rebound and component checks passed. Conditional one-read source headroom improves while issuer, report reservation and full 2 MiB/R1-R8 remain open. Native starts 0, quota 1.

## V199 - Root Keeper receipt cap and contract

Unpublished Root and active Keeper path share 131072-byte cap; exact read and over-limit refusal passed. An Entry candidate validates Root trace and backing fields in 24 synthetic cases; protected receipt join and complete budgets remain open. Native starts 0, quota 1.

## V200 - Keeper trace and inner join component

An isolated component combined new Root trace validation with existing Root/S parsing and inner raw join: two synthetic positives and 25 negatives passed, with zero historical body reads. Protected claimed receipt join and full budgets remain open. Native starts 0, quota 1.

## V201 - Protected historical receipt negative control

A normal-token component read and hash-verified the preserved BA-owned protected Root receipt and rejected it under the newer required fields. Existing historical meaning is unchanged; a protected positive join remains open. Native starts 0, quota 1.


## V202 — P13 input-domain reconciliation

CC01 retains 128000 bytes. The old 12000-byte projection and V2 6152-byte bound are scoped to their drafts; V13 draft bytes total 6060, while final dynamic inputs remain pending. P13 and old ZIP models remain distinct. Same-context hex-only arithmetic gives +232000 bytes from 12000 to 128000; whole-run feasibility and overflow remain UNKNOWN. Formal Native starts 0, remaining 1. See G2_P13_INPUT_DOMAIN_AND_BUDGET_RECONCILE_V1.md.


## V203 — parent-source current gate and budget reconciliation

The current Root parent-source helper checks identity, ACL and matching mappings but does not itself hash the body; independently qualified issuer custody remains required. V171 concerns an older two-read path and is not a current unconditional charge. Current issuer and parent-source qualification flags remain zero-initialized and unassigned in the checked candidate sources. Full protected receipt join and R1-R8 remain unqualified. Formal Native starts 0, remaining 1. See G2_PARENT_SOURCE_CURRENT_GATE_AND_BUDGET_RECONCILE_V1.md.


## V204 — Keeper role lineage counterexample

The previous positive synthetic join assigned PID 102 and creation 103 to both Root-reported S and S-reported child, and omitted S self identity. The parser accepted both reports. Its positive evidence covers parsing and four-lane join only; protected full join was not exercised. Cross-report process identity validation and meaningful positive/negative fixtures are required. Formal Native starts 0, quota 1. See G2_KEEPER_ROLE_LINEAGE_COUNTEREXAMPLE_V1.md.


## V205 — Keeper role lineage repair candidate

Unpublished isolated candidate compares Root-observed S with S self PID and birth, and checks distinct P identity and necessary temporal ordering. The old synthetic counterexample was rejected; one positive, ten negative and a corrected full synthetic report-pair join passed. New release entry 247808 bytes, SHA b38dcbff7bfd1fb441520c59eaebbeee429034fb2578881222d971eb308138fb; old-candidate conditional read room falls by 1024 to 31869 bytes. Real protected join and full budget remain unproved. Formal Native starts 0, quota 1. See G2_KEEPER_ROLE_LINEAGE_REPAIR_ACTUAL_V1.md.


## V206 — protected historical lineage compatibility

Two existing protected V15 Root/S receipts were read on retained originals with protected ACL and EOF checks. Root-observed S identity matches S self PID and creation; the historical no-P S report is correctly rejected for full lineage. Source requests 74639 bytes, metadata requests 12608 bytes, work 32 and tail 4 calls. Full protected new-contract join remains unproved. Formal Native starts 0, quota 1. See G2_KEEPER_LINEAGE_PROTECTED_HISTORY_ACTUAL_V1.md.


## V207 — synthetic claimed-receipt actual file I/O

The V205 claimed-receipt path joined synthetic Root and S files with actual identity, full reads, EOF, digests and readback claims. Four ACL checks were explicitly test stubs; role and sealed states were synthetic. Wrong attempt and wrong Root SHA were rejected with handle cleanup. Actual positive source requests 148179, writes 148175, metadata requests 15712, work 120 calls; separate preparation and wrapper costs remain outside this subtotal. Full protected join remains unproved. Formal Native starts 0, quota 1. See G2_KEEPER_CLAIMED_IO_COMPONENT_ACTUAL_V1.md.


## V208 — current Entry with diagnostic Keeper handoff

Current V205 diagnostic Entry received eleven-provider Keeper source handoff and a synthetic child-birth frame; correct frame passed, wrong frame was rejected. In both cases all 25 pending handles were recorded closed and original process terminal and both stream EOFs observed. The ordinary diagnostic Keeper is not a qualified issuer and the frame is not a protected formal plan. Formal Native starts 0, quota 1. See G2_KEEPER_LINEAGE_ISSUER_HANDOFF_ACTUAL_V1.md.


## V209 — Keeper lineage width boundaries

Current identity checker accepted synthetic Root 131072 bytes and S 262143 bytes; S before_own_report object 65535 bytes passed and 65536 rejected by DOC_CAP. Actual producer reachable object width remains unproved and timing is sample-only. Formal Native starts 0, quota 1. See G2_KEEPER_LINEAGE_WIDTH_COMPONENT_ACTUAL_V1.md.


## V210 — S35 before-report width bound

The actual S35 encoder produced an 8060-byte maximal-width named before_own_report object; allowing a generic 20-digit native context value gives 8073 bytes, within DOC_CAP under the stated source, finite JSON and locale conditions. Path-error objects and token count are separately bounded. Whole report and formal resource envelopes remain unproved. Formal Native starts 0, quota 1. See G2_S_BEFORE_REPORT_WIDTH_BOUND_ACTUAL_V1.md.


## V211 — Root R6 reservation boundary

The current Root configuration function rejected 116736 and 140287 bytes and accepted 140288 at V13 stdout/stderr caps 0/8192 with isolated fixture parameters. If V8 Root row is a write allocation and all other V8 rows stay fixed including the unproved outer allowance, the replacement adds 23552 and yields a 4925-byte conditional allocation proof gap. Actual runtime overflow remains UNKNOWN. Formal Native starts 0, quota 1. See G2_ROOT_R6_ALLOCATION_BOUNDARY_ACTUAL_V1.md.


## V212 — native Entry R6 reservation boundary

Current Entry allocation guard at 600 work plus 400 tail rejects 114010 and 161831, accepts 161832. The old 114010 entry row described a different C# authority. Under the stated old-row and outer-allowance assumptions, replacing both Root and Entry local floors yields a 52747-byte conditional allocation gap, not an observed runtime overflow. Formal Native starts 0, quota 1. See G2_ENTRY_R6_ALLOCATION_BOUNDARY_ACTUAL_V1.md.


## V213 — S35 report profile and deferred claim

The S35 original encoder produced 221838 producer and 221832 deferred bytes in a named maximal-width synthetic state; plus inherited 64-byte slack the deferred report and 286-byte claim produce a 260-byte S conditional allocation gap under the old profile. Combining that named conditional replacement with V212 yields a 53007-byte allocation-proof gap. Universal reachability and actual overflow remain UNKNOWN. Formal Native starts 0, quota 1. See G2_S35_FIXED_PROFILE_REPORT_COMPONENT_ACTUAL_V1.md.


## V214 — P13 reader and tail named composition

The first fixture injected inconsistent CLEANUP_CONFIRMED=true despite reader emergency and is retained without success inference. Corrected P13 fixture returned 1 with local receipt false and full refused chunk retained; the separate broad-cap Receipt fsync/close sample retained 398459 bytes of original stderr and 264400-byte ownership. Even optimistic named-sample substitutions leave 4999 bytes of conditional V213 gap; those samples are not full failure bounds. Formal Native starts 0, quota 1. See G2_P13_READER_TAIL_OVERLAP_ACTUAL_V1.md.


## V215 — Root paired-handle reservation candidate

The original guarded fixture reached 66 recorded handles from cap 64 after CreatePipe. A new unpublished Root candidate checks room for two before pipe and process creation; four real-pipe fixture boundaries pass, including synthetic pending slots. Root and Entry were rebuilt with matching Root SHA; process-creation guard and all other handle sources remain unproved. Formal Native starts 0, quota 1. See G2_ROOT_PAIRED_HANDLE_GUARD_ACTUAL_V1.md.


## V216 — Root paired process-creation guard

With 63 tracked handles the candidate guard rejected before CreateProcessW. With 62 it admitted one suspended synthetic child, observed its original process terminal and exit 0, and closed all 64 tracked handles. The full root_start_S and formal S/Job paths were not executed. Formal Native starts 0, quota 1. See G2_ROOT_PAIRED_PROCESS_GUARD_ACTUAL_V1.md.


## V217 — Root file-handle reservation candidate

The prior candidate opened a protected file at 64 tracked handles and then recorded 65 plus UNKNOWN. The new unpublished candidate reserves one slot before CreateFileW, records a pre-snapshot refusal, and preserves tail reads when prior UNKNOWN exists and room remains. Four synthetic boundary cases passed; Root and Entry were rebuilt and rebound. Other handle sources and full R3 remain unproved. Formal Native starts 0, quota 1. See G2_ROOT_FILE_HANDLE_GUARD_ACTUAL_V1.md.


## V218 — Root handle API reservation candidate

Fifteen named handle-API capacity fixtures passed and a separate actual provider-forward fixture refused its 22nd duplicate before issuance with 21 outputs retained then closed. The new Root/Entry pair is unpublished and complete inherited-object, failed-return, R3 and source proof remain open. Formal Native starts 0, quota 1. See G2_ROOT_HANDLE_API_GUARD_ACTUAL_V1.md.


## V219 — Root provider batch reservation

The unpublished candidate includes unregistered slots in the 22-handle provider batch precheck. An exact-fit fixture forwarded 22; an insufficient fixture refused before any duplicate. Against the prior named fixture it avoids 21 duplicates, 21 inheritance checks and 21 closes on that branch; formal full-path savings remain unproved. Root and Entry were rebuilt and rebound. Formal Native starts 0, quota 1. See G2_ROOT_PROVIDER_BATCH_GUARD_ACTUAL_V1.md.


## V220 — Root pending-provider handoff

In two independent ordinary-account components, 39 actual inherited handles were registered; the correct 11-pair metadata vector was accepted and 22 handles forwarded, while swapped provider metadata was refused. The positive child recorded 215 work/61 tail calls and 61 peak tracked handles. Issuer authority, full source hashes, protected formal plan and production gates remain unqualified. Formal Native starts 0, quota 1. See G2_ROOT_PENDING_PROVIDER_HANDOFF_ACTUAL_V1.md.


## V221 — source guard same-handle hash and handoff

Eleven original guards were hashed completely with EOF, retained through one 39-handle inherited receiver, and rechecked by the same handle after terminal; all hashes and identities matched. Parent source requests total 12266331 bytes in 111 calls; receiver source requests 0, work 215/tail 61. The ordinary component does not qualify the formal issuer or all runtime costs. Formal Native starts 0, quota 1. See G2_ROOT_PROVIDER_SAME_HANDLE_HASH_ACTUAL_V1.md.


## V222 — Root provider move component

Four ordinary-account components covered 22 sequential provider-handle moves and failure boundaries. Peak tracked handles 44; good move work 66 calls. Root and Entry are unpublished and formal qualification and budgets remain open. Formal Native starts 0, quota 1. See G2_ROOT_PROVIDER_MOVE_GUARD_ACTUAL_V1.md.


## V223 - Root provider move trace reachability

The release entry remains behind qualification gates. Under the named 43-live, four-cleanup-slot state, 22 successful moves require pre-move trace T <= 591 and 66 work calls; all other gates and full-path cost remain open. Formal Native starts 0, quota 1. See G2_ROOT_PROVIDER_MOVE_TRACE_REACHABILITY_V1.md.


## V224 - Root provider move trace component

Two actual-handle components with injected trace counts 591 and 592 respectively moved all 22 or refused the final attribute query; all 43 or 44 known handles were closed. Formal reachability and full budgets remain open. Formal Native starts 0, quota 1. See G2_ROOT_PROVIDER_MOVE_TRACE_BOUNDARY_ACTUAL_V1.md.


## V225 - Root conditional formal handle floor

Current unchanged successful wiring requires at least 53 pre-move handles, implying T <= 581 for the named trace condition. Two components injected 10 additional event handles and trace counts 581 or 582; cleanup returned. Actual formal resource costs and issuer qualification remain open. Root uses the v2 source grant, which retains the mapping. Formal Native starts 0, quota 1. See G2_ROOT_PROVIDER_FORMAL_HANDLE_FLOOR_ACTUAL_V1.md.


## V226 - Keeper release compile boundary

The existing diagnostic Keeper fails strict release compilation because the shared report references conditionally absent entry_lanes. An isolated storage-declaration fix compiles release and diagnostic; release rejects missing and diagnostic arguments. Formal issuer, dynamic plan, custody and complete resources remain unqualified. Formal Native starts 0, quota 1. See G2_KEEPER_RELEASE_COMPILE_FIX_ACTUAL_V1.md.


## V227 - Entry inherited grant early close

Actual event-handle control reproduced a confirmed early close incorrectly classified UNKNOWN. The unpublished Entry candidate records per-grant confirmed closes; 22 real provider grants moved and all 23 pending handles closed, while budget failures retain UNKNOWN as appropriate. Release grew 512 bytes; full budgets and issuer qualification remain open. Formal Native starts 0, quota 1. See G2_ENTRY_PENDING_EARLY_CLOSE_FIX_ACTUAL_V1.md.


## V228 - Keeper/Entry diagnostic rebind

A path mismatch caused the rebind fixture to reject; both observed processes terminated and Entry closed 25 inherited grants. Outer result is UNKNOWN because original-handle close return was not recorded. A path-corrected V2 was compiled only; no retry. Formal issuer and budgets remain open. Formal Native starts 0, quota 1. See G2_KEEPER_EARLY_CLOSE_REBIND_ACTUAL_V1.md.


## V229 - Entry pending close unknown injection

An actual event handle was closed and a false return was injected. Entry retained UNKNOWN, recorded no early close and issued no second close; this is a fault model, not a spontaneous Windows failure. V228 remains UNKNOWN and is not retried. Formal Native starts 0, quota 1. See G2_ENTRY_PENDING_CLOSE_UNKNOWN_ACTUAL_V1.md.


## V230 - Original 28/54 supervisor rebind

An independent project supervisor successor updates only the Driver SHA to the verified R51 bytes. Baseline is preserved and R56 continues to reference it. The candidate is not executed; full runtime and resource qualification remain open. Formal Native starts 0, quota 1; original 28/54 and R56 14/20 runs 0. See G2_R47_R51_SUPERVISOR_REBIND_ACTUAL_V1.md.


## V231 - R47 pre-read limits

The independent R51-bound supervisor candidate prechecks raw and encoded Witness capacity and rechecks deadline before reading. Five memory cases and three real pipe/witness cases pass; an in-flight read crossing deadline remains unconfirmed, and full runtime/resources remain open. Formal Native starts 0, quota 1; original 28/54 and R56 14/20 runs 0. See G2_R47_BOUNDED_READ_ACTUAL_V1.md.


## V232 - R56 ROOT manifest birth dependency

Direct ROOT argv commits the manifest digest before process birth, while protected entry and resource proofs bind the actual ROOT identity. Two synthetic identities yield distinct manifests. A qualified same-process loader or post-birth channel remains possible and unimplemented; actual custody and budgets remain open. Formal Native starts 0, quota 1; R56 and 28/54 runs 0. See R56_ROOT_MANIFEST_BIRTH_CAUSALITY_ACTUAL_V1.md.


## V233 - R56 ROOT resume and remote slots

The unpublished ROOT successor preserves four pending remote slots after an unconfirmed resume invocation. AST projections cover unissued, lost return, and return counts; a real ResumeThread on the current running thread returned previous count zero. Actual H/ROOT custody and complete budgets remain open. Formal Native starts 0, quota 1; R56 and 28/54 runs 0. See R56_ROOT_RESUME_UNKNOWN_ACTUAL_V1.md.


## V234 - R56 ROOT postbirth digest candidate and retained fixture

The unpublished ROOT candidate receives a readonly fixed digest and binds an independently reopened no-write-sharing guard. Real reader, guard (ACL stub), and two share-object components passed. A separate postbirth fixture stopped with Win32 32; child exit 1 is independently observed while parent remains live retaining the original, streams not fully sealed. UNKNOWN, no retry. Formal Native starts 0, quota 1. See R56_ROOT_MANIFEST_BOOTSTRAP_ACTUAL_V1.md.


## V235 - R56 retained fixture and independent-reader draft

Original parent remains live and original child terminated 1. Two candidate pipes report raw closing state; one contains 374 bytes preserved by non-consuming peek. Earlier wait lacked SYNCHRONIZE and was corrected by a separate query. New independent-read-object V2 is static only; no retry. Formal Native starts 0, quota 1. See R56_ROOT_POSTBIRTH_RETAINED_AND_DRAFT_V2.md.


## V236 - Retained postbirth fixture disposition

After preserving both candidate pipe objects and exact child terminal, the authenticated synthetic parent alone was stopped once; outer original process terminal and both EOFs were confirmed. Child original-handle close and pipe role attribution remain UNKNOWN; no retry. V234 live journal appended and its exact prior prefix was snapshotted. Formal Native starts 0, quota 1. See R56_POSTBIRTH_CUSTODY_DISPOSITION_ACTUAL_V1.md.


## V237 - R56 combined ROOT/SDK handle admission

Real-handle fixtures reproduced joint cap 10 reaching 11 in Native and SDK post-create paths. The unpublished successor adds pre-create joint checks for named ROOT and SDK sites; real event/pipe and SDK-open checks passed. Directory return-state projection preserves unknown after dispatch. Full H/L concurrency, failure ownership and resources remain unproved. Formal Native starts 0, quota 1. See R56_ROOT_JOINT_HANDLE_ADMISSION_ACTUAL_V1.md.


## V238 - R56 ROOT creation return and ownership

The unpublished ROOT successor records CreateProcess call phase and preserves UNKNOWN and remote reservations when creation or handle registration is unconfirmed. Six AST projections passed; one real suspended synthetic process returned both originals and an injected registration error preserved UNKNOWN, after which the fixture child was stopped and originals closed. Actual lost-return custody and full budgets remain open. Formal Native starts 0, quota 1. See R56_ROOT_CREATION_CUSTODY_ACTUAL_V1.md.


## V239 - R56 ROOT Job and pipe return slots

The unpublished ROOT successor records Job and pipe creation phase and handle ownership conservatively. Real empty Jobs and pipes were used with injected lost-return and registration failures; original fixture handles closed. Production lost-return custody and full budgets remain open. Formal Native starts 0, quota 1. See R56_ROOT_JOB_PIPE_CUSTODY_ACTUAL_V1.md.


## V240 - R56 H/L joint handle admission

Unpublished ROOT/H/L successors share the joint handle lock for named Native and SDK creators; H binds the new L/W SHA. H/L real pipe, two-thread ordering and cleanup projections passed with synthetic remote slots. Actual child creation, full issuer and complete resource bounds remain open. Formal Native starts 0, quota 1. See R56_HL_JOINT_ADMISSION_ACTUAL_V1.md.


## V241 - R56 creation return slots

Three unpublished ROOT/H/L candidates preserve untrusted 24-byte creation slots. Eighteen memory projections and three separately suspended synthetic child creations passed; fixture original handles were closed. External lost-return custody, qualified issuer and joint budgets remain open. Formal Native starts 0, quota 1. See R56_CREATION_SLOT_ACTUAL_V1.md.


## V242 - R56 bootstrap conditional prefix

Static V241 source accounting gives 13 counter calls and 2,284,423 requested bytes for three named successful-prefix items; other operations and the joint account remain open. Protection constructor precedes the ROOT try, requiring external failure custody. Issuer and preinitialization source continuity remain unqualified. Formal Native starts 0, quota 1. See R56_V241_BOOTSTRAP_ADMISSION_ACCOUNT_V1.md.


## V243 - R56 single creation slot lock

A forced in-memory concurrent schedule dispatched two fake creates through V3. V4 moves slot test and registration under the existing lock; H/L/W label projections dispatched one and rejected the contender. Eighteen prior cases passed. Formal concurrency reachability, native V4 behavior, issuer and resource qualifications remain unproved. Formal Native starts 0, quota 1. See R56_CREATION_SLOT_CONCURRENT_GUARD_ACTUAL_V1.md.


## V244 - R56 forced lock contention

Independent in-memory V4 fixture confirmed the second thread reached the lock while the first remained in a simulated creation, for H/L/W. Each role issued one fake creation and rejected the contender. Formal thread reachability and native V4 behavior remain unproved. Formal Native starts 0, quota 1. See R56_CREATION_SLOT_CANDIDATE_V4/contention_v2.terminal.json.


## V245 - R56 bounded bootstrap source reads

Unpublished V4-derived ROOT reads initial files to observed same-handle size plus one, maintaining the original 2 MiB cap and digest checks. Ten ordinary-file fixtures passed, including injected stale-size and budget failures. Conditional named prefix becomes 187,271+n requested bytes with two extra source counter calls; full accounting and issuer qualification remain open. Formal Native starts 0, quota 1. See R56_BOUNDED_INITIAL_READ_ACTUAL_V1.md.


## V246 - ROOT SDK bootstrap budget order

A real ordinary-file projection exposed SDK bytes read before ROOT budget delta import. The unpublished successor binds the existing budget before Protection and admits I/O and requested bytes before dispatch. Five budget-order and ten inherited file cases passed. Actual issuer, constructor failure custody and complete R1-R8 remain open. Formal Native starts 0, quota 1. See R56_ROOT_BOOTSTRAP_BUDGET_ADMISSION_ACTUAL_V1.md.


## V247 - ROOT main prefix budget integration

Ten local ordinary-file cases execute V245 and V246 actual main prefixes with synthetic Protection and bootstrap aggregate. V246 rejects before SDK open or read when respective limits are short; successful delta import does not double count. Digest handoff and real issuer remain unqualified. Formal Native starts 0, quota 1. See R56_ROOT_BUDGET_MAIN_PREFIX_INTEGRATION_ACTUAL_V1.md.


## V248 - Actual Protection constructor ordinary-token rejection

Two independent ordinary fixtures exercised the pinned SDK through the actual V246 Protection constructor. V2 recorded matching user/image and primary non-elevated token, expected rejection, zero known tracked handles and original child terminal with both EOFs. The selected charge prefix was 19 I/O and 189,821 requested bytes. Elevated acceptance, issuer and joint budgets remain unproved. Formal Native starts 0, quota 1. See R56_PROTECTION_CONSTRUCTOR_NON_ELEVATED_ACTUAL_V1.md.


## V249 - Existing admin console linked token

The live admin console linked token is type 2. Its duplicate using the exact SDK identification-token parameters succeeded, matched the SDK owner SID and all returned handles closed. The first overly narrow type-1 assumption and FAIL_CONDITION are preserved. AccessCheck, actual issuer and full resources remain unqualified. Formal Native starts 0, quota 1. See R56_ADMIN_CONSOLE_LINKED_TOKEN_ACTUAL_V1.md.


## V250 - Existing protected SDK object AccessCheck

The actual V246 Protection.protected and pinned SDK checked the existing SDK parent and file against an identification token derived from the live verified elevated console. Both owner, protected DACL and excluded ordinary mutation mask passed; selected SDK charges were 38 and 15,072 requested bytes. The pre-load source window, actual issuer, ROOT directory and joint budget remain open. Formal Native starts 0, quota 1. See R56_SDK_OBJECT_ACCESS_ACTUAL_V1.md.


## V251 - R56 existing ancestor pin sample

The actual V246 SDK and Protection.ancestors sampled and locally pinned four existing ROOT ancestors, then reconfirmed each ID on its held handle. SDK charges were 64 and 12,960 requested bytes; tracked handles closed. ROOT target remained absent and discovery/reopen continuity and independent issuer remain unqualified. Formal Native starts 0, quota 1. See R56_ROOT_ANCESTOR_PIN_ACTUAL_V1.md.


## V252 - SDK same-handle protection and hash

One actual SDK file handle held with no write sharing passed Protection.protected, full 187,148-byte SHA-256, EOF and same-handle end identity. The observed SDK sample charged 44 calls and 202,269 requested bytes; all tracked handles closed. Pre-load continuity, existing mappings, issuer and total budgets remain unqualified. Formal Native starts 0, quota 1. See R56_SDK_SAME_HANDLE_PIN_ACTUAL_V1.md.


## V253 - R56 fixed Python authority conflict

The actual fixed Python and parent fail V246 source authority under the real linked ordinary token. An existing protected same-SHA executable passed the local source check, but its isolated import census lacks ctypes, _ctypes and five other named modules. Full runtime closure, path rebind, issuer and budgets remain open. Formal Native starts 0, quota 1. See R56_PYTHON_AUTHORITY_AND_PROTECTED_CANDIDATE_ACTUAL_V1.md.


## V254 - R56 staged Python closure and path rebind

An 88-file unprotected runtime copy adds 618,928 bytes to the protected baseline. First import failed for __future__; V2 and the three-source path rebind passed isolated definition/runtime imports with local ctypes and libffi. This does not establish formal protected publication, full closure, original 28 driver rebind or resource qualification. Formal Native starts 0, quota 1. See R56_RUNTIME_CLOSURE_AND_REBIND_ACTUAL_V1.md.


## V255 - R56 protected runtime publication readiness

The 88-source plan, bounded publisher and original-handle launcher are frozen. All staged sources were simultaneously pinned and rewound; a normal-token denial and separate silent elevated Python probe passed. No protected target has yet been created. Formal Native starts 0, quota 1. See R56_RUNTIME_PUBLICATION_READINESS_V1.md.


## V256 - R56 protected Python runtime published

One OS-elevated preparer created and verified 10 directories and 88 files. Independent linked-token readback checked all 98 object IDs and permissions, all file hashes and directory listings. The published interpreter passed non-formal candidate imports. Publisher stdout/stderr were not captured; actual issuer, source continuity and full budgets remain open. Formal Native starts 0, quota 1. See R56_PROTECTED_RUNTIME_PUBLICATION_ACTUAL_V1.md.


## V257 - Protected R56 ROOT source readiness

The research parent grants ordinary WRITE_DAC; a protected sibling root was selected. Three path-rebound sources passed twelve synthetic scope cases. A three-file source plan, original-handle launcher, guard preflight and normal-token refusal are frozen before preparation. Formal Native starts 0, quota 1. See R56_PROTECTED_ROOT_SOURCE_READINESS_V1.md.


## V258 - R56 protected ROOT sources published

One elevated preparer created a protected ROOT directory and three source files. Independent linked-token readback confirmed all four object IDs, permissions, hashes and namespace; nine published path-gate cases passed. The V257 preparation read subtotal was 144 bytes low, corrected here. Issuer, continuity, all budgets and original 28 path remain open. Formal Native starts 0, quota 1. See R56_PROTECTED_ROOT_SOURCE_PUBLICATION_ACTUAL_V1.md.


## V259 - R56 protected project inputs readiness

The original project-source probe stopped UNKNOWN on an object-shape check; a separate guarded source preflight confirmed exact bytes and link counts 1/2/2. A new protected-copy publisher allows known source aliases and requires unique new targets; no old file or link is changed. Formal Native starts 0, quota 1. See R56_PROJECT_INPUT_PUBLICATION_READINESS_V1.md.


## V260 - R56 protected project inputs and source rebind

One elevated preparer created three protected project-source copies with unique target links. Independent linked-token readback checked all six object IDs, permissions, hashes and namespace. A new R56 source candidate rebinds the three exact-byte copies and passed static and actual-path checks. Initial project probe UNKNOWN is retained. Formal Native starts 0, quota 1. See R56_PROTECTED_PROJECT_INPUTS_AND_REBIND_ACTUAL_V1.md.


## V261 - R56 project-rebound source preparation readiness

Three candidate sources bind protected exact-byte project copies and a new protected ROOT directory. Source preflight held and verified all three; the one-shot publisher binds the plan. Formal Native starts 0, quota 1. See R56_PROJECT_REBOUND_ROOT_SOURCE_READINESS_V1.md.


## V262 - Project-rebound R56 ROOT sources published

One elevated preparer created the second protected ROOT directory and three rebound source files. Independent linked-token readback confirmed all four object IDs, permissions, hashes and namespace; seventeen published path-gate cases passed. Original project hashes and link counts remain intact. Issuer, continuity, all budgets and original 28 path remain open. Formal Native starts 0, quota 1. See R56_PROJECT_REBOUND_ROOT_SOURCE_PUBLICATION_ACTUAL_V1.md.


## V263 - Actual elevated R56 source gate and handle floor

The actual elevated Protection constructor and eight protected sources passed in local components. With four synthetic reserved slots, 12 local handles filled a 16-slot limit and the next pin was refused before CreateFileW. Named successful bootstrap requires at least 31+N ROOT slots, distinct from H host limit; issuer and joint resources remain open. Formal Native starts 0, quota 1. See R56_ELEVATED_SOURCE_GATE_AND_HANDLE_FLOOR_ACTUAL_V1.md.


## V264 - R56 pre-consumption nine-slot gate

An unpublished successor checks the nine named later Job, digest, pipe and H slots before writing consumed.json. Five in-memory cases verify 30/31 and 118/119 boundaries and existing Native handles. It is not a durable reservation or full resource proof. Formal Native starts 0, quota 1. See R56_ROOT_PRECONSUME_GUARD_ACTUAL_V1.md.


## V265 - Elevated 88-runtime-pin component

An elevated non-formal Protection component held all eight fixed sources, 88 real runtime files and six synthetic stand-ins together with four reserved remote slots. The actual local count was 110; 118 rejected and 119 accepted an additional nine-slot check. All tracked handles closed; formal issuer, runtime completeness and full budgets remain open. Formal Native starts 0, quota 1. See R56_ELEVATED_88_RUNTIME_PINS_ACTUAL_V1.md.


## V266 - R56 pre-consumption gate publication readiness

The guarded three-source candidate and one-shot protected preparation are frozen; three source guards passed. The 119-slot observation remains a conditional minimum, not a full R3 proof. Formal Native starts 0, quota 1. See R56_PRECONSUME_GUARD_PUBLICATION_READINESS_V1.md.


## V267 - R56 pre-consumption guard sources published

One elevated preparer created a third protected ROOT directory with the pre-consumption slot guard. Independent linked-token readback confirmed all four object IDs, permissions, hashes and namespace; seventeen published path-gate cases and guard placement passed. Issuer, continuity, full runtime and budgets remain open. Formal Native starts 0, quota 1. See R56_PRECONSUME_GUARD_PUBLICATION_ACTUAL_V1.md.


## V268 - R56 full 88-file four-role read bound

When ROOT, H, L and W each read all 88 published runtime files, body reads alone total 39,199,092 bytes, 5,644,660 beyond 32 MiB. This excludes only that named condition; actual certificate lists and formal excess remain unknown. Formal Native starts 0, quota 1. See R56_88_FOUR_ROLE_READ_BOUND_ACTUAL_V1.md.


## V269 - R56 role import samples and conditional path pricing

Four non-formal protected-Python role import/image samples and two minimal import blocks completed. Observed runtime paths would cost 37,314,597 body bytes if read separately; runtime union plus 21 system paths would cost 34,548,482 if each named path is fully read once. System loader-object binding and actual certificates remain unproved. Formal Native starts 0, quota 1. See R56_ROLE_SOURCE_PRICING_ACTUAL_V1.md.


## V270 - Current system image object shapes

Twenty-one current system image paths had distinct file IDs, trusted owners, protected DACLs and ordinary mutation excluded; each had two hardlinks and would fail the current ROOT single-link gate. Metadata observation does not bind the earlier loaded image object. Formal Native starts 0, quota 1. See R56_SYSTEM_IMAGE_AUTHORITY_ACTUAL_V1.md.


## V271 - Guarded hashes of current system files

Twenty-one current two-link system path objects were simultaneously held read-only, fully hashed and rechecked with trusted owner/DACL and ordinary mutation excluded. The 25,093,880 body bytes and full per-object hashes are recorded; mapping to actual loader objects and formal reuse remain unproved. Formal Native starts 0, quota 1. See R56_SYSTEM_IMAGE_GUARDED_HASH_ACTUAL_V1.md.


## V272 - Same-backing check for 21 system images

One non-formal child compared its 21 natural system images against read-only sections created from 21 hashed source handles held through terminal; all matched and a wrong-file control returned 0xc00000d4. Parent SDK process_starts=0 excludes the actual one Popen. Formal four-role continuity, preexisting writable mappings and full budget remain open. Formal Native starts 0, quota 1. See R56_SYSTEM_IMAGE_MAPPING_ACTUAL_V1.md.


## V273 - ctypes image delta and standard ABI comparison

Two non-formal held-process profiles differed only by importing ctypes; eleven added image paths total 11,201,824 metadata bytes. A conditional comparison with the existing 28,160-byte ABI binary leaves headroom, but R56 SDK/API/structure equivalence and actual loaded sources remain unproved. Formal Native starts 0, quota 1. See R56_CTYPES_IMAGE_DELTA_ACTUAL_V1.md.


## V274 - R56 direct ABI named gap

Static inventory finds all 25 H/L Native signature names in the existing 41-name ABI, but at least eight SDK and three direct ROOT API names are missing. Name equality does not prove structures, LastError, ownership or failure semantics. Formal Native starts 0, quota 1. See R56_DIRECT_ABI_GAP_ACTUAL_V1.md.


## V275 - Linked-token owned return component

A 42-entry isolated successor compiled and an ordinary-process component observed successful TokenLinkedToken ownership and explicit close, invalid-handle failure, and old raw-class rejection. Elevated path, integration, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_ABI_LINKED_TOKEN_COMPONENT_ACTUAL_V1.md.


## V276 - Identification token duplicate component

A 43-entry isolated successor compiled and an ordinary-process component observed identification-level token duplication, explicit close and invalid-handle failure. Elevated path, integration, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_ABI_DUPLICATE_TOKEN_COMPONENT_ACTUAL_V1.md.


## V277 - Flush, zero-seek and object query components

Two isolated successors compiled; owned synthetic-file components observed fixed flush, zero-seek and 56-byte NtQueryObject results, failure controls and same-handle reference comparison. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_ABI_FLUSH_SEEK_NTQUERY_COMPONENT_ACTUAL_V1.md.


## V278 - Same-object descriptor and AccessCheck component

An isolated successor compiled; one synthetic file matched AccessCheck reference and failed closed on mismatch or invalid handles, and a second synthetic file denied the read-data right. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_ABI_ACCESSCHECK_COMPONENT_ACTUAL_V1.md.


## V279 - Descriptor parser and direct ABI adapter components

Bounded owner and control parsing matched two real object descriptors and 20 SID references; an ABI adapter matched two same-handle raw descriptors. An earlier denied-fixture reopen failed with Win32 5 and is retained. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DESCRIPTOR_PARSE_ADAPTER_COMPONENT_ACTUAL_V1.md.


## V280 - Relative directory creation component

A synthetic relative directory was created with retained original handle and same File ID; collision and invalid input controls passed. Ordinary use of the frozen administrator-owner SDDL returned STATUS_INVALID_OWNER. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_ABI_NTCREATE_DIRECTORY_COMPONENT_ACTUAL_V1.md.


## V281 - Exclusive file SDDL component

An exclusive synthetic file retained its identity and seven-byte roundtrip; duplicate creation and malformed inputs were rejected. Ordinary use of the frozen administrator-owner SDDL returned Win32 1307. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_ABI_CREATEFILE_SDDL_COMPONENT_ACTUAL_V1.md.


## V282 - Directory retained return-slot bridge component

A ROOT-shaped mock bridge retained its native frame across an injected post-return MemoryError; the original directory handle was identified and explicitly closed without retry. Normal, collision and invalid-SDDL controls also passed. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECTORY_ABI_BRIDGE_COMPONENT_ACTUAL_V1.md.


## V283 - Directory bridge with real SDK accounting

The real R56 Bridge and SDK OwnedHandle classes tracked a normal synthetic creation and recovered the original handle after injected post-return MemoryError. Pending remains CALL_DISPATCHING; full recovery authority and ROOT closure remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECTORY_REAL_SDK_COMPONENT_ACTUAL_V1.md.


## V284 - Synchronous directory return-slot recovery

Same-thread exception recovery adopted the retained original handle once and passed actual ROOT cleanup while preserving UNKNOWN. Injected adoption failure remained UNKNOWN and cleanup rejected it. Crash, independent authority and full resources remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECTORY_SYNCHRONOUS_RECOVERY_COMPONENT_ACTUAL_V1.md.


## V285 - Synchronous file return-slot recovery

A synthetic file bridge used actual ROOT accounting and SDK handles; same-thread post-return recovery retained UNKNOWN and closed the original handle. Adoption failures and unproved creation failures were rejected by the added cleanup guard. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_FILE_SYNCHRONOUS_RECOVERY_COMPONENT_ACTUAL_V1.md.


## V286 - Direct ROOT bridge integration candidate

An unpublished, default-unbound ROOT successor passed scoped AST, synthetic directory and publication tests, and same-thread file/directory fault cleanup. Protected ACL gates were stubbed; ctypes removal and formal provenance remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_ROOT_INTEGRATION_COMPONENT_ACTUAL_V1.md.


## V287 - H direct digest bootstrap component

Five synthetic children tested direct H bootstrap: read-only digest passed without ctypes, writable and malformed inputs were refused, and a post-native fault retained its frame. Protected loading and full H execution remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_H_DIRECT_BOOTSTRAP_COMPONENT_ACTUAL_V1.md.


## V288 - H/L direct native, synthetic Job and clock tariff

H/L direct adapter passed synthetic pipes, layout, attributes and one Job/child; V1 omitted H clock charging and V2 corrected it, with actual HostBudget controls. Formal source binding, SDK ctypes and full budgets remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_HL_DIRECT_NATIVE_COMPONENT_ACTUAL_V1.md.


## V289 - Direct H/L source candidates and ROOT receipt compatibility

Isolated H/L candidates passed unbound gates, H digest bootstrap, two pipe controls, AST and pending-slot cleanup checks; ROOT V2 direct PROCESS_INFORMATION receipt matched ctypes. Formal source binding, SDK ctypes and full budgets remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_HL_CANDIDATES_COMPONENT_ACTUAL_V1.md.


## V290 - Direct process fingerprint and token facade

Direct process fingerprint and token fields matched the frozen SDK on the same ordinary process handle. A separate no-ctypes child retained open/close return frames under injected faults. Elevated/AppContainer paths and full SDK integration remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_PROCESS_FACADE_COMPONENT_ACTUAL_V1.md.


## V291 - Direct same-handle file facade

Direct file identity, descriptor, access and read matched the frozen SDK on one handle; a no-ctypes child completed synthetic write, flush and readback. Write-return fault remained UNKNOWN without retry. Full SDK and protected role remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_FILE_FACADE_COMPONENT_ACTUAL_V1.md.


## V292 - Direct SDK and 88 source pins

An ordinary no-ctypes process held and verified the recorded 88 runtime sources; 1353 successful file calls compacted to peak one pending frame. Earlier CRT sharing diagnostic failure is retained; elevated role and full resources remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_SDK_88_SOURCE_COMPONENT_ACTUAL_V1.md.


## V293 - Token handle accounting and unknown 88 seal

V1 omitted temporary token handles; V2 adds accounting and passed real Bridge and small-concurrency controls. A separate 88-source attempt lost its captured output at sealing and remains UNKNOWN with no retry; V3 evidence is retained. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_TOKEN_HANDLE_ACCOUNTING_ACTUAL_V1.md.


## V294 - Direct SDK local and remote duplicate components

Local duplicate and ordinary-token rejection passed. Synthetic remote transfer confirmed same directory File ID and receiver close, while the formal remote slot remains unconfirmed. Managed duplicate/close overlap passed; historical 88 UNKNOWN remains without retry. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_SDK_DUPLICATE_COMPONENT_ACTUAL_V1.md.


## V295 - Direct ROOT SDK and bootstrap seam

Direct ROOT protected-directory and synthetic transfer tests passed; an ordinary constructor refused cleanly. A mixed-ctypes counterexample and missing bootstrap-native charge were corrected in successors; empty-Job and accounting controls passed. Full qualification and prior 88 UNKNOWN remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_ROOT_SDK_BOOTSTRAP_COMPONENT_ACTUAL_V1.md.


## V296 - Helper binding, source rebind and loader probes

H/L helper binding counterexamples were corrected; isolated sources were rebound and three protected-Python loader probes ran without ctypes. Image paths yield a conditional subtotal only; trusted loading, full runs and prior 88 UNKNOWN remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_HELPER_REBIND_LOADER_COMPONENT_ACTUAL_V1.md.


## V297 - Direct loader three-role image backing component

One ordinary keeper held 17 source files and read-only sections through ROOT/H/L probes; 51 same-backing checks and three mismatch controls passed without ctypes. Candidate ABI remained unprotected; preexisting writers, full budgets and prior 88 UNKNOWN remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_DIRECT_LOADER_IMAGE_MAPPING_COMPONENT_ACTUAL_V1.md.


## V298 - W frozen Driver guarded import contrast

Frozen Driver import loaded ctypes in the W sample. A bounded module-local guard passed two 20-variant local contrasts with matching selected semantics, while 32 of 76 artifact byte pairs differed. Guarded import sample stayed ctypes-free; full qualification and prior 88 UNKNOWN remain open. Integrated R56, remaining ABI gaps, provenance and R1-R8 remain open. Formal Native starts 0, quota 1. See R56_W_DRIVER_IMPORT_GUARD_COMPONENT_ACTUAL_V1.md.


## V299 - W guarded import image backing component

One ordinary keeper and a W import-only probe completed 17 same-backing checks and one mismatch control; V2 L/W binding and the Driver import guard were exercised without ctypes. ABI and source protection, initialization chain, full W work and joint budgets remain open. The earlier 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_W_IMAGE_MAPPING_COMPONENT_ACTUAL_V1.md.


## V300 - Child entry and exact component scope

Three V2 child-command shapes invoke unbound role sources; exact protected component names fail H/L source scope. An unpublished V3 successor adds thirteen exact path names and passed scoped AST and pre-IO controls. The cross-process loader, protected source custody and full budgets remain open; earlier 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_CHILD_ENTRY_SCOPE_COMPONENT_ACTUAL_V1.md.


## V301 - Read-request accounting counterexample and successor

H and L/W ordinary reads counted returned bytes after reading; seven-byte synthetic controls requested eight and charged seven, or zero on a raised read. V4 candidates precharge requested bytes, and 14 synthetic normal, short, failed and boundary controls passed. Cross-role budget, protected loader and full acceptance remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_READ_REQUEST_ACCOUNTING_COMPONENT_ACTUAL_V1.md.


## V302 - Four separate V4 binding and argument seam probes

Four ordinary non-formal V4 fixture processes reached an intercepted argument parser after component injection, exited zero and observed no ctypes. Actual admissions, protected loading, formal child commands and joint resources remain unproved. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_V4_FOUR_ROLE_BINDING_ACTUAL_V1.md.


## V303 - Default-closed cross-process loader candidate

V5 role commands target a source-hashing loader; four ordinary fixtures passed default refusal, scoped handle sharing, digest rejection, role binding and prefix-charge checks. ROOT prefix was also checked from its actual AST. Protected publication, external qualification, initialization custody, implicit/native and joint costs remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_LOADER_CANDIDATE_COMPONENT_ACTUAL_V1.md.


## V304 - L/W read snapshots and strict receipt checks

Synthetic V5 report projections concealed differing read counters; V6 added snapshots and cross-checks but a bool/int alias counterexample remained. V7 added strict types, passed scoped receipt controls and four ordinary loader fixtures. Protected issuance, failure closure and complete joint accounting remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_LW_READ_EVIDENCE_COMPONENT_ACTUAL_V1.md.


## V305 - ROOT directory adoption order and real synthetic transfer

V7 read L/W artifacts before accepting exported directory handles, and synthetic pre-registration failure could clear the remote slot. V9 moves adoption before L/W reads, retains uncertain adoption state, and bounds handle values. Scoped failure controls and one real ordinary-directory remote adoption passed; ACL qualification, external authority and joint budgets remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_ROOT_ADOPTION_ORDER_COMPONENT_ACTUAL_V1.md.


## V306 - V9 protected source publication and readback

One elevated preparation published 16 exact V9 files; independent ordinary-token readback checked 17 objects, identities, descriptors and complete file hashes. Four protected-source binding probes stopped before admission with loader default closed. External preinitialization authority, complete budgets and prior 88 UNKNOWN remain open. Formal Native starts 0, quota 1. See R56_DIRECT_V9_PROTECTED_PUBLICATION_ACTUAL_V1.md.


## V307 - V9 protected ABI four-role image backing

One ordinary keeper held 17 qualified-at-observation image sources and sections through four non-formal V9 role probes. All 68 same-backing comparisons and four mismatch controls passed, including the protected V9 ABI; W exercised guarded Driver imports. Full preinitialization source custody, issuer and joint resources remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_V9_FOUR_ROLE_MAPPING_ACTUAL_V1.md.


## V308 - Observed V9 sources held before four child births

One ordinary keeper held 17 protected images and 70 additional sources before and through four non-formal V9 children; the extra set included one unprotected fixture. All observed non-frozen module paths were held, no extant caches were observed, and 68 same-backing checks passed. Full dynamic closure, keeper preinitialization, writable-map exclusion and joint resources remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_V9_PREINIT_CUSTODY_ACTUAL_V1.md.


## V309 - Held-source W workload stops on six unheld modules

One non-formal W local-surrogate attempt stopped after its first variant snapshot exposed six unheld module paths; eight outputs and raw streams were retained. The old supervisor did not serialize the W exit code, which remains UNKNOWN; no automatic retry occurred. An independent six-source readback passed and a static supervisor successor preserved failure fields in synthetic controls. Full dynamic image binding and joint resources remain open. Prior 88 UNKNOWN remains without retry. Formal Native starts 0, quota 1. See R56_DIRECT_V9_HELD_WORKLOAD_GAP_ACTUAL_V1.md.


## V310 - Compression image mapping and real failure-record control

A separate import-only fixture mapped 19 images, including the two protected compression extensions, against held sections; all same-backing checks passed. A harmless real child exiting 7 exercised selected supervisor failure-record nodes and retained its original handle and streams. The earlier W workload and 88-source seal remain UNKNOWN and were not retried. Formal authority and joint resources remain open. Formal Native starts 0, quota 1. See R56_DIRECT_V9_COMPRESSION_MAPPING_ACTUAL_V1.md.


## V311 - Expanded V9 source custody and compression imports

One ordinary keeper held 19 image files and 74 additional sources before four import-only children. All 76 image-backing comparisons, four mismatch controls and observed module-path checks passed. The previous W workload and 88-source seal remain UNKNOWN and were not retried; full dynamic closure, formal issuer and joint resource bounds remain open. Formal Native starts 0, quota 1. See R56_DIRECT_V9_EXPANDED_CUSTODY_ACTUAL_V1.md.


## V312 - W bootstrap ReadFile request accounting

V9 bootstrap buffered reads omitted read-byte accounting; a synthetic buffered counterexample demonstrated the gap. Default-closed V10 precharges native pipe requests and passed real complete, truncated and split-write pipe controls plus synthetic failure tests. Fragmentation and actual packet-size bounds remain conditional; formal authority and joint budgets remain open. Earlier W and 88 UNKNOWN states remain without retry. Formal Native starts 0, quota 1. See R56_W_BOOTSTRAP_READ_COUNTER_ACTUAL_V1.md.


## V313 - W bootstrap EOF and suspended-child frame fixture

V10 framed reads left a trailing byte unexamined. Default-closed V11 adds a charged broken-pipe EOF check and passed local complete/trailing/open-writer controls. One synthetic suspended child received a single frame after parent write and close; original process exit and both stream EOFs were observed. Formal W admission, external timeout and full joint budgets remain open. Earlier W and 88 UNKNOWN states remain without retry. Formal Native starts 0, quota 1. See R56_W_BOOTSTRAP_EOF_ACTUAL_V1.md.


## V314 - Partial four-role named read accounting

V11 synthetic projections concealed individually valid charges whose four-role sum exceeded 32 MiB. Default-closed V12 records strict ROOT/H/L/W named charges, refuses known over-limit and missing cases, and labels external/implicit costs UNKNOWN. Boundary, output and four-role binding controls passed; full report capacity, external authority and total budget remain unproved. Earlier W and 88 UNKNOWN states remain without retry. Formal Native starts 0, quota 1. See R56_JOINT_READ_ACCOUNT_ACTUAL_V1.md.


## V315 - Conditional V12 final-account capacity

Under explicit fixed-image, two-export and finite-counter assumptions, serialized H/L/ROOT final reports have conditional maxima 1111/1155/605 bytes. A synthetically long Path-equivalent image is refused at 7111 bytes; a short real alias resolved to the fixed spelling while the long alias creation failed Win32 3. Actual formal image spelling, policy maxima, failure and full 2 MiB/32 MiB budgets remain open. Earlier W and 88 UNKNOWN states remain without retry. Formal Native starts 0, quota 1. See R56_FINAL_ACCOUNT_CAPACITY_ACTUAL_V1.md.


## V316 - ROOT variant partial read ceiling

The V12 success path reads at most 362496 body bytes plus 76 EOF requests and 81920 named directory charges, totalling 444492 bytes; the corresponding partial failure envelope is 456780 bytes. SDK identity, other roles, external, implicit and cleanup costs remain UNKNOWN. V9 and V12 belong to different runs. See R56_ROOT_VARIANT_READ_CAPACITY_ACTUAL_V1.md. Formal Native starts 0, quota 1; historical UNKNOWN remains without retry.


## V317 - ROOT variant SDK partial read accounting

The V12 selected successful variant loop has a conditional 608652-byte and 930-call named upper bound including two SDK identity checks per file. A conservative partial failure envelope is 620940 bytes and 932 calls; final failure and the whole attempt remain UNKNOWN. Formal Native starts 0, quota 1. See R56_ROOT_VARIANT_SDK_READ_ACCOUNT_ACTUAL_V1.md.


## V318 - Protected custody dependency candidate

A default-closed and unexecuted successor points four custody fixture dependencies to byte-identical protected V9 files. Bridge and need ASTs match across previous, protected V9, and V12; the entire ROOT modules differ. Fixture plan, child and candidate remain in the research directory; formal issuer, pre-initialization continuity and full resources remain UNKNOWN. Historical W and 88 UNKNOWN remain without retry. Formal Native starts 0, quota 1. See R56_ISSUER_PROTECTED_DEPENDENCIES_ACTUAL_V1.md.


## V319 - Protected dependency import fixture outer identity UNKNOWN

A single ordinary import-only attempt recorded all four role exits 0 and 76 same-backing comparisons, and four module source paths in the protected V9 directory. The retained parent handle returned exit 0 and complete streams, while terminal QueryFullProcessImageNameW failed Win32 31 before terminal times were saved; outer identity remains UNKNOWN and this attempt is not retried. SDK 24436449 read-request bytes plus four separate module body reads of 34445 bytes are partial. Formal issuer and complete R1-R8 remain UNKNOWN; formal Native starts 0, quota 1. See R56_ISSUER_PROTECTED_DEPS_IMPORT_ACTUAL_V1.md.


## V320 - Independent terminal process-time recording draft

A static supervisor successor preserves process-time, image and job results separately and conditionally accepts terminal image Win32 31 only with matching original handle, PID, creation time, initial image and exit time. Eight extracted-expression controls passed; no real-handle proof or new attempt. V319 remains UNKNOWN and is not retried. Formal issuer and full resources remain UNKNOWN; Native starts 0, quota 1. See R56_ISSUER_SUPERVISOR_V2_TERMINAL_RECORD_ACTUAL_V1.md.


## V321 - Real original-process-handle diagnostic

One separate harmless ordinary child exercised the V2 snapshot and condition. The same retained handle and creation time were observed live and after exit, terminal image query returned Win32 31, exit time was retained, both streams reached EOF and the original handle was closed. Scope is one component; historical V319 remains UNKNOWN without retry, and issuer and complete R1-R8 remain UNKNOWN. Formal Native starts 0, quota 1. See R56_SUPERVISOR_SAME_HANDLE_DIAGNOSTIC_ACTUAL_V1.md.


## V322 - V12 protected publication and role binding

One authorized protected publication created 16 V12 files, 306246 bytes. Independent readback verified 17 protected objects, matching file identities, full SHA and EOF. Four separate role parser fixtures loaded the published candidate, all exited 0 with the loader gate closed. Publication ShellExecute stdout and stderr were not captured; formal issuer, preinitialization continuity and whole R1-R8 remain UNKNOWN. Historical V319, W and 88 UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_DIRECT_V12_PROTECTED_PUBLICATION_ACTUAL_V1.md.


## V323 - V12 prebirth observed-source custody

One independent V12 import-only experiment held 19 image sources/sections and 74 additional sources before four roles; 76 same-backing checks and four negative controls passed. A same original keeper handle retained creation and exit times despite terminal image Win32 31. Partial named requests subtotal 25510102 bytes; 34445 module body bytes and other sources/costs remain separate. Fixture and keeper themselves lack formal issuer qualification, full dynamic closure and whole R1-R8 remain UNKNOWN. Historical V319, W and 88 UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_DIRECT_V12_PREINIT_CUSTODY_ACTUAL_V1.md.


## V324 - Native read-only source guard fixture

A single nonformal native process held 92 observed protected/system source handles, verified SHA and file identity, then rechecked and closed all 92. Named file calls 1248, read requests 23471133 bytes; crypto and clock calls separately recorded. The native guard itself is not protected, performs no descriptor/access checks or role launch, and preexisting mappings, issuer authority and whole budgets remain UNKNOWN. First compiler failure and correction retained. V319, W and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_NATIVE_SOURCE_GUARD_ACTUAL_V1.md.


## V325 - Native source guard security observations

One V2 native fixture checked the expected ordinary token, protected DACL, owner and maximum access at initial and terminal checkpoints for 92 held source files. One separate wrong-owner negative fixture rejected at the first item and closed its file. The positive named request account is 1618 calls and 24413213 bytes; security call overlap and outside costs remain explicit. Issuer preinit, ancestor protection, writable mappings and full joint resource bounds remain UNKNOWN. V319, W and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_NATIVE_SOURCE_GUARD_V2_ACTUAL_V1.md.


## V326 - Native held-source four-role binding window

A nonformal native guard held 92 validated sources while four independent V12 parser-boundary role fixtures ran and terminated. Original process handles, streams, terminal identity and release ordering were recorded. Guard and role loader named requests total 25090842 bytes, with other overhead and failure costs excluded. Guard and supervisor remain unprotected research sources; same-window image mapping, issuer authority and full dynamic/R1-R8 closure remain UNKNOWN. V319, W and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_NATIVE_SOURCE_GUARD_V3_ACTUAL_V1.md.


## V327 - Native held-source four-role image mapping

One nonformal native guard held 92 sources and 19 read-only sections while four V12 import-only roles performed 76 same-backing comparisons and 4 mismatch controls. Original and duplicated section handles closed; original role process identities and streams recorded. Partial named/high-level requests 25483629 bytes; runtime, outer and failure costs remain open. Native guard and supervisor are unprotected; preinit issuer, dynamic closure and full R1-R8 remain UNKNOWN. V319, W and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_NATIVE_SOURCE_GUARD_V4_ACTUAL_V1.md.


## V328 - Protected native guard prebirth self mapping

One protected V5 guard executable was published and independently read back. One nonformal attempt pinned its exact file and readonly section before process birth; self-image same-backing and an unrelated-image control passed. The guard then held 92 sources and 19 sections through four V12 import-only roles, with 76 same-backing comparisons and four mismatch controls. Partial named/high-level requests 25587498 bytes. Supervisor preinit, existing writable mappings, full dynamic closure and joint R1-R8 remain UNKNOWN. V319, W and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_NATIVE_SOURCE_GUARD_V5_ACTUAL_V1.md.


## V329 - Protected native guard directly owns four import roles

A V6 native guard was built, exercised in a research fixture, published as a protected file and independently read back. In one separate protected-object fixture it was pinned before birth and verified its own image mapping, then directly created suspended and supervised four V12 import-only roles. Seventy-six same-backing checks and four mismatch controls passed; role streams and terminal records were saved. Partial same-attempt requests 25758924 bytes, plus 178923 encoded output request bytes tracked separately. Outer supervisor preinit, existing writable mappings, full dynamic closure and joint R1-R8 remain UNKNOWN. V319, W and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_NATIVE_SOURCE_GUARD_V6_ACTUAL_V1.md.


## V330 - Separate T14 local surrogate under native source custody

Two fixed synthetic fixture inputs were published and independently read back. In one separate nonformal V7 run, the native guard held 94 sources and 19 sections through four import-only roles; W executed only the distinct T14/BASE local surrogate with 28 synthetic callbacks, local oracle PASS, 7 separately hashed artifacts and 3265 payload bytes. The earlier T01 workload, V319 and 88 historical UNKNOWN remain without retry. Partial same-attempt requests 28315884 bytes; original 28/54 and formal 14/20 remain NOT_RUN, authority and whole R1-R8 remain UNKNOWN. Formal Native starts 0, quota 1. See R56_W_T14_LOCAL_EXPERIMENT_ACTUAL_V1.md.


## V331 - V12 worker counter exclusion and V13 bounded driver read

A static monotone-counter audit shows the V12 worker cannot reach the seventeenth of twenty required Driver reads even with zero other read cost. V13 uses the frozen 59734-byte Driver length, preserves SHA validation and reduces an unclipped read request from 2097153 to 59735 bytes. An isolated actual-file comparison passed, V13 was published/read back as 16 protected files, and four parser-boundary role controls passed with the loader closed. Complete workload and joint R1-R8 remain unproved. T01, V319 and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_W_DRIVER_BOUNDED_READ_ACTUAL_V1.md.


## V332 - V13 distinct T13 local surrogate

One separate nonformal V13 T13/BASE local surrogate returned local oracle PASS with two synthetic callbacks and three injected faults under a native-held 94-source/19-section import fixture. Five artifacts, 4468 payload bytes and MarkerFault output were independently reread. The 75 detailed events were not serialized, so independent event order remains UNKNOWN. Partial same-attempt requests 26280642 bytes; formal 14/20 and original 28/54 remain NOT_RUN. T01, V319 and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_W_T13_LOCAL_EXPERIMENT_ACTUAL_V1.md.


## V333 - V13 local T02-T12 batch with serialized witness

One separate nonformal native-held V13 batch executed 17 distinct T02-T12 local surrogate variants while excluding T01, T13 and T14. Local oracle PASS, 34 synthetic callbacks, 33 injected faults, and 827 serialized event records were independently reviewed; 57 files total 142589 actual bytes versus 144962 tracked payload, including 2373 precharged unwritten bytes. Partial same-attempt requests 27769433 bytes; witness and supervisor remain unprotected, full dynamic/R1-R8 unknown. Formal 14/20 and original 28/54 remain NOT_RUN. T01, V319 and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_W_BATCH_T02_T12_LOCAL_ACTUAL_V1.md.


## V334 - Conditional prefix request exclusion and V14 bounded reads

Under the same fixed 94-file native guard and a successful L/W path, six V13 default requests plus fixed source-guard requests total 37218631 bytes, exceeding 32 MiB by 3664199 before other costs. V14 requests min(observed size plus one, remaining) without changing the input cap or post-read checks. The actual R52 lock and ten in-memory boundary models passed, 16 protected files were published and independently read back, and four parser-boundary controls passed with the loader closed. Full joint costs and issuer remain UNKNOWN. T01, V319 and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_BOUNDED_INPUT_READ_ACTUAL_V1.md.


## V335 - H conditional prefix request exclusion and V15 bounded reads

With the same 94-file guard rebased to V14, five H success-path default requests and fixed guard requests total 35121485 bytes, exceeding 32 MiB by 1567053 before other costs. V15 uses observed size plus one within the existing remaining budget, preserving path, input-cap, counters and post-read checks. Two actual historical locks and eleven in-memory boundary models passed including active-budget accounting; 16 protected files were published and independently read back, and four parser-boundary controls passed with the loader closed. Whole resources and issuer remain UNKNOWN. T01, V319 and 88 historical UNKNOWN remain without retry; formal Native starts 0, quota 1. See R56_H_BOUNDED_INPUT_READ_ACTUAL_V1.md.


## V336 - Frozen nominal path and separate runtime rebinding

The observed W frozen importlib.machinery has an absolute nominal path missing in the current 88-file runtime while V15 requires absolute paths in a readable source catalogue. A separate protected 89-file runtime adds the 880-byte nominal file without altering the old 88; V16 sources were rebound, published/read back, and four parser controls passed. W confirms FrozenImporter, frozen registry, nominal file and synthetic catalogue membership; nominal source is not claimed as executed frozen code. Two auditor final-print TypeErrors occurred after audit writes; separate file checks recorded them. Fourteen observed frozen nominal paths were outside the former 94-source guard; adding them would require at least 108 file slots and rebind of the new runtime. Prebirth mapping, issuer and whole R1-R8 remain UNKNOWN. Historical UNKNOWN preserved; formal Native starts 0, quota 1. See R56_FROZEN_NOMINAL_ORIGIN_ACTUAL_V1.md.


## V337 - Protected native guard holds 108 V16/V2 observed origins

A V11 native guard expanded the file slots and, in separate research and protected-object fixtures, held 108 sources including 14 frozen nominal paths and 19 sections through four V16/V2 import-only roles. Protected guard self-image mapping, 76 role same-backing comparisons and four mismatch controls passed. V2 python312.dll was mapped in each role while the nominal paths remained independently pinned. Partial same-attempt requests 26487491 bytes; parent process in tool Job, child job statuses individually unknown, supervisor preinit, dynamic closure and full R1-R8 unknown. Initial publication-plan derivation asserted before target creation; corrected plan published once. Historical UNKNOWN preserved; formal Native starts 0, quota 1. See R56_NATIVE_SOURCE_GUARD_V11_ACTUAL_V1.md.

## V338 - Conditional runtime budget and synthetic mapping fence

The specified 108-source candidate subtotal is 33888340 requested bytes, 333908 above 32 MiB; diagnostic-path and snapshot scope remain conditions. An existing writable mapping blocked a read-share-only guard in one synthetic sample (Win32 32), with no generalization to formal sources. Formal issuer, dynamic closure and joint R1-R8 remain UNKNOWN. Formal Native starts 0, quota 1. See R56_RUNTIME_BUDGET_AND_MAPPED_FENCE_ACTUAL_V1.md.

## V339 - Source guard and role certificate overlap

All 72 H and 83 L/W snapshot certificate rows match V11 guard identities, paths, sizes, hashes and recorded security fields. Conditional hypothetical replacement ceiling is 5696787 requested bytes; actual V16 retains all rereads and no budget credit is taken. The guard and H snapshot are separate windows; qualified issuer, equivalence, runtime closure, secure transfer and all replacement/other costs remain unproven. Formal Native starts 0, quota 1. See R56_V16_GUARD_CERTIFICATE_OVERLAP_V1.md.

## V340 - H authenticated historical lock single-read candidate

A syntax-only candidate parses the already SHA-verified R54 bytes instead of performing a second read. Isolated statement controls show equal unchanged input and preserve the verified bytes if a hypothetical second read changes; original digest rejection retained. First analysis attempt asserted after candidate write with exact assertion unknown; later independent checks passed. Conditional read saving 15637 bytes, leaving V338 subtotal 318271 bytes above 32 MiB before rebind costs; retained buffer lifetime must be accounted. Candidate not published or formally executed. Formal Native starts 0, quota 1. See R56_H_SINGLE_VERIFIED_LOCK_READ_ACTUAL_V1.md.

## V341 - W verified R52 guard paths candidate

An isolated syntax-only candidate derives the W read allowlist from its own SHA-verified R52 lock instead of a second unverified read. Mocked function controls preserved approved paths and rejected a path inserted into a hypothetical changed second lock. L/W keep separate lock checks. Conditional W saving 13251 requested bytes; with unintegrated H candidate the V338 subtotal remains 305020 above 32 MiB before rebind and other costs. Tuple lifetimes, dynamic closure and formal issuer remain unproven; no budget credit or protected publication. Formal Native starts 0, quota 1. See R56_W_VERIFIED_R52_GUARD_PATHS_ACTUAL_V1.md.

## V342 - W candidate frozen input path check

An extracted candidate read_r52 function read the actual frozen lock, four named inputs and original manifest with matching bytes and digests; it returned 26 verified paths, 14 case groups and 20 variant identities. No variants or formal entry executed. Initial receipt counted six function reads (243425 bytes) and omitted the independent comparison reread (13250 bytes); separate audit records seven-read returned total 256675, with request bytes and implicit I/O unknown. Formal Native starts 0, quota 1. See R56_W_VERIFIED_R52_FROZEN_INPUTS_ACTUAL_V1.md.

## V343 - Guard descriptor sizing sample failed before query

One read-only sample compared 108 same-handle identities using incompatible volume byte order, recording IDENTITY_FAIL before any descriptor query. Control flow continued through 108 objects; all 108 closes returned. Offline byte-order conversion matches recorded identities but does not establish descriptor lengths, protection or formal custody. The apparent zero new-request sum is not an estimate. A 289858-byte descriptor-size sum would conditionally cover the known 305020-byte deficit before other costs; extra sizing calls and all unlisted costs remain. Sample not retried. Formal Native starts 0, quota 1. See R56_GUARD_SECURITY_DESCRIPTOR_SIZING_ACTUAL_V1.md.

## V344 - Sized security descriptor guard candidate

A separate V11 source candidate queries initial descriptor size and requests that capacity, then uses the initially verified length for final comparison. Strict GCC syntax check passed; candidate not executed or published. The first 108-source sample failed before size queries and was not retried. Actual lengths, 108 added query calls, lifetime, R1-R8, formal issuer and source closure remain unproven; no budget credit. Formal Native starts 0, quota 1. See R56_NATIVE_GUARD_SIZED_DESCRIPTOR_CANDIDATE_ACTUAL_V1.md.

## V345 - Sized descriptor controls and synthetic Win32 check

The extracted candidate C function passed seven mocked decision controls, including growth, access refusal and changed final descriptor. One new synthetic file produced Win32 122 on the zero-size query and identical 172-byte descriptors through exact and 4096-byte requests on the same handle; close returned. The prior 108-source failed sample was not retried. Actual 108-source lengths, full Windows AccessCheck, protected custody, implicit I/O and joint R1-R8 remain unknown. No candidate publication, execution or budget credit. Formal Native starts 0, quota 1. See R56_GUARD_SIZED_DESCRIPTOR_CONTROLS_ACTUAL_V1.md.

## V346 - Historical descriptor matching and 20-variant optimistic bound

A separately held protected guard binary outside the failed 108 sample had a 160-byte descriptor matching its earlier digest. Historical readbacks match 94 of the 108 guard rows by path, identity, size, file digest and that descriptor digest; remaining 14 are unmatched. A new SDDL-created synthetic object attempt failed with Win32 1307 before creation and was retained. Holding V338 components fixed and optimistically granting both unpublished H/W savings and maximum possible descriptor saving, twenty complete Driver reads still yield 34173716 requested bytes, 619284 above 32 MiB before other costs. This only excludes the specified conditional route. Formal Native starts 0, quota 1. See R56_GUARD_DESCRIPTOR_HISTORICAL_MATCHES_ACTUAL_V1.md.

## V347 - Integrated V17 source staging

Staged 16 V17 source files after verifying V16 protected readback hashes, integrating the isolated H and W changes and rebinding loader specs and H validator hash. Fifteen Python files compiled for syntax, all 15 loader specs matched, loader remains default closed. H explicitly deletes verified lock bytes after use; actual peak memory remains unmeasured. First build input failed Python parsing before any statement; successful subsequent stage preserved. No protected publication, import, formal execution, issuer or joint budget qualification. Formal Native starts 0, quota 1. See R56_DIRECT_SOURCE_V17_STAGING_ACTUAL_V1.md.

## V348 - V17 nonformal four-role binding

One new ordinary staged fixture ran ROOT/H/L/W through loader preparation and stopped each before admission. Four original process handles matched live image, creation and terminal identities; all exited zero, communicate collected both streams and all initial processes were in the tool Job. Gate closed behavior and post-stage hashes passed; W frozen nominal membership scoped to self-constructed catalogue. Loader self-reported 677771 read-request bytes, excluding external/implicit costs. No formal issuer, admission, Driver main, protected publication or full R1-R8 qualification. Formal Native starts 0, quota 1. See R56_DIRECT_V17_NONFORMAL_BINDING_ACTUAL_V1.md.

## V349 - V17 protected publication and independent readback

One elevated CREATE_NEW publication produced 16 V17 protected files, 306357 bytes, and independently verified publication manifest and cleanup. One ordinary-token readback checked same file identities, complete hashes, EOF, effective access and exact namespace; its original process and streams reached terminal. Readback explicit 283 calls and 415213 requested bytes are preparation costs, not a formal joint budget. Default loader remains closed; issuer, prebirth custody, closure and R1-R8 remain unknown. Formal Native starts 0, quota 1. See R56_DIRECT_V17_PROTECTED_PUBLICATION_ACTUAL_V1.md.

## V350 - V17 protected source four-role binding

Four ordinary roles directly prepared the published V17 sources and stopped at parser before admission; all exited zero, same original process identity and stream EOF were observed, and all began in tool Job. The default loader gate refused, 16 protected file hashes matched after the fixture, and loader self-reported 677771 requested bytes. No Driver main, formal issuer, prebirth custody or full resource proof. Formal Native starts 0, quota 1. See R56_DIRECT_V17_PROTECTED_BINDING_ACTUAL_V1.md.

## V351 - V17 guard identity snapshot rebind

Rebound 16 V16 rows in the 108-source observation list to V17 protected publication and independent readback identities, leaving 92 prior snapshot rows unchanged. Known guard payload, loader and mandatory-source length deltas sum to 192 requested bytes under V346 fixed conditions; conditional optimistic excess is 619476 before rebuilt guard and omitted costs. This is a cross-time snapshot, not a same-window custody or formal budget proof. Formal Native starts 0, quota 1. See R56_DIRECT_V17_GUARD_REBIND_PLAN_ACTUAL_V1.md.

## V352 - V17 sized descriptor native guard build

A research fixture rebinds 16 of 108 source rows, all role command paths and loader hashes to V17 and incorporates the scoped-sized-descriptor candidate. GCC strict build succeeded; the new binary is 279261 bytes, 194 more than V11. Candidate was not executed or published; actual descriptor lengths, same-window protection, issuer and full R1-R8 remain unproven. Formal Native starts 0, quota 1. See R56_NATIVE_GUARD_V17_SIZED_STAGING_ACTUAL_V1.md.

## V353 - V17 sized guard stale ABI identity and source correction

One distinct nonformal V17 guard fixture held 108 sources, checked security twice and produced four role records, but the outer validator rejected ROOT because the embedded ABI identity remained V16. Original status remains UNKNOWN_OR_FAIL. Offline decoding recovered four streams, each with the same stale ABI identity and 19 same-mapping status zeros. Guard descriptor requested bytes were 18336 initial plus 18336 final, 848064 below the corresponding fixed 4096-byte requests; all other costs and formal resource admission remain unknown. A separate identity-fixed candidate compiled but was not run; no retry. First ledger construction failed after report creation, before snapshots; corrected construction preserves report. Formal Native starts 0, quota 1. See R56_NATIVE_GUARD_V17_SIZED_ATTEMPT_AND_IDFIX_ACTUAL_V1.md.

## V354 - Protected publication of V17 identity-fixed guard

One CREATE_NEW publication produced the identity-fixed V17 guard, 279387 bytes, with independent ordinary-token readback of same identity, full digest, EOF, effective access and namespace. Publisher and readback original processes reached terminal with confirmed closes; readback explicit 46 calls and 294508 requested bytes are preparation only. The corrected guard was not executed, and prior stale-identity UNKNOWN remains preserved. Formal Native starts 0, quota 1. See R56_NATIVE_GUARD_V17_IDFIX_PUBLICATION_ACTUAL_V1.md.

## V355 - Corrected guard static command binding

Four embedded Windows command lines parse to the exact corrected child payload and intended roles, and each complete UTF-16 command appears once in the published binary. All 19 mapped paths/identities and 108 source paths match the observed V17 list; previous V16 ABI identity is absent from the payload. This is static only, not a retry or live custody proof. Prior UNKNOWN remains; issuer and R1-R8 unknown. Formal Native starts 0, quota 1. See R56_NATIVE_GUARD_V17_IDFIX_STATIC_BINDING_ACTUAL_V1.md.

## V356 - V17 lean preadmission origins and conditional floor

New H/L/W preadmission snapshots each observed 73 unique absolute paths; W module-definition and main-import-only observation found 77. Six compression diagnostic files were absent, but full workload closure and same-window custody are not proved. Under stated fixed V338/V17 conditions, optimistically removing those six sources from guard and both certificates plus all remaining descriptor charges, then adding observed self-pin and mandatory 76 artifact identity/EOF plus 20 directory enumeration charges, leaves 33649953 bytes, 95521 above 32 MiB before unlisted costs. No formal Driver main or admission. Formal Native starts 0, quota 1. See R56_DIRECT_V17_LEAN_ORIGINS_AND_BUDGET_ACTUAL_V1.md.

## V357 - Bounded final path controls and V18 staged

A bounded UTF-16 final-path candidate passed 13 real Windows same-handle synthetic cases, including Unicode and a length-expanding casefold fallback; fallback is separately charged. V18 integrates the candidate in 16 staged sources, loader remains closed. Under explicitly optimistic V356 source and cost assumptions, 76-file success-path saving is 117296 bytes; after facade rebind, minimum remaining descriptors, six control identities/EOF and relaxed witness lower bound, named requests still exceed 32 MiB by 4394 before other costs. No formal admission or Native. See R56_V18_BOUNDED_PATH_AND_CONDITIONAL_FLOOR_ACTUAL_V1.md.

## V358 - V18 protected publication and role binding

One CREATE_NEW publication produced 16 V18 protected files, 306886 bytes. Independent ordinary-token readback checked identities, hashes, EOF, access and exact namespace. Four ordinary role probes used protected V18 sources and stopped before admission; all exited zero with same original process identity and streams collected, and all began in the tool Job. Loader self-reported 679887 requested bytes, 2116 above V17; external and implicit costs remain. Formal issuer, prebirth custody, dynamic closure and R1-R8 remain unknown. Formal Native starts 0, quota 1. See R56_DIRECT_V18_PROTECTED_PUBLICATION_AND_BINDING_ACTUAL_V1.md.

## V359 - V18 ABI mapped-file positive and negative control

One new nonformal child loaded the protected V18 ABI while the parent held read-only V18 and V17 files and passed read-only sections. Same-mapping status was zero for V18 and 0xC00000D4 for the distinct V17 object despite equal file digest. File identities, full digest, EOF, child original process, streams and closes were recorded. This covers one image only; no formal issuer, full closure, Job or R1-R8 proof. Previous UNKNOWN not rerun. Formal Native starts 0, quota 1. See R56_V18_ABI_SAME_FILE_NEGATIVE_CONTROL_ACTUAL_V1.md.

## V360 - Bounded directory ABI and conditional budget correction

An isolated 1024-byte bounded directory-info ABI and facade passed seven same-handle synthetic directory cases and three mocked failure controls. A separate six/long-name fixture failed during long-name creation; six intermediate results were not persisted, original UNKNOWN retained without retry. Review found a 68-byte omitted ROOT source rebind delta: V357 conditional excess is 4462, not 4394. Adding conditional directory source-rebind cost/saving and previously omitted ROOT second complete H read gives a conditional excess of 60132 before other costs. Formal Native starts 0, quota 1. See R56_BOUNDED_DIRECTORY_ABI_AND_BUDGET_CORRECTION_ACTUAL_V1.md.

## V361 - V19 bounded-directory source staging

Staged 16 V19 source files after verifying V18 protected readback hashes, integrating the scoped bounded-directory ABI, FileFacade and ROOT wiring, and rebinding loader specs and H validator hash. Fifteen Python files compiled for syntax, all loader specs matched, and the gate remains closed. No protected publication, staged role execution, issuer or joint budget qualification; six/long sample UNKNOWN remains. Formal Native starts 0, quota 1. See R56_DIRECT_SOURCE_V19_STAGING_ACTUAL_V1.md.

## V362 - Share and parent-rename synthetic controls

One scoped NTFS same-process synthetic set observed Win32 32 for existing writer versus read-only guard, guard versus later writer, and guarded file rename. Guarded parent rename returned 5 without a parent pin and 32 with a parent pin. A separate no-handle parent rename succeeded while a child opened with full sharing also produced error 5; attribution of the first parent error remains unknown. No formal source-byte reuse or full closure proved. Formal Native starts 0, quota 1. See R56_SHARE_AND_ANCESTOR_RENAME_SYNTHETIC_ACTUAL_V1.md.

## V363 - V19 directory ROOT control, protected publication and binding

Seven new synthetic directory cases exercised V19 extracted ROOT directory statements with staged new ABI/facade, including extra-name rejection and directory close; prior six/long UNKNOWN not rerun. One CREATE_NEW publication produced 16 protected V19 files, 309355 bytes, with independent ordinary-token identity/hash/EOF/access readback. Four ordinary role probes stopped before admission and exited zero; all began in tool Job. Loader self-reported 688572 requested bytes. Formal issuer, prebirth custody, dynamic closure and R1-R8 remain unknown. Formal Native starts 0, quota 1. See R56_DIRECT_V19_PROTECTED_PUBLICATION_AND_BINDING_ACTUAL_V1.md.

## V364 - Bounded AccessCheck buffer candidate

Two real same-token/descriptor controls showed equal granted access and privilege results for 20 versus 1024-byte buffers, with zero-size query reporting error 122 and 20 required. A bounded fallback guard candidate compiled and six mock branches passed, without guard execution. Under explicitly optimistic V360 assumptions, 102 sources times two no-fallback checks could save 204816 request bytes; 632-byte binary growth leaves 144052 bytes conditional headroom before unlisted costs. Source pruning, real 102-source behavior, issuer and full R1-R8 remain unproved. Formal Native starts 0, quota 1. See R56_GUARD_ACCESSCHECK_BOUNDED_CANDIDATE_ACTUAL_V1.md.

## V365 - Three Protection SDK constructor reads

V19 ROOT, H and L each invoke the unchanged Protection constructor, whose supplied reader must return and SHA-check the full 187148-byte original SDK. The ROOT mandatory-source SDK pin is a distinct later read; the guard and observed H/LW certificate sets omit this SDK. Adding these three previously unlisted requests (at least 561444 bytes) to the optimistic V364 listed floor yields 33971824 bytes, 417392 above 32 MiB before other costs. This is conditional on the stated route and not a general impossibility. Formal Native starts 0, quota 1. See R56_THREE_PROTECTION_SDK_READ_BOUND_ACTUAL_V1.md.

## V366 - Synthetic read-only shared section comparison

Three baseline processes independently read and hash 187148 synthetic bytes; three subsequent processes hash bytes from a pagefile-backed section materialized once. Read-only section rights were checked and write mapping denied in parent/children. Observed explicit file-request comparison is 561447 versus 187149 bytes, difference 374298; sample creation, implicit/pagefile I/O, total memory, concurrency, trusted issuer and failures are not bounded. No real SDK, formal roles or Native. See R56_SHARED_SECTION_SYNTHETIC_CONTROL_ACTUAL_V1.md.

## V367 - Guarded real SDK shared-section scoped control

One ordinary supervisor held the protected SDK and parent with matching identities and first/final security; it read and SHA-verified the 187148-byte SDK once, copied bytes into an unnamed section, removed write access, and three sequential independent consumers verified the same digest via read-only handles. The SDK was not executed and no formal actors or Policy/Approval were read. Supervisor self-reported 86 named calls and 216873 requested bytes, excluding setup, streams, memory and implicit/pagefile I/O. No trusted issuer, concurrency or R1-R8 proof. Formal Native starts 0, quota 1. See R56_SDK_SHARED_SECTION_SCOPED_CONTROL_ACTUAL_V1.md.

## V368 - Guarded SDK shared section concurrent control

One ordinary supervisor held and SHA-verified the protected SDK and parent; three independent read-only section consumers were simultaneously live at a barrier, each verified the digest and denied write mapping. All then exited zero, streams and handles closed. Summed per-process working snapshots were 75874304 bytes; summed individual peaks through respective barrier samples were 82825216 bytes, not exact simultaneous or full-lifetime peaks. Named parent requests 118 calls/217839 bytes exclude startup, streams, pagefile and failure costs. No SDK execution or formal roles. Formal Native starts 0, quota 1. See R56_SDK_SHARED_SECTION_CONCURRENT_CONTROL_ACTUAL_V1.md.

## V369 - Bounded read-only SDK section ABI controls

A research-only ABI adds a fixed-size read-only section copy with saved map/copy/unmap evidence. V1 lacked a distinct copy-fault field when unmap also failed; V2 corrected it. Real synthetic section controls passed; test-only injected dual fault retained both errors and a view, followed by one explicit successful unmap. Three concurrent consumers then used the V2 ABI to copy and hash actual guarded SDK bytes, with views unmapped before the barrier and handles retained readonly. No SDK execution or formal actors. ABI loading, startup, pagefile, memory peaks, issuer, full R1-R8 and failures remain unproved. Formal Native starts 0, quota 1. See R56_ABI_READONLY_SDK_SECTION_CONTROLS_ACTUAL_V1.md.

## V370 - Diagnostic SDK section reader controls

A one-attempt diagnostic reader retains unresolved native frames and reserves mapping and buffer resources. Its initial normal control stopped on a fixture buffer type error; original UNKNOWN remains without retry. A distinct injected dual-fault branch retained the view and confirmed one explicit unmap. A separate guarded SDK concurrent control passed with three independent readers; total logical mapped source bytes were 561444 and per-consumer buffer reservations sum 1122888. Formal integration remains false; mapped-byte budget semantics, implicit I/O, issuer and full R1-R8 are unproved. Formal Native starts 0, quota 1. See R56_SDK_SECTION_READER_CONTROLS_ACTUAL_V1.md.

## V371 - Diagnostic SDK section ROOT-H-L handle chain

One ordinary supervisor held and verified the protected SDK and parent while three nested diagnostic role-named processes passed a read-only section ROOT-H-L, cleared inherited flags and independently verified the SDK digest. Original child process identities, streams and section closes were recorded. Total logical mapped source reservations were 561444 bytes and buffer reservations 1122888; formal byte accounting, implicit I/O, issuer, full memory and failure tails remain unknown. Diagnostic reader formal integration stays false; prior normal UNKNOWN preserved. Formal Native starts 0, quota 1. See R56_SDK_SECTION_CHAIN_DIAGNOSTIC_ACTUAL_V1.md.

## V372 - V19 lean 17-variant local origin observation

One nonformal 108-source/17-image fixture completed four role exits and 17 prior-passing synthetic variants. W observed imports of all six optional compression-related modules; precise trigger and timing remain unknown. The two extension modules were held but excluded from image same-object checks. No source or budget credit follows. Guard reported 2905 calls and 24202167 requested bytes; complete joint accounting remains unknown. Formal Native starts 0, quota 1; historical UNKNOWN preserved. See R56_V19_LEAN_WORKLOAD_ORIGINS_ACTUAL_V1.md.

## V373 - V19 observed six-source conditional cost

The 17-variant local W observation found six optional imports. A protected source-level path through Driver argparse and shutil is consistent with the untimed events. Under the V365 fixed model, restoring one full guard read for all six adds 344129 bytes and yields 761521 bytes conditional excess; restoring the guard and two original certificate passes yields 1449779 bytes conditional excess. More costs and formal closure remain unknown. Two workload-loaded extension modules lack an observed same-object image comparison in the 17-image fixture. Formal Native starts 0, quota 1. See R56_V19_OBSERVED_SIX_CONDITIONAL_COST_ACTUAL_V1.md.

## V374 - SDK reuse best-case under six-source restoration

Assuming the strongest possible zero-cost reuse eliminates all three 187148-byte constructor reads, the V373 guard-restored scenario remains 200077 bytes over 32 MiB, and the guard plus two unchanged certificate passes scenario remains 888335 bytes over. Timing, issuer, source-byte accounting, implementation, other costs and formal feasibility remain unproved. These are conditional arithmetic bounds. Formal Native starts 0, quota 1. See R56_SDK_SHARE_V19_SIX_BESTCASE_ACTUAL_V1.md.

## V375 - Selective certificate reuse crosswalk

A static comparison matches 59 prior H certificate rows and 70 prior L/W rows to the separately observed V19 guard. Eight common non-six files account for 1876629 bytes over 24 hypothetical H/L/W full rereads; eliminating those at zero cost would leave 426850 conditional headroom under the V373 guard-and-two-certificate restoration model. Current roles still reread them. V19 formal certificate rows, qualified same-window issuer, equivalent validation and all replacement/failure costs remain unproved; no actual credit. Formal Native starts 0, quota 1. See R56_V19_SELECTIVE_CERTIFICATE_REUSE_CROSSWALK_ACTUAL_V1.md.

## V376 - Eight references observed in V19 H/L/W

The V16 candidate certificate crosswalk and V19 guard intersect with all three nonformal H/L/W final module-path snapshots in 45 paths. Eight selected paths excluding the six optional modules correspond to 1825479 bytes over 24 hypothetical role rereads and 375700 bytes conditional headroom before replacement and other costs in the V373 model. The V375 bootstrap external file was absent from the three snapshots and is replaced by collections/__init__.py. Prior candidate records remain intact. Actual role certificate rows, trusted same-window issuer, identity checks and budgets remain unproved. No formal savings or activation. Formal Native starts 0, quota 1. See R56_V19_OBSERVED_EIGHT_REFERENCE_ACTUAL_V1.md.

## V377 - Existing admin console read-only momentary identity

Two existing PowerShell processes 14132 and 7764 were queried through same process handles. Both were live, outside Job, same user, elevated primary-token processes; each recorded creation FILETIME matches its earlier binding. Query handles were closed. This momentary observation does not establish a trusted issuer, current retained process custody, formal source continuity or R1-R8. No target process launched, credential read or ACL changed. Formal Native starts 0, quota 1. See R56_EXISTING_ADMIN_CONSOLE_READONLY_ACTUAL_V1.md.

## V378 - Current top-level phase reason reconciled

The top-level phase_reason was still describing the old V20 four-phase preflight. Checked the attempt10 scoped synthetic acceptance and the separate 156-check formal two-case acceptance, and corrected only that summary. CC02 subgoals PASS within their frozen scopes; G2 remains INCOMPLETE, Native qualification and formal R56/28-54 remain NOT_RUN, Native starts 0 and quota 1. Historical events retained. See G2_PHASE_REASON_CURRENT_EVIDENCE_V1.md.

## V379 - Eight candidate references in nonformal guard window

Verified that all 108 compiled plan rows match the guarded source manifest and that the same nonformal guardian completed all first/final checks and closes. H, L and W each observed the eight candidate module paths within that guardian process lifetime, with original role time and EOF evidence. Role paths alone do not prove loaded Python object identity; trusted issuer, formal certificates, prior writable mappings and full joint accounting remain unknown. Formal Native starts 0, quota 1. See R56_V19_EIGHT_GUARD_ROLE_WINDOW_AUDIT_V1.md.

## V380 - Post-workload extension image binding

One distinct nonformal guarded run completed the 17 previously passing T02-T12 synthetic variants, retaining prior UNKNOWN attempts untouched. After W completed the workload it enumerated 19 images and compared the actual loaded _bz2 and _lzma image objects with read-only sections of the held guarded files; both same-object checks returned zero, with no extra images in the final census. Four roles exited zero with EOF. Guard named calls 2887/read requests 24203531; post-census 20 native calls/43012 buffer requests are separately recorded. No formal issuer, dynamic closure, R1-R8 or formal budget credit inferred. Formal Native starts 0, quota 1. See R56_V19_POST_WORKLOAD_IMAGE_BINDING_ACTUAL_V1.md.

## V381 - Nonformal guarded eight-source receipt delivery

One new nonformal guardian held 108 sources and issued four bounded inherited-pipe receipts carrying eight selected source references, per-role PID/birth and source-plan digest while each child was suspended; sent and recipient records matched the original process identities, and four roles exited zero with EOF. Fifteen in-memory negative controls passed, and W completed 17 local variants plus post-workload extension image checks. Receipts total 8434 bytes; four high-level reads reserve 16388 bytes. Guard named calls 2897/read requests 24205524. Pipe raw bytes were not independently archived. No trusted issuer, formal certificate, dynamic closure, complete R1-R8 or budget credit inferred. W wrapper initializes zlib/base64 before its audit hook. Formal Native starts 0, quota 1; historical UNKNOWN unchanged. See R56_V19_GUARDED_RECEIPT_ACTUAL_V1.md.

## V382 - Independently reconstructed raw guard receipts

In one new nonformal guarded attempt, all four role-received pipe payloads were emitted as hex, independently extracted to four raw files, and matched byte-for-byte against reconstructed source references and the actual PID/birth values. Total receipt bytes 8435; raw copy write and offline reread each 8435 bytes; four high-level reads reserve 16388 bytes. Guard reports 2942 calls/24222892 requested bytes; full native pipe, initialization, failure and joint costs remain unknown. All roles and 17 previously passing local variants completed, and W post-workload image comparisons passed. During V3 staging the V381-locked staging script was inadvertently edited; its exact original bytes were restored and all 99 V381 items reverified, though its modification time changed. Formal issuer, source closure and R1-R8 unproved; no budget credit. Formal Native starts 0, quota 1. See R56_V19_GUARDED_RAW_RECEIPT_ACTUAL_V1.md.

## V383 - Receiver birth identity before workload

An in-memory counterexample showed the prior nonformal receiver accepted a syntactically valid but wrong creation time; its supervisor would detect the mismatch only after role completion. A successor uses the fixed native ABI to verify its own PID and creation FILETIME before Driver import or workload. Seventeen negative controls passed; four roles in one new nonformal guarded run confirmed their true identity before work, retained raw receipts, exited zero with EOF, and W passed 17 local variants and post-workload extension mapping. Identity checks add eight named native calls and 128 bytes of buffer requests across roles; guard recorded 2914 calls/24223340 read requests. An initial build stopped on a trigraph warning with no executable; the escaped successor compiled and ran. The check occurs after Python/runtime initialization and does not prove trusted issuer, preinitialization continuity or complete R1-R8. All 95 prior V382 locked items matched; no formal budget credit. Formal Native starts 0, quota 1. See R56_GUARDED_RECEIPT_BIRTH_BINDING_ACTUAL_V1.md.

## V384 - Bounded receipt writer and cancellation control

The prior nonformal receipt used synchronous WriteFile before the suspended child resumed; CreatePipe buffer size is a suggestion and a full pipe can block. A separate real synthetic control observed timeout, successful CancelSynchronousIo, thread termination and Win32 995; possible partial pipe delivery remains unknown. An extracted exact helper passed 12 mocked paths; two earlier mock builds failed clobbered-variable warnings without executables. A new nonformal guarded run used bounded writer threads, preserved UNKNOWN if terminal status or receipt-pipe creation was unconfirmed, and completed four roles and 17 local W variants. Guard recorded 2911 named calls/24223312 requested bytes; normal helper delta is 16 calls and 16 return-buffer bytes for four roles, with one extra writer thread peak and 1709 extra binary bytes. Thread stack/R5, other pipe failures, external unknown custody, issuer and joint R1-R8 remain unproved. Prior 109 V383 locked items matched. Formal Native starts 0, quota 1. See R56_RECEIPT_BOUNDED_WRITER_ACTUAL_V1.md.

## V385 - Eight protected Python 3.12 inherited-handle identities

A parent held eight candidate source file objects and passed inherited duplicates to the protected Python 3.12.14 child. Its fstat device and inode matched the full FileIdInfo volume and low 64-bit file identifier for all eight, whose upper file-id halves happened to be zero; first/final parent identities and all closes were recorded. A separate interpreter sample showed eight mismatches against the legacy 32-bit volume tuple despite matching low 32-bit volume and file index. No general 128-bit or other-filesystem equivalence is inferred. Under the stated normal path assumptions the existing H/L/W checks retain 294 explicit Python metadata calls; only 72 open/read/close calls are potential substitution candidates. No source content was read by these controls. Prior 129 V384 items matched. Formal issuer, certificate, dynamic closure, R1-R8 and budget credit remain unproved; formal Native starts 0, quota 1. See R56_EIGHT_PY312_STAT_IDENTITY_ACTUAL_V1.md.

## V386 - Actual ordinary guard access and elevated console comparison

While the actual nonformal guard held 108 sources, the same-user non-elevated caller obtained and closed query, duplicate-handle, VM-write/operation and WRITE_DAC process handles; no handles were duplicated and no memory or DACL changed. A controlled X marker then caused the guard's expected RELEASE_BARRIER refusal, exit 1 and 108 file/19 section closes; its raw UNKNOWN_OR_FAIL state is preserved and no role started. Separately, the same ordinary caller obtained query but received Win32 5 for the other three masks on two existing elevated consoles. The observations concern different targets/windows and the denial mechanism is unknown. The current guard explicitly refuses elevated primary tokens; an elevated successor with a linked ordinary access-check token is needed and remains unqualified. Prior 11 V385 items matched. Formal Native starts 0, quota 1. See R56_GUARD_LIVE_ACCESS_ACTUAL_V1.md.

## V387 - Protected elevated guard candidate and independent readback

An elevated guard successor requires the current user primary token to be elevated and admin, then uses its checked linked ordinary token for source AccessCheck. Seventeen mocked token branches passed, and one actual ordinary-token run refused before source reads. A unique protected directory and 286854-byte diagnostic executable were published using the existing Windows elevation path; publisher and independent ordinary readback confirmed matching file identity, SHA-256, EOF, protected DACL and ordinary access. The preparer was in a Job. Actual elevated guard execution, ordinary access isolation of that guard, formal issuer, dynamic closure and joint R1-R8 remain unproved; no formal budget credit. Prior 17 V386 items matched. Formal Native starts 0, quota 1. See R56_ELEVATED_GUARD_PROTECTED_READBACK_ACTUAL_V1.md.

## V388 - Elevated guard V1 failure and linked token V2 candidate

One nonformal elevated V1 guard stopped before source opens and roles with original UNKNOWN_OR_FAIL, error 5; its linked token close and original process termination were confirmed. The 21 security-call count is consistent with the linked TokenType query/check but does not distinguish query failure from non-primary type. A separate existing elevated console produced a same-user non-elevated TokenImpersonation at SecurityIdentification level; it cannot retroactively identify the exited guard token. The distinct V2 candidate accepts either a primary linked token or an identification-level impersonation token, retains same-user/nonelevated checks and reports token stage. Twenty mocked paths and a real ordinary-token refusal passed; V2 has not yet been protected-published or executed elevated. Prior 51 V387 items matched; V1 unknown preserved. Formal Native starts 0, quota 1. See R56_ELEVATED_GUARD_LINKED_TOKEN_CLASSIFICATION_ACTUAL_V1.md and R56_ELEVATED_GUARD_LINKED_TOKEN_V2_CANDIDATE_ACTUAL_V1.md.

## V389 - Elevated guard V2 extra mapped image, failure preserved

Distinct V2 diagnostic guard was protected-published and independently read back. In one elevated run within the tool Job it validated and closed a same-user non-elevated linked TokenImpersonation/SecurityIdentification token; an ordinary same-user peer could query the live guard but received Win32 5 for duplicate-handle, VM-write/operation and WRITE_DAC. ROOT diagnostic role then exited 1 because its 17 expected images plus C:\Windows\SYSTEM32\apphelp.dll (observed size 678520) were present. The extra actual mapped object was not held or compared. Guard original state UNKNOWN_OR_FAIL remains, 108 first source checks and closes/19 section closes were recorded, but final source checks were not reached. V1 was not retried. Formal Native starts 0, quota 1; complete issuer, closure and R1-R8 unproved. See R56_ELEVATED_GUARD_V2_EXTRA_IMAGE_ACTUAL_V1.md.

## V390 - Current apphelp object and sixteen-reference conditional plan

An independent read-only same-handle control found the current apphelp.dll at 678520 bytes with the previously recorded file ID and SHA-256, trusted owner/protected DACL and ordinary read-only access; it has two hard links. This later object was not compared to the exited V2 role mapping. Unchanged ROOT pin_source rejects this object if directly included because its SDK uses the one-link default. Under explicit fixed-model and nonoverlap assumptions one added full apphelp read leaves the eight-reference hypothetical 302821 bytes short. A draft 109-source/16-reference plan has a 4046/4096-byte fixed maximum frame and a 591824-byte conditional headroom before unlisted costs; 600 role path/status calls are retained and no formal credit is claimed. One initial planning assertion miscounted path components before creating a file; exact count is 84. V1/V2 unknown preserved, prior 37 V389 items matched. Formal Native starts 0, quota 1. See R56_APPHELP_CURRENT_GUARDED_HASH_ACTUAL_V1.md and R56_ELEVATED_109_SOURCE_SIXTEEN_REFERENCE_PLAN_V1.md.

## V391 - Protected elevated 109-source guard nonformal pass

The distinct protected 290541-byte candidate completed 109 first/final source checks and closes plus 20 section closes in one elevated nonformal run within the tool Job. Its linked token was identification-level impersonation, and ordinary peer access allowed query but denied duplicate-handle, VM-write/operation and WRITE_DAC. All four diagnostic roles exited zero with EOF and compared their actual apphelp mappings with the guarded file object; W final census had 20 images and no extras. Sixteen-record raw receipts totalled 16147 bytes; H/L/W observed all selected paths while ROOT lacked traceback.py, corrected in the offline audit without a rerun. W completed the 17 previously passing local synthetic variants with 34 callbacks, 33 injected faults and 827 serialized events. Guard named calls 3193/read requests 24921235; listed partial requests including high-level reserves 27575400, not full R1-R8. Formal source loops and ROOT unique-link gate unchanged, ordinary peer marker not a formal authority. Prior 17 V390 files matched; historical failures/UNKNOWN preserved. Formal Native starts 0, quota 1. See R56_ELEVATED_109_GUARD_LIVE_ACTUAL_V1.md.

## V392 - Pipe creator PID metadata ABI and default-closed protected V20

Two metadata-only Win32 APIs were appended at ABI IDs 53/54, preserving all prior 53 IDs and frame logic. One independent inherited anonymous/named pipe control after writer close returned the creating parent PID and matched its actual process creation time; invalid handles retained Win32 6 and four wrong output lengths rejected before dispatch. This identifies creator metadata, not every writer or authority; anonymous applicability remains platform-specific. A sixteen-record worst-case frame is 4046 bytes, plus issuer birth 4086, plus both issuer PID/birth 4110 over the 4096 cap. A default-closed V20 sixteen-file package containing the ABI was protected-published and independently read back; eleven source files unchanged, other Python changes only namespace/hash binding. New physical IDs need guard rebinding. Sender identity, keeper-death containment, source-sharing activation and joint R1-R8 remain unproved. Prior 122 V391 items matched. Formal Native starts 0, quota 1. See R56_PIPE_PEER_ID_ABI_ACTUAL_V1.md and R56_DIRECT_V20_PROTECTED_READBACK_ACTUAL_V1.md.

## V393 - Standard source custody handoff with planned keeper termination

One ordinary synthetic control transferred a seven-byte source handle, the original leaf process object and both unique reader handles to the observer before ACK. Keeper then confirmed original readers closed and was terminated exactly once as planned; the leaf remained live. Observer source duplicate still denied write open with Win32 32. Only after original leaf exit zero, two independent EOFs, raw stream saving, source ID/digest/EOF verification were duplicates released; write open then succeeded without writing. No new Job objects were created. The keeper had consumed zero leaf bytes, so arbitrary in-flight reader loss and observer death remain outside this sample. Scaling the listed identity/size/duplicate/close pattern to 109 sources has 654 call components, 6976 return-buffer bytes and 109 source-handle peak before other obligations, not a full bound. Prior 76 V392 items matched. Formal Native starts 0, quota 1; formal issuer, source sharing and R1-R8 unproved. See R56_SOURCE_CUSTODY_HANDOFF_CRASH_ACTUAL_V1.md.

## V394 - Actual V20 109-source observer custody

A distinct protected guard rebinding sixteen V20 objects exported all 109 held source handles. Its elevated original observer duplicated every source object before release, verified full file identity, length/shape, held copies through all known role and guardian terminals, saved/fsynced a 55394-byte pre-release record and then confirmed all copies closed. Actual custody native calls 872, metadata requests 12208 bytes, source-copy peak 109 and final live count zero; source bodies were not reread by observer. Four diagnostic roles exited zero with EOF and V20 image-object checks passed; W completed 17 local variants, 34 callbacks, 33 faults and 827 event records. Guard calls 3005/read requests 24920731; listed partial requests including high-level reserves 27587104, not whole R1-R8. All processes remain in tool Job. This is a normal actual 109-source transfer; the prior one-source crash control remains separate, unknown descendants would retain copies, and observer death/formal tree/source substitution remain unproved. Prior 12 V393 items matched. Formal Native starts 0, quota 1. See R56_V20_CUSTODY109_LIVE_ACTUAL_V1.md.


## V395 2026-12-01T18:47:52.229627+08:00

# R56 V20：109 项来源守卫受控终止对照

V2 局部对照通过。提升监督者复制并首态核对 109 个实际来源句柄，独立创建合成叶进程。
普通同账户对端的查询允许，复制句柄、写内存及改 DACL 请求均返回 Win32 5。
守卫收到零个 G 字节，在叶已就绪后按计划终止一次，退出码 0xCC02CAFE。
监督者持副本期间，同一 direct_loader.py 的写打开返回 Win32 32；叶继续存活。
叶随后收到事件并退出 0，守卫和叶四路原始流均已封存，各自取得 Win32 109 EOF。
109 项末态元数据与首态相同；关闭前回证已 flush/fsync，再释放全部副本。
之后同一来源文件的写打开成功并核对原 File ID，正文写入为 0。

来源副本段：872 次调用、12,208 字节元数据请求。再计释放后的同物检查为 875 次、12,264 字节。
流读取请求及实际原文长度另列 audit_actual.json；这两项局部账尚未合成全部 R1–R8。

V1 原始 UNKNOWN 保留：末态映像查询返回 Win32 31，验收代码索引 image 时发生 KeyError；
其叶等待超时退出 1。独立处置先复制保管 109 源、核对两个原进程柄的终态，再一次终止保管进程，
封存关闭前证据并释放副本。V1 的未封存流保持 UNKNOWN。
V2 采用新源码、新目录和新单次槽；末态依赖持续持有的原柄、信号、原生 PID 和精确创建 FILETIME，
另行登记末态映像查询的 Win32 31。原历史源码及受保护守卫保持原字节。

该对照覆盖独立监督者存活、其自行创建的叶进程和预 G 保管段。
监督者死亡、正式 H/L/W 进程树、任意在途消费和可信 Job 外入口继续待证。
正式 Native 启动 0 次、剩余 1 次；R56 正式 14/20 与原 28/54 继续 NOT_RUN。G2 保持 active。



## V396 2026-12-01T19:00:37.742481+08:00

# R56 本机标准创建入口能力

新增实测：提升调用者经本机 Win32_Process.Create 创建了 PID 35592，
创建 FILETIME 为 134405962857137738 的 Python314 诊断进程。
真实主令牌 Type=1、Elevated=1、AppContainer=0，实际 IsProcessInJob=False。
父方在进程存活时绑定 WMI 返回 PID 和创建时刻，完成 ACK 后经所持查询/等待柄确认退出 0，随后关闭柄。
提升调用者的原 PowerShell 子进程句柄、真实退出 0、双路 EOF 和原始 stdout/stderr 已封存。

WMI 暴露 PID。父方随后打开的查询/等待柄明确登记为后取句柄。
正式 ROOT 的原创建句柄须由该宿主在后续 CreateProcessW 时取得并持续保管。
本对照仅查询自身状态，无正式 Native/Job 创建、凭据读取、保护副本发布或服务/策略修改。
WMI 子进程的 stdout/stderr 未被该 API 捕获，其本地有界身份回证用于此能力样本。

对照差异和失败原样保留：显式 CreateFlags 的 V1 返回 21、无 PID；默认标志普通进程对照通过；
普通 WMI 再 runas 的提升子进程处于某个 Job，来源未定，其验收为 UNKNOWN；
提升调用者 V1 受继承的 launcher.slot 新鲜性检查冲突影响，缺少内层回证；
V2 仅修正该内外层门归属及外层缺回证封存，取得本次正向结果。
四份 WMI Create 返回记录已落盘；缺回证的提升 V1 调用量保持 UNKNOWN 0–1。

来源守卫、16 项完整回证及 109 源保管控制继续引用 V394/V395。
正式接入仍需受保护宿主源码、原生进程及流柄、初始化前来源连续性、
可信一次派发状态和完整 R1–R8。正式 Native 启动 0，剩余 1，G2 active、未完成。



## V397 2026-12-01T19:16:38.236892+08:00

# R56 V21：精确两链接系统映像适配

候选仅改变 Protection.protected 和 Protection.pin_source，增加一个冻结引用常量。
仅当 apphelp.dll 的路径、长度及 SHA 完全匹配时进入专用分支，再检查实际 File ID、
链接数精确为 2、首末元数据、可信所有者、受保护 DACL 和普通令牌无变更权限。
其余来源使用原单链接分支，AST 比对通过。完整正文 SHA、EOF 和原文义务保持。

22 项纯内存边界控制通过，覆盖错误路径/摘要/身份/长度/链接数、首末变化、
目录权限失败和异常时已返回句柄的登记。随后，一个普通本地 Py312 子进程在既有工具 Job 内，
用 V20 实际 SDK 和本进程自身的普通令牌执行两个候选方法，固定只读对象检查通过。
没有令牌模拟、凭据读取、提升、管理服务调用、保护目录发布或 ACL 修改。
该对照跳过 Protection 构造函数及正式进程树；其资格范围保留在这两个方法。

真实对象 678520 字节，File ID 5eecea8decea5eb16e422200000001000000000000000000，
SHA-256 055a5f86aae369ab44d0deebac7cc2104b4ab328718f3c028625bd63984cba32。
所有者为 TrustedInstaller，普通有效权限 1179817，links=2。
方法实测 34 次调用、688137 字节请求；完整局部 SDK 账 56 次、690865 字节，句柄峰值 4，最终活体 0。
进程退出 0、原进程柄终态及双路 EOF、stdout/stderr 原文和关闭前记录已封存。

新增成功路径为 4 次元数据查询、96 字节请求及对应 4 次时限查询。
新增规范证据记录 251 字节。该记录外围封装、写入/flush 和全 R3/R5/R7/R8 仍需进入同一构建的账。
原 47 次历史样本使用另一套上下文；本轮没有用两者差值宣称节省。

完整 V21 静态包 16 文件、311191 字节，较 V20 增加 1836 字节。
所有语法、15 项 loader 长度/SHA 绑定、H 对 L 的摘要绑定及规范化 AST 对照通过；ABI 原字节保持。
_QUALIFIED_LOADER_READY=False。V21 保护副本尚未发布，目标 File ID 保持待定。
现有 V20、历史源码、历史锁及实际 ACL 原样保留。

下一步工程缺口仍为正式来源读取等价凭据的权源/发送端及窗口绑定、受信独立入口、
初始化前来源连续性和全 R1–R8。精确两链接候选解决结构性拒绝分支，正文读请求节省为 0。
正式 Native 启动 0、剩余 1；正式 R56 14/20 和原 28/54 仍 NOT_RUN。G2 active、未完成。



## V398 2026-12-01T19:55:54.558040+08:00

# R56 具名来源凭据：V398 进展与实际停点

实际前置通过：接收方持有由 CreateNamedPipe 服务端缩减到 0x120089 的副本。
写端关闭后，客户端 PID 和精确创建时刻核对成功，固定 7 字节原文及 Win32 109 EOF 保留。
原服务端含 WRITE_OWNER 的 V1 对照已拒绝并原样保留；该原柄未交给接收角色。

V2 发送端二进制已按 CREATE_NEW 发布并独立回读；File ID 为
ea66413a664109314d011c00000001000000000000000000，249168 字节，
SHA-256 2fdbd965f590548b82e456abe74a9f0f9776d4afe0ecaa3fdd2d9686ccca7a6b。
新目录/文件的保护 DACL 和普通只读权限检查通过，现有文件及 ACL 保留。

一次 V2 实际守卫对照停在 ROLE_PIPES，错误 535。四个接收角色创建调用为 0；
pid=0 的 ROLE_RESULT 是失败占位记录。守卫原进程柄确认退出 1，stdout/stderr 均已封存并取得 EOF。
由于接收者形状验收拒绝，监督者曾保留 109 个副本。独立处置依据已封存的原终态及零接收者证据，
先接管、首末核物，再一次结束保管进程并释放副本，最终活体 0。原尝试保持 UNKNOWN。

定位对照实际观察：同一组普通令牌管道的三个句柄上 GetKernelObjectSecurity 均成功，
描述符有效、实际长度 204，而 LengthNeeded=0。V2 把该值当成失败；当次守卫缺少逐调用返回三元组，
其确切 Boolean/LengthNeeded 继续 UNKNOWN，当前判断由计数停点、源码和独立同类观测共同支持。

V3 只修正描述符成功返回的长度确认和即时错误捕获，保留所有者、DACL 保护及普通 GR 限制。
严格编译通过，249904 字节，SHA-256 ed0871a9eeefb0b745afcf03ef8bb87601e5f931a467a79d00cfc252475b7712。
V3 尚未发布或运行，目标物理身份待定。原 V1 编译失败、V2 源码、保护副本和失败回证均保留。

V3 纯对照：52 项报文、115 项正常/首次失败路径、6 项所有权异常通过。
完整 16 项原文记录及发行者创建时刻的最长帧 4086/4096 字节。
接收端模型原生调用最多 105、请求 7010 字节；四角色正常合计 396、27680 字节。
正常 V3 具名管道设置候选 66 次、6208 字节。导入、源码读、stdin 包装关闭、编码、
独立封存、全 R3/R5/R7/R8 和正式路径剩余成本另计，这些局部数值尚非完整联合账。

下一步：按新版本实际来源核验和单次资格门推进 V3 的独立发布/回读及元数据诊断，
以新回证决定来源凭据的权源/窗口接入。沿用持续工程授权，保留工具 Job 边界；
历史 V2 额度不恢复，原尝试不重跑。正式读取门保持，证据抵扣为 0。
正式 Native 启动 0、剩余 1；R56 14/20 和原 28/54 仍 NOT_RUN。G2 active、未完成。



## V399 2026-12-01T21:14:04.753547+08:00

# R56 V3：发布后只读复核与启动前静态准备

V3 的 CREATE_NEW 单文件发布完成，发布进程退出 0，原进程柄关闭，发布器登记句柄活体 0。
新增一个保护子目录和一个文件；现有文件及其 ACL 保留。
文件 D:\G2-CC02-FormalHostCode-V1\G2_R56_NAMED_RECEIPT_ISSUER_V3\guard_fixture.exe 为 249904 字节，File ID ea66413a66410931a4011c00000001000000000000000000，
SHA-256 ed0871a9eeefb0b745afcf03ef8bb87601e5f931a467a79d00cfc252475b7712。

本轮随后收到新的边界提示，已将新增实验进程停在启动前，并询问本轮是仅只读/静态，
还是继续冻结的 Job 内单次元数据诊断。尚未收到该问题的明确答复；此前持续授权原样保留，
本记录没有新增案例批准事件。

之后只读复核由普通工具令牌执行，候选二进制未加载。文件、子目录和保护根三项均回读
首末 File ID/长度/属性、路径、DACL 和自身普通令牌有效权限。文件同柄读 249904 字节并确认 EOF，
5 次请求共 249905 字节，SHA 与发布记录一致。所有复核句柄已释放。
有效权限结果的直接主体是当前工具的普通令牌；发布器的关联普通令牌记录独立保留。

新控制器源码和命令已经准备。15 项纯收尾模型通过：正常四子进程、已知单子进程失败、
零子进程加 pid-zero 占位包均要求真实原终态/EOF 再释放；缺失终态、缺失 EOF、来源元数据改变
或关闭效果不明时保留 UNKNOWN。关闭前先封存记录，关闭失败保持单次尝试。
这些模型仅验证收尾准入和顺序，没有生成真实接收器回证。

V3 元数据诊断启动 0 次，四接收角色启动 0 次，尝试额度 1 次尚未使用。
启动包为 R56_NAMED_RECEIPT_V3_DIAGNOSTIC_PACKAGE_V1.json，状态为范围澄清待定。
历史 V2 UNKNOWN 和全部旧来源保持原样。正式来源读取抵扣仍为 0，全 R1–R8 继续 UNKNOWN。
正式 Native 启动 0、剩余 1；R56 14/20 和原 28/54 仍 NOT_RUN。G2 保持 active、未完成。



## V400 2026-12-01T21:41:36.706073+08:00

# V400：只读费用复核与固定缓冲计费候选

调度器本轮实际返回 blocked；本轮按普通消息完成已授权的只读/静态工作。
上一轮运行边界澄清没有明确答复，V3 新诊断及正式 Native 均停在启动前。

新增静态结果：同一构建的列明请求合计 25049706 字节，距 32 MiB 的算术差值为 8504726。
描述符容量及无回退路径来自 V394，守卫输出排空、短读、导入、外围采样、失败和正式工作负载等仍需计入。
该差值属于条件账，完整适配及实际超额状态继续 UNKNOWN，正式抵扣为 0。

监督者快照漏计已定位：两个快照共六个原生接口调用，原路径缓冲参数容量共 131144 字节。
新候选保持六次调用，在当前冻结守卫映像名域内使用 512 WCHAR 并逐项收费，共 2120 字节。
相比校正后的旧容量减少 129024；与旧账的零收费比较时，新账需补 2120，负向抵扣为 0。
九项纯内存控制覆盖原输出等价、失败返回、边界及收费前拒绝。
旧泛化 helper、原冻结入口和原启动包保持原字节，新候选没有启动。

PE/COFF 实际布局核实 `.bss` 虚拟段 317584 字节，三块互不重叠的输出缓冲共 311072。
另外列明调用链数组 143360 字节。此处记录静态预留范围，实测 RSS/Commit 和完整并存峰值仍待证。
Native R3 的 approved_limit 仍为 null；CC02 其他实验的额度没有迁作本阶段资格。

来源副本计数器中的 872 次收费另有 109 次 GetCurrentProcess 调用未纳入；
守卫 fs_calls、安全/加密 API、角色原生调用和 Python 显式 I/O 的单位仍需统一。
完整逐项表与 PE 符号见 R56_NAMED_RECEIPT_V3_STATIC_COST_AUDIT_V1/actual.json 和 report.md。

本轮实验/接收器启动 0，提权/管理服务调用/保护目录发布/实际 ACL 变更 0，凭据读取 0。
正式 Native 启动 0、剩余 1；R56 14/20 和原 28/54 仍 NOT_RUN。完整目标保持未完成。



## V401 2026-12-01T23:26:05.033310+08:00

# V401：调用归因与分维度计费复核

本轮调度器返回 active。运行边界澄清仍待答复，本轮仅编写纯数据工具、运行纯内存控制并读取既有归档。
现有 V3 二进制、冻结启动包和运行目录保持原字节，候选/接收角色新启动为 0。

R54 的 R2 单位要求按主体和 API 操作分别计数，来源请求、文件写入与物理 I/O 保留独立含义。
现有 Bridge 明确说明 io 是联合显式账户，win32 是重叠的原生子集；两者直接相加会重复。
新增校验器按照 actor/PID/创建 FILETIME/phase/occurrence 标识调用，保留多个视图的关联。
契约预留/收费单位另列；API 返回 FALSE 仍计一次，调用前已拒绝计原生零次，但审批/尝试额度不恢复。
未决调用保持 0-1；匹配的 UNKNOWN_INTENT -> RETURNED 只细化同一次调用，不生成额外调用。

28 项纯数据对照通过：重叠视图、不同阶段、PID 重用、代码身份冲突、重复记录、缺失请求、
未知调用及预留单位均逐项验收。生产计数器和正式采集格式尚未接入这个工具。

读取 SHA 已锁定的 R56_ABI_PIPE_PEER_ID_CONTROLS_V1 旧回证，按已有串行记录顺序重放：
15 条原生返回、4 条原生分派前拒绝，已知该 ABI 子集的请求容量为 64 字节。
该重放保留旧归档的端点/平台适用范围和非正式身份，未升级任何发行者资格；
导入、父进程、非 ABI I/O 及完整进程树不在这 15 条记录内。

当前 V2 失败守卫只有 fs/security/crypto/clock/pipe 标量，未给出每次调用的共同身份。
因此保留各原值，合并后的真实原生调用总数继续 UNKNOWN，实际超限状态也继续 UNKNOWN。
新的最小证据字段已列明；未来若补充采集，需要同时计入新增记录的 R3/R6/R7 与失败收尾。

正式 Native 启动 0、剩余 1；V3 诊断启动 0、剩余 1。
R56 14/20、原 28/54 仍 NOT_RUN；完整来源权源和联合 R1–R8 未闭合，整体目标未完成。



## V402 2026-12-01T23:45:02.116603+08:00

# V402：原 G2 目标验收索引

完整目标保留：CC02、CC01/CC02 联合容量与来源、实际 Windows Native Job、R56 正式14/20、原28/54及论文级可复核证据。
两项完成范围均已回读实际最终验收及其来源，整体仍未完成。

| 验收对象 | 当前结果 | 证据与边界 |
|---|---|---|
| CC02 合成四阶段 | 冻结范围已完成 | Attempt10 四阶段及自身 R1–R8 PASS；进程重建范围 |
| CC02 正式两案 | 冻结范围已完成 | 实际 CASE_A/B、156 项 PASS；预期资源行拒绝、Approval 正文未读；Native 仍独立 |
| CC01 输入域和四函数 | 局部完成 | 真实 APPROVE、R62 源码保持；B-H/完整运行费用和原静态边界矩阵尚待 |
| 来源保管/恢复 | 局部完成 | 109源正常交接及守卫受控终止局部通过；监督者失效和正式树未闭合 |
| 正式发行者回证 | 待证 | V3 已发布及只读核物，当前真实接收器启动0，正式读取抵扣0 |
| 合格入口和连续 RSS | 待证 | loader 默认关闭；原创建柄、初始化前连续性、独立强制限制与尾部仍需真实资格 |
| 全 R1–R8 | 待证 | 八项正式 approved_limit 均为 null；条件请求差值不能承担整体准入 |
| 原生 Job 资格 | NOT_RUN | 正式启动0、剩余1；P/H/L/W 与 R/O/I 仍需独立验收 |
| R56 正式14/20 | NOT_RUN | 单个 W 顺序20变体；17个局部变体及独立 T13/T14 不能拼成正式批次 |
| 原28/54 | NOT_RUN | 原监督器仍 pin 旧 Driver；新的一常量绑定候选尚未部署及重新绑定证书 |
| 论文级完整闭环 | 局部证据 | 历史正例/失败/UNKNOWN保留；原目标的实际完整运行与联合最终验收尚缺 |

源码中还保留 ROOT 七项和 inner 五项独立证明标志；本索引仅枚举，不把这些12个源码标志
与 R56 Oracle 的原始功能要求混同。当前正式执行模板仍未获资格，其未来 joint_proof 等目标路径没有实物。

本轮修复原28/54的一个来源前置：只在新研究目录候选中把监督器 DRIVER_SHA 改成已冻结的 R51 Driver 摘要，
完整函数/类 AST 及其他字节一致。原监督器、Driver、测试、资源/审批/时限/证据门保持原样。
新候选仍需实际 policy、证书、解释器及未来部署来源绑定，不具当前执行资格。

旧 FINAL_ACCEPTANCE.md 保留历史时间线；本文件和同名 JSON 是本轮按原目标逐项核验的当前索引。
当前运行边界问题未答复，V3 新诊断和正式 Native 均停在启动前。
本轮候选导入/实验启动/测试运行/保护发布/ACL改动/凭据读取均为0，整体完成标记保持false。



## V403 2026-12-01T23:50:43.784092+08:00

# V403：当前运行边界待答，自动 Goal blocked

当前实际 get_goal 为 active 后，已完成三轮同条件核查：V401、V402、V403 的运行范围答复均为空。
可独立推进的本阶段只读/静态事项已完成并冻结；当前新启动槽仍为空，新增实验和正式 Native 为0。
本轮完成阻塞审计后，Goal 服务已返回 blocked，此文件只记录该服务结果。

停止点：是否启动已冻结的 V3 单次元数据守卫/接收器诊断。此前全权工程授权保留；
最近边界提示所对应的当前运行范围尚需研究者明确。没有新增批准事件，没有将自动续转解释为表决。

研究者可明确选择“后续仅只读与静态”或“继续冻结的 Job 内单次诊断”。
后一项仅推进该次诊断，其余来源资格、完整 R1–R8、正式 Native、14/20 和原28/54仍按实际证据推进。

V3 诊断0启动、剩余1；正式Native0启动、剩余1。旧失败、UNKNOWN、源码、保护副本和锁保持原状。
原 G2 目标与验收范围保留，完成标记 false；本轮没有追加实验或变更系统环境。



## V404 2026-12-02

# V404：研究者选择仅只读与静态

客户端日期：2026-12-02（Asia/Shanghai）。研究者普通消息原文：“- **仅只读与静态**”。
当前运行范围问题已得到真实答复，登记为 READ_ONLY_STATIC_ONLY；当前待答状态结束。

后续范围为读取已有材料、静态源码/产物核查，以及审计和决定文档。
V3 新诊断、候选源码导入/执行、动态测试、凭据读取、保护发布、ACL/服务/系统变更、正式 Native 及回归派发保持关闭。
历史全权授权和批准事件保持原字节；当前较窄范围适用于后续行为。
旧冻结启动包保留历史内容，由本新决定承接当前状态；没有新增正式运行批准事件。

Goal 服务本轮实际返回 active。完整 G2 原目标保留，执行相关验收继续待证，完成标记 false。
V3 诊断0启动、剩余1；正式Native0启动、剩余1；R56 14/20 和原28/54仍 NOT_RUN。
后续只读/静态核查可继续；如未来范围发生变化，按届时真实指令另行记录。



## V405 2026-12-02

# V405：R8 超时与保管职责只读审计

2026-12-02，当前范围 READ_ONLY_STATIC_ONLY。本轮只解析已封存源码和既有回证，候选导入/执行、测试及实验启动为0。

## 源码定位

| 职责 | 源码事实 | 当前可支持的结论 |
|---|---|---|
| C 全局截止检查 | GetTickCount64 的120秒检查在选定工作项之间执行 | 同步 API 本身及所有保管路径的时长仍需资格证据 |
| 放行屏障 | 同步 ReadFile 读取一个G字节 | 本地没有独立的等待上界 |
| 回证写线程 | 1500ms等待、取消请求、2000ms等待 | 未确认线程终态会进入持续保管 |
| 单角色收集 | 每角色30秒协作检查 | 覆盖该收集循环，完整全局终态待证 |
| 强制停止 | TerminateProcess后 WaitForSingleObject(INFINITE) | 原柄保留，但全路径完成时间没有由该参数建立 |
| Python观察 | communicate(timeout=35)超时后，继续无timeout的communicate | 观察超时维持同一实际对象，未产生重跑 |
| UNKNOWN保管 | C与Python均存在持续保管分支 | 资源和证据保留；与120秒完整完成之间的职责仍待闭合 |

## 强制停止后的具体证据缺口

C 的 done 分支在等待成功后设置 terminal=true，随后关闭原进程/线程柄。
在关闭和 emit_role 之前，该分支没有重新执行 GetProcessTimes/GetExitCodeProcess，
也没有最后一次排空/EOF确认。exited=0 与 exit=259 可以来自初始化默认值，
外部不能据此判断实际仍存活或已成功完成。监督者按缺失终态/EOF保留UNKNOWN，符合其当前资格门。
未读流内容在读柄关闭后不能仅从摘要恢复；已有原文前缀与完整性状态应保持各自含义。

## 旧实际记录的范围

此前 V2 非正式守卫在创建接收角色前退出1，角色创建为0。保管者持续保留109份副本，
之后独立处置核实并释放，最终活体0。该保管者的创建/退出FILETIME差值为176.1793903秒。
记录没有把这一差值绑定到正式R8的单调时钟根；该次也未执行正式Native。
因此这里登记归档观察，正式R8是否超限继续UNKNOWN。

## 后续工程所需证据

需要同一权威纪元、全部拥有者的终止/等待/尾部职责、关闭前的真实进程返回、
独立保管的费用和允许的UNKNOWN结果。若持续隔离保管与严格120秒完成的定义不同，
须由真实合同决定承接，当前静态审计不替换其含义。

本轮保持所有源码、旧回证、保护副本和系统配置原状。R8批准值仍为null；
V3诊断与正式Native均0启动、各剩余1；整体目标继续未完成。



## V406 2026-12-02

新实证授权已绑定冻结V3单次元数据组件；直接来源/描述符/未用启动槽复核通过。正式Native和回归不自动准入，失败/未知零自动重跑。


## V407 2026-12-02

# V407：V3 单次实证结果

冻结入口完成一次，状态 PASS_SCOPED_ACTUAL_NAMED_ISSUER_METADATA。
守卫和四个元数据角色均退出0，原进程身份/创建与退出时刻、stdout/stderr原文和双路EOF全部核对。
发行者PID/出生时刻/提升主令牌/SID/保护映像绑定一致，接收柄权限精确0x120089。
四帧完整16项记录合计16299字节，逐帧原文与SHA封存。
109来源的守卫首末检查及关闭通过；独立复制109份，关闭前记录已同步，最后活体0。

守卫读取请求24796771字节，已与同一次原始数据精确对齐：
原列固定部分24757625 + 写线程退出码查询16 + 原文排空38546 + Peek查询584。
接收端原生调用396、请求27680；副本段872收费/12208字节；自身映像固定20收费/250073字节。
这些独立部分仍需并入包括启动、导入、流收集和外围所有者的完整账，标签计数不能直接相加。

同一监督者单调事件区间为1.4804798秒，范围从GUARD_PIN_ISSUED至SUPERVISION_TERMINAL；
前缀初始化及最后封存不在该区间。该次正常路径完整终态通过，全部失败域的R8资格继续待证。

旁路R5观察命令因PowerShell未解析无路径限定的脚本名而未执行，原始工具错误已保留。
本次R5记UNKNOWN缺测，缺测值不写0；本次诊断不会为补内存样本而重跑。
后续内存/强停观察须采用独立具名、独立额度的合格夹具，并分别报告覆盖范围。

V3额度已使用1、剩余0；原V2 UNKNOWN保留。正式Native启动0、剩余1，正式14/20和原28/54未运行。
本结果证明当前构建的具名元数据绑定及来源保管正常路径；正式来源复用和全R1–R8仍未闭合。



## V408 2026-12-02

## Material Passport

- Origin Skill: academic-research-suite / experiment-agent
- Origin Mode: validate
- Origin Date: 2026-12-02
- Verification Status: ANALYZED
- Version Label: g2_memory_terminal_v1

## 本轮实证范围

两个独立具名控制各运行一次，固定触页16MiB。沿用普通基础设施宿主和私有Py312，合成数据不含生产业务或原件。
109项来源在创建前按冻结目录核验并持有，原进程柄覆盖整个观察与终态采集，全部来源最后释放。

| 案例 | 退出码 | 保持分配时当前WS | 终态生命周期峰值WS | 终态当前WS | 终态峰值Pagefile |
|---|---:|---:|---:|---:|---:|
| NORMAL_RELEASE | 0 | 31330304 | 31330304 | 32768 | 25763840 |
| PLANNED_STOP | 3422704898 | 31309824 | 31309824 | 32768 | 25726976 |

数值单位为字节。终态查询成功且峰值保留，但当前工作集已降至32768字节。
这两条实际控制反驳“终态当前工作集能够上界该进程完整生命周期峰值”的断言；它们未证明连续内存强制限制。
正常/预定停止的身份、真实退出码、原始stdout/stderr及EOF均在原柄释放前确认。
所列单调时间只覆盖定义的案例区间，全部失败路径的严格120秒合同继续UNKNOWN。

## 统计与复现状态

每案例n=1，描述性记录；未计算p值、置信区间或总体效果。未为复现而重跑已完成额度。
Reproducibility: CANNOT_VERIFY — repeated-run verification not performed。冻结源码、输入、命令和原始输出可供未来独立审签复现。
Fallacy Scan: 11/11 checked；详细逐项评估见同名JSON，固定构建/输入域和工程迭代局限保留。

## 研究结论索引

原件恢复、来源正常保管与受控停止、终态采集和预算适用条件的证据分级见 G2_EMPIRICAL_RESEARCH_CLAIMS_V1.json。
V3原诊断R5旁路缺测仍保留，本独立夹具只补充观察接口与收尾方法，未替代该次缺失样本。
正式Native0/剩余1；14/20和原28/54尚未运行，完整G2目标未完成。


## V409 2026-12-02

当前工作集 V2 两案各运行一次。恢复前回读 32 MiB 工作集上限，子进程首次采样和触页后均保持同一设置。
正常退出 0，计划强停退出 3422704899。原句柄确认进程身份、真实终态和双路 EOF 后释放，109 项来源首末一致，最后活体 0。
两案生命周期峰值均为 33558528 字节，高于设置 4096 字节。该构建的两次观察直接反驳设置值等于精确测量上限的断言。
父级原生工作 1412 次、收尾 111 次。把已包含的 12 次计划强停至关闭调入收尾时，为工作 1400、收尾 123。
显式读取含请求预留 24952312 字节，两次 ABI 各请求 34305 字节。外层启动器和系统隐式 I/O 继续待证。
组件原始回证与验收见 G2_PRE_RESUME_WS_CURRENT_BUILD_V2/actual.json 和 G2_PRE_RESUME_WS_CURRENT_BUILD_V2_ACCEPTANCE.json。
正式 Native 0/余1，V3 余0，两套正式回归仍为 NOT_RUN。G2 调度 active，项目验收未完成。


## V410 2026-12-02

R56 V22 默认关闭候选收集 ROOT/H/L 原持有句柄上的 PID、出生时间、退出时间和退出码，
并分别检查 stdout/stderr 的原文前缀与 EOF。冻结 V21 保留。
一项固定子进程强停对照通过，原始双流各 18 字节、退出 3422704901、原句柄已释放；
七项确定性对照覆盖身份不符、拒绝前零调用、首路失败后继续第二路及禁止重复末轮等。
三个终态观察点合计至多增加 6 次明示原生调用，请求预留 120 字节。
双路末轮仍采用至多 68 次 Peek/Read 的原条件上界，隐式与外围成本另外待证。
同一根时钟下的全路径 R8、外层 UNKNOWN 保管、整树 R5、正式来源与全 R1–R8 继续待证。
本轮局部对照 1/剩0；正式 Native 0/余1、V3 余0、正式14/20及原28/54未运行。


## V411 2026-12-02

V23 修订 ROOT 四份控制文档及 H 源码的重复读取，使用同一受保护原件句柄核完后返回正文。
固定受保护 V20 H 文件 62034 字节上比较两条路径，调用 33→19，显式请求 134126→71647。
本项实测差额 62479 字节，其中正文和EOF请求 62035 字节。八项逻辑对照通过。
子进程原柄退出0及双路EOF、实际原字节和最终句柄释放已核。
V23 固定 H 的适用路径可去掉62273字节正文及EOF请求，其他四份正式输入长度待定，V23尚未发布。
早期在内存保留的H正文至多62272字节，正式整树峰值及未计成本继续待证。
局部对照使用1剩0，正式Native 0/余1，V3余0，两套正式回归未运行，G2继续active。


## V412 2026-12-02

独立普通私有Job提交对照配置单进程128MiB、合计192MiB。两子进程恢复前实际归属、144字节限制回读及身份已证。
A96和B48提交成功。A持有时B的56MiB请求返回1455，A释放后B的同长请求成功。B的后续32MiB请求返回1455。
拒绝后峰值Job报告229928960字节，比配置201326592高28602368。此为实际报告计数反例，内核内部原因待证。
两子进程原身份及退出0已证，A双路EOF，B双路EOF UNKNOWN。首轮B原记录保留、无重跑。
核对监督者相同PID/出生/映像后一次处置，实际退出3422704903，观察句柄已关闭。
V2只修复归属列表的已关闭编号复用，定向替身通过，新的实际Job/子进程为0。
正式Native 0/余1，V3余0，两套正式回归仍未运行。完整G2继续active。


## V413 2026-12-02

正式S35对P已经取得原柄终态内存值，但未与Policy P分项比较。
S36候选在既有字节来源和额度核对后记住P分项，完整收流及产物采集后再判断Local结果。
峰值/原柄终态/批准额缺项拒绝，工作集或PeakPagefileUsage各自按批准P数值比较。
编译器/W4/WX通过；实际四个固定控制均有原柄终态、双路EOF和关闭回证。
八项分类对照包括限额内、等于、各超1及缺失字段。终态判定不新增Win32或读取请求。
控制器具名静态上下文增24字节，O1候选EXE增512字节，报告字段形状相同。
整树连续内存资格、最终入口和联合资源账仍待证，V36未发布。
Native 0/余1，V3余0，两套正式回归未运行，G2继续active。


## V414 2026-12-02

以当前V227 Entry固定的Root实际来源，向后绑定S36长度、SHA及未来路径，向前重绑Entry的Root长度与SHA。
初版包含搜索拾取早一代头文件，封存而不采纳。V2显式优先使用V227夹具，逐项校对编译器包含文件。
Root验证新版本接受、旧版本及单字段错配4项拒绝；Entry通过新形状和9项错误挡门。
四项附加正反对照及两项读取比较共6个隔离进程，原柄终态及双路EOF齐备。
S36 263680，Root 242176，Entry 248320。若各仅完整读一次且其他项不变，具名读请求增512字节。
三个未来保护文件未发布，发行者、真实源保管和联合R1–R8仍待证，八类批准数值仍null。
Native 0/余1；V3余0；两套正式回归NOT_RUN；G2继续active。


## V415 2026-12-02

通过Windows标准提升流程，按精确清单CREATE_NEW发布S36、Root和Entry保护对象，754176字节。
发布者原柄PID/创建/退出时刻和退出0，已知柄0；三个对象分别完整读回、File ID、SHA及DACL核验。
实际普通主令牌再次同物读回，三次写打开返回Win32 5，已知柄归零。
发布准备的显式SDK请求1559598读、754176写；普通复核777799读、0写。正式运行未消费本项准备费用。
三份实际File ID接入未生效输入/Manifest草稿并逐一核对13条摘要边。
入口活体、实际发行者和最终受保护控制输入File ID尚未知，原2MiB/32MiB及八项批准null保留。
正式Native 0/余1，V3余0，两套正式回归NOT_RUN，完整G2继续active。


## V416 2026-12-02

对当前Entry诊断映像绑定Keeper V416，正常出生摘要与受控错误摘要分别实际启动一次。
正案报告掩码2295、Entry退出1191184631，负案于接管前拒绝、Entry退出4。两案Keeper退出0。
各案25个继承柄均确认关闭，两个Keeper原句柄终态与双管道EOF、两个Entry原进程及终态文件双EOF已证。
每次192字节合成帧保留4096字节请求账。真实运行时文件与独立发行者仍待证。
曾指定的管理员PowerShell PID7764使用原查询柄读回出生134401724923287145、提升主令牌与Job外，未改变窗口。
该元数据说明现场基础设施仍在线，Keeper组件本身为普通诊断。
正式Native 0/余1，V3余0，两套正式回归NOT_RUN，完整G2继续active。


## V417 2026-12-02

只读Keeper预检发行版已严格构建，诊断模式及普通主体拒绝各一次，后者正文请求0。
无创建进程/恢复线程接口导入。由系统标准提升仅CREATE_NEW发布预检对象37376字节，原句柄证实际退出0。
普通令牌同物回读相同File ID、SHA256与DACL，写打开Win32 5。保护对象单次发布已结清。
预检可绑定自身、11来源及V415三份保护代码，Job外实际单次预检尚未启动。
包装器核绑定7764，当前工具会话的错父分支在创建Keeper及占用槽前拒绝。
正式运行时发行者独立待证；Native0/余1、V3余0及两套正式回归NOT_RUN；G2继续active。


## V418 2026-12-02

当前正式Entry编码/准入原函数组件一进程六对照，原句柄终态0、双EOF和关闭有证。
现有具名其它费用固定时，Entry自身余108825；653条所需108741，654条所需108894。
1000条自身161832局部通过，带原外围82944时联合差53007；只在同一模型下外围上限29937。
Entry→Root两路与Root→S两路为不同文件，旧16384按对应对象独立保留，未重复抵扣预算。
现有算术分离角色费用和真实运行，所有正式完整R6/R7、实际超限与外层用量继续待证。
前一Job外Keeper预检无派发槽/实际回证，余1。Native0/余1、V3余0，原定回归NOT_RUN。


## V419 2026-12-02

核对R57沿用90/115/120受检准入与UNKNOWN保管，未替换为严格全路径完成。
当前Entry最后准入采样前已有两次时钟。旧代码只比较第一次，第二次即使到期仍能下发。
V419未发布候选用第二次结果再作同域截止检查，先验证再生成调用记录。
七组旧新替身对照；旧7次、新2次，五条到期路径无主动作及调用行，两个合法动作各3次时钟。
两对照进程均实际退出0、双EOF、原柄关闭。候选二进制248320字节，已发布Entry未换。
最终stdout、OS调度/迟返和外侧真实同纪元核验仍需补齐。Keeper Job外预检无回证，余1。
正式Native0/余1、V3余0，两套回归NOT_RUN。G2继续active。


## V420 2026-12-02

Entry stdout尾部补显式写/刷新前QPC和刷新返回采样；逻辑转换预留为已发请求，序列化字段沿用。
V1实测旧新相同3438字节，Windows文本输出末尾CRLF。V2保守计每LF的附加字节，
保留实际fwrite逻辑返回。8个受控截止/预算/短写样本通过。成功段增加3个QPC。
两个拒绝步骤不影响独立原句柄和双EOF；五个固定对照工件的真实退出0。
V2新候选248832字节，尚未发布；implicit CRT、系统晚返回与全R6/R8不由此推出。
当前Keeper原单次Job外预检是否已创建回证见验收文件；Native0/余1、V3余0，原定回归NOT_RUN。


## V421 2026-12-02

Entry最终摘要未发布候选从CRT改为一次原生WriteFile，原地转换CRLF，不追加新缓冲。
原V420输出和本次物理写入样本3438字节逐字节相同；时限、物理预留、短写/错误及禁止重发8项通过。
已核成功子路径2次通道/类型查询加1次尾写，最多17原生、8次QPC。摘要为自身写入前快照。
初编C4305源于CRLF字面量转义，V1留证，V2严格编译成功、248832字节。
现有启动横幅的CRT语义另计，唯一尾WriteFile仍可迟返，独立发行者、R6/R8与外侧Keeper继续待证。
正式Native0/余1，V3余0，两套回归NOT_RUN，G2继续active。


## V422 2026-12-02

复用V421原生stdout函数，真实管道合成196656字节，立即读取与过点读取各一次。
立即组原进程退出0，迟读组退出2，原字节SHA一致、双EOF与原柄关闭齐备。
迟读组在截止前Peek看到全部，过点读取前原进程仍活，WriteFile返回晚201.7581ms。
原夹具预设Peek只能部分出现，保留UNKNOWN_NO_RETRY；独立复核只确认上述实测事实。
完整原文/Win32成功不替代同域返回及终态证明。正式R8仍UNKNOWN，Keeper外侧预检等现场结果。
正式Native 0/余1，V3余0，两套正式回归NOT_RUN，G2继续active。


## V423 2026-12-02

三项本地固定进程各运行一次，双路正文逐字节相同，全部退出0、EOF和原柄关闭。
同一QPC分别给出：截止前终态/回读/关闭；截止后同原柄WAIT_TIMEOUT证明超时；
首次终态观测在截止后又无晚活下界，作为UNKNOWN。FILETIME用于身份，不换算为QPC。
两类错误身份/时钟域拒绝支持判据，正式根纪元/观察权源与各角色完整R8尚待。
V417现场Keeper回证仍待，Native 0/余1，V3余0，原两套正式回归NOT_RUN。


## V424 2026-12-02

整理论文工程验证V3，5组结论绑定10份根回证，并核对12个本地链接。
对读取差额、工作集与提交指标、R6候选容量和真实迟返作重新计量；
同样输出/退出的三值反例仅支持证据可区分性，未提出相对通用原进程观察方法的新机制。
V412 B双EOF和V422原始迟读分类维持UNKNOWN，未重跑。完整G2尚未验收。
V417外部Keeper预检无回证，余1。正式Native0/余1；V3余0；原两套正式回归仍NOT_RUN。


## V425 2026-12-02

原28/54当前R51绑定候选增失败后已证终态的一次旧限额尾读，原drain与Witness渲染不变。
独立真实两管道对照用模型状态拒绝未终结/已过点/存在未提交前缀，不读取不写Witness；正向双路22+22字节、
两条完整帧、原read EOF及四夹具柄关闭已证。
实进程夹具观察变量名错误，原始UNKNOWN保留，未执行候选尾读；PID36152原观察者仍在。
仅修正后继夹具源码，未重跑。正式R47/R56/Native未执行，Native余1；Keeper现场回证仍待。


## V428 2026-12-02

现有管理员 Windows PowerShell 重绑后，V417 只读来源预检唯一一轮通过。Keeper 覆盖11提供者和3发布映像，原句柄关闭及双EOF确认。正式发行者仍待资格，Native0/余1。
Runner 工作路径换成相同字节的独立单链接对象；历史审计路径保留原 File ID 和原字节，工作路径 SHA 与 Git 状态保持。
V427/V428 隔离候选增加 T20 分阶段见证和 R47 终态内存门。V427 内存/时钟失败归因模型通过；两轮 T20 模型部分回证保持 UNKNOWN。V428 V01主调用34条事件、0模型写，恢复碰夹具限额，V02未进；未生成正式物理阶段回证。
R56 T01 历史六项缺口对应 V23 使用的 V2 包，现物 File ID/长度/SHA 与 V19 记录相符；同次加载与两扩展实际映像同物仍待。
正式 Entry/Root/S 仍停在发行者和连续保管门。八项正式值仍null，V3余0，原两套回归NOT_RUN；以上增量未修改V425历史UNKNOWN。调度工具仍显示blocked，本次按普通消息执行。


## V434 2026-12-02

V429 严格编译 Entry 收尾候选，正式发行者和其他准入门保持关闭。正常、首次失败及不明保管七项函数模型通过。V434 V2 按同一助手的真实两管道对照，两次同原柄退出0、双EOF、原柄关闭，加持有文件File ID复核。六路正式账、实际发行者与连续保管仍待。
V430 两变体模型校准恢复段471/415次。V431 两变体八份阶段实物49408字节，同柄回读验证全部事件展开与原记录一致。正式两套回归NOT_RUN。
R56 V432在创建前拒绝，守卫启动0。V433重绑File ID编码后首次实际启动一守卫四角色，108/19项原句柄覆盖及双扩展末次映像同物，T01局部1注入、2回调、106见证事件。原外层因继承17变体断言保留UNKNOWN；独立原始回读仅确认本次单变体范围。
正式Native0/余1，Keeper与V3余0，本轮正式额度未改及历史UNKNOWN保持。调度工具仍显示blocked，按普通消息持续推进。


## V437 2026-12-02

V435 V3同新二进制两项实际六路组件，三名受限合成写者各次由原进程句柄确认终态，Job活跃数与列表均清空，六原物完整回读与EOF确认。分别工作210/收尾208次和工作199/收尾218次。原V1编译和V2就绪拒绝保留。
V436将八件T20阶段封存索引绑定原28／54实际main的结果，既有八文件正向及缺项和观测不完整反例通过，正式运行未启动。
V437/V24使R56的ROOT实际pin路径及W来源门要求T01六原物，普通模型检查覆盖缺件、重复、错误File ID和模块路径错配。未发布，保留原20/37/66。实际W原生扩展映像段仍待接线，V433原UNKNOWN保留。
正式发行者和真实Entry/Root/S同次联合账仍缺，八项正式值未改，Native0/余1，Keeper/V3余0，两套正式回归NOT_RUN，Goal active。


## V440 2026-12-02

V439编译新Entry，在派发前、占槽前、恢复前和封存后复用发行者原查询/等待柄。实际原活体、错出生、错PID、原柄已终态四对照通过；原正式发行者和Root资格门保留，不推定实际权源。候选增量工作9/尾3具名调用上界。
V438/V25将两扩展的固定File ID、只读视图、加载映像同物核验接入T01真实W代码路径。受保护V2解释器下单次组件实测两个同物、错File ID拒绝，43/25次已列原生调用，正向43204字节元数据缓冲；实际生产W未创建。V433 UNKNOWN保留。
V440独立回读八件T20原件共49416字节请求，错摘要拒绝，两套正式回归继续NOT_RUN。
Native0/余1，Keeper及V3余0，R1–R8为空；正式发行权源、同次来源保持和联合费用继续待证。Goal active。


## V446 2026-12-02

V441接入受保护的独立发行者出生回证引用和同一尝试匹配，九项合成解析/匹配通过。正式ROOT及发行者实际权源未推定。V442独立诊断发行者与Entry已冻结，现有管理员窗口PID30756仍同一出生，待一次现场独占发布及派发；旧Keeper与V3额度均未用。
V444同一W完整合成20/37/66通过，T01两个扩展在T02之前证实际映像同物，108原件及19节首末完整；原V443变量覆盖导致的UNKNOWN保存。正式V25未启用。
原28/54独立整套模型首次V445在T15预留前先入路径读门，返回TERMINAL_READ_DEADLINE，UNKNOWN保留。V446隔离Runner补截止前置而原判据不变，28/54及T20实物链全部通过，实际合计72748字节。原工程Runner字节不变，正式Source/Runner绑定仍待。
正式Native0/余1，两个正式回归NOT_RUN，八项正式批准值未变。Goal active。


## V450 2026-12-02

V447 ROOT 在开始父来源映射前读取已核自身证明，验原身份、物件及映像范围，九项解析对照通过。V448 S把现有来源复用门改为受保护联合证明绑定同次Root和11项向量，八项对照通过。旧门保留。V447首个编译器参数缺失在V2纠正。
V449按 S→Root→Entry 实际编译依赖绑定精确路径、长度和摘要，总760832字节。待发布尚无正式发行者，现有接通门未放行。
R47固定解释器按原flags启动，只测引导模块和探针导入后映像，36/30项、22项多链接，已见distutils钩子；保留原单链接门，未声称全部闭包。
V442槽及回证继续缺，等待已给的一次现场操作。Native0/余1，Keeper、V3余0；两个正式回归NOT_RUN，Goal active。


## V451 2026-12-02

原28／54冻结无 site 候选。监督器和Driver要求 -S，子命令绑定相同启动参数。V446 Runner原字节复用，语法与限定差异通过。当前带 site 的解释器实际观察到 _distutils_hack，其 .pth 来源与原目录类型门冲突。22 项多链接 Windows 映像仍待同物、保护和连续保管。V446 八份阶段回证及总见证共 72748 字节，观测余量 58324 字节，正式失败容量继续待证。
V435 同一夹具二进制的正常和首次失败回证原流与各六件原物均重新匹配。每次六路263字节。已计量原生工作／收尾分别1262／1248、1196／1308次，其中时钟调用已计。正式发行资格、连续保管、B–H和 R1–R8 联合账继续待同构建。V442 现场槽、结果及原始流未见。
V444 守卫和四角色的原始双流摘要分别匹配，四角色均退出0且双EOF，记录范围仍为具名合成模型。V25十六件候选源摘要匹配，共324872字节，拟保护路径缺失，正式外层保管待证。
正式Native 0／余1，V442 0／余1，旧Keeper与V3余0。两套正式回归NOT_RUN，八项批准值null，G2 active。本轮新增实验启动0。


## V452 2026-12-02

原28／54补齐当前Windows映像物理快照。22个映像各有两个别名，System32与WinSxS各22个，卷号／File ID、原柄首末和完整SHA匹配；正文请求26676934字节，含22次EOF读。当前非提升令牌的44个别名与25个父目录完成DACL最大权限核对。具名变化权限只见C:\可新增子目录，未见删除子项权限。正式加载时映像同物、实际角色权限和原柄连续保管待证。
R56对照V20正向发布与V25候选。16件中11件同摘要、5件变更，拟发布324872字节，比V20多15517字节。四角色已列加载前缀条件账为260次／714429请求字节，正式外层、隐式加载、连续保管及失败账独立待证。V25加载器仍默认关闭。
V449 S 的旧5进程／4 Job字段覆盖S层，Root另证Y的6成员范围。完整同窗须合并Entry、发行者与Y，外层监测也需计价。命名角色同窗8进程／5 Job仅为条件枚举，实际峰值UNKNOWN。Entry与Root均有无限保管分支，正式R8最终处置界待证。
V442同一控制台仍存活，现场槽及原始回证未见。正式Native 0／余1，V442 0／余1，旧Keeper与V3均余0。两套正式回归NOT_RUN，八项正式资源值null，G2 active；本轮新增实验0。


## V453 2026-12-02

Entry以V449为基线，编译通过原Root句柄终态内存候选。收尾先尝试六路封存，然后使用仍持有的原Root柄读取峰值并在释放前记录。失败和缺失样本记UNKNOWN，已有首故障继续保留。增量1次具名收尾、6次计量原生调用（含3次时钟）、80字节元数据缓冲，回报预留加160字节。编译产物仅为obj，完整R5、R8与正式保护构建仍待证。
R56 V25 的T01映像助手核到循环重绑定和bytes转换同窗。具名bytearray载荷条件峰值8196字节，纳入短暂切片和bytes副本后为10240字节。显式调用条件上界536次。正式全链R3仍未闭合，V25正式加载器继续默认关闭。
V442现场槽、原始回证及双流未见。正式Native 0／余1，V442 0／余1，旧Keeper和V3均余0。两套正式回归NOT_RUN，八项正式资源值null，新增实验启动0。G2 active。


## V454 2026-12-02

R56 V25 的 T01 在 MapView 返回未确认、视图尚未登记时，会进入两次 owner CloseHandle。V26 沿用已有 ownership_unknown 防线，阻止这两次关闭，未确认状态写入 W 账本与原始摘要，L 正向验收要求所有登记项已释放。源与保护路径重绑，默认入口保持关闭。
同一提取函数内存对照8项通过。未确认 MapView 的关闭尝试2→0，未确认 section 创建1→0；正向两张映像及四次正常关闭不变。每个既有记录仅增加字段条件宽度198字节，新增具名原生调用0。对照未观察Windows真实效果及退出，完整R3/R7/R8仍待。
V442现场槽与回证及原双流未见，需现场操作者提供后核验。正式Native 0／余1，V442 0／余1，旧Keeper与V3余0，正式两套回归NOT_RUN，八项资源值null。新增Windows实验0，G2 active。


## V455 2026-12-02

原28／54使用固定解释器及V451四项启动参数完成一次普通标准库观察。原进程柄创建至真实退出0，双流EOF、原柄关闭与同一解释器文件首末回证齐。无site启动观察24个初始模块，四项路径，无site-packages。29项直接标准库导入均成功；正式Driver、Supervisor、回归和Job均未运行。
同一安装下17项标准库报告.py路径，其中16项默认缓存实际存在且头部时间戳和源长度当前匹配。-B禁止写入，已存缓存可能读取。实际加载档案仍UNKNOWN。现有受保护R56 PythonV2的解释器及两核心DLL字节相同，17项目录路径15项原字节匹配，sqlite3和unittest缺。两个具名包加SQLite二进制限定清单19文件、2014432字节，完整闭包及同次加载保管仍待。
V455观察已用1、余0，旧V450重跑0。Native 0／余1，V442 0／余1，槽及原始现场回证未见。旧Keeper与V3余0，两套正式回归NOT_RUN，八项资源值null，G2 active。


## V456 2026-12-02

原28／54在研究目录组装源文件版运行时。复用受保护V2快照89件，加入V455具名缺口19件、静态依赖17件及哈希扩展PE声明的libcrypto一件。最终126件、20502528字节，目录精确清单无.pyc。独立普通观察一次，29项直接导入、73项文件来源、5项具名映像路径及SQLite内存查询均通过。原句柄退出0、双路EOF、原句柄关闭、源码对象和摘要首末一致。工作区回读41005308请求字节，正式预算继续独立。
静态后继为拟发布路径重新绑定Driver和Supervisor，须核验python312._pth固定长度与摘要及三项实际搜索路径。原单链接校验AST、执行许可和G4证书门保留。已发布的R56运行时保持，原28／54正式加载和完整保管证据仍待。
V456普通观察1／余0，旧V455重跑0。正式Native与V442均0／余1，V442槽及现场回证未见。旧Keeper和V3均余0，R56及原28／54正式NOT_RUN，八项正式资源值null，G2 active。


## V457 2026-12-02

冻结两个准备清单并回读所有待复制字节。R47 14目录、129文件、20774150正文，包括126件运行时与三件同树受保护代码候选。R56 V26 1目录、16文件、325796正文。父保护目录当前同历史File ID，两目标均未创建。
以旧89件实际发布请求账回交叉核公式。R47三遍正文及EOF请求62322837字节，仅该项超旧准备R2工作29292693字节；正文写入超旧准备R6限3996934字节，命名正常工作9275调用也高于旧8000。需专门准备账，正式合同值未改。
R56 V26派生原V20 CREATE_NEW发布候选，仅重绑叶、清单和实物字节，语法与反向差异通过。原具名计费口径含旧外层预留1069工作调用／1860884读取请求字节。仍待合格提升入口和独立普通回读；未发布或启动。
V442槽及实际原始回证仍缺。正式Native与V442均0／余1，旧Keeper和V3余0，八项正式资源null，两套正式回归NOT_RUN。G2 active。


## V458 2026-12-02

原28／54的单次129文件准备额度形成V458待定包。工作调用10000，工作读67108864，写25165824；具名条件账连同原外围预留9542次／64292764请求读取／21890310写及收尾预留。实际耗时和OS隐式项仍待。发布静态稿含顶部必拒绝，未实施新额度或保护复制。正式八项资源保持null。
V442操作者仍是实际缺项。原PID与出生当前可见，现场槽及原回证未见。将原锁定19430字节脚本的同一已验证管理员控制台命令集中到一份文件，PowerShell解析通过。工具会话当前非提升。
R56独立发布器继续引用V457。正式Native和V442均0／余1，旧Keeper和V3均余0。两套正式回归NOT_RUN，新增实验及保护写入0，G2 active。


## V459 2026-12-02

Native V449检出正式证明顺序矛盾。Entry必须在Root原进程创建前固定manifest摘要，manifest含S实际读取的joint_proof摘要与长度。S却要求这份证明含同次Root真实PID和创建FILETIME。Root再向S转交相同manifest摘要。按现有合同，真实出生后观察不能在出生前进入既定摘要。以产物和引用源码逐边锁定，未触碰正式启动。
最小后继需让既有批准、来源向量与资源配额留在冻结证明中，由合格独立观察者在实际Root原句柄产生后，另绑定同次出生及连续保管。S继续比较原父柄、静态来源向量与独立同次回证。V442诊断可贡献其实际范围，不补V449的Root／S顺序。
V442槽、原始回证未见。R47准备额度UNDECIDED，R56保护发布未发生。Native与V442均0／余1，旧Keeper与V3余0，两个正式回归NOT_RUN。八项正式资源null，G2 active。


## V460 2026-12-02

V449后继S拆分冻结的来源批准与出生后原柄回证谓词。MSVC /W4 /WX编译通过。一次纯内存夹具16项全通过，同一冻结字节分别接收两组独立模拟Root/S出生，互换、缺件、错误创建时刻、摘要或向量、未批准以及旧静态出生字段均拒绝。夹具原柄退出0、双路EOF并确认关闭。
正式S调用显式传NULL以保持门关闭。仍缺实物回证的独立权源、同次受保护交付、原句柄和正常／首故障资源证书。仅对具名标准JSON字段计算宽度，完整回证及各方预算仍待。V442尚未产生原始回证。
纯夹具1／余0，正式Native与V442均0／余1，旧Keeper、V3余0。R47额度UNDECIDED，R56发布未发生，两套正式回归NOT_RUN，八项正式值仍null。G2 active。


## V461 2026-12-02

一次普通同构建控制使用1个Root夹具及2个接收者。V460谓词实际读取独立外层在两次真实出生后交付的帧，同一冻结manifest与joint摘要均保持。两个接收者由同一临时Root原进程的查询／等待副本核身份，匹配退出0，单改原创建FILETIME退出11，Root最终退出0，三份原柄终态与双流EOF齐。首次编译的本地函数名冲突已另版修正，原日志保留。
两条路径各738字节原回证、3次读取／741请求字节。每条接收者身份账10次，直接针对原Root柄7次；原输出Root计数8包含一笔自身映像对照。正式提供者权源、资源全账与加载保管没有随普通夹具通过。归属修订仅解释原计数，原流不变。
普通控制3进程／余0。V442仍缺现场回证，正式Native和V442各0／余1，旧Keeper和V3余0。R47准备额度仍待决定，R56保护发布未见，两套正式回归NOT_RUN，八项正式值null。G2 active。


## V462 2026-12-02

S后继收帧助手复用已有非阻塞消息管道和实际V460计量门，最多每阶段8次探测并要求EOF。一次普通Windows夹具7项通过，匹配738字节，超宽、第二帧、空闭、收帧或EOF超窗、阻塞模式全部按预期拒绝。全部管道关闭，唯一夹具原进程退出0，双路EOF及原柄关闭通过。
正常帧5具名调用／30计量原生调用，已有帧缺EOF 19／114，均不含夹具起始的1次QPC。静态助手条件上限33具名／198计量调用，最多2048字节正文请求、132字节元数据请求，Sleep请求合计上限140ms。实际OS调用完成以及正式外层R1–R8仍无证明。
正式V460仍传NULL，保护来源单独待证。V442现场槽及原始回证仍缺。普通夹具1／余0，正式Native与V442各0／余1，旧Keeper与V3余0。两套正式回归NOT_RUN，八项正式资源null，G2 active。


## V463 2026-12-02

将V462同原字节收帧器接入V460出生校验候选。先有完整单帧和EOF，再用同一既有解析槽核静态批准和原柄字段。真实原始Root及两普通接收者同一构建，匹配退出0，改同一Root创建时刻退出11，Root退出0。两个接收者双读柄关闭，三原进程柄终态及双路EOF齐。
两条实测各738正文，7具名传输调用／42计量调用，加1次夹具初始QPC；身份查询10次另计。旧正式入口仍NULL，试验的提供者权源为固定替身。取得独立现场权源后再推进正式保护交接、B–H与R1–R8完整账。
普通夹具3进程／余0，V442现场槽和原回证未见。正式Native与V442均0／余1，旧Keeper与V3余0。两个正式回归NOT_RUN，八项正式值null，G2 active。


## V464 2026-12-02

R56 V26的独立普通回读器已冻结。历史V20同形16件受保护实例以当前非提升主令牌一次读取，实际对象、DACL、普通权限、原字节SHA、EOF和末态均匹配。原进程退出0、双路EOF、原柄关闭，具名349次／437963字节请求，峰值20柄、终局0柄。直接复制自己的普通识别令牌，无模拟调用或提升。
V26条件预测350具名次／454404 SDK计量请求字节；计量初始化前三份读请求单列上限465679。新版本V26保护发布和原发布进程回证仍缺，实际普通回读尚未发出。V442仍无现场回证，R47准备额度仍待。正式Native和V442各0／余1，旧Keeper和V3余0，两个正式回归NOT_RUN，八项正式值null。G2 active。


## V465 2026-12-02

R56 V26准备器增加现有管理员控制台入口，绑定原PID、FILETIME、映像与提升令牌。对冻结V457准备码持原进程柄、两路有界读取；若终态或收尾未明则保留原柄及UNKNOWN。V1静态稿的保管与请求计数问题在V2修正。V2九项内存对照通过，两条现场命令静态解析通过。
入口采用实际请求量限制，文件／双流具名请求上限466815字节，证据写入147456字节，在V457原外层预留量内；隐式I/O和实际现场费用待证。现有本地控制台尚未执行，V442和R56发布槽缺，现场命令已集中。V464普通回读仍待V26实际发布。
正式Native与V442各0／余1，旧Keeper与V3余0，两个正式回归NOT_RUN，八项正式值null。R47准备额度UNDECIDED。G2 active。


## V466 2026-12-02

S回报补齐三类收帧API名称，V463其余源码及正式NULL门保持。原编码器普通夹具一次退出0、原柄及双路EOF确认，实物字段98字节。Trace类型行保守151字节，33个额外行加名称最多5114字节。
以仍未获批的V8具名账计，若收帧33行全部新增，S自身份额保守证明差额4376；若在既有行额度内，同一具名模型仅名称后余640。若S追加、另存原始帧、管道写和Entry收尾预留均为独立项，全局条件余9257。S源请求中的管道O_READ最多2048，旧条件余量剩11488。完整正式B–H与R1–R8继续待证，实际超限UNKNOWN。
现场V442与R56 V26仍无槽及实测，R47待决定。V466普通编码器1／余0，正式Native与V442各0／余1，旧Keeper和V3余0。两个正式回归NOT_RUN，八项正式批准值null。G2 active。


## V467 2026-12-02

S候选回报已绑定收帧字节数、SHA、EOF与实际判断。V463两份原字节复用，一次普通夹具5项通过。匹配、出生不符、格式坏、缺EOF、无读柄均保持原区分。缺EOF即使完整捕获738字节也拒绝；原柄、双路EOF及实际退出0确认。
具名字段上限189字节，原收帧额度内的CPU散列最多2048字节，不增加具名Windows调用。按历史V8附加项条件账，S缺口4565，全局条件余9068。正式是否超限仍UNKNOWN。
正式门仍NULL，V442现场及R56 V26发布未见，R47额度待决定。普通夹具1／余0，正式Native与V442均0／余1，旧Keeper及V3余0，两个正式回归NOT_RUN，八项正式值null。G2 active。


## V468 2026-12-02

用户恢复G2调度，从V467接续，保留原验收目标。当前工具会话未提升；已将原管理员控制台的V442及R56 V26单次命令和最小回传要求一次发给用户，现场槽与回证尚未落盘。
实际用户回复批准V458的R47准备额度。保留原决定文件，新增批准事件，并冻结129文件、14目录的一次CREATE_NEW计划、发布器、原柄观察入口和事后独立普通回读。具名条件账9545工作调用、64295428工作读取请求字节、21890310写入加收尾预留。现阶段只有静态核验通过，保护发布和普通回读均未启动。
正式Native、V442、R56 V26保护发布及R47准备各0／余1。Keeper和V3余0，两套正式回归NOT_RUN，八项正式资源值null。G2 active。


## V469 2026-12-02

现场R47准备退出0，原进程PID和创建时刻首末匹配，双路EOF、原柄关闭，129文件／14目录发布通过。具名发布账9275工作调用、63516557请求读取字节、20802204请求写入字节，另有明确前置和收尾；计入旧外层预留后仍在已准准备限内。
一次本地普通独立回读通过，143件物理身份、普通权限、DACL、原字节、EOF和末态匹配。具名账3007调用、21820151请求读取字节、峰146柄、终局0柄，读回进程原柄、双路EOF及实际退出0齐。
R47单次准备已用，正式28／54未启动。V442和R56后续命令改为无窗口变量的独立一行，原命令与历史回证保留。正式Native0／余1，Keeper／V3余0。


## V470 2026-12-02

R47普通观察首个预核对因旧系统卷标识字节序不同拒绝，未占槽；同一个ntdll文件号、大小和内容SHA一致，保留旧范围，按规范化标识完成首次实际观察。
实际已发布解释器复用V456导入探针。持续保管151份文件与14目录，实际加载32个映像均同物，其中系统22和保护目录10。73个文件模块来源可见。原进程终态、双路EOF、原柄关闭、文件与目录首末身份及终局0柄齐。
这是独立观察，正式28／54仍未启动。现行单链接门仍需独立对待多链接系统映像，正式G4同次保管、实际联合作用域及费用仍待。V442与R56 V26现场槽尚无。


## V471 2026-12-02

V442现场单次使用，外层保持UNKNOWN_NO_RETRY。原始出生帧、ACK、Issuer与Entry原柄身份和终态、双流摘要／EOF及关闭见证核验。唯一拒绝是观察器要求Entry退出0，实际0x470008FF等于编译源码规定0x47000000或上2303。原观察器末态保护柄复核未到达；当前独立回读两映像同物不能补历史闭合。V442余0，正式发行者资格仍false。
R56 V26保护发布16文件／1目录通过。发行进程终态退出0、双流EOF及原柄关闭齐，一次V464独立普通回读通过。具名回读350调用／454404读请求字节，峰值20柄、终局0。保护发布余0。正式外层独立根身份、初始化前连续保管和R1–R8仍待，原加载开关保持false。
两套正式回归NOT_RUN，正式Native0／余1、Keeper和V3余0，历史回证按原样保留。


## V472 2026-12-02

R56 V26实际已发布代码和V2解释器材料同次保管127文件、11目录。四个普通独立初始化过程真实完成prepare及runtime，17个映像每角色全同物，T01六模块还未导入。四原进程退出0、双路EOF、原柄关闭和全部保管对象首末匹配。
四角色首层具名加载总260次调用、716277字节请求。仅观察初始化，现行false门保持，完整正式外层ROOT原柄/清单证明、全联合账和一个W的20／37／66仍待。V442原UNKNOWN保留，未重试；正式Native0／余1，两个正式回归NOT_RUN。



## V473 2026-12-02

普通 Windows 只读预检完成一次。V452／V470 的22个系统映像各有两个具名硬链接，同卷号和File ID，正文散列、EOF、受信所有者、普通权限及首末身份吻合。25个目录父链的普通权限和首末回证通过。SDK计1668次、27199398请求字节，四个已锁输入另计12次、277007请求字节，峰值71柄、末态0柄。宿主前缀及证据封存另计。R457及项目文件单链接门保持。后继正式G4仍需在同次持柄贯通正式引导到原进程终态及实际映射，正式28／54未启动。

R56 V26源码中的六项T01来源与旧原始回读及V472范围逐项一致。属于跨版本来源核对。正式外层ROOT及同一W的20／37／66仍待，正式R56未启动。Native记录了Entry、Root、S精确停止点。正式发行者、同次独立回执、B–H及八项正式资源值仍待。正式Native 0／余1，V442、Keeper、V3余0，保留原UNKNOWN，调度blocked。



## V474／V475 2026-12-03

V474实际由ROOT挂起创建原S，独立观察者复制核对查询／等待句柄，生效前延迟150480600 ns。写入737字节并确认唯一写端关闭后才发一次ACK。S实际接收同一回执，具名管道5次、含该段时钟等原生31次。ROOT在原S句柄确认退出0和原件关闭，四路EOF。外层随后在终态核对报Win32 31，保留UNKNOWN_NO_RETRY，未重跑正常分支。

V475仅执行尚未到达的首拒绝对照。相同ROOT／S二进制，观察者拒绝后S恢复0次、回执写0次。ROOT退出0，S由原持有者处置后退出86，外层原ROOT与S查询／等待副本各自回读匹配终态、均关闭。四路EOF。两终态映像查询均实测Win32 31，活体映像由原句柄身份延续。两夹具各1 ROOT、1 S；正式Native 0／余1，V442／Keeper／V3余0。保护发行者、正式链及联合容量未通过，正式R56和28／54仍NOT_RUN，调度blocked。



## V476 2026-12-03

R47连续保管普通组件实际执行一次。22个系统映像及各自两个链接、25个系统父链目录，以及129个已发布文件和14目录，在同一次已发布Python进程运行前取得、保管到原进程终态并复核。实际加载32个映像，同物匹配22个系统和10个保护树映像。原进程启动前身份、普通主令牌、终态退出0、原柄关闭及双流EOF齐。工具会话Job状态如实保留，正式G4尚待。

SDK具名工作5293次／49788656请求读字节，收尾48次／9407字节，四份历史输入另计12次／277007字节，峰227柄，末态0柄，组件进程1次。解释器引导、子进程内调用及封存等外围另计。R457单链接校验和正式联合资源仍待接入，同步保留V475及V442 UNKNOWN。正式Native 0／余1，两套正式回归NOT_RUN，调度active。



## V477／V478 2026-12-03

修订R47候选监督器的已知系统映像双链接检查。限定V470所记22条Windows系统文件，绑定完整路径、File ID、长度、SHA-256、双链接、同句柄首末元数据及EOF。逐条真实读取通过。原R457会拒绝实际双链接ntdll；普通项目单链接通过，多链接项目与未列目录保持拒绝。错误摘要、长度、File ID与末态身份反例均拒绝。九项控制通过，22文件具名925次、26679068请求读取字节；候选正常每文件较旧流程新增4项具名调用、4项底层文件信息查询、2次fstat和96字节缓冲请求，外围另计。

V477测试版本引用旧保护路径，V478只重绑候选自身目标路径为r478，所有函数AST一致，另行记录实际SHA-256；原R457和V477保留。候选尚未保护发布。外层V476与新候选的同次绑定、正式G4和联合资源仍待。正式Native 0／余1，V442／Keeper／V3余0，两套正式回归NOT_RUN，调度active。



## V479 2026-12-03

同一普通组件进程中将V478候选22条系统文件检查接入已发布R47解释器。外层在进程出生前至原柄终态持续持有并复核143个保护文件及目录、22个系统映像及别名和25个系统父链目录，也持有工作区候选源码与组件稿。子进程核对22条系统对象，同一进程检查前后32个实际加载映像均同物且集合一致。原进程退出0、原柄关闭、双路EOF，实际工具Job状态保留。该组件未进入正式main，候选尚未保护发布。

外层具名工作5318次／49879052请求读字节、收尾90次／19237字节、四项锁定输入12次／277007字节，子进程候选22项显式检查925次／26679068字节。相加6345次／76854364字节，内层导入与观察调用、OS加载、外层启动和封存仍另计。正式G4和联合资源未闭合，正式Native 0／余1，V442／Keeper／V3余0，两套正式回归NOT_RUN，调度active。



## V480 2026-12-03

R478保护副本的一次CREATE_NEW发布器及现场入口已准备。目标是原保护树中的单个新文件，正文85687字节，SHA-256为713ec86a7e3257436f86db772d04731d59a927a1fb9b6d296dbedeb96edfdd29。发布器复用已核SDK，以原句柄核对源、父目录、普通权限、写入、回读和File ID，留存日志。启动器绑定现有管理员控制台原进程、记录发布原进程与双流。普通令牌两次对不同稿的前置验证均在创建前拒绝，实际CREATE_NEW 0／余1。

独立普通回读已扩展到130文件及14目录，原129文件的发布与读取回证保留。130项清单和重复、摘要、额外对象、路径穿越等四项纯控制通过。工具未发现可操作的管理员窗口，现场命令已发出，等待实际回证。正式G4、Native、R56和28／54尚未完成，正式Native 0／余1，调度active。



## V481–V485 2026-12-03

用户在原管理员控制台执行R478发布。原发布进程PID 38816退出0，原柄终态、关闭及双流EOF齐。目标File ID为ea66413a664109312d111c00000001000000000000000000，85687字节，SHA-256为713ec86a7e3257436f86db772d04731d59a927a1fb9b6d296dbedeb96edfdd29。父目录身份、DACL和普通有效权限首末吻合。SDK具名108工作调用、1次收尾，读280952字节、写87108字节，最终回证另计4次和2658字节。单次发布余0。

独立普通账户回读130文件、14目录通过，原进程退出0、双流EOF、原柄关闭，具名3027次、21913119读取请求字节、峰147柄、末态0柄。外围入口和封存成本另计，正式G4未闭合。

V481以真实本机消息管道对照表明V467回执解析依赖调用方事先认证，虚构不存在的观察者PID可被内部谓词接受。独立实测显示服务端PID在写端关闭后仍可查询。V482候选绑定独立原进程查询／等待句柄及管道创建者PID，真实正常、伪造PID和未绑定三例结果符合预期。V483进一步实测服务端句柄转交后，查询仍显示创建者PID而另一进程实际写入。V484因此保留独立写端保管的关闭门，真实对照确认在证明缺失时拒绝。上述都是普通组件，未证明正式发行者或完整链。V442 UNKNOWN保留，正式Native 0／余1，两套正式回归NOT_RUN，调度active。



## V486 2026-12-03

R478实际保护副本在同一普通组件中与后继树连续保管。进程出生前至原柄终态持有并复核130文件、14目录、22系统映像及别名与25系统父链目录，R478 File ID与V485发布回证一致。已发布解释器加载并执行候选22项系统源检查，同一原进程前后32映像同物、集合一致。实际退出0，原柄关闭，双流EOF。候选正式main和28／54均未调用。

外层工作5342次／49976664请求读字节，收尾88次／19233字节，原始输入12次／277007字节，子进程显式检查925次／26679068字节，部分合计6367次／76951972字节，峰230柄、末态0柄。解释器和外围成本另计。正式G4、联合预算及Native独立写端来源资格仍未闭合。正式Native 0／余1，V442／Keeper／V3余0，两套正式回归NOT_RUN，调度active。



## V487 2026-12-03

复用既有SDK的创建时进程描述符，以同一普通账户实际创建一个受控子进程，前后分别直接尝试OpenProcess。恢复前后各七项PROCESS_DUP_HANDLE、PROCESS_VM_WRITE、PROCESS_VM_OPERATION、PROCESS_CREATE_THREAD、PROCESS_TERMINATE、WRITE_DAC、WRITE_OWNER均返回Win32 5。目标进程DACL受保护，普通令牌最大权限131072；创建者原柄可确认同一进程退出0，原柄关闭及双流EOF齐。具名工作84次、读取请求76422字节、写1字节，收尾14次／83字节，峰12柄、末态0柄。

此回证限普通组件，进程位于工具Job，创建者保有原柄。正式独立发行者的受保护源码、创建者自身DACL及持柄链、写端从创建至关闭的独占性仍待核验；V484写端资格门保持关闭。正式Native 0／余1，V442／Keeper／V3余0，两套正式回归NOT_RUN，调度active。



## V488 2026-12-03

普通组件复用SDK创建时进程DACL，持有子进程原柄及生产者源码。子进程创建不可继承的本机消息管道写端，核对实际客户端PID，发送固定9字节合成帧并关闭写端。接收方在写入前后读到同一实际创建者PID并确认EOF。同账户从另一进程按七项权限逐项OpenProcess，恢复前后均返回Win32 5。原进程同一身份退出0、原柄关闭、双流EOF。具名外层工作90次／78681读取请求字节／写1字节，收尾16次／205字节，峰12柄、末态0柄；子进程和外围成本另计。

该进程位于工具Job，创建者持有完整原柄，组件源码和解释器加载仍属于普通观察。正式受保护发行者及其创建者、完整持柄链、写端独占寿命和联合预算尚待证明；V484写端资格门保持关闭。正式Native 0／余1，V442／Keeper／V3余0，两套正式回归NOT_RUN，调度active。



## V489 2026-12-03

同组真实普通进程完成两例写端与接收端组合对照。每例创建一个带受保护进程DACL的管道创建者和一个独立V482接收者；创建者写端不可继承，客户端PID核对通过，写端关闭时创建者保持活体。接收者持有该创建者原进程的查询／等待副本，匹配有效回执并拒绝伪造观察者PID。创建者七项普通进程权限在创建前、活体和写端关闭后均拒绝。四个原进程分别退出0、原柄关闭，双流EOF；两份原始回执和八路原始流已封存。

外层SDK具名工作273次／464122读取请求字节／写1505字节，收尾71次／1561字节，峰20柄、末态0柄；进程创建4次。SDK及模板的独立加载、两角色内部调用、系统加载、外层启动与封存另计。ROOT、清单和证明字段使用合成值，控制者提供回执并持有创建者完整原柄。正式保护发行者、独立控制者和全生命周期预算仍待，V484写端门保持关闭。正式Native 0／余1，V442／Keeper／V3余0，两套正式回归NOT_RUN，调度active。



## V490 2026-12-03

R56已发布V26加载器及root_bootstrap_direct在两个普通合成子进程中完成出生后清单摘要对照。每案先创建零字节摘要文件并将只读句柄继承给挂起的子进程，取得原进程PID与创建时刻后生成合成清单，写入64字节摘要、关闭写端、以不共享写入的同物柄回读后再恢复。有效摘要与实际清单及进程身份一致，退出0；错误摘要由组件探针拒绝，退出7。两原柄终态、关闭、双流EOF与摘要文件File ID核对齐。127文件和11目录同窗保管并末态复核。正式ROOT main未调用，清单和摘要文件在普通工作区。

具名外层工作3542次／37895257读取请求字节／写326字节，收尾36次／2501字节。两子进程加载及摘要读计144次／338092字节；四项来源输入另计12次／281726字节；探针明确读及进程查询22次／99934字节。部分合计3756次／38617510读取请求字节，峰150柄、末态0柄。内核加载、其余模块与外围封存仍另计。正式独立入口、保护输入、同次已加载映像和R1–R8未闭合，R56正式NOT_RUN，Native 0／余1，调度active。



## V491 2026-12-03

R56出生后摘要交接加入同一子进程映像同物检查。普通组件分别执行有效摘要与错误摘要两例，127文件和11目录贯穿两个进程的生命周期并末态复核，每个进程实际加载的17个映像均与受保管文件同物。有效摘要退出0，错误摘要由组件探针拒绝并退出7，两原柄终态／关闭及双流EOF齐。清单和摘要为工作区合成文件，正式ROOT main未调用。

外层具名3542工作调用／37898546请求读字节、56收尾／7699字节，探针的加载、摘要、来源读、进程查询及两次映像观测合并已知项共4084次／38704645读取请求字节；OS加载、内部原生计时和外围封存另计。系统父目录同次保管、映像卸载失败收尾、独立保护入口及正式R1–R8仍待。Native 0／余1，两套正式回归NOT_RUN，V442／Keeper／V3余0，调度active。



## V492 2026-12-03

R56普通组件将出生后独立入口回执加入摘要交接。每案由创建者在子进程挂起出生后，依据原柄PID和创建时刻、已保管V26 ROOT源码及预建摘要文件File ID生成工作区回执，持有回执并把其身份与SHA写入合成清单，再写64字节摘要并关闭写端。有效案子进程经既有bootstrap读取摘要后，复核清单、回执同物和SHA、自身身份、ROOT源码引用及继承摘要File ID，退出0。错误摘要由组件探针拒绝，未读取入口回执，退出7。两案各17映像同物，127文件及11目录同窗保管，原柄终态与双流EOF齐。

外层具名工作3580次／37908081读取请求字节／写2718字节，收尾60次／8227字节。加已知来源读取、两子进程加载与摘要、显式探针及映像调用，部分合计4131次／38715559读取请求字节。OS加载、原生内部和外围封存另计。上述回执为工作区合成物，正式独立权源、保护输入、系统父链及失败收尾预算仍待，正式ROOT main未调用。正式Native 0／余1，两套正式回归NOT_RUN，调度active。



## V493 2026-12-03

R56出生后入口回执及摘要交接加入系统父链同窗保管。复用已核系统保管接口，两个普通组件进程出生前至原柄终态持有并末态复核127来源文件、11保护目录，以及22系统映像、各自别名和25系统父链目录。有效回执及摘要通过，错误摘要在读取入口回执前由组件探针拒绝，各17实际映像同物，原进程退出分别为0和7，双流EOF及原柄关闭齐。测试输入为普通工作区合成物，正式ROOT main未调用。

外层具名工作5243次／65117156读取请求字节／写2710字节，收尾60次／8227字节；加三份系统目录证据、系统保管源读取、四项原始输入、两子进程加载摘要、探针和映像调用，部分合计5806次／66025671读取请求字节，峰220柄、末态0柄。OS加载、ABI内部和外围封存另计。正式独立权源、保护输入、映像失败收尾和R1–R8仍待。正式Native 0／余1，两套正式回归NOT_RUN，调度active。



## V494 2026-12-03

R56合成组件复用系统保管器已散列并持续持有的22个系统源原柄，删除同一责任和阶段的第二次打开、散列及关闭。源列表逐项匹配路径、File ID、长度和SHA，缺项、身份错误、摘要错误和已关闭柄四项静态反例均拒绝。两普通组件仍分别完成有效入口回执及错误摘要对照，各17映像同物，127文件、11保护目录、22系统映像及别名、25系统父链贯穿生命周期并复核；原进程退出0／7、双流EOF及原柄关闭齐。

与V493相比，外层工作调用减少683次，请求读取减少26707107字节。按具名操作归因，22文件的419次分块、22次EOF及242项打开／元数据／关闭共683次，读取请求减少26703334字节；保管源码缩短3757字节，合成路径变化16字节。峰值柄220降至198。V494外层4560工作次／38410049读取请求字节，收尾60次／8227字节；联合已知项5123次／39314803字节，OS加载、ABI内部和外围封存另计。正式ROOT未启动，正式入口、失败收尾和R1–R8仍待，Native 0／余1，调度active。



## V495–V498 2026-12-03

CC01冻结源码和R61决定哈希吻合。V495测试包装在controller AST片段的生成器表达式处因exec使用分离globals／locals而退出1，原始错误保留；V496仅修正包装作用域。随后直接调用冻结admit、validate_limits、main、pinned、Evidence.write及原controller AST片段，共40项合成输入和内存流控制通过。

S=128000及C=4096等号通过，S=128001及C=4097在全文Hex前拒绝。A上限或联合P载荷差1字节拒绝，等号通过；Witness预留等号通过，超1和未知前缀拒绝。两种7字节输入在原main中记录Policy RAW_CAPTURED及Approval UNREAD；合成R59的1048576字节Policy在读取Approval前拒绝，八项null资源也在该点拒绝。Policy／Approval读取异常保留原错误和EVIDENCE_UNKNOWN。真实Evidence.write方法在内存流上验证单次载荷记账，短写、写异常、fsync异常和关闭异常保留UNKNOWN；原main的Writer前缀及关闭异常处理通过。

上述属于函数与内存夹具控制，未读正式Policy／Approval原件，未创建真实Writer或运行Native。M在冻结controller中固定为0，非零边界保持条件算术；完整B–H共存、系统来源、实际Job和资源仍待。正式Native 0／余1，两套正式回归NOT_RUN，调度active。



## V499–V501 2026-12-03

V499在W创建前因D卷根普通令牌具有DELETE而拒绝，W启动0次。只读复核确认卷根File ID及描述符，普通令牌没有DELETE_CHILD、WRITE_DAC和WRITE_OWNER；V500只对精确卷根按此事实核验，并持续持有无删除共享的保护代码根和父链。V499原回证保留。

V500在同一个普通W进程中使用已发布V26加载器及目标源码，执行实际Driver.main的20个合成边界变体。20个结果容器均捕获，独立事件计数37次注入、66次回调、1121事件，T01后及T02前19个映像同物，包含_bz2和_lzma。外层贯穿保管105个保护运行源、22个系统源、3个保护夹具，11个运行目录、25个系统父链和5个额外父链；原进程退出0、原柄关闭、双流EOF。完整见证270320字节，SHA-256 db9397704ad7b262cfb859a65350f1c3ae47193ae2e820d3c46f9fd15a206bde。

初次事后清单因Windows DirEntry.stat不返回链接数和inode而停止，V501以路径stat和同句柄fstat修正，77文件、21目录、321847保留字节回读通过，原错误保留。外层具名4589工作次／38959490请求读字节、26收尾／4138字节；W夹具io 5003、payload 324220，子加载／映像及已知外层源读取分开计入，部分合计9895次／41361197读取请求字节；事后清单另601次／321924字节。ABI内部、OS加载及失败路径仍未闭合。该W位于工具Job且为普通权限，正式ROOT、H和完整外层未执行，R56正式NOT_RUN。Native 0／余1，原28／54 NOT_RUN，调度active。

## V503 2026-12-03

正式监督器候选已接入继承回执读端和观察者柄的既有绑定，发行者独占写端资格门保持关闭。候选及组件包装 /W4 /WX 编译通过。首次组件按单次额度执行，原进程退出0、双流EOF；包装将句柄上限留为0，首个hold产生 DECLARED_HANDLE_PEAK，回证保留 UNKNOWN_NO_RETRY，正式启动0次。单独修正包装已编译，未执行。正式发行者、父端交付、联合账仍待。Native余1，R56和原28/54正式NOT_RUN，调度active。

## V504 2026-12-03

V503新增入口的独立拒绝控制完成：7组错误参数及不可继承管道均拒绝，句柄释放，原进程退出0、双流EOF；正式启动0。V503历史UNKNOWN_NO_RETRY保持原样。根端既有正式路径在 FORMAL_PROVIDER_S_FORWARDING_PENDING 处停住，发行者、正向回执和联合资源账仍待；Native余1，R56和原28/54正式NOT_RUN。

## V505 2026-12-03

ROOT后继候选补齐回执读端与观察者句柄参数、继承向量和关闭路径，保留 FORMAL_PROVIDER_S_FORWARDING_PENDING 正式停门，独立发行者与写端资格仍待。ROOT及拒绝控制均编译通过；首次控制包装编译因嵌套wmain宏冲突失败，原编译输出保留。修正包装对真实不可继承管道的拒绝和释放通过，原进程退出0、双流EOF。未验证正向转交，Entry输入和联合R1-R8待接入。Native正式启动0余1，R56及原28/54正式NOT_RUN。

## V506 2026-12-03

Entry候选新增回执读端接收，复用已核发行者查询柄，并将两份继承副本纳入ROOT启动向量及原关闭顺序。诊断版和发布版均编译通过，发行者实际资格门仍关闭。独立控制在真实不可继承管道上拒绝并释放句柄，原进程退出0、双流EOF；有效回执和三角色同构建未运行。资源联合账及受保护构建绑定仍待，Native正式启动0余1，R56及原28/54正式NOT_RUN。

## V507 2026-12-03

发现V506沿用较旧Entry，未保留V441发行者出生回证、父进程及待处理句柄账；V506只保留为历史组件。V507基于V441及其原派发和父源码保管头文件重接回执读端，发行者四项关键函数原文一致；两种构建通过。独立组件实际登记24个可继承合成句柄，拒绝匿名管道并全部关闭，原进程退出0、双流EOF。新入口带父源码两柄及额外回执两柄，V505旧ROOT参数不兼容，ROOT需重基线；未做正式派发。Native余1，R56和原28/54正式NOT_RUN。

## V508 2026-12-03

ROOT候选重接父源码保管v31，继承向量由39扩至41，保留父源码两柄并通过待处理账认领新增回执两柄；结构上匹配V507的58项参数。ROOT_PENDING_INTEGRATION_QUALIFICATION_PENDING及FORMAL_PROVIDER_S_FORWARDING_PENDING均保留。组件实际捕获41个可继承合成柄，父源码和回执位置正确，拒绝非进程观察者并全部关闭；原进程退出0、双流EOF。正向三角色构建、发行者权源和联合R1-R8仍待，Native启动0余1，正式R56及原28/54为NOT_RUN。

## V509 2026-12-03

按S、ROOT、Entry顺序建立工作区同构建候选，实际长度和摘要逐层写入下一层；六项二进制路径／摘要字面值核对通过。S两项非正式内置自检通过，各原进程退出0、双流EOF；正式启动0次。三个拟用保护路径的当时只读检查均未发现对象，尚未发布。S独占写端门和ROOT两道停门保留；实际发行者权源、正向全链和联合R1-R8仍待。Native余1，正式R56及原28/54为NOT_RUN。

## V510 2026-12-03

发现V508及V509的ROOT使用较早基线，未包含V447父来源证明和后续提供者移动及回证记账。V510以V449 ROOT重接回执向量并重新按S、ROOT、Entry顺序构建，父来源解析、物件绑定及双柄预留函数与原文一致，六项二进制路径／摘要字面值核对通过。原组件历史不变；本轮未运行V510或发布保护物。两个ROOT正式停门保留，发行者权源、全链与联合R1-R8仍待。Native启动0余1，R56及原28/54正式NOT_RUN。

## V511 2026-12-03

独立普通进程建立消息管道并向ROOT组件交付读端、观察者查询柄及39个合成柄。组件复用V510 ROOT原代码，登记41柄并通过管道创建者与活体进程身份绑定，父端启动副本及子端41柄关闭，原进程退出0、双流EOF。该控制不发送回执、不证明发行者或独占写端；父端和隐式资源开销另计。V503历史UNKNOWN及零重试不变。Native正式启动0余1，R56及原28/54正式NOT_RUN。

## V512 2026-12-03

核对V449发现V510 Entry仍指向旧keeper文件名；V512仅改该一处为既有正式issuer拟用路径并重编译，保留V510 ROOT摘要。发行者路径当时未发现对象，实际身份与摘要待定。诊断自检退出0、双流EOF且原始自检字段PASS；外层误按state字段判定UNKNOWN，原记录和零重试保留，另存原始数据核对。Native正式启动0余1，R56和原28/54正式NOT_RUN。

## V513 2026-12-03

发现V512沿用的Entry派发遗漏V453原ROOT终态内存观测；V513合并原派发头及回报和收尾预留，诊断版、发布版编译通过。一次独立组件以触碰4 MiB的真实合成子进程验证：原柄终态后读得工作集峰8585216字节、提交峰6287360字节，子进程退出0、原柄关闭，外层双流EOF。该结果仅为单进程组件，正式R5树级和各角色同次证据仍待；Native启动0余1，正式R56和原28/54为NOT_RUN。

## V514 2026-12-03

按V511成功路径与V510 ROOT代码归因：41项登记及13项载体检查合计54工作调用，41项关闭计收尾；当前计数器口径分别为324及246原生记账单位，元数据请求280字节。这些数值是成功路径推导，原V511未输出计数；Python外层和系统隐式费用另计。按相同角色原路径的条件增量，ROOT工作21、收尾2，Entry工作13、收尾1；S载体绑定11项，帧和收尾仍待。V513单独实测内存查询收尾1／原生6，未与V511同次相加。正式R1-R8仍UNKNOWN，Native启动0余1。

## V515 2026-12-03

将V489受控创建者与V474挂起前回执组件按一个新合成范围组合：普通观察者以原柄核对ROOT及挂起S，受保护DACL创建者写入738字节并先关闭写端，观察者随后许可恢复S；S验证原ROOT句柄及同一回执，三个原进程退出0，六路原始流EOF。创建者前后七项同账户危险权限均拒绝；SDK具名工作134次／读293629／写744，收尾24次／读212，ROOT/S及外围另计。旧S组件自身未绑定创建者原柄，正式发行者和独占写端仍未证明；V503/V442历史UNKNOWN保留。Native正式启动0余1，正式R56及原28/54为NOT_RUN。

## V516 2026-12-03

独立新合成控制将受控创建者、挂起ROOT/S与V510 S相同源码组合：S持有实际创建者查询／等待柄，绑定管道创建者并读取738字节后，在独占写端资格门按预期拒绝；控制退出0表示拒绝行为通过。三个原进程退出0、六路EOF，创建者前后七项普通权限均拒绝。S组件实测17项选择调用、103原生记账（含频率准备），另有10项未纳该计数的身份查询；SDK具名工作136次／读296709／写744、收尾24次／读212，外围另计。未证明正式发行者或独占写端，V503/V442历史UNKNOWN保留。Native启动0余1，R56和原28/54正式NOT_RUN。

## V517 2026-12-03

核对V515原始回执与创建者源码：协调者构造合成正文，创建者从stdin接收后原样写管道；正文声称的ROOT摘要为64个b，而实际合成ROOT映像摘要为44c355e7190ecfc50d4aaf9ff7ba47769d048ad21da6dd892d8b5742e2adaceb。旧S夹具采用合成清单并接受该帧，结论仅限传输／解析，不证明实际独立发行者或物理来源。V516同类新S绑定实际创建者柄后在独占写端门拒绝；该门须保持关闭，直至同次独立权源、原句柄和写端全生命周期受证。正式Native启动0余1，R56和原28/54正式NOT_RUN。

## V518 2026-12-03

独立合成Entry→ROOT→S对照使用同一夹具映像：协调者从Entry原柄复制挂起ROOT查询／复制柄，再从ROOT原柄复制挂起S查询柄；按实际受保管夹具File ID与SHA构造737字节回执，写端关闭后恢复S。三个原进程退出0、六路EOF；Entry及S各以同句柄复读自身夹具并核对同一File ID/摘要。SDK部分工作13次／读184473、收尾1次；Entry/S各自主体读取请求合计至少366594字节，进程与外围另计。回执权源布尔和provider向量为合成，旧S不核发送者，内核映像同物及正式发行者仍待。正式Native启动0余1，R56及原28/54为NOT_RUN。

## V519 2026-12-03

新合成Entry→ROOT→S控制同次结合真实夹具File ID／SHA、两级原进程柄、挂起前消息和V510相同S源码的创建者柄绑定；S读取738字节后在独占写端门按预期拒绝，三个原进程退出0、六路EOF。控制退出0只表示预期拒绝。SDK部分工作13次／读187033、收尾1次；S选择调用17、原生103（含频率），另有10项身份查询；Entry/S各自主体文件复读请求至少371714字节，外围另计。权源布尔、provider和角色均为合成，S停门先于完整声明核验；发行者、真实映像背书与联合预算仍待。正式Native启动0余1，R56及原28/54为NOT_RUN。

## V520 2026-12-03

两个独立单次合成组件仅在测试调用者中强制写端资格标志，以检验V510 S源码门后谓词：实际夹具File ID／摘要匹配时接受，回执File ID改一位时以S_DETACHED_ROOT_CUSTODY_MISMATCH拒绝；每案Entry、ROOT、S原进程退出0、六路EOF。每案S选择调用17、原生103（含频率），另有10项身份查询及外围开销。测试标志不证明发行者资格，正式S门仍关闭；权源与来源向量为合成，内核映像同物和完整R1-R8待证。正式Native启动0余1，R56及原28/54为NOT_RUN。

## V521–V522 2026-12-03

新增发行者单次消息载体组件，明确只负责传输而不证明正文或发行者权源。V521首次编译修正括号后通过，唯一组件尝试在准备阶段失败，工作5／原生30、收尾3／原生18，进程退出3、双流EOF及句柄释放；未记录Win32错误，具体失败原因UNKNOWN且不自动重试。依据此前通过接口，V522客户端增加FILE_WRITE_ATTRIBUTES，并为未知写入或关闭保留拥有进程和句柄，增加准备错误回报；后继编译通过但未执行。正式独占写端门和发行者资格保持未证，Native启动0余1，正式R56及原28/54为NOT_RUN。

## V523 2026-12-03

独立Windows API对照各建一次本地合成消息管道：仅GENERIC_READ的客户端设置模式返回Win32 5、模式仍0；加FILE_WRITE_ATTRIBUTES后设置和读回成功，模式3。两组句柄关闭、描述符释放，原进程退出0、双流EOF。该证据支持V522权限修正，但V521缺原始错误与逐调用回证，具体停点仍UNKNOWN；本轮未重跑V521或执行V522。正式Native启动0余1，R56和原28/54正式NOT_RUN。

## V524 2026-12-03

新范围内对V522后继进行单次合成验证：7字节单次写、写端关闭、同帧及EOF、重复写入在API前拒绝、句柄与描述符释放均通过，原进程退出0、双流EOF；V521未重跑。具名工作17／原生102、收尾2／原生12，外层及隐式成本另计。观察器记录短暂活体pending后由同一原柄确认终态，记录保留；首次观察器参数类型错误发生在目标创建和配额登记前，原观察器及错误核对保留。组件仅证明同进程传输，实际权源、正文真实性、独占写端与正式全链仍待。Native启动0余1，R56及原28/54正式NOT_RUN。

## V525 2026-12-03

新原生跨进程组件以V522载体创建私有写端，观察者从创建者原柄复制实际读端及其查询／等待柄交给接收者；创建者关闭自身读端副本、写入固定7字节并关闭写端，接收者核对管道创建者与原进程、同帧及EOF，两个原进程退出0、四路EOF。创建者DACL受保护，写端关闭前后七项同账户危险权限均拒绝。观察者SDK具名工作151／收尾41，创建者13／1，接收者14／2；进程引导、直接标准流、系统与封存另计。协调者仍持强权原柄，正文为固定夹具，正式发行者、独占全生命周期及R1-R8仍未证明；Native启动0余1，R56和原28/54正式NOT_RUN。

## V526 2026-12-03

原生合成发行者接收从Entry、ROOT原进程分别复制的ROOT/S查询柄，自行查询进程身份、复核ROOT路径并从自身夹具文件句柄计算File ID/SHA，独立构造737字节回执；协调者仅提供句柄及顺序。写端关闭后S绑定发行者柄并接收同一帧，四个原进程退出0、八路EOF。S资格标志及发行者权源布尔仅为测试模拟，协调者持强权原柄，正式发行者、内核映像同物和独占全生命周期未证明。发行者选择工作25／收尾3，S工作17，观察者SDK工作181／收尾37；三角色夹具正文复读请求至少663555字节，外层及OS另计。Native正式启动0余1，R56及原28/54为NOT_RUN。

## V527 2026-12-03

四角色普通合成组件各自在本进程将已加载MEM_IMAGE与打开的夹具文件映射执行NtAreMappedFilesTheSame，匹配同一File ID及SHA。发行者自身文件原柄跨回执与下游三个原进程终态持续保管，末态同柄复核后释放；自构回执被S测试接受，四个原进程退出0、八路EOF。发行者工作49／原生294、收尾6／原生36，S工作17，观察者SDK工作181／收尾37；Entry、ROOT、S未计正文读请求至少680451字节。四角色为同一普通夹具，S资格和权源布尔为测试模拟，协调者持强权柄；正式来源权限、映像内容、独占写端及完整R1-R8仍待。Native启动0余1，R56及原28/54为NOT_RUN。

## V528 2026-12-03

一次普通四角色合成将issuer、Entry、ROOT、S拆为四个File ID互异但字节相同的夹具文件；观察者同窗保管四原件，各角色验证自身MEM_IMAGE与自身文件映射同后备。发行者额外持有自身及ROOT文件原柄至下游三原进程终态并复核，按ROOT守卫File ID/SHA及原进程查询柄自构回执，S绑定发行者并按测试资格接受；四个原进程退出0、八路EOF。发行者工作60／原生360、收尾9／原生54，S工作17，观察者SDK工作223／收尾40；Entry/ROOT/S正文复读请求至少1136645字节，其他外围另计。权限及独占为测试模拟、四文件字节相同；正式源、不同生产角色与联合R1-R8仍待。Native启动0余1，R56及原28/54为NOT_RUN。

## V529–V530 2026-12-03

同一普通夹具源码以四个角色常量分别构建不同SHA和File ID，四角色在同窗各自核对MEM_IMAGE与本文件后备，观察者保管四源，发行者另保管自身及ROOT源至下游终态；发行者从原查询柄与ROOT守卫构造回执，S按测试资格接受，四个原进程退出0、八路EOF。独立V530以参数结构完整的错误角色各启动一次，均返回79、双流EOF；较早缺参数的对照较弱。角色常量可写且代码同源，不作为安全隔离证明；发行者权源及S资格仍为模拟，正式来源、独占和全R1-R8待证。Native启动0余1，R56及原28/54为NOT_RUN。

## V531 2026-12-03

一次普通四角色合成中，发行者实际同窗保管四个不同摘要／File ID角色夹具和11项目录列明提供者文件，发送前及下游终态后同柄复核；独立观察者另持15源句柄并核对提供者身份／摘要向量。四角色自验各自映像后备，发行者按原查询柄和ROOT源构造回执，S按测试资格接受；四原进程退出0、八路EOF。发行者正文请求13194079字节恰等11提供者12266320加四文件927744及15次EOF，工作294／收尾48；SDK工作537／收尾54，Entry/ROOT/S直接读及外围另计。提供者权限和各角色实际加载映射、正式issuer权源及写端资格仍待，标志仍为模拟。Native启动0余1，R56及原28/54正式NOT_RUN。

## V532 2026-12-03

一次四角色普通合成复用g2_formal_provider_bind：发行者和观察者各持11个目录提供者原件，四角色分别将实际已加载映像与同File ID提供者数据映射比对，开始及结束均为0x8ff，即自身加8个已加载提供者；另3项保管但未加载。四原进程退出0、八路EOF，正式权源和S资格仍模拟。具名工作：issuer524、Entry230、ROOT230、S247、SDK548；收尾依次217、169、169、169、55，分属角色部分合计1779／779，直接启动、角色正文读、标准流、系统和失败路径另计。正式Native启动0余1，R56及原28/54为NOT_RUN。

## V533 2026-12-03

一次普通四角色合成中，发行者持11个已hash原守卫并从本地第二次同File ID打开签出11组元数据／只读映射柄；观察者从发行者复制22柄至Entry，Entry和ROOT逐级核验及转交，S接收并验证。各角色首尾已加载来源掩码0x8ff：自身加8个提供者；另3项持柄未加载。四原进程退出0、八路EOF；S资格与发行者权源仍模拟。具名工作issuer524、Entry318、ROOT318、S269、SDK592，收尾依次217、191、191、191、55，部分合计2021／845；直接启动、正文读、系统、失败路径及封存另计。正式Native启动0余1，R56及原28/54为NOT_RUN。


### V534 — 已哈希原来源句柄直接派生合成接力

单次普通合成四角色通过，11 组来源句柄来自发行者已哈希原保管句柄；四个原进程退出 0，八路 EOF。发行者具名工作/收尾调用为 491/206；正式权源、独占写端、失败路径和联合资源账仍待证。正式 Native 启动 0，剩余 1；R56 和原 28/54 正式执行均未运行。回证：G2_V534_PARTIAL_ACCEPTANCE_V1.json。


### V535 — V534 同二进制的缺失 ACK 拒绝对照

发行者写入合成回执并关闭写端后，观察器关闭 ROOT 放行管道且写入 0 字节。ROOT 未恢复 S，原句柄终态确认发行者、Entry、ROOT、S 退出码分别为 0、92、81、86，八路 EOF。已核四映像的 File ID 和 SHA-256 与 V534 一致。正常对照掩码 0x8ff，拒绝对照的发行者、Entry、ROOT 为 0x8f7，两次均保管 11 项来源。具名工作与收尾部分账为 1683／608，六路外直读另有 10 次、40960 请求字节。正式候选尚缺独立权源、恢复前 ACK、写端资格和完整联合账。正式 Native 启动 0 次，剩余 1 次。R56 与原 28/54 正式回归未运行。回证 G2_V535_PARTIAL_ACCEPTANCE_V1.json。


### V536 — ROOT 挂起准备与 S 恢复分离

ROOT 在原句柄出生、Job、令牌、工作集和启动副本关闭核验后才登记挂起准备。正式 ROOT 缺独立 ACK 时拒绝恢复，观察模式保留原路径。记录恢复调用是否发出和实际返回，提取同一函数的十个替身对照通过。V513 Entry 只改 ROOT 长度与摘要两项绑定，候选 ROOT 与 Entry 均构建成功。正式 Native 启动 0 次、剩余 1 次。正式权源、ACK 输运、写端独占及联合账仍待证。回证 G2_V536_PARTIAL_ACCEPTANCE_V1.json。


### V537 — 独立 ACK 管道和原回证保留

同一普通夹具的八个真实命名管道对照通过。ACK 独立完成 172 字节和 EOF，原回证仍可读到 7 字节与 EOF。原回证保持排队时，Peek 在打开和关闭写端的两态均返回相同结果。ACK 接收具名成功 5 次，写端未关闭分支 19 次，现有轮询源码上界 33 次。正式独立发行者、写端归属和同次原柄证明保持待核。正式 Native 启动 0 次、剩余 1 次。回证 G2_V537_PARTIAL_ACCEPTANCE_V1.json。


### V538 — ACK 读端独立对象绑定及限宽

候选 Entry 与 ROOT 复用 ROOT 的 stdin 槽交接 ACK 专用只读端。候选两端构建通过。普通对照确认可核分离对象，拒绝同物别名和多余权限，171/173 字节帧在读正文前被拒绝。首套控制的权限子项因预期错误名写错返回 2，原回证保留，独立单项已核对实际错误。正式受保护发行者、恢复前消费接线及联合账仍待证。正式 Native 启动 0 次、剩余 1 次。回证 G2_V538_PARTIAL_ACCEPTANCE_V1.json。


### V539 — 发行者到 ROOT 的独立 ACK 四角色合成接力

发行者从真实持有的查询句柄派生 ACK，在原回证写端关闭后提交并关闭独立 ACK。ROOT 在恢复 S 前核对原柄、ACK EOF 和同次回证摘要并保留 S 的独立正文。四角色均退出 0，八路流 EOF。具名工作／收尾部分账 2083／838，ROOT 放行核验实测 20 次。正式保护身份与写端独占仍未证，正式 Native 启动 0 次、剩余 1 次。回证 G2_V539_PARTIAL_ACCEPTANCE_V1.json。


### V540 — 正式 ROOT 候选恢复前 ACK 边界及条件容量

候选 ROOT 与新摘要绑定的 Entry 构建通过。独立发行者资格未接通，空资格实测在读取前拒绝。48 次及 172 字节局部预留的十项边界对照通过。当前编码器 64 槽 ACK 条件界 118480 字节，160 槽压力形状 132208 字节，条件缺口 1136。正式 Native 启动 0 次，剩余 1 次。回证 G2_V540_PARTIAL_ACCEPTANCE_V1.json。


### V541 — 正式发行者准备候选与四对象来源锁

保护发行者准备入口建立，精确绑定 V540 Entry、ROOT 与沿用的 S。工作区路径实测首门拒绝，来源读取 0，Entry 创建 0。普通元数据核对四个正式保护目标均缺席，V442 诊断仍保留。已冻结四对象发布输入，尚缺受保护发布、独立回读及同次真实持柄。正式 Native 启动 0 次、剩余 1 次。回证 G2_V541_PARTIAL_ACCEPTANCE_V1.json。


### V542 — 四对象保护发布入口及工作区对照

四对象发布输入复用 V541，当前父链和保护根只读核对已绑定。本机工作区同句柄读回、拒绝覆盖、错误摘要拒绝和普通入口拒绝四项通过。实际管理员控制台待执行，保护发布创建 0，正式 Native 启动 0、剩余 1。回证 G2_V542_PARTIAL_ACCEPTANCE_V1.json。


### V543 — R56 和原 28/54 的来源正文下界

R56 一次读取并核 EOF 请求 37064990 字节，R47 为 47536901，均高于 32 MiB 比较基准。R47 当前两次读取的重复系统正文为 26676912 字节；即使计一次，部分账仍 50275060 字节。两分支不授予实际扣减，正式超额未知，原回证不重跑。V542 现场发布待回证。正式 Native 启动 0 次、剩余 1 次。回证 G2_V543_PARTIAL_ACCEPTANCE_V1.json。


### V544 — R47 正文读取下界门与同对象元数据传递

隔离 R47 候选在首项运行时正文前应用已用费用加必要读取下界。17 项边界对照通过。普通跨进程控制以原散列句柄派生元数据权限，接收者同 File ID、数据读取拒绝，外层保管至终态和双 EOF。正式无读取抵扣，V542 现场回证待核，Native 启动 0 次、剩余 1 次。回证 G2_V544_PARTIAL_ACCEPTANCE_V1.json。


### V545 — V542 回读后的保护发行者准备资格入口

定位 V542 发布及普通独立回读缺席。V545 只适用于一次 V541 准备态，独立核对四个同物来源、原挂起进程、过程 DACL、原终态和双流。21 个合成回证匹配对照通过。缺真实 V542 回证的普通入口实际在创建前拒绝。准备角色启动 0，正式 Native 启动 0、剩余 1。回证 G2_V545_PARTIAL_ACCEPTANCE_V1.json。


### V546 — ROOT 原追加流上的 S 出生通知前缀

一次自有普通文件夹具实测同物读取 0、57、128 字节，完整帧时原写端仍在，终态式仅共享读打开返回 32。文件锁和追加柄沿用现有模式。正式 ROOT、原件和 V542 输入未改，早期同次出生及只读位置尚需接入发行者。正式 Native 启动 0 次、剩余 1 次。回证 G2_V546_PARTIAL_ACCEPTANCE_V1.json。


### V547 — 四角色原流出生通知与 ACK 同次接力

普通四角色夹具在 ROOT 存活且 S 挂起时，以原追加流读到 128 字节出生通知。原句柄核对后发行者生成 ACK，原流终态前缀逐字节一致，四进程退出 0，七路管道及一份文件均有 EOF。发行者权源仍为夹具模拟。V542 发布回证仍未落盘，正式 Native 启动 0 次、剩余 1。回证 G2_V547_PARTIAL_ACCEPTANCE_V1.json。


### V548 — S 出生原柄的映像路径和原流长度轮询

发行者从活体 S 查询柄取得映像路径，与已哈希留柄的 S 文件对齐再发送 ACK。四角色退出 0，所有流到 EOF。原流轮询改为单次长度查询，完整前缀处恢复同柄身份核验。SDK 工作 769 降至 708；正式抵扣 0。V542 待现场回证，Native 启动 0 次、剩余 1 次。回证 G2_V548_PARTIAL_ACCEPTANCE_V1.json。


### V549 — 显式挂起与仅调试创建的映像事件次序

两个自有夹具均在入口标志出现前确认处置并释放原柄。显式挂起的 600 毫秒等待返回 121，未有出生映像 hFile。仅调试模式的创建事件 3 给出与保管原件同 File ID 的 hFile。该模式保留独立记录，正式创建旗标不变。V542 回证仍待，正式 Native 启动 0 次、剩余 1。回证 G2_V549_PARTIAL_ACCEPTANCE_V1.json。


### V550 — ROOT 候选的挂起出生通知与 stdout File ID 绑定

候选 Entry 与 ROOT 构建通过，保持 41 柄，以独立参数匹配原 stdout File ID。ROOT 只在 S 挂起准备后追加一次 128 字节，读回同物长度证据；不宣称终态或落盘。向量七项对照通过；64 槽编码器条件界 118635 字节。正式资格门不变，V542 输入不动。正式 Native 启动 0 次、剩余 1 次。回证 G2_V550_PARTIAL_ACCEPTANCE_V1.json。


### V551 — 发行者直接消费原流通知并取得 S 查询柄

普通夹具向发行者交接真实 ROOT 原句柄副本及同物只读原流。发行者自身读取 128 字节，从 ROOT 原柄取得 S 窄权限查询柄，然后写入并关闭 ACK。协调者没有向发行者移交 S 句柄。四角色退出 0，七路管道和一份文件均达 EOF；发行者具名工作增加 9、收尾增加 1。正式权源不变，V542 回证仍待。正式 Native 启动 0 次、剩余 1。回证 G2_V551_PARTIAL_ACCEPTANCE_V1.json。


### V552 — 原通知 File ID 不符的首次失败保管

一次普通四角色首失败夹具在原通知正文读取前拒绝错误预期 File ID。发行者从未发送正文或 ACK，先关闭未写过的两写端，再确认 ROOT 原柄终态。S 未恢复，发行者、Entry、ROOT、S 出口为 83、92、81、86，所有原流确认 EOF。联合具名部分账 1835／654。V542 回证仍待，Native 启动 0 次、剩余 1 次。回证 G2_V552_PARTIAL_ACCEPTANCE_V1.json。


### V553 — Entry 挂起 ROOT 后的原柄与原流交接候选

Entry 候选保持 V550 ROOT 绑定。已确认挂起原柄后，在实际发行者提供的非等待状态管道输出一次定宽受限交接。普通管道和六项报文对照通过，实测宽形状 402 字节。正式发行者、权限与预算未放行。V542 回证仍待，正式 Native 启动 0 次、剩余 1。回证 G2_V553_PARTIAL_ACCEPTANCE_V1.json。


### V554 — 真实 Entry 原柄接受 V553 交接

普通对照以自己创建的 Entry 原柄解析交接，派生同一个挂起 ROOT 原进程和只读原流。错误摘要零具名调用拒绝，正向接收工作 22、收尾 8；Entry 退出 0 双流达 EOF，ROOT 夹具始终未恢复，原句柄终态和关闭已核。正式提供者和预算不获提升。V542 回证仍缺，正式 Native 0 次、剩余 1。回证 G2_V554_PARTIAL_ACCEPTANCE_V1.json。


### V555 — Entry 计划单帧 EOF 与出生后封存顺序

候选在原 64 次共享轮询内要求计划单帧与 EOF。本机五种实际管道控制通过：有效 168 字节，活写端超时，额外帧与空关闭均零正文读取。出生形状对照证明计划摘要必须随实际 Entry 出生变化。正式角色未启动，V542 回证仍待。正式 Native 启动 0 次、剩余 1 次。回证 G2_V555_PARTIAL_ACCEPTANCE_V1.json。


### V557 — 发行者单计划帧与 Entry EOF 接收

V556 发送前拒绝且写入 0。独立管道对照核到出站服务端状态和容量查询 Win32 5。V557 以入站读端和专用客户端写端一次发送 210 字节并关闭，V555 实际接收函数确认 EOF 后接受，二次发出前拒绝。33 参数与 28 项白名单形状核验通过。未创建正式角色，V542 发布仍待回证。正式 Native 0 次、剩余 1。回证 G2_V557_PARTIAL_ACCEPTANCE_V1.json。


### V558 — 普通 Entry 夹具实际继承 28 个句柄

一次挂起创建与一次恢复。夹具验证 33 个参数、28 个实际继承句柄和 11 对合成元数据与只读映射。发送端关闭后恢复，V555 接收器在 EOF 后接受 213 字节单帧。原进程退出 0，stdout、stderr 分别达到 EOF，12 个来源文件同句柄末态一致。调用计数限夹具。V542 保护发布与独立回读仍为正式前置。正式 Native 启动 0 次、剩余 1。回证 G2_V558_PARTIAL_ACCEPTANCE_V1.json。


### V559 — 同一构建的计划来源首次拒绝及原柄终态

同一普通夹具镜像实测两次各自冻结的输入。正常段发送 215 字节，恢复一次，原进程退出 0。首次失败在实际 File ID 与预期冲突时拒绝，计划写入和恢复均为 0，终止请求仅一次。原柄确认退出 92，双流分别零字节达 EOF，12 个来源末态和已知句柄关闭均核实。首次失败发行方收尾为 72 次计量调用、9 次直接观测调用，最终报告另有两项 C 标准 I/O。V542 发布与独立回读仍待，正式 Native 启动 0 次、剩余 1。回证 G2_V559_PARTIAL_ACCEPTANCE_V1.json。


### V560 — 发行者状态端点及查询等待权限对照

实际匿名写端不满足 Entry 状态端点判据，仅查询的发行者句柄执行零超时等待返回 Win32 5。普通子进程用实际继承的 0x00101000 句柄确认发行者存活，核对非等待命名管道的真实服务端 PID，并拒绝错误的期望 PID。正常段单帧 219 字节、原柄退出 0、双路 EOF。来源首拒绝仍为零写入、零恢复、原柄退出 92 和双路 EOF。4 KiB 只对应夹具，正式单次终态写及联合预算另证。V542 现场回证仍待，正式 Native 启动 0 次、剩余 1。回证 G2_V560_PARTIAL_ACCEPTANCE_V1.json。


### V561 — Entry 终态消息的容量对照

复用冻结 Entry 终态写函数，保留两条共 629 字节的前缀，终态前零排空。实测 4096 字节管道拒绝 262143 字节单次终态写并返回零字节；266240 字节管道在本地截止前完整写入。关闭写端后用 4096 字节分块独立检查三条消息边界，共 67 次读含 EOF、请求 270337 字节，实际保留 262772 字节与预期逐字节相同。管道报告容量与内核驻留内存另计。V542 现场回证仍待，正式 Native 启动 0 次、剩余 1。回证 G2_V561_PARTIAL_ACCEPTANCE_V1.json。


### V562 — 同次原柄 Offer／最大终态与 V542 实际发布闭合

普通夹具以实际 Entry 原句柄派生 ROOT 和同物原流，确认后才发送回复。ROOT 始终挂起，原柄退出86；Entry 单次最大终态输出后退出0。状态流262607字节、三条消息、67次读，双路EOF与已知句柄关闭确认。V542四次 CREATE_NEW 发布及普通账户独立回读通过，四个身份、摘要和DACL逐项吻合。冻结发布属于V541／V540／V510。下一现场项为V545单次准备预检。正式Native启动0、剩余1，正式R56和原28/54待执行。回证 G2_V562_PARTIAL_ACCEPTANCE_V1.json。


### V563 — ROOT 实际状态接线与同构建 Entry

ROOT 两处固定接线拒绝改成既有继承账和 provider 向量状态校验，后续来源、原柄、容量、ACK 及发行者权源门继续执行。新 Entry 编译绑定新 ROOT 的291328字节与实际SHA-256，使用v563新叶名。专用普通对照41个真实可继承Event，捕获41次、关闭41次，新增状态门零调用；登记／关闭状态破坏均拒绝，缺独立权源时零恢复。ROOT 文件增4096字节、PE映像增8192字节，完整新增可达路径费用待证。V545现场回证仍待，正式Native启动0、剩余1。回证 G2_V563_PARTIAL_ACCEPTANCE_V1.json。


### V564 — Entry 父来源门连接实际证据

Entry 内部确认位接入既有独立发行者匹配、继承账和实际保留来源句柄／映射检查。普通组件正向同物通过，错误预期File ID及不同实际映射均拒绝，缺独立发行者在新增调用前拒绝。正常检查24次、正文0字节；新Entry文件261120字节，PE映像范围相同。首次编译的有符号比较告警已以DWORD显式转换修正，原字节及输出保留，最终/W4 /WX通过。新源期待未来v564发行者，V563 ROOT绑定保持。V545现场回证仍待，正式Native启动0、剩余1。回证 G2_V564_PARTIAL_ACCEPTANCE_V1.json。


### V565 — 当前构建的发行者准备接口

新发行者准备源码固定到V564 Entry／V563 ROOT／V510 S的实际字节，复用已测的单计划管道、266240字节状态管道及28项启动ABI准备接口。准备句柄上限128，正式资源值保持待定。双句柄创建增加调用发出／返回／不明输出区分，初稿源码与二进制保留。最终候选198656字节，SHA-256 f2fb1835c1f5b85e0f329415ada8734c6cd90f281129ddf60feda8beb5331868，编译/W4 /WX通过。成功准备路径正文读取条件值13288799字节，属静态推导。候选实际运行、保护发布、Entry创建均0。V545现场回证仍待，完整现场发行控制器仍待实现及取证。正式Native启动0、剩余1。回证 G2_V565_PARTIAL_ACCEPTANCE_V1.json。


### V566 — 现场资格依赖 blocked 登记

上一轮V565为源码进展。本轮无新实验进展，也未发现已启动的V545可观测原柄。V563／V564／V565连续记录缺启动槽与实际回证，当前再次确认。工具诊断进程主令牌未提升且在Job内，管理员窗口30756出生时间保持134406621264898708。Goal服务已实际返回blocked，完整目标继续保留，正式Native启动0、剩余1，R56与原28/54正式待执行，全部历史UNKNOWN保留。下一实际取证由Windows管理方在原控制台执行既有V545命令一次并回传结果。审计 G2_V566_SITE_DEPENDENCY_BLOCKED_AUDIT_V1.json，服务回证 G2_V566_GOAL_SERVICE_BLOCKED_RESULT_V1.json。


### V567 — V545 Win32 87 的真实管道配对修正

用户提交V545实际创建失败回证并恢复active。旧调用1次、返回false、Win32 87、无原柄返回，UNKNOWN_NO_RETRY与旧额度消耗保留。实际自有管道元数据确认旧子端标志[true,false,false]，修正后[true,true,true]，旧收集器两个写端均无读权限。新观察器仅将一行配对改为sin,stdin,pout,sout,perr,serr，语法及AST精确差异通过。新脚本13391字节，SHA-256 4e732197540b40d6539298adfdd833606f8825a56224501895f94d5a74669a8f，独立V567目录限一次新准备调用。元数据探测首次缺SDK绑定异常保留，修正探测无子进程且6句柄关闭，费用仅按本次快照记。正式Native启动0、剩余1。回证 G2_V567_PARTIAL_ACCEPTANCE_V1.json。


### V570 — V567 连续现场依赖 blocked

V568／V569／V570三次连续核对均缺V567启动槽、实际结果、保管停点和双流，未确认在途实验原柄。V567修正源码及单次入口保持冻结，旧V545 UNKNOWN与消耗额度保留。本轮无新源码、实验、保护写入或凭据读取。Goal服务已返回blocked，完整任务及所有未完成验收保留，正式Native启动0、剩余1，正式R56和原28/54待执行。下一实际步骤由管理方在既有PID30756控制台执行V567冻结命令一次。审计 G2_V570_V567_SITE_BLOCKED_AUDIT_V3.json，服务回证 G2_V570_GOAL_SERVICE_BLOCKED_RESULT_V1.json。


### V571 — V567 实际准备通过与范围核验

用户提交V567返回0。原始文件独立核验：发行者PID35872、出生134407537769275294、退出134407537770510620，同原柄退出0，stdout694字节及stderr0字节均EOF。普通进程权限0，四角色File ID与V542保护发布／回读一致，加载掩码2303始末相同。发行者工作596、收尾219；外层工作214、报告内收尾26，最终记录封存另计4，具名成功小计1059。正文请求13269343字节，owned峰值分角色51／16。该范围限既有V541准备，不赋予全链资格。旧V545 UNKNOWN及旧额度保留，V567新额度已用完。正式Native启动0、剩余1。服务仍blocked，本轮按普通消息继续源码工作。验收 G2_V571_ISSUER_READINESS_ACCEPTANCE_V1/acceptance.actual.json。


### V572 — ROOT／S 权源路径接线与独立审阅

新ROOT release和S exclusive-writer确认只在实际内核父关系、已有受信父源码路径、原发行者实例／令牌／Job／DACL与保护源码核验后赋值。同套S278016、ROOT300032、Entry261120、准备发行者198656字节编译/W4 /WX通过，新保护发布0。普通父实例控制子进程41692退出0、双流EOF，真实父接受5次调用，错时刻拒绝3次、错PID拒绝1次，缺完整权源仍拒绝。完整正向权源及发行控制器仍待。R7成功形状上界120943余10129，宽失败形状上界142113证明差11041，实际超限UNKNOWN。独立新上下文审阅33主路径／73引用一致，总体WARN、同系列暂定，指出请求字节命名及记录器文件／后缀记账和旧摘要注释。V573继续修正，全部原输入保留。正式Native启动0、剩余1。验收 G2_V572_PARTIAL_ACCEPTANCE_V1.json。


### V573 — 独立审阅后的限定纠正

原V567／V542回证保持原哈希。V571衍生更正版分列源码请求13269343、正文13269328、EOF请求15。V567实际记录文件4、6504字节，外层成功收尾30次；V542发布实际代码4加记录2共6文件、最终收尾5次，独立读回证据1文件、收尾4次。后续记录器源码纳入R4及临时句柄，真实3字节文件和额度拒绝通过，关闭失败为明确模拟。新Entry仅纠正父摘要来源注释，编译后摘要5869a12a1e6a14b32701e14211ddf4e0bd761a324a04315c69dcb8137dfc97d3，准备发行者重绑后37670bbe57f81ae31b4f57bf3cad04014e168c6742b6a9357173b764fd7d4633。ROOT／S字节保留。第二轮审阅58引用匹配，原P2限定闭合、总体WARN；后续observer路径已在bound_v2静态修正，候选清单同步V4。完整controller、正向全权源、写端及R1–R8／失败容量仍待，11041字节证明缺口与实际UNKNOWN保留。正式Native启动0、剩余1，服务仍blocked，本轮普通消息工作。验收 G2_V573_PARTIAL_ACCEPTANCE_V1.json。


### V574 — 实际发行者控制器后继与保管缺陷修正

Goal服务active，历史blocked记录保留。V567来源准备范围复用。新增共享Entry原柄控制器，普通正常输入内层PASS（Entry退出0、ROOT原柄接收、262607/50字节双流与EOF），外层终态映像查询失败保持UNKNOWN_NO_RETRY，零重跑。独立首次来源冲突PASS：计划写0、恢复0、一次处置、退出92、双EOF/原柄关闭。具名selected工作/收尾为587/50及260/57，direct另11/2及11/0，CRT/所有角色全账仍待。V2头修正未确认创建与停止失败的原柄释放，两项停止模型及FALSE PI模型通过，明确simulation_only。源码审阅补齐时间合同、尾窗EOF/实例刷新、sticky封存、trace前缀SHA/独立读回和观察者映像来源，所有旧快照保留。最终V5发行者236544字节，SHA9f63a723f44cf37c59b8c628e6dcafc954b264b11761cc4f3bdde1ec5756636a，编译/W4 /WX通过。系统Python314及三个父链只读来源窗口PASS；初次TrustedInstaller owner过严拒绝的UNKNOWN保留。新保护发布和特权角色运行均0，正式资源8项null，R7证明差11041/实际UNKNOWN，Native0/余1，正式R56及原28/54待。限定验收G2_V574_PARTIAL_ACCEPTANCE_V1.json。


### V575/V576 — 当前五件源码实际保护发布与普通加载来源窗口

既有管理员控制台30756执行一次冻结V575入口，实际发布Python进程30140/出生134408372267866300，原柄退出0，双EOF/原生关闭确认；stdout4013、stderr0，外层请求16384、等待7。五次CREATE_NEW共1098028字节，另受保护退出回证1件。独立普通读回44264实际核身份/全文SHA/权限均PASS，零live；tool chunk57794e退出0封口。原保护回证保留：ASCII中文路径损失按固定已审源码三路径只读解释；.NET四allow ACE重排对应独立精确descriptor hash，五代码仍原226a检查，旧只读拒绝UNKNOWN保留，无重发。发布子进程具名工作514/收尾快照1，记录+stdout后缀6，成功收尾合7；完整bootstrap/外层内部成本继续开放。V576普通只读窗口161物理文件/32PE backing、132Python路径/30目录，正文41636982、请求41637143、工作4002/收尾32、owned峰225，属于post-import与backing范围，代码消费/preinit/内存仍待。11原生provider 8复用窗口+3独立读，零不一致。来源窗口总体WARN，实际发布限定PASS，同系列暂定。正式资源8项null，R7证明差11041/实际UNKNOWN，Native0/余1，R56和原28/54正式仍待。Goal服务active；验收G2_V576_PARTIAL_ACCEPTANCE_V1.json。


### V577 — 当前私有观察者/发行者/挂起Entry受控入口冻结

沿V576实际五件保护代码，新增受信管理端A0来源保管、私有SDK挂起观察者、当前发行者原柄及Entry独立查询交接。候选仅ACK后明确拒绝，Commit/Entry恢复/ROOT/S/P均0，独立最多观察者1/发行者1/Entry1，零重跑；正式额度0/余1保留。V1审阅发现stdin继承、合帧误PASS、虚假EOF，V2修复；V3/V4补共享60/90、清理阶段、等待裁剪、外层120秒及精确R5数量。实际普通控制继承0→1、合帧拒绝/分帧[48,37]；trace和等待注入为明确模型；冷启动只执行定义/导入，未启私有角色。准备态同系列暂定审阅通过，所有旧源码/UNKNOWN保留。现场动作已一次发给管理员，当前未凭intent推断在途进程。完整G4、生产正向链、联合R1–R8/正式两回归仍待，正式资源八项null。限定验收G2_V577_PARTIAL_ACCEPTANCE_V1.json。


### V578 — 当前ROOT正文序列化容量静态闭合

独立只读审阅确认旧差11041来自人工160槽样本，不是实际可达超限。当前ROOT配置前即64，配置<=64且失败恢复，关闭槽复用/新开和双柄配额预留；当前root_report前704轨迹和18backing。阶段化路径与当前Entry固定1–6位目录/keeper文件名，JSON含引号最宽140；早期失败与后期capture成功分别覆盖。保守公式139805−96×143+601+82+1625+128=128513，cap131072余2559；后期ACK779由capture-phase8199余量覆盖，原始源码及cap均不改。checker源摘要/路径/算术通过（首次等式把含引号140与内容138混用，修正为上界后通过，非ROOT运行）。静态正文容量闭合；历史160槽142113/差11041/实际UNKNOWN保留，发布/deferred失败、尾部资源/原柄/UNKNOWN生命周期及全R1–R8仍开放。V577冻结候选待真实管理员动作，未据文件意图声称在途；Native0/余1、两正式回归待，Goal服务active。验收G2_V578_PARTIAL_ACCEPTANCE_V1.json。


### V579 — 当前ROOT快照后有限发布／清理计费

三份源码SHA复核一致，原稿保留，V2推导覆盖末次QPC失败后主调用成功并继续执行、关闭准入先耗时钟后失败及清理再试、成功发布需临时空槽。成功L<=63给出selected97/107，trace98/108、native584/644、clock293/323；保守98/108及6倍/3倍外包络仍足够。Source请求普通128514／deferred生产者287，独立keeper正文128514另计，零读折扣；metadata2224/3360、write128513/128799。失败文件新增0-1/0-2。UNKNOWN子树仅普通分支以Sleep替代release_all，持续时间继续UNKNOWN。源码审阅同系列暂定，执行者算术checker真实返回PASS，属静态计算，角色运行0。完整R7/R8与全角色R1–R8、正式八项资源值仍待；V577现场动作已请求，原始回证待。Goal服务active；Native0/余1，正式R56和原28/54待，V3/Keeper余0，旧UNKNOWN保持。验收G2_V579_PARTIAL_ACCEPTANCE_V1.json。


### V580 — V577独立归档验收器修复与准备

独立源码审阅发现旧验收器publisher双流路径与冻结wrapper实际host双流不符，以及观察者结果只核SHA、未关联原FileID与长度。仅新增派生V4修复，冻结管理端/driver/wrapper/保护代码保持。V4共16422字节，SHAfbd356e7580151333038217292c36b6105c201737827b6730e832f89253116bc。扩展原始双流与实时EOF封存记录、独立trace/两控制读取、跨主体同PID/出生/映像/终态关联；Entry自身EOF仍范围外。12项纯内存控制通过，明确simulation_only，实际冷读未执行。十文件读容量1212416+十EOF+metadata、SDK owned峰12可容纳显式门；Python临时分配、bootstrap/记录后缀与全主体R1–R8继续开放，同系列暂定。V577现场回证待，候选启动0，Native0/余1，两正式回归待，V3/Keeper余0，旧UNKNOWN保留，Goal active。验收G2_V580_PARTIAL_ACCEPTANCE_V1.json。


### V581 — V577现场入口依赖blocked登记

实际SDK只读原柄确认管理员控制台30756/出生134406621264898708、系统Windows PowerShell映像、primary/elevated/Job外，前后实例一致，句柄关闭。当前工具Python15560未提升且Job内。V579、V580及本轮均缺V577外层intent、候选目录和保护退出回证；当前无已确认活体候选原柄，本轮属于只读准入复核，未视作实验等待。独立正文/后缀与冷读验收准备已完成；同一现场依赖满足连续三轮门，Goal服务实际返回blocked。下一步由Windows管理方在原30756控制台执行已冻结V577命令一次；只覆盖候选拒绝，Commit/Entry恢复/ROOT/S/P为0。正式Native启动0/余1，两正式回归待，V3/Keeper余0，完整原目标及全部历史UNKNOWN保留。审计G2_V581_SITE_DEPENDENCY_BLOCKED_AUDIT_V1.json，服务回证G2_V581_GOAL_SERVICE_BLOCKED_RESULT_V1.json。


### V582 — V577 现场尝试进入 UNKNOWN 保管

用户回传 V577_UNKNOWN_RETAINED_NO_RETRY。核对实际 host.outer.intent.json、management.unknown.json 与 unknown_retained.json。V581 将外层意图文件名误写成 publisher.outer.intent.json，本轮按真实名称核读，历史原件保留。落盘失败为 start_birth:RuntimeError:UNLEASED_CODE_OPEN。创建意图和 created 标志早于底层 API，实际发行者创建发出／返回保留 UNKNOWN(0–1)。原控制台30756及管理进程43720查询同一出生实例仍活，普通查询访问观察者55064返回 Win32 5，终态未取证。保护退出回证和外层双流缺失。PID9840 的只读查询映像为 conhost.exe，未记作发行者。独立冷解释器仅执行冻结 guard 函数与 UTF-16LE 编码，复现清单缺缓存的拒绝。现场触发路径未落盘，保持 UNKNOWN。V577候选额度已用完，零重跑，正式Native启动0、剩余1，正式R56与原28/54待执行。调度已由用户恢复 active，完整目标未完成。记录 G2_V582_PARTIAL_ACCEPTANCE_V1.json。


### V583 — 创建前 UTF-16LE 来源预检

沿用原来源 guard 和启动方式。两个来源对象只读核对FileID、精确长度、SHA、末端同物及普通写入位为0，扩展166文件候选来源片段。派生V5先完成编码预检，再允许原入口记录创建意图。新回证分列创建意图、SDK额度计数与原始进程柄返回，正额度无返回仍UNKNOWN。保管两件文件期间执行四个普通冷解释器控制：双来源通过，旧清单和各缺一件均在编码打开前拒绝。另有四个创建计数判定模拟。实际候选角色启动0。两个来源增加3440正文／3442正文含EOF请求，无新父链。沿现有管理端两次复核，显式文件守护增量为28调用、5890读取请求字节、2个句柄，帧及全资源另计。原V577管理进程43720同一出生实例仍活，终态回证未出现，原尝试UNKNOWN及余0。正式Native启动0/余1，正式两套回归待，目标active。记录G2_V583_PARTIAL_ACCEPTANCE_V1.json。


### V584 — 管理端绑定命令编码来源与冷胶囊

沿用V577管理者前置来源保管，绑定V583的166件清单和V5观察者源码。加入两个编码叶在原句柄上的FileID／正文／DACL／普通有效权限关联，创建前及终态复核入口分列。普通夹具持有166件／27父项并两次复核，中间用同管理端原式形成胶囊，单个冷Python执行定义与编码预检，实际打开所绑定UTF-16LE缓存。四项拒绝控制覆盖未放行派发、缺源、错FileID及同原柄错DACL。实测来源主体窗口3285调用、43142525显式读取请求，报告另列查询、关闭及负控制，全部句柄释放。冻结源码包派发门保持false，私有观察者、发行者、Entry、正式Native启动均0；V577管理者43720同出生仍活，原终态缺，旧UNKNOWN及额度余0，正式Native余1、两套回归仍待。验收G2_V584_PARTIAL_ACCEPTANCE_V1.json。


### V585 — 原28／54前置源读取预扣纠正

只读三个既有普通夹具。201字节文件在旧式正文加1额度下通过早门，实际EOF前遭PRE_QPC_READ_LIMIT并成功关闭。非整块为正文加2；返回上限须计EOF的预扣峰值，调用下界须计路径访查、打开、前后stat、关闭与系统原柄查询。原V486实测22项重算925调用／440metadata／26679068请求／26679024返回全部相符。依据V543的152项固定清单，必要请求47539164，较32MiB参考差13984732，较旧同口径多151；稳定全父链路径条件下最少4311显式调用，普通保守必要界2757。路径条件和短读均保留各自范围。正式运行及全角色超限情况UNKNOWN，零扣减。派生候选只加严前置门和更新待发布叶名；五项提取判定控制通过，保护发布与涉验角色均0。V577管理原实例仍活、终态缺，其额度余0，正式Native0/余1，两个正式回归待。验收G2_V585_PARTIAL_ACCEPTANCE_V1.json。


### V586 — R56 同一W原始回证与事后清单核账

按字节/SHA连接V500外层、W双流、原PID/出生/退出/EOF/关闭及V501事后清单。journal的卷号与FileID低64在现有NTFS记录下匹配同一文件；20变体14模板、37注入、66回调、1121事件和77件名称对应。两件零字节文件都在该变体记录WRITE_ADMISSION_REFUSED，payload324220与保留321847相差2373。T01六件原路径/物理身份/长度/SHA与持有目录相符，两扩展NtAreMappedFilesTheSame=0；四件Python只证来源路径，消费字节仍未认定。独立拆分V501旧9895次和41361197读取请求，W四件固定输入漏读前后8次fstat；修正为9903次，字节同。另加实际事后清单601次/321924字节，条件合计10504次、41683121字节，较参考差504次/8128689字节；原逐件回读即使只计77件开读关也差134次。全正式超限UNKNOWN，零成本扣减，未启动任何角色。V577原管理端同实例仍活且终态缺，正式Native0/余1，两套正式回归待。验收G2_V586_PARTIAL_ACCEPTANCE_V1.json。


### V587 — 当前 Native 两端持有来源按物理身份归并

将V584实际只读守护夹具的固定166件与当前已保护发行者的四代码／十一provider读循环绑定。物理交集12含四个保护代码、八个provider，路径/卷与File ID/精确长度/SHA一致；另三provider只由发行者清单增加。分别完整读及EOF至少56045428；即使每物理对象仅一遍，169件仍需43638960，较32MiB参考差10084528。V584含metadata实测读43142525，与发行者软件读循环前缀13342047相加得条件56484572，两种读维度分列。此证否定仅凭跨端重复扣减满足32MiB的固定全读路线。未授读取信用，未调整正式R2，实跑超限UNKNOWN；后续Entry/ROOT/S/P、保管与失败尾部仍待。V577原管理端仍活且缺终态，Native启动0/余1，正式两回归待。验收G2_V587_PARTIAL_ACCEPTANCE_V1.json。


### V588 — V577活体内存只读取证及P内层Job读回缺口

实际只查询V577管理进程43720，按保管日志绑定创建FILETIME134409581279870878，前后核对同一映像和wait258。内核当前工作集29356032、峰38027264、Pagefile峰29544448，句柄关闭。从创建到采样的OS壁时4691秒，范围仅该进程本次采样，正式R5与R8不据此通过。已请求原PID30756控制台仅从存量上下文回传原柄零时等待及两路EOF/任务/读取计数，脚本语法通过。固定P v13的R/O/I三处verify_job提取内存回复对照11例；六个欠缺启用位/额度偏离/宽度过短的回复被旧门接受，精确候选谓词拒绝，未调用真实Job查询或写入P。G/Y有各自读回，子角色终态量测有独立条件；全套硬上界未结。V577旧UNKNOWN和余0保持；Native0/余1，两正式回归待。验收G2_V588_PARTIAL_ACCEPTANCE_V1.json。


### V589 — P v14候选与真实空Job读回控制

由保护P13固定摘要派生，仅改SELF叶名和R/O/I共用的Job提交/读回。使用同一已绑定Policy的精确字段，先检64位范围，再核返回宽度、实际启用标志、活动限额和两项commit数值。普通同机七个无名空Job，三组正确内核读回通过；两个缺提交限制位和两个不同commit数值均拒绝，均无成员且CloseHandle确认。越SIZE_T拒绝发生在任何Job API之前。试验只执行派生方法的空Job夹具，未导入运行完整P；无正式角色、无保护写入，不形成全树R5实测。S固定P路径/双SHA、ROOT固定S、Entry固定ROOT、发行者固定角色集的实际源码关联已记录。P候选未发布，正式同构建链与容量仍待，V577原管理员只读回证仍待。正式Native0/余1。验收G2_V589_PARTIAL_ACCEPTANCE_V1.json。


### V590 — Native P14同构建候选与二进制重绑验证

保留所有旧源及保护对象，在工作区独立派生S、ROOT、Entry、issuer，先固定v590同宽路径，再按S→ROOT→Entry→issuer编译。四件/W4 /WX均成功，S278016／ROOT300032／Entry261120／issuer236544，PE AMD64及栈保留1048576/提交65536。原始二进制验证13个预期宽路径名、6种预期摘要；旧角色叶名均无残留。Observer入口的发行者是固定路径，Entry由输入记录实际绑定，初版checker按错固定路径条件后已纠正，未改构建。候选六件合计1198342字节，P加762，其他五件同长度；CREATE_NEW待实际发布，当前各目标叶不存在。真实FileID/权限、同构建资源/完整入口仍待；保护发布和角色启动均0。V577原管理者仍保管原件终态待，正式Native0/余1，正式R56与28/54待。验收G2_V590_PARTIAL_ACCEPTANCE_V1.json。


### V591 — V590六件保护发布准备与独立回读门

复用V575实际通过的原柄CREATE_NEW和保护退出见证，不复用旧ASCII路径擦除。六件1198342字节按原权限受保护发布，另第七件UTF8退出见证。普通身份实际预检查六件源File ID互异、完整SHA、父链与目标空位均过。预检快照135调用／1220476读请求，零未闭SDK句柄，最终记录另计。外层wrapper静态语法和原编码表达式中文路径实控通过。独立原柄读回的六项判定对照通过，含ASCII擦除、错包装器、错描述符、缺EOF、错流摘要拒绝，明确模拟。现场publisher和目标CREATE_NEW均0，冻结唯一现场命令待原PID30756；V577原会话保管无改动，原只读回证待。正式Native0/余1，两个正式回归待，完整同构建资源尚缺。验收G2_V591_PARTIAL_ACCEPTANCE_V1.json。


### V592 — V590实际发布回证到管理端来源绑定

新只读binder绑定冻结V591包和V584管理端。先要求实际保护退出见证、完整发布原对象和独立回读；六件保护源在普通主令牌下同窗再次打开，核对FileID/正文/DACL/权限/EOF，三路事实一致才写停用候选。复用V584来源保管，更新已发布五件角色并额外保管P14，清单167件，六角色描述符用同原柄前后核验。内存对照通过，相同字节换FileID、错描述符、未确认关闭、同物别名、旧ROOT ID、错P SHA均拒绝。正常具名增量条件123调用/193699读请求，P持有和三时点权限另计，不充当完整R1–R8。实际探测守卫返回3，V591发布/独立回读/受保护原终态三件缺，绑定输入和管理端输出未产生，派发0。V577保管与原控制台回证待，正式Native0/余1，两正式回归待。验收G2_V592_PARTIAL_ACCEPTANCE_V1.json。


### V593 — V590编译选中的回执宽度与B–H两项保留

依据实际编译依赖区分两份同名接收头，V590 Entry选本地派生头，ROOT与Entry引用的宽度头同字节，共同cap131072，未选用旧107520规定。提取实际长度谓词与宽体JSON罩层扫描函数，以普通C夹具执行八项长度/链接/语法对照，128513和131072通过，超长、双链接及结构坏均拒。同理S罩层可到262143；更小字段的DOC_CAP65536仍为独立条件，未认定完整语义验收。按已批准CC01合同A655360与原B–H保留1441792，选择成功分支ROOT正文128513＋S正文262143＋两附单各286，合391228，仅扣这些后暂余1050564，其他B–H产物/失败复写与实际R7审批仍开。无正式角色和受保护写入；V591发布见证、V577原控台回证待。正式Native0/余1。验收G2_V593_PARTIAL_ACCEPTANCE_V1.json。


### V594 — V590六路原件与发行者独立产物归账

按实际编译依赖核对Entry Keeper创建六原件，ROOT/S沿原append和metadata柄交接，终态子快照核同File ID而不读正文，不对四条被转交原件重复收R7。发行者另写Entry stdout/stderr捕获266240/8192和最多229376字节迹线；与V593两正文和附单391228、两固定8192流合预留911420，B–H余530372。采用当前源码自检六路示例向量，具名合计1329212、暂余112580；正式P产物、外层及失败保管继续开放。示例Keeper全封存本身103次具名选择、434182正文含EOF请求、13344 metadata；不含Job及失败。历史V435正常和首失败各六对象和终态摘要回核，均263正文、Keeper269读取请求，独立观察实际332另计，仍同六保留对象。无角色启动或保护写入。V591发布与V577控制台待，正式Native0/余1，两正式回归待。验收G2_V594_PARTIAL_ACCEPTANCE_V1.json。


### V595 — P14晚回执失败的重复异常内容与同窗容量

按冻结P14源码原终止顺序，实际保护Python312解释器运行四个纯内存流控制，使用真实默认异常组stderr格式化。回执fsync失败，早先已确认P产物和本次未确认关闭记录均按各自状态统计。65536原始输入时早先确认内存产物197630、真实stderr263233；只用V594已剩B–H112580支付前者仍差85050，stderr进既有409600槽不重复扣。131072输入时前者394240、stderr525379，分别差281660与115779。若以真实渲染字节替换该槽且其他示例前缀仍同窗，合1839231，差B–H397439，其余正式生产者和未确认回执未加。此为受控输入的容量条件，未证明真实轨迹可达或正式超限。四个普通解释器控制，正式角色/保护写入0。V591发布见证、V577原控制台仍待，Native0/余1，正式R56与28/54待。验收G2_V595_PARTIAL_ACCEPTANCE_V1.json。


### V596 — P14晚失败相邻字节边界与拒绝重复制

沿V595同原方法用固定CPython实际渲染相邻序列：在示例112580剩额中P已确认末尾产物37186刚好、37187多3。409600外层stderr槽102127余1、102128差3；若同场允许将同一stderr按实际大小重拨，74295余4、74296差3。另执行明确缓冲替身和P14真实读者/异常组代码：4096个被独立拒绝字节，非帧路径在Native IO／full_refused／last_raw三处共24576个hex字符，帧路径在raw赋值前停止，只有两处共16384个hex字符。初版夹具缺ctypes的设置失败原样保留，以和保护Python直接ABI语义对应的小缓冲替身补证。八个普通解释器控制成功，未消费正式额度。全部为当前具体夹具与条件预算，运行可达最大、其他生产者和正式超限继续UNKNOWN。V591/V577原控制台待，Native0/余1。验收G2_V596_PARTIAL_ACCEPTANCE_V1.json。


### V597 — 冷启动实际文件打开与映像路径的具名读账

普通冷胶囊在166件和27父链同时持有下记录61实际代码打开和31映像名，另将模块来源/cache候选/固定引用分列。包含全部观察与必需引用得165件42660516正文含EOF请求；仅本次未观测psapi.dll42864正文，未给省读信用。进一步只算直接审计打开及命名映像92物理件已39888553；与现发行者15件按File ID ideal归并99件41899848，差32MiB参考8345416。证伪只裁掉来源旁证或纯去重可让固定全文路线满足参考值，未推定任何正式超限。输出为普通控制，仅映像路径观察不宣称映像背书，消费字节/preinit/实际失败源闭合仍待。现Map无角色动作；V591、V577待现场，Native0/余1，两回归待。验收G2_V597_PARTIAL_ACCEPTANCE_V1.json。


### V598 — 原目标证据索引与论文补记

校验当前声明的原始SHA和范围，保留原11项要求，合成四阶段及Policy两案限定通过，其他九项尚未完整。R56仅同一普通W组件，R47仅计数器和前置拒绝组件，正式回归均待。同V597冷映像31件的清单正文含EOF单走37908663，已经高于32MiB；从打开+映像+发行者的归并账去libcrypto一件的静态反事实仍36670423、差3115991。未变更DLL、未授源读取信用。论文补记区分实际样本、夹具实测、条件计费和仍缺的实际终态。历史V3正文与V9验收不覆盖。V591/V577待原控制台，正式Native0/余1，正式资源待。验收G2_V598_PARTIAL_ACCEPTANCE_V1.json。


### V599 — 等待原管理员控制台回证，阻塞登记

V595至V598及本轮同一现场条件连续出现。V591冻结发布原意图、流水、结果、独立回读及保护退出见证皆缺；V577原句柄/双流回证仍缺。实际只读原PID出生与wait复核：控制台30756及原管理者43720仍活，当前工具令牌不提升且在Job内。已提交V591冻结发布和V577原控制台只读状态两个明确操作。V598完整11项范围保持，两CC02场景限定通过，九项未结；实验前置仍依赖现场原件及真实联合资源。Goal服务实际返回blocked，与三文件对齐。Native0/余1，两正式回归待，V577保管UNKNOWN/V3/Keeper余额保持。审核G2_V599_SITE_WAIT_BOUNDARY_AUDIT_V1.json，服务结果G2_V599_GOAL_SERVICE_BLOCKED_RESULT_V1.json。


### V600 — V591实际保护发布与V592实物绑定

原控台V591动作真实落盘。六次CREATE_NEW三联流水，六件代码1198342字节与一个保护UTF8退场见证。发布者49012原柄退出0、双EOF和原柄关闭，发布原JSON、原stdout与保护承诺同摘要；stdout4491、stderr0。普通独立读回六件通过，工具终态0；再次同窗开六件核发布/独立回读/现物，V592实际FileID来源167件停用计划已写，工具终态0。普通冷胶囊持167源、27父目录、8同柄权源验证并关清，具名3623调用/43342956读取请求，较V584闭壳快照净123/193699。这仍为发布、回读、来源绑定及普通definitions夹具；实际受保护角色与整套资格运行0。V577原控台回证待，历史UNKNOWN保留，正式Native0/余1，两正式回归待。调度服务active。验收G2_V600_PARTIAL_ACCEPTANCE_V1.json。


### V601 — 新保护对象的正式输入固定与真实启动门

V600实际发布及独立同物回读锁定六件。生成仅补充来源的V601非派发材料；原V6旧Root/S/P引用本轮不冒用。按编译Entry/发行者核五资格、live Entry出生、三份终稿顺序、实际Commit后产生challenge并仅接受独立同物批准。没有制造正式计划、范围授权、Commit或Approval；外层真实角色、同窗B–H和八项资源值仍必需。新管理端167件、发行者15件按实物合并，共12重合，170件理想全读43739275，较32MiB参考差10184843；无抵扣路线56145743，管理端现有具名含metadata实测与发行者正文前缀条件56678271，完整R2待。V577仍等待原控台只读输出。正式Native0/余1，R56和28/54待。验收G2_V601_PARTIAL_ACCEPTANCE_V1.json。


### V602 — CC01 原19案例关联与A本地真实文件控制

复核归档R62当前源/初始源，遮蔽四函数后字节相同；旧19行执行状态维持NOT_RUN。按真实来源将V496/V497/V498的条件型组件与19个原行逐项关联，M4096/4097只证已提取数值门，当前生产源M固定0。冻结Evidence.write和close_stream实际对两个新普通文件作单次控制。合成S128000+C4096形成260096字节，真实write/flush/fsync/close并读回两原始输入；原始BOM、空白与LF完整，重复写拒绝且仅一次payload扣记。少1字节的另一新槽保持0、无write和扣记。未读取任何正式Policy/Approval原件，未启动正式角色，原R62完整测试仍未运行。V577原控台待，Native0/余1，B–H/R6/R7闭合待。验收G2_V602_PARTIAL_ACCEPTANCE_V1.json。


### V603 — 当前构建 R8 时间域对照

冻结V592两份实际等待方法在模拟时间和进程信号下，按共享90秒时间窗预留5秒，均在85秒截止。模拟终止84秒时两者通过，88秒时两者超时；此反例中独立发行者4秒启动，于94秒到达局部上限。Entry局部120秒与正的外层同步收尾无法完整容纳于全局120秒，正式执行是否超时为UNKNOWN。Commit后轮询128次、Sleep参数25毫秒，最后一个无开销名义检查时点为3175毫秒；本次未测真实响应时间。继续保留真实Commit后独立批准次序及同次退出、双EOF、关闭回证要求。V577原控制台只读回证待，候选余0。Native正式0/余1，两正式回归未运行。验收G2_V603_PARTIAL_ACCEPTANCE_V1.json。


### V604 — 当前 R8 固定等待与绝对剩余时间对照

按V590构建绑定实际Entry、ROOT、S、发行者调用点。Entry工作等待已压到余量，仍有ROOT和S的1000毫秒、发行者工作1000毫秒及收尾100毫秒固定请求。普通未命名Windows事件四组均真实返回WAIT_TIMEOUT，零等待有信号对照返回0、原事件关闭成功。在剩100毫秒时，固定1000实际1008.3318、按余量100实际110.1854毫秒；剩25时，固定100实际108.351、按余量25实际31.451毫秒。按余量处理只限制请求参数，未证明内核返回及最后退出、双流EOF、关闭或封存能按时。Python 3.14的perf_counter_ns在同进程的原生QPC夹窗，不能替代各角色实际出生和P自身时钟边界。正式R8未批准，真实正式超时UNKNOWN，V577原控台回证待。Native 0/余1，两正式回归未运行。验收G2_V604_PARTIAL_ACCEPTANCE_V1.json。


### V605 — 后继原生等待请求限宽并重绑定

使用已有调用前QPC与角色阶段截止、硬截止取小，保留事后原跟踪和句柄身份。ROOT与S工作等待及现有收尾参数接入，发行者工作与收尾同样接入。计费拒绝时返回独立失败值，拒绝路径不触发内核等待。按S→ROOT→Entry→发行者用原编译参数/W4/WX编译并从二进制回读绑定；观察器改用新发行者名，P14原字节一致。普通事件七项通过，其中五次实际等待、两次拒绝无等待，原事件关闭返回。每替换一次等待增量为零个计费时钟和原生调用；跨路径总次数、共同起点与实际真终态仍待。无受保护发布或受保护角色运行，V577原控台回证待。Native 0/余1、两正式回归未运行。验收G2_V605_PARTIAL_ACCEPTANCE_V1.json。


### V606 — 固定 P 解释器时钟域实测与共同窗交接

固定3.12解释器的普通时钟子进程真实退出0，父持原柄，双EOF各确认。64个子QPC样本组均落在父原生QPC夹窗。子perf由QPC提供，monotonic由GetTickCount64提供。第7、61个零基样本的同时偏移约束排斥一个固定偏移，间隙15118000纳秒。该间隙只证实测反例，不作为保证误差。列明Manager→Observer既有绝对时间、Observer→发行者物理控制合同、发行者→Entry计划与独立证书和Entry→ROOT→S受核Manifest四处交接。共同绝对窗及P原20/25/30本地时钟分别取证，当前未批准R8、未判正式时间。V577保管UNKNOWN待原控制台，Native 0/余1，正式回归未运行。验收G2_V606_PARTIAL_ACCEPTANCE_V1.json。


### V607 — 三角色受核 Manifest 截止消费端

Entry、ROOT、S 在原有受保护 Manifest 和原正式来源路径内核共同QPC频率、起点、层级硬截止和余量，按共同与本地截止取早。旧根的正式S释放前不再刷新工作截止；正式S的工作接入计费调用门。保留P14原字节及独立提交时序。普通编译重绑定四个候选，映像内实际摘要均回读。九项数值夹具通过，覆盖晚起同窗、更紧本地窗、错误时钟、阶段到期和父级零余量。各消费端通过路径增1笔计费QPC，Entry映像extent增4096字节，4件文件合计增8192字节，正式新构建资源另核。当前尚无真实外层及发行者时窗、共同生命周期和完整收尾；未发布、未运行正式角色。V577保留，Native 0/余1，两回归未运行。验收G2_V607_PARTIAL_ACCEPTANCE_V1.json。


### V608 — 发行者共同截止与三份文档同值门

当前未发布重绑定四候选。观察器按实际频率核对共同QPC与共享预算，并在发行者创建前重查工作时间。发行者在原观察者与目录检查后先采用物理控制合同，再扫描角色与准备Entry创建；按共同和已有截止取早，并验证保留尾段和Entry结束余量。原控制合同→执行计划的同一窗口SHA门、执行计划→锁定Manifest原字节比较均完成编译和顺序核对。真实Commit及独立批准次序照旧。普通7项原生与6项观察器夹具通过，发行者映像extent增4096字节，观察器为频率查询预扣3项并新增两处时钟采样；整次增量仍待实账。正式所需真实管理方起点及同次权限和收尾证据仍缺。V577待原控台，Native 0/余1，两正式回归未运行。验收G2_V608_PARTIAL_ACCEPTANCE_V1.json。


### V609 — 管理者产生共同 QPC 原字节和三载体

按V592原有SDK预算起点和10MHz原生QPC频率派生绝对窗，验证偏移、父级收尾、tick量化、外层界及过期。停用管理者已在首个目录动作前接入，既有正式次数门不放开。同次普通实测两个采样相隔20453800纳秒，产生同一402字节窗口。控制合同、计划和Manifest样例共用确切原字节，V608实际观察器校验函数接受，还核验七项拒绝。样例偏移不记批准值。当前无真实管理方起点、独立的正式数值和联合收尾权限证据，未发布或启动正式角色。V577待控制台，Native 0/余1，两正式回归未运行。验收G2_V609_PARTIAL_ACCEPTANCE_V1.json。


### V610 — 独立 START 接收窗与单阶段余量

同一受保护窗绑定批准绝对截止、轮询次数和间隔。接收在真实Commit后，并在Entry工作截止前核完批准，正常ACK与Commit沿原节奏。保持原观察者原柄和命令栅栏。128次上限的接收环条件账为768计费调用／4608原生项（含2304时钟）／5120元数据字节／4095输入请求字节；另有开始和收件后验证时钟、批准原件查询和整个后续尾段需联核。C八项条件对照保留第4秒、6秒窗、50毫秒的具体例，旧25毫秒末次3.175秒，不推定现场的人工时延。管理者/观察器合法同窗及四项联合拒绝通过，四候选编译及摘要回读完成。当前无现场决定或正式额度批准。V577仍待，Native 0/余1，两正式回归未运行。验收G2_V610_PARTIAL_ACCEPTANCE_V1.json。


### V611 — V610 三责任 R2 来源前缀账

以V592实际167件和V600历史保护物理来源为底，代入当前五件普通候选字节且新的FileID仍空。管理者、观察器、发行者的全文及EOF条件小计42819883／1407698／13355871字节，共1093笔请求。现有引导另有两份SDK、两份Observer与一份driver，5次读取443522字节，前缀合计58026974。假设所有责任完全去重，已列170件仍43755462。与32MiB算术差24472542；P现存32MiB代码门是内部角色合计，正式外层联合额度另须有据。64MiB账面剩9081890，尚缺其余角色、控制记录、元数据、双流读回、首次失败及最终收尾；V610批准段条件上限单列。未读保护正文，V577待原控台，Native 0/余1，两正式回归未运行。验收G2_V611_PARTIAL_ACCEPTANCE_V1.json。


### V612 — R56 T01 四个 Python 实际编译输入

固定R56的3.12解释器内，四个受核源shutil、bz2、lzma、_compression通过同一原柄读、两端原File ID与SHA核对、同一字节编译和执行。全部对象与V586来源身份吻合，本次四次正文打开且无四模块pyc打开。错摘要在执行前拒绝。普通原进程49288退出0且双EOF；正向20选择调用、87007读取请求字节，错摘要分支4次／56199字节。W候选静态接到实际T01变体的同记录，保持20变体和既有原生映像检查。历史两扩展回证引用，不冒充同次映像保管。整套正式R56和原28/54未运行，尚无实际新保护W或同次联合账。V577待原控台，Native 0/余1。验收G2_V612_PARTIAL_ACCEPTANCE_V1.json。


### V613 — 同一普通 W 的 R56 六来源与 20 变体

单次普通W46324，真实出生134410102408209688、原柄退出0、双EOF及原柄关闭均核，外层来源末态复核完成。T01同一记录四个Python以受核原句柄字节编译并执行，两个扩展实际映像同物，14模板20变体37注入66回调1121事件，77个确认文件；原journal271494字节。新具名账9923次／41455371读请求字节；独立清单601次／323098字节，总10524次／41778469字节，旧参考差524／8224037，其中W实测新增20次，四源正文87007、标识查询192字节计入。外层及正式其余角色、隐含开销仍待。此为工具Job内普通组件，正式R56 NOT_RUN，原28/54 NOT_RUN，Native 0/余1，V577仍待原控台。验收G2_V613_PARTIAL_ACCEPTANCE_V1.json。


### V614 — R47 T20 八相读回接入当前 Supervisor

V457受保护Driver已写八相，V544尾收据缺独立读取。在V544普通后继保留Driver和Runner绑定、原入口和保护门，加入正式R2批准值核对及原孩子退出0／双EOF后的固定STATE_WITNESS和八相只读，具名同柄、EOF、SHA、前相链、54索引及各相观察完整。关闭预留、期限前拒绝和原态保留。V446既有八文件和索引复核实得297计费文件操作和72757请求字节，471及415恢复事件保持；缺相、错摘要、开前与开后过期、字节超限、关闭预留不足六项拒绝均无未关普通句柄。没有批准正式额度或计为真实28／54，未发布保护后继。V577待原控台，Native 0/余1，正式R56也待。验收G2_V614_PARTIAL_ACCEPTANCE_V1.json。


### V615 — 同一 R47 候选保留两端计费及终态回证

V614接入了T20终态读回，仍携V544较早的启动读取下界。新候选以V585原修正为准接入V614，当前Driver和Runner原绑定照旧。新增在T20开始前按每次文件操作最多一项QPC并加一次末核的充足性检查，维持普通及紧急收尾分隔。通过5项早期下界、7项既有物理阶段读回及3项QPC余量对照。以旧152件清单和V446正向终态相加，条件子账3054次／47611921请求字节，较32MiB参考差14057489；本夹具路径QPC最多298，正式其余启动、失败和终态未证。无保护发布或正式主体启动。Native 0/余1，两正式回归待，V577原控台回证待。验收G2_V615_PARTIAL_ACCEPTANCE_V1.json。


### V616 — R615 单文件保护发布准备

复用V480实际通过的单文件准备入口和原控台30756，绑定合并候选96628字节。源摘要、父目录原身份、目标DACL及普通权限固定，原创建柄内冲洗、回绕、完整读回及EOF核定；外围仍保留出版者原柄及双流。当前目标未存在，槽未消费，现场命令冻结。普通独立回读器确认缺外层终态即拒绝，在终态后只回读新件。computer-use技能禁止自动操作终端；原管理员窗口需执行发布命令，V577原窗只读回证继续独立。发布0/余1，正式28/54和R56未运行，正式Native 0/余1。验收G2_V616_PARTIAL_ACCEPTANCE_V1.json。


### V617 — Native V610 五件保护发布准备

按V591实测路径冻结当前Entry、ROOT、S、发行者和Observer五件1114215字节以及独立退出回证上限。P14依据先前实际发布和本构建相同摘要沿用，不重复创建。普通实际预检核五源完整摘要、当前父目录和五目标缺席，计122次和1135172读取请求字节（末回报另），无保护写、无角色创建、末态0柄。新发布槽仍未消费，R615也完整等待原控台。正式独立入口、资源、Commit及收尾尚未授权实发；V577原控制台回证待。Native 0/余1，两正式回归未运行。验收G2_V617_PARTIAL_ACCEPTANCE_V1.json。


### V618 — V610 物理绑定器等待现场回证

以V592实际167件、V617五件待发布和已保护P14为基线接入V610管理者候选。后续核出版原柄、独立复读与当前同窗三方FileID、SHA及权限，再只替换五角色；P14要求原身份。内存正对照和错FileID、DACL、关闭不明、别名、陈旧ID及P替换六拒绝通过。实际入口验证确认发布结果、独立回读及保护退出三件均缺，未造实际计划；R615仍无原窗口槽或终态。无保护变更、额外正式批准与派发。Native 0/余1，R56和28／54 NOT_RUN，V577继续待原控台。验收G2_V618_PARTIAL_ACCEPTANCE_V1.json。


### V619 — R56 正式候选接入真实 T01 源字节

用正式W原有Native句柄、受核读取和关闭接入首变体四源编译，原两扩展映像、14／20／37／66条件照旧。普通受核3.12组件取回同物四源并编译、两扩展实际映像相符。原进程退出0、双EOF，正向Native28次和87391请求字节，错摘要前拒绝5次/56247，均无留存柄。V613原变体与新组件记录的完整Witness样例序列化115469字节，距262144条件余146675，不冒充正式上界。16件新源目录重绑定、正式L/W loader仍关闭，未发布。V617与R615现场回证未落，V577仍待。正式R56、28／54未运行，Native 0/余1。验收G2_V619_PARTIAL_ACCEPTANCE_V1.json。


### V620 — R56 V619 十六件准备与一次现场交付

从原V465已核现场和V619候选准备16件329871字节、唯一新目录。文件原创建柄冲洗和回读，外层保留原出生到终态、双EOF及关闭，普通读回首先要求实际外围原始回证。当前普通连续预检236次、363775请求字节，16源及空目标核验，末态0柄，无写和角色启动。R615、Native V610和R56 V619的三独立现场命令已集中，另列V577只读。当前V619启动槽无、发布余1，正式loader仍停用，实际正式R56与28/54均未运行、Native 0/余1。验收G2_V620_PARTIAL_ACCEPTANCE_V1.json。


### V621 — R7 观察器两份外部归档受控预扣

V610原archive在实际普通FileIO及固定SDK中R6=20、R7=10仍写11字节。新候选先作归档责任累计预扣，11在Create前拒绝，6+4齐整时加1拒绝；短写7保留预扣8且后续拒绝，原柄关清。未更改V617发布对象和历史原件。源绑定观察器两个独立归档上限16384+8192，V594假设向量剩112580先纳该项余88004，外层其他收据、正式容量、失败尾账仍缺，实际超限未知。三个现场准备仍待，Native0/余1，两正式回归NOT_RUN。验收G2_V621_PARTIAL_ACCEPTANCE_V1.json。


### V622 — 同一观察器的回报和两份原流共用 R7

V621普通候选与V583驱动衔接，原始流、独立出生回报和同一身份的检查点先按序列化实宽扣一次，出生回报读取保留原字节。两个可连续发生的UNKNOWN路径分别预留原每件32768上限，占用不与普通路径混抵。普通文件对照6原流+38回报满44后超一在Create前拒绝，两个25字节失败回报仍写出，重用同路径拒绝；一次请求8短返回7仍预扣8。V621条件B–H账面88004先扣两个失败预留余22468，仍需其他正常回报、管理者和原生责任以及R6/R8配合。未改V617或执行现场。三项发布与V577待，Native0/余1和两正式回归未执行。验收G2_V622_PARTIAL_ACCEPTANCE_V1.json。


### V623 — 管理者共同留存写入与引导帧必要字节

V610管理者四处落盘路径连到同一责任R7写前计费，ACK管道另计；留存到期、超额和路径消费原语保留。普通实测35字节正常满额、独立UNKNOWN43字节仍写出，超额无Create，短写7保持预留8。计划继续停用，UNKNOWN容量需要实际批准。当前167条物理身份及摘要最低18704 ASCII字节，冻结V610 driver 19863；若复用V622 recorder driver则20249，合38953下界，比V622旧示例22468差16485（旧驱动差16099），只有同B–H留存域的归属成立时才比较。V600历史普通63006仅作曾实测。正式其余责任、R6/R8收尾没有授信用。三项现场及V577待，Native0/余1，两正式回归未运行。验收G2_V623_PARTIAL_ACCEPTANCE_V1.json。


### V624 — 两份原字段从同柄压缩留存对照

普通CP314保留两个只读原对象，子进程通过明确的继承名单核原FileID和完整字节，从994字节配方按原字段顺序重建63575字节及相同完整SHA。普通同字节替代文件的FileID不同被拒，双子各原退出0/2及独立双EOF有据，角色主入口均未调用。若正式原两对象已计价且独立受权，同例新增留存差62581；显式子读申请多18025，正式R2/R3、启动初期源权以及同一次外层生命周期仍待。负例普通副本单独归档，本次不授正式抵扣，不动保护发布。V577与原现场三出版待，Native 0/余1，两正式回归未运行。验收G2_V624_PARTIAL_ACCEPTANCE_V1.json。


### V625 — 配方引导接入停用管理者

在V623候选改持久化短配方，原目录和driver要求批准保护根、同柄核DACL/有效权限及完整SHA、原FileID和回绕。明确承载两个新继承源柄，父端清继承但持原对象到终态。实际同一命令体在普通CP314使用790字节配方，重建43222字节后执行一次替身；错源摘要、错展开摘要、同字节换物均退出1，无驱动输出；四个原进程退出与双EOF经核。普通显式请求58142，维持新增两柄条件。真实当前保护源的启动前依赖、正式R2/R3/R7/R8及角色准入未证，未追加保护写，三出版和V577待，Native0/余1，两正式回归未运行。验收G2_V625_PARTIAL_ACCEPTANCE_V1.json。


### V626–V627 — 配方引导早期开件与名义 PE 枚举

V626早期审计在无扩展显式DLL名处拒绝，原stdout空、原stderr保留，原终态记录当次未落。V627独立普通槽仅在当前已核映像内唯一绑定kernel32请求，绝对路径仍对原名单。真实21个代码打开事件、27命名映像和6个DLL标签均核；删普通catalogue中的真实python.exe项时，在驱动执行前退出1，正例退出0，两原柄和双EOF均确认。枚举29选定原生查询、57348请求元数据缓冲字节另计；初始解释器加载、源消费字节和连续真实映像背书尚需正式父级证据。原发布准备不变、三出版及V577待，Native0/余1，两正式回归未运行。验收G2_V627_PARTIAL_ACCEPTANCE_V1.json。


### V628 — 引导中27个实际活体映像同物

普通CP314同一引导后/驱动前，27件逐个检查目录FileID和长度、原象对只读4096以内窗口的同物，NtAreMappedFilesTheSame全0，读柄和节柄逐件确认关闭。普通目录改python.exe身份仍同路径时，驱动前退出1，正向退出0，两原柄及双EOF完整。新增选择297次、明列元数据2592字节、同时最多2查核柄；原Kernel32显式重复同路径从5请求归一，ntdll显式请求另计。未读取27件全文，未减正式R2；受保护正式全生命周期、原件权限、源字节和早期模块仍待。三项现场及V577待，Native0/余1，两正式回归未运行。验收G2_V628_PARTIAL_ACCEPTANCE_V1.json。


### V629 — 普通引导跨同次连续来源窗口

同次普通父进程在子进程创建前核实并持有 V592 的167个源原柄、27个父目录柄和2个令牌柄，保持至原子进程39856退出0及双EOF，再核源身份和8个选定权限对象，最后全部释放。V628紧凑引导的27个实际映像与父持原件同物，21次早期代码打开均在原持有集合。
父SDK计3125次、43260760请求读取字节、峰值196柄及最终0柄，唯一一次普通Popen创建单独见原终态，未计入SDK的process_starts。子映像选择性核查297次及2592元数据请求字节。三个显式子输入请求合58180字节含EOF探读，完整引导、观察器启动和隐式内核I/O均在本小计范围外。
结果仅适用V592旧实际目录与V628普通引导。V610当前物理绑定仍待发布。R615、V610、V619各待一次既有管理员控制台发布，V577仍待原窗只读回证。正式Native 0/余1，R56与28／54尚未运行，V3和Keeper均无剩余额度。验收G2_V629_PARTIAL_ACCEPTANCE_V1.json。


### V630 — 当前紧凑引导两处准入接线缺口

复用V628原路径谓词，在原生打开处以陷阱截断。V618实际清单产出路径及其沿用的V592驱动路径均报MANAGEMENT_BOOTSTRAP_PROTECTED_SOURCE，均未触及打开。形态合格的保护路径抵达陷阱，仅验证门的走向。原manager次序为目录378、控制合同395、ACK402、保护来源406、创建观察器435。应在产生前三项作用前完成两份保护原件的准入。
只抽取观察器签名和留存类型。V622驱动需要R7ObserverReservation和reservation关键字，V617冻结的V610观察器两项均缺，V622配对观察器均具备。当前五件发布不含清单及驱动。现场同物绑定提供实际File ID后，才确定最终清单字节并将选定的成对来源、两个保护引导原件和R7联合账纳入后继。离线接口核对无正式额度信用。
三项现场发布均未见槽或终态，分别余1。V577保持UNKNOWN并待原窗只读回证。Native0/余1，正式R56和28／54尚未运行。V3和Keeper余额均0。验收G2_V630_PARTIAL_ACCEPTANCE_V1.json。


### V631 — 准备槽消费前核引导原件

从V628派生停用候选，先核两路径和宽度，保留运行时源与父链后同柄核目录清单和驱动。创建控制目录前完成原件权限、完整SHA、File ID与回绕。原配方格式、继承向量、启动及原终态处置未改。
离线抽取原候选与后继准备步骤，五个对照覆盖工作区清单、工作区驱动、错摘要、驱动可写及文件身份别名。五项均同因拒绝，目录／合同／ACK请求3降0。固定动态字段正向配方838字节同摘要，读申请和原柄向量一致。正常路径无新增选定原生调用和请求字节，驱动缓冲可能提前驻留最多131072字节，仍需联合测峰。
当前物理来源、V622观察器与驱动配对及正式预算未闭合。现场状态见验收的具名文件快照。V577续留原UNKNOWN，Native 0/余1，R56与28／54均未正式运行。验收G2_V631_PARTIAL_ACCEPTANCE_V1.json。


### V632 — 出生回证引用移至 Commit 所绑定的计划

从V415九份实际草稿解析并核对全文摘要依赖。接入V610出生回证后，旧结构的清单、联合证明、容量、运行时和回证形成环。旧文件保持原字节。Entry后继仅把出生回证引用从运行时证书移到Commit绑定的执行计划，保留完整manifest SHA、保护路径、同物原柄、独立实读、现有证书门及原进程身份。
13节点离线模型取得依次封存次序，其中manifest领先出生回证、计划、Commit、COMMIT_OBSERVED和独立START。以内存模型的完整摘要实核各边，改清单原字节时原回证摘要不符。语法首次引用旧同名头后退出2，按V610本地头优先的原顺序复验退出0。未生成可执行文件。
V622匹配观察器的驱动仍为首次拒绝诊断，需要另接正向编排及真实Commit后决定。三项现场仍无槽或终态，各余1。最新源码尚未合成或绑定为正式同构建，Native 0/余1，两正式回归未运行。验收G2_V632_PARTIAL_ACCEPTANCE_V1.json。


### V633 — Native 同构建候选的编译与产物角色表回读

沿V610冻结编译路径和48输入，依次连编S、ROOT、Entry、issuer，四者退出0。Entry纳入V632执行计划中的出生回证引用，观察器纳入V622共享留存。P14保留原字节。ROOT指向新S，Entry指向新ROOT，发行者从PE读出三条连续指针／长度／摘要记录并与新产物逐条核实。四旧叶名均从新原始产物消失，并测试同宽V610旧摘要缺席于实际角色表。
V633仍在工作区，四角色均未启动，未作保护发布。V622匹配驱动仍只覆盖首次拒绝，正式正向编排、真正Grant及Commit后独立START、实际物理绑定与R1–R8联合账待。V617保持独立V610候选准备范围。
R615与R56 V619仍可在同一原窗口独立发布，各余1。V577仍为UNKNOWN保管，原额度不恢复。Native0/余1，正式两回归未运行。验收G2_V633_PARTIAL_ACCEPTANCE_V1.json。


### V634 — V633 保护发布包与普通现场前置

以V633新编译实体、V617原进程出版协议和V591已核权限边界封存五件1115747字节及一份独立退出见证。P14沿用已保护原件。普通预检实际核五个来源对象、父链和目标缺席，结尾记录前122次、1136704请求读字节、峰9柄与末0柄。末回报另计4次落盘操作和2次stdout操作。
包装与现场命令的PowerShell语法、冻结摘要与长度已核。现场原管理员控制台30756发布余额1。V610旧包仅作历史候选，当前同构建使用V634。完成后依冻结独立回读入口关联保护退出、双EOF及五件File ID与权限。
本轮零保护写、零正式角色启动。正式Native 0/余1，R615与R56 V619独立现场仍各余1，V577原UNKNOWN保留。正向驱动、物理源权和正式联合资源仍待。验收G2_V634_PARTIAL_ACCEPTANCE_V1.json。


### V635 — V633 发布后物理角色目录绑定入口

将V634已冻结保护发布和V633同构建与V618原三方绑定复用，绑定当前实际的五个受保护角色、原P14及其余目录成员。正向内存对照得到167件、42821248字节，分别拒绝退出PID错、独立退出冲突、File ID换物、当前DACL变化、原柄关闭缺证及P14替代。模拟身份未落盘。
实际入口在发布记录、独立回读、保护退出回证三件缺失时拒绝且无实际目录输出。成功时用单文件记录物理来源和回证，维持禁派发。V622仍为首次拒绝对照，正向驱动字段和保护目录文件字段均待实际绑定。
V634、R615和R56 V619现场均无派发意图或终态，各余1。V577维持原UNKNOWN。Native0/余1，正式两回归未运行。验收G2_V635_PARTIAL_ACCEPTANCE_V1.json。


### V636 — V633 紧凑引导读账及 Commit 前控制上界

按V633长度及V635的167源模型，采用V631紧凑引导路线对账管理者、观察器与发行者具名请求。固定58013238字节；清单C读3次、驱动D读2次、配方W读1次，每项包含一字节探读。最大输入尺寸下该分项58672700字节，列出的读取1103次。此分项不含底层隐式读取、Entry／ROOT／S／P、正式正向构建余项和全生命周期收尾。
原发行者ACK与COMMIT各固定128轮。每帧4095上限约束累积实返，按源码正短读保守界每帧516032请求字节，实际Windows可达性未知。Commit后START已有独立的累计请求4095帽。25毫秒调度的末次名义轮为3175毫秒，真实截止还看原生开销、活体及获准绝对时限。
V634及两独立回归出版仍无现场回证。实际预算超限UNKNOWN，正式R2/R8均无值，Native0/余1。验收G2_V636_PARTIAL_ACCEPTANCE_V1.json。


### V637 — 控制匿名管道的复制权限和短读实测

普通同对象夹具核Windows授予0x120089含FILE_READ_DATA。原柄Peek见64，复制柄读17，原柄按64请求实返47。授0x120088时Peek和Read均Win32 5，原柄完整取64。单读柄的64、1、4095请求均等量实返。各分支EOF观察到109，末0柄。记录前50次工作调用、3次尾调用、7137读请求字节，零正式角色创建。
V622的正式代码路径目前只调用Peek，夹具证明的是复制柄可读能力和有竞争读者时的原读短返；不将该反例归给真实正式轨迹。仅去掉FILE_READ_DATA无法在此实物上保留Peek。继续按V636保守计费，较紧界需同次观察读者保管和ReadFile请求/实返，或接入明确的发行者确认。
三现场发布仍无槽和终态，分别余1。原V577 UNKNOWN保持。Native0/余1，两正式回归未运行。验收G2_V637_PARTIAL_ACCEPTANCE_V1.json。


### V638 — 原发行者输出显式 ACK 确认候选

发行者完成ACK身份与原柄核验后，在既有stdout经计费WriteFile输出一帧，观察端在原捕获流核两PID与创建FILETIME、活体及截止。替换V622正文可读复制柄，Commit与独立START原检查保持。候选最大帧166字节，格式栈192字节，另列原stdout持久化、副记录与实际读请求，联合上限未改。
真实发行者源码按现有头语法编译通过。普通无角色格式夹具实测最大宽度，接收端一个正向与七个拒绝对照通过。候选驱动仍用于首次拒绝边界，V633/V634冻结包未改，未发布V638。
V634、R615、R56 V619均待原管理员回证，各余1。Native0/余1，两正式回归未运行。验收G2_V638_PARTIAL_ACCEPTANCE_V1.json。


### V639 — 显式ACK在普通原进程双流中的实测

复用V638格式器和接收谓词、V633 EventCapture，在两组普通进程对观察真原流。正向原stdout152字节且正确接收，错Entry出生反例151字节，在下一控制帧前拒绝。两例发行者替身stdout和stderr各2次512请求，含各自EOF；Entry替身两流均仅1次512 EOF。原stderr分别实返28字节。八路原始流均封存。
四原进程均原句柄见真实退出0、末0柄。夹具尾读及真实终态按同次SDK账记录；不将本次调度和输出推定为正式R2/R7上界。V633/V634冻结范围继续保留，V638正向正式全链仍未接。
V634、R615、R56 V619均待原管理员回证，各余1。Native0/余1，两正式回归未运行。验收G2_V639_PARTIAL_ACCEPTANCE_V1.json。


### V640 — 显式 ACK 同构建产物

按S、ROOT、Entry、issuer连编49项来源，四角色退出0。从发行者PE核三条实际路径、长度及摘要，核新ACK标记和对应拒绝驱动，旧V633发行者未含该标记。合并V632计划回证和V638输出ACK，P14按原字节沿用，Commit及独立START次序保留。
发行者文件长度比V633多512字节，其他四件宽度不变。具名各读取责任按实际读次另纳账。V640未发布、未启动，正式正向驱动与物理、资源边界待。
V633/V634原包保留。V634、R615、R56 V619现场均无槽和终态，分别余1。V577原UNKNOWN。Native0/余1，两正式回归未运行。验收G2_V640_PARTIAL_ACCEPTANCE_V1.json。


### V641 — 显式 ACK 构建的发布前置与独立物理绑定

以V640产物封存五件1116259字节及独立保护退出见证。普通预检核实际五源、保护父链和目标缺席；结尾记录前122次、1137216请求读取字节、末0柄。包装原字节与PowerShell语法已核，现有原窗30756单次准备。V634仍绑定原V633。
实际绑定入口复用独立回读及三方同物，内存167件、42821760正文结果保持禁派发。等宽旧摘要、同摘要换File ID、变DACL和原柄关闭缺证均拒绝，实际仍缺发布、独立回读、保护退出三件。正向驱动、真正Grant与真实Commit后独立START仍待同次证据。
V641、R615、R56 V619的现场发布各余1，无保护写或角色启动。Native0/余1，两正式回归未运行。验收G2_V641_PARTIAL_ACCEPTANCE_V1.json。


### V642 — START 前同柄核独立决定原件

沿V640已绑定的真实Commit身份、原挑战和截止，将独立批准按固定保护文件、File ID、保护DACL、全文原字节和三原实例校验。现有C发行者独立重核保持。候选在写前置已发送闩锁，失败走原UNKNOWN保管，不再尝试。原批准文件读柄纳全生命周期保管。
离线对照：调用方APPROVE与文件DENY不一致时，旧观察者形成一次START，新观察者形成0次。14项首次拒绝、单次正向和重复／写出不明不重送均通过。按冻结SDK名义增量工作17次／最多14441请求字节，正常末段再核与关闭3次／48字节；全域预算仍待。无正式START。
V641发布原包完好且尚无现场回证，R615和R56 V619各余1。独立真实决定来源及正式正向入口仍待。Native0/余1，两正式回归未运行。验收G2_V642_PARTIAL_ACCEPTANCE_V1.json。


### V643 — 正向观察者控制顺序候选

在同次原ACK通过后接入正式清单、独立出生回证、计划和Commit的同实例引用；原生COMMIT_OBSERVED后才请求独立决定。候选调用V642同柄核决定，发START后才进双流与终态。文件提供者须从独立来源完成实际读回，候选不自生Grant或决定。
正向模拟各动作依序，11种首次拒绝加写不明与终态缺失，共13反例。过期、错出生引用或真实Commit回证不合时，保持原保管且不再发。无实际控制帧或正式派发，正式文件提供者未绑定。
V641、R615、R56 V619均仍待现场，各余1。Native0/余1，两正式回归未运行。验收G2_V643_PARTIAL_ACCEPTANCE_V1.json。


### V644 — 保护文档原件接入正向观察流

先绑定外部已核控制目录原柄，再按一次开启原柄核清单、计划、Commit的路径、对象、保护权限、全文SHA和EOF，将引用和正文交V643。回报持柄到同次收尾。V642承担已有START原件核对，V644仅在COMMIT_OBSERVED后交接，避免重复本角色START文稿读取。
离线正向和8项拒绝通过，错目录、File ID换物、等宽换字节、可写和过期都停在Commit前。错误Commit回证不请求独立START。按现有SDK条件增量56工作调用、98675请求读字节上界、尾重核关闭20次、4原柄；联合账未闭合。
实际独立文件权源尚未绑定，V641、R615、R56 V619均待现场。Native0/余1，两正式回归未运行。验收G2_V644_PARTIAL_ACCEPTANCE_V1.json。


### V645 — 正向文档引用的有界权源管道

候选在明确批准的非阻塞字节管道上用SDK长前缀，持调用方原权源查询柄，在发送前和交付后核PID、创建时刻、映像与活体。三阶段顺序随原Commit回证，短读费用按请求量累计。写出不明消费该阶段并不重送。外部主体资格单独由现场证据决定。
离线正向分片及8KiB决定正文包装通过，12项错实例、过宽、过期、重送等拒绝均无交付。六次原端复核每次6项选定调用、1072请求元数据字节，体、头、Peek均有显式上限公式，真实时序及合计未批准。
V641、R615、R56 V619现场仍无回证，各余1。Native0/余1，两正式回归未运行。验收G2_V645_PARTIAL_ACCEPTANCE_V1.json。


### V646 — Windows 非阻塞字节管道定向对照

普通自有双工名管道的客户端新开默认模式0，显式改为1后实际对端PID核合。复用V645精确读循环，90字节帧按1、3、23、63四请求等量实返，有EOF109，结束0柄。真实初始夹具进程在Job，正式权源构造器拒绝。
饱和对照的8192字节WriteFile返回成功位真、实写0。全宽确认不可用成功位替代，V645SDK短写不明时停止同阶段不重发原要求继续适用。真实数据只证明这次普通管道，正式联合账与主体仍无信用。
V641、R615、R56 V619均待现场发布，各余1。Native0/余1，两正式回归未运行。验收G2_V646_PARTIAL_ACCEPTANCE_V1.json。


### V647 — 原观察者绑定的文档引用服务端

与V645客户端复用SDK长度前缀及有界分段。服务端按原观察者PID、出生时刻、映像和非阻塞模式逐阶段复核，仅从独立已发行文件入口取得引用。START请求必须与服务端独立COMMIT_OBSERVED的挑战及已提供Commit摘要同时一致，才读取独立决定。未生成决定或授权。
模拟客户端和服务端全三阶段依序，超过单次SDK写量的回报同次分段交付。8项错端、错生日、终止、错清单、错挑战、拒绝和写出不明均按门停。每阶段三次原端复核，单次6选定调用、1072请求元数据字节；正式资源、真实供件与联合窗口未核。
V641、R615、R56 V619现场各余1，无实际权限决定或保护变更。Native0/余1，两正式回归未运行。验收G2_V647_PARTIAL_ACCEPTANCE_V1.json。


### V648 — 真实普通命名管道的三阶段对照

同一普通主体持自有分别非阻塞端，在实际Win32字节流跑V645和V647协议。正向客户端写124/729/281、服务端写404/738/674，双端按4字节头及正文接收，三阶段交付。错挑战时服务端只回前两阶段，不请求独立决定，客户端第三轮见109。两个对照均再见EOF109，末0柄。
测量使用普通夹具端点身份；V645正式构造器仍拒绝夹具Job。合计SDK前置234工作次／37954请求读字节、尾4次／8请求读字节，无子进程或保护写。联合正式角色、实际独立供件与容量未授信。
V641、R615、R56 V619现场各余1。V577保留原UNKNOWN。Native0/余1，正式两回归未运行。验收G2_V648_PARTIAL_ACCEPTANCE_V1.json。


### V649 — 正向观察者驱动候选

V649内联已验的V643正向顺序、V644原件读回和V645权源通道，观察模块强绑定V642。用外部核准的R1–R8和观察者账，沿原管道柄及原权源过程柄核主体，在创建前拒绝缺资格。已知首次失败保留原双流，写出不明仍走原UNKNOWN。
仅对照正向接口和终态要求，六项必需参数缺失、缺权源及原恢复拒绝按门停；无正式角色或保护写。候选39083字节，实际管理者与权源尚未绑定。候选正向收尾仍需联合峰值和实际R2/R8取证。
V641、R615、R56 V619现场各余1，Native0/余1，两正式回归未运行。验收G2_V649_PARTIAL_ACCEPTANCE_V1.json。


### V650 — 正向参数紧凑配方和原句柄继承

目录原字节承载静态正式参数，短配方仅带权源管道及查询柄、控制目录回证；ACK号码恢复成V649规定的整数。48责任普通对照，内联9982字节、紧凑1242字节，子级核全部展开摘要后验两个原文件及三个实际继承柄。原进程退出0和双EOF齐备。拟用8柄完整显式向量同时做别名与关闭对照。
首普通对照的替身漏import ctypes并退出1，原stderr已保留，修正只用于该替身。实际正式管理者与合格权源尚未接入。局部字节差不计正式R2/R3/R7信用。
V641、R615、R56 V619现场各余1，Native0/余1，两正式回归未运行。验收G2_V650_PARTIAL_ACCEPTANCE_V1.json。


### V651 — 正向管理者创建路径候选

从V631接V650紧凑引导与八显式继承柄。真实启动方应提供受核目录对象和独立权源原进程／管道；目录和驱动File ID均在创建前同柄比较。权源两副本进入明确向量，原创建返回后关闭副本保留其原出处。使用V649正向终态及同一原句柄退出和两路EOF，不走历史首拒绝的退出序列。
九项缺资源、错原物、错权源及错终态测试离线通过，直接普通命令行拒绝。首次构造源的异常分支缩进经语法检查修正。进入观察者后，在可核记录前正式次数为未知。无真实正向创建，批准目录和独立权源仍欠外部回证。
V641、R615、R56 V619现场各余1，Native0/余1，两正式回归未运行。验收G2_V651_PARTIAL_ACCEPTANCE_V1.json。


### V652 — 正向路径的 R2 具名分项及 R8 开口

以V640发行者及V642观察器宽度、V649正向驱动更新V636的紧凑读前缀。V651权源副本、观察者权源入场、V644及V642同柄读回和三阶段原端校验共并入固定205次及134560请求读字节。按各宽度上限，列出源、入场及原生三控制正文请求条件共59671909字节，尚加管道请求、回报及实际轮询。
具名分项扣除后64MiB参考差7436955，外层证据、其余角色、实际尾段及联合R1–R8仍待。原生ACK至Commit名义末轮3175毫秒，尚不能证明外部清单、原柄出生回证和Commit前缀可于同次真实窗口完成。正式R2/R8保持null，实际超限UNKNOWN。
V641、R615、R56 V619现场各余1，Native0/余1，两正式回归未运行。验收G2_V652_PARTIAL_ACCEPTANCE_V1.json。


### V653 — Commit 接收的独立绝对窗口候选

在同一R8合同中显式绑定Commit截止、轮询次和间隔，与后续独立START截止有序。原ACK保持原逻辑。原生Commit接收复用有界预扣和4095累计请求帽，观察者和正向供件沿用新截止，超时不进入下一阶段。
C候选语法通过，小C条件夹具保持128轮，将25毫秒旧名义3175与50毫秒、6000截止下4000毫秒输入比较，正向通过。Python缺批准、顺序倒置、截止和轮询异常拒绝，晚Commit回证仍保管。Commit控制正文静态上限改为4095；差511937字节是条件计费变化，当前正式路径未记信用。
V653尚未合正式构建，禁止把夹具6000等参数当正式批准。V641及两回归保护发布待，Native0/余1。验收G2_V653_PARTIAL_ACCEPTANCE_V1.json。


### V654 — 正向时钟与四角色同构建

同一V654编译S、ROOT、Entry和发行者，发行者原PE回读三个角色的路径、长度和SHA。V653独立Commit窗口进入发行者、观察器、正向驱动和管理者。P14沿旧字节。
构建时发现V651的V649驱动摘要抄录与真实同名源不同，保留旧档，在V654用实际新驱动和观察器摘要校正。配置对照取本构建原字节摘要，拒绝旧错摘要；无实际正式参数和权源。
新版未保护发布或角色启动，V641原范围仍为V640，各原现场待。Native0/余1，两正式回归未运行。验收G2_V654_PARTIAL_ACCEPTANCE_V1.json。


### V655 — V654 七件正向候选的保护发布前置

V654七件1216530字节独立冻结，包含四角色、观察器、正向驱动与管理者；P14沿原物。最多24行日志，加最终记录和stdout，内层保守写上界1347602，仍在协议2MiB准备上限内。未替换V641或使用历史额度。
实测普通预检核七源、保护父链及目标不存在，结尾记录前148次、1239841请求读字节、末0柄。脚本及现场命令语法和同包SHA已核；未做保护写，实际退出与File ID仍待。
当前正向发布使用V655原管理员命令。R615和R56 V619仍可独立准备，各余1。正式Native0/余1，两正式回归未运行。验收G2_V655_PARTIAL_ACCEPTANCE_V1.json。


### V656 — 七件保护实际回证的绑定入口

同窗读取V655出版、独立退出及普通读回，再对七件当前保护文件与原P14持原柄。模型保留167件运行时域、42826304字节，管理者和正向驱动分别保留保护身份，避免计入运行源重复。目录派发保持关闭。
内存正向及7拒绝覆盖换物、同宽旧摘要、DACL、关闭、引导别名和原退出实例。实际入口仍缺三份真实回证，未写实际ID目录。正式批准、独立权源继续待。
V655、R615、R56 V619现场各余1。Native0/余1，两正式回归未运行。验收G2_V656_PARTIAL_ACCEPTANCE_V1.json。


### V657 — 普通活体 Job 两项提交限额与宽限对照

同一工作夹具三次在Resume前确属新建Job。先提交和触碰8MiB，再对64MiB申请作进程48/Job128、进程128/Job48和128/128交叉。前两实际1455拒绝，宽限实际成功。原进程工作集及提交峰、Job峰和另一限额余量单列，三原进程退出0、双EOF与末0柄齐备。
工作集设置在普通令牌返回1314，保留该失败后单独进行仅提交量对照。原工作集flags10不作硬限制证明。首次夹具摘要抄录错误和早期1314均停在创建前；复验直接读取V639回证引用。正式R5须在合格主体与全角色同次证明。
V655、R615、R56 V619现场各余1。Native0/余1，两正式回归未运行。验收G2_V657_PARTIAL_ACCEPTANCE_V1.json。


### V658 — 同 Job 提交量对照与成员账差异

同一新建Job设128MiB进程、80MiB Job，两原句柄在Resume前确属Job。各预热8MiB。先询请求64MiB在两个已知活体时1455拒绝；经其原进程终态和双EOF后，另一仍活体的首次64MiB成功。两原退出0、管道双EOF、末0柄。
进程清单最初24字节缓冲返回234。扩大后与基础Job会计均返回4/2/0，已确原柄数2/1/0。不得据此称为排他两成员，保留真正成员和计数形态的未闭缺口；未把普通对照计入正式R5。
V655、R615、R56 V619仍无回证，各余1。Native0/余1，正式两回归未运行。验收G2_V658_PARTIAL_ACCEPTANCE_V1.json。


### V659 — Job 额外 PID 出现的生命周期窗口

自有新建Job分别于空、原进程暂停未分配、已分配未Resume、已Resume未发大申请以及原终态和双EOF后取会计和清单。活体数实际0/0/1/2/0。额外记录是不同PID，在Resume前无，在Resume后首样出现，终态后归0。排除清单重复行解释；额外PID归属未知，未查询该PID或生成64MiB申请。
原替身由stdin EOF退出13，原进程终态、两EOF与末0柄确认。正式R5排他成员和硬工作集仍待由合格宿主取证。V655、R615、R56 V619现场各余1。Native0/余1。验收G2_V659_PARTIAL_ACCEPTANCE_V1.json。


### V660 — 单字节 PE 子系统的 Job 名册对照

同一无CRT普通夹具两映像仅PE子系统第284字节3→2，保持Win32原创建、相同Job和双流。控制台样活体0/1/2/0，Windows样0/1/1/0。两个原对象均在Job内、退出0和双EOF齐备，末0柄。
额外PID只出现在本次控制台样，支持与子系统相关。身份未查证，正式四角色与实际P14/R5不授夹具通过。V655、R615、R56 V619现场各余1。Native0/余1。验收G2_V660_PARTIAL_ACCEPTANCE_V1.json。


### V661 — 同一控制台映像的创建标志与 Job 名册

同一控制台替身原字节、相同STDIO和自有Job。CREATE_NO_WINDOW活体0/1/2/0；仅将控制台创建标志换为DETACHED_PROCESS的对照为0/1/1/0。原父仍在既有Job，两原替身创建即在Job，再实际分配同配置新建Job；无breakaway。两原退出0及双EOF齐备。
仅普通同映像对照。新增现象支持为正式候选评估控制台创建边界，未更改保护源码、未核定额外PID实体、未授正式R5。V655、R615、R56 V619现场待，Native0/余1。验收G2_V661_PARTIAL_ACCEPTANCE_V1.json。


### V662 — 实际两 Python 解释器控制台标志与 Job 尾部

同柄保持实际CP312、CP314路径File ID与全文SHA，分别跑两种标志的公开标准流替身，全程保持普通现有Job。无窗口CP312名册0/1/2/0、CP314为0/1/2/1；分离控制台两组0/1/1/0。四原始句柄均退出0、双EOF与末0柄有据。
CP314无窗口在原退出及双EOF后仍有1个Job成员，身份未知，不能用两个原流终态推断整Job终态。分离标志结论限本次普通解释器，对正式角色、AppContainer和合格宿主不授信。
V655、R615、R56 V619现场各余1。Native0/余1，正式两回归未运行。验收G2_V662_PARTIAL_ACCEPTANCE_V1.json。


### V663 — CPython 3.14 原终态、双 EOF 与 Job 归零分测

同一解释器同公开输入，在原退出与双EOF后、写原流前持Job采样。无窗口两次观察仍1活体、第三次为0，首次归零观察距已核终态双EOF4.9233毫秒。仅分离控制台样首次0，距0.0949毫秒。两个原进程退出0，双EOF与末0柄确认。
上述是普通样本的观察点，不是正式结束时刻或R8上界。未查询额外PID，未把原进程终态替作整个Job终态。V655、R615、R56 V619现场各余1，Native0/余1。验收G2_V663_PARTIAL_ACCEPTANCE_V1.json。


### V665 — 三项保护发布和独立回读确认

原发布进程终态退出均为0，双EOF及原句柄关闭有据。V655七代码件及独立保护退出回证通过；R615一件与R56 V619十六件加一目录均通过普通独立回读。三项发布余额各0。
V656实际绑定167项运行时来源，管理者与驱动分别保有独立File ID。正式批准目录、R1–R8和活体独立权源待补。Native正式0/余1，R56及原28/54未运行。验收G2_V665_PARTIAL_ACCEPTANCE_V1.json。


### V666 — 已物理绑定的 V654 来源读取子账

与V654实际编译引用的十一项provider清单逐项对齐，并按V656的167/7/15项三责任来源分别计正文与EOF。实际长度推导固定58,110,294字节；沿C/W上限，子账58,507,610字节及1103条具名读请求，比V652同口径多6420字节。未套用旧承载者费用，真实同次终态、其余责任和正式资源值待。Native正式0/余1。证据G2_V666_NATIVE_V654_SOURCE_WIDTH_R2_V1.json。


### V667 — R615 实际原物参考目录与 R2

由V616同物发布与普通独立回读取R615路径、File ID、长度与SHA-256。沿V485/V486原152项顺序只替换R478，匹配Driver、Runner与22项系统对象。预QPC读请求下界47,550,105字节，增加10,941，调用下界不变。历史T20条件加72,757字节后为47,622,862。实际超限UNKNOWN，正式28/54未运行，Native0/余1。证据G2_V667_R615_PHYSICAL_REFERENCE_AND_R2_V1.json。


### V668 — R56 V619 原物目录及 H 正文门

按V620独立读回替换V543参考目录的16项后继，130项合计37,068,935字节，正文超H两证书的32MiB静态门3,514,503字节，原范围无扣减。对齐H/W的14/20顺序、ROOT/W六项T01及既有普通同W记录。正式R56未运行，Native0/余1。证据G2_V668_R56_V619_PHYSICAL_SCOPE_AND_CERTIFICATE_CAPACITY_V1.json。


### V669 — 管道客户端原 PID 的双进程对照

父连接后继承的子进程活体未改变服务端报告的客户端PID，子进程直接连接时报告子PID。两普通夹具均留在Job，原终态退出0且双EOF。V654预连接继承与V647首个原观察者PID检查存在直接冲突。保护源码及正式次数原样，Native0/余1。证据G2_V669_NATIVE_AUTHORITY_PIPE_PEER_ORIGIN_V1/authority_handoff_gate.actual.json。


### V670 — 观察者直接连接与原权源核验组件

普通双进程对照实测双方原句柄与管道PID相符，错误原件在首字节前拒绝并关闭，重复Open计费0。观察者正向连接段7次/1068字节，错误身份段预扣4次/8字节加1次尾部关闭。正式同构建入口和外部权源登记待，Native0/余1。证据G2_V670_NATIVE_OBSERVER_AUTHORITY_CONNECT_V1/fresh_authority_endpoint.acceptance.json。


### V671 — 观察器直接连接的管理器与驱动同构建

工作区后继统一配方与8降7继承向量，首拒绝、双路原证、ACK和Commit后独立START保留。离线通过10项，明确恢复前真实登记器、监听器原物、保护发布和联合资源待，Native正式0/余1。证据G2_V671_NATIVE_FRESH_AUTHORITY_SAME_BUILD_V1/same_build_integration.acceptance.json。


### V673 — 独立登记的原观察器副本实测

V672 终态映像查询WinError31保持UNKNOWN。V673独立普通对照先取活体原映像，退出后由原柄对照时间；从保留的Manager取得仅查询/等待的正确原件，错对象和错创建时刻均拒绝并关闭，按PID重开0。正向登记复制核验5次/1064字节。真实监听、控制通道和正式联合账还缺，Native0/余1。证据G2_V673_NATIVE_REGISTRATION_LIVE_IDENTITY_CONTROL_V1/authority_registration.acceptance.json。


### V676 — 同一原观察器的登记控制管道与数据管道

V674与V675的UNKNOWN原样保留；V675子stderr定位夹具模式查询函数入参缺指针，新增槽独立修正。V676普通同次原管道证明登记在放行前完成，观察器亲连后权源用登记原柄核对实际对端，两个证据端EOF和原终态一致；正式Job门仍拒此普通夹具。管理者及权源登记部分SDK207调用、9982请求读字节、798请求写字节。正式Native0/余1，R56及原28/54待。证据G2_V676_NATIVE_REGISTRATION_TWO_PIPE_ACTUAL_V1/two_pipe_registration.acceptance.json。


### V678 — 重启后现场原控制台重新绑定

实际开机2026-12-07 12:41:56+08:00，原控制台30756已失。V677命令语法和候选SHA通过；普通工具实测在写启动意图前被CC02_ACTUAL_ADMIN_HOST_REQUIRED拒绝，V677现场额度余1。V678后继以保护计划三元组绑定新管理员控制台，八项离线通过。V577历史UNKNOWN保留。正式Native0/余1。证据G2_V678_NATIVE_PROTECTED_CONSOLE_REBIND_V1/console_preflight_and_rebind.acceptance.json。


### V679 — 登记窗口的 R2 调用与请求量归因

按V674和V645对应具名位点核平V676实账，管理器／权源4／154次Peek和各2次ReadFile，固定分别17／28调用、3208／5344读取请求字节。基于单次阶段及前缀和正文共用池给出分片下符号上界。V677现场及正式联合账待，Native0/余1。证据G2_V679_NATIVE_REGISTRATION_R2_CALL_AND_BYTE_PROOF_V1.json。


### V680 — 控制端关闭后的数据阶段同窗句柄

同次普通管道分离对照在登记和数据原柄身份均通过后提前关登记控制端，权源4柄降3，管理器实测EOF时两个原进程仍活。数据末端实际双EOF、原退出0与关闭齐。只前移1次关闭，整段峰值不扣。现场V677待，Native正式0/余1。证据G2_V680_NATIVE_CONTROL_CLOSE_AFTER_DATA_IDENTITY_V1/control_close_window.acceptance.json。


### V681 — 独立 Commit 见证的原发送端核验

两份公开合成帧同为212字节且SHA相同，原发送端交付一帧，错原件在正文读取前拒绝，212字节仍在队列。双路原终态归档。正向片段16次/2364读取请求字节；后继正式原生发行者直连、独立权源接收及决策待。V677现场待；Native正式0/余1。证据G2_V681_NATIVE_INDEPENDENT_COMMIT_WITNESS_V1/independent_commit_witness.acceptance.json。


### V683 — 原生独立 Commit 见证发送组件

V682 /W4 /WX编译完成，首次帧宽检查UNKNOWN原字节保留。V683用同一DLL按现场排队量核211字节原生帧，正向16次/2140读/211写，错误权源8次/1072读/零写，均1次关闭，无第二次发送。真实原生发行者合同、独立权源保管和V677现场仍待，Native0/余1。证据G2_V683_NATIVE_EMITTER_FRAME_WIDTH_CONTROL_V1/native_commit_witness_emitter.acceptance.json。


### V684 — 原生发行者的计费Commit见证接线

工作区原生发行者候选按保护合同及独立权源原柄核端点，真Commit后按原计费宏发见证再发stdout；不确定写入原柄保管。/W4 /WX编译通过，两版仅布局执行证实固定命名存储加248字节。43996实际同人、Job外但未提升；V677待。Native正式0/余1。证据G2_V684_NATIVE_ISSUER_METERED_COMMIT_WITNESS_V1/issuer_witness_integration.acceptance.json。


### V686 — 命名管道描述符的有效实际长度

V677实际Job外管理员控制台31048通过，首个监听描述符返回长度门拒绝，历史UNKNOWN和槽留存。普通自有管道复现API成功且长度输出0；同柄描述符实际140字节。V686确切候选读取器通过，保留所有者、受保护DACL与普通有效权限门，现场独立槽余1。正式Native0/余1。证据G2_V686_JOB_FREE_AUTHORITY_BRIDGE_DESCRIPTOR_FIX_V1/descriptor_fix.acceptance.json。


### V687 — V686 现场通过与见证原柄后继传递

同一管理员控制台31048实际双管道登记、数据核验、双路EOF及真实退出0，监听普通令牌有效权限两项0。登记 SDK 子账197/9945/801，现场诊断额度0，正式Native0/余1。V687已将发行者继承增至5柄并要求管理ACK前登记真实发行者原柄，八项离线通过。同构建C与正式权源联合账待。证据G2_V687_NATIVE_WITNESS_ORIGINAL_GRANT_STAGE_V1/qualified_site_and_witness_abi.acceptance.json。


### V688 — 见证原生角色与观察器同构建

S→ROOT→Entry→发行者四项以/W4/WX重建，PE实际十一条路径/摘要引用均核，观察器、驱动及管理器同批固定。仅布局运行，与V684见证布局一致。V666同口径宽度子账增加25358，余责任及事实权源待。控制台31048同实例存活；正式Native0/余1。证据G2_V688_NATIVE_WITNESS_SAME_BUILD_V1/same_build_witness.acceptance.json。


### V689 — 同控制端第二原柄登记与直送见证

Job内普通三进程同次先登记观察器再登记发行者，三原件退出0与双EOF俱全，见证来自第二次登记的同一原柄。第二登记实账231调用/11268读取请求/940写入请求。现场控制台31048同实例。正式Job外权源、保护发布与联合预算待，Native正式0/余1。证据G2_V689_NATIVE_ISSUER_WITNESS_REGISTRATION_V1/witness_registration.acceptance.json。


### V690 — Job 外同控制双登记及见证现场诊断冻结

原31048同实例，沿V686描述符修复、V689同控制两登记与V681独立见证。三处保护监听和Job外身份待现场。命令语法通过；工具父实例错误于意图前拒绝，诊断余1。正式Native0/余1。证据G2_V690_NATIVE_JOB_FREE_TWO_REGISTRATIONS_PREFLIGHT_V1/job_free_preflight.freeze.acceptance.json。


### V691 — 十二件同构建和权源组件保护发布冻结

普通原件预检12项、213调用/1296345字节，保护实际写入0。冻结正文1267149、内部写请求上界1459661，现场发布余1，控制台31048同原实例。V690原意图仍待，正式Native0/余1。证据G2_V691_NATIVE_WITNESS_PROTECTED_PUBLICATION_V1/publication.freeze.acceptance.json。


### V692 — 十二件实际保护原件的独立绑定入口

结构对照核验167项Native核心、5件权源附属与角色独立，错File ID和别名拒绝。实际发布三证槽未齐，无正式目录生成；V690和V691现场待，Native正式0/余1。证据G2_V692_NATIVE_TWELVE_ACTUAL_BINDER_V1/binder_stage.acceptance.json。


### V695 — Entry原柄登记与现行保护发布更新

V693首次普通夹具第二登记前NameError，UNKNOWN保留。V694独立对照发行者和Entry两原柄同次登记、见证、原终态及双路EOF，第二登记645调用/15301读取/1225写入。V695改管理器和登记器、余十件旧SHA相同，十二件普通先验通过、V691旧意图0、保护写0。正式Native0/余1。证据G2_V695_NATIVE_ENTRY_BOUND_PROTECTED_PUBLICATION_V1/entry_bound_publication.acceptance.json。


### V696 — 含 Entry 原柄的 Job 外现场预检冻结

在原31048窗口把V694新增Entry交接纳入Job外诊断，仍使用V686实际描述符修复，三保护监听、直连见证及四夹具终态待现场。V690与V691原意图均尚无，当前V696与V695各余1，正式Native0/余1。证据G2_V696_NATIVE_JOB_FREE_ENTRY_BOUND_WITNESS_PREFLIGHT_V1/entry_job_free_preflight.freeze.acceptance.json。


### V697 — 独立权源交付前的保护文档原件核验

复用V644同柄读取及V688内容校验，在V647交付前核五原件。六项内存对照覆盖早期决定、错见证、回显差异、错File ID和同宽错字节，拒绝时审批回复0；无真实决定写入。V695/V696现场待，Native正式0/余1。证据G2_V697_NATIVE_AUTHORITY_BOUND_DOCUMENT_SUPPLY_V1/document_supply.acceptance.json。


### V698 — 独立权源会话候选内存对照

V698 通过语法和五组内存对照，覆盖登记顺序、原进程句柄复用和失败停止。现场仍需 V695 发布独立回读、V696 诊断、真实文档入口与终态管道回证。正式 Native 启动 0 次，余 1 次。证据见 G2_V698_PARTIAL_ACCEPTANCE_V1.json。


### V699 — 独立权源会话 R2 和计时账

按 V698、V697 和冻结 SDK 推导权源侧的固定计费及轮询变量。V694 第二轮登记的 618 次权源工作调用已包含在 664 次连续区间内。现场发布、准入回证、实际权源责任额度和各失败分支收尾仍待闭合。正式 Native 启动 0 次，余 1 次。证据见 G2_V699_NATIVE_AUTHORITY_R2_R8_PARTIAL_ACCOUNT_V1.json。


### V700 — R56 分角色证书和联合读取下限

按 V619 冻结入口、历史锁和普通 W 的映像原始回证核 130 项输入。H 已知前缀 740172 字节，L/W 各 898670 字节。仅移除 KERNELBASE.dll 时，L/W 仍各差 125021 字节。正式回归超限仍 UNKNOWN。证据见 G2_V700_R56_ROLE_CATALOGUE_AND_JOINT_READ_FLOOR_V1.json。


### V701 — R615 的 T20 读回及随后计费

九件文件按正式路径形状最多 270 次显式文件操作。271 次普通 API 余量只覆盖读回，加摘要封存及最终 Job 查询为 278 次。最后关闭失败仍保留 UNKNOWN。回归未运行，正式资源保持待定。证据见 G2_V701_R47_T20_READBACK_AND_NORMAL_TAIL_V1.json。


### V702 — R47 T20 回报和 Job 查询的准入门

后继稿把读回后的 7 次普通 API 納入同一准入门。277 次不足时在读前拒绝，278 次通过内存对照。最后关闭失败仍以 UNKNOWN 处理。后继保护发布和正式入口仍待。证据见 G2_V702_R47_T20_TERMINAL_ADMISSION_ACTUAL_V1.json。


### V703 — R702 单文件保护发布冻结

沿用 V616 原创建句柄读回和独立普通读回。普通令牌已复核实际父目录身份、DACL、有效权限和目标空缺。发布意图和实际结果均待现场。证据见 G2_V703_R47_R702_PUBLICATION_FREEZE_ACTUAL_V1.json。


### V704 — 已核 Commit 到独立 START 决定接口

先核同次直连 Commit 见证和观察者回显，再把挑战与三个原进程身份交给独立决定回调。内存对照覆盖挑战变化、见证错误、决定文件不符、无决定和超时；正式 START 尚未发生。证据见 G2_V704_NATIVE_INDEPENDENT_START_REQUEST_HANDOFF_ACTUAL_V1.json。


### V705 — 独立权源的三个原柄终态观测

用普通 Windows 夹具实测正常终止、已知非零退出和保持原柄的等待超时。完整终态观测计 12 次收尾调用、120 字节读请求，夹具分别归档双流原字节和 EOF。正式权源和同构建流回证仍待接入。证据见 G2_V705_NATIVE_RETAINED_ORIGINAL_TERMINALS_ACTUAL_V1.json。


### V706 — Native 发行者双流创建时保护

普通 Windows 对照显示无继承 ACE 的保护父目录不能给默认创建的子文件带来保护标志。候选复用保护记录写入器，实测双流上限合计 21 次收尾调用，增加 13 次和 2160 字节读取。正式替换发布、实际双流和角色联合账仍待。证据见 G2_V706_NATIVE_PROTECTED_ISSUER_RAW_ARCHIVE_ACTUAL_V1.json。


### V707 — Native 终态和六路原始流联证

同字节替换的普通 Windows 夹具验证 File ID 差异。候选管理器加入创建原柄身份，独立核验按三角色终态、双流 EOF、File ID 与散列接续。现场发布和真实正式回证仍待。证据见 G2_V707_NATIVE_TERMINAL_STREAM_EVIDENCE_JOIN_ACTUAL_V1.json。


### V708 — Native 权源与六流回证的七件保护发布补件

冻结补件并以普通令牌核对七件源码的实物身份、父链和目标空缺。实际发布之前必须有 V695 实物绑定和 V696 现场通过。保护创建 0 次，正式 Native 0 次。证据见 G2_V708_NATIVE_AUTHORITY_PUBLICATION_SUPPLEMENT_ACTUAL_V1.json。


### V709 — Native 基础件和补件的实物绑定

补件先核对发布与独立回读，再取当前原件身份，File ID 变化时正文读取 0 次。成功结构保留 167 个基础运行时引用并选择两份后继启动组件。正式准入仍关闭。证据见 G2_V709_NATIVE_BASE_SUPPLEMENT_BINDING_ACTUAL_V1.json。


### V710 — Native 权源同柄源码装载

8220 字节夹具由两次回读的 16442 字节请求收敛到一次的 8221 字节请求。持柄期间替换被拒，末件错摘要时未执行前件。正式九模块仍待现在构建的实物绑定。证据见 G2_V710_NATIVE_AUTHORITY_PINNED_CODE_INTAKE_ACTUAL_V1.json。


### V711 — Native 权源会话闭合顺序

九项模型覆盖正常路径、决定前来源变化、非零终态、超时和档案替换。非零或超时不请求管理器回执，且原件保留给外层。正式启动与审批写入均为 0。证据见 G2_V711_NATIVE_AUTHORITY_SESSION_CYCLE_ACTUAL_V1.json。


### V712 — 权源终态前缀与释放记录

用普通 Windows 夹具确认同一前缀在会话关闭成功和失败路径上保持同摘要。关闭失败不产生成功释放记录。外层实际封存和形式资源账仍待。证据见 G2_V712_NATIVE_AUTHORITY_RELEASE_RECEIPTS_ACTUAL_V1.json。


### V713 — V695 十二件保护发布和实物绑定

管理员窗口回报 V695 成功。原进程退出码 0，原柄关闭、双流 EOF 均有实测回证。普通令牌独立回读十二件并完成同物绑定。正式角色 0 次，下一道现场门为 V696。证据见 G2_V713_NATIVE_V695_PUBLICATION_AND_PHYSICAL_BINDING_ACTUAL_V1.json。


### V714 — V696 现场失败后的监听校验修复

V696 权源子进程因 named_listen 的 connector 未绑定自然退出 1。后继的三处显式绑定通过普通 Windows 管道对照，单次现场诊断待原管理员窗口。历史 V696 保留 UNKNOWN，正式 Native 启动 0 次。证据见 G2_V714_NATIVE_ENTRY_PREFLIGHT_REQUIRE_FIX_ACTUAL_V1.json。


### V715 — 诊断就绪屏障与重启后窗口绑定

V714 首登记耗尽轮询额度，观察者就绪超时，原始回证完整保留。V715 四角色就绪后才开启登记，已通过普通管道和启动顺序对照。待 PID 11848 窗口单次现场验证。证据见 G2_V715_NATIVE_DIAGNOSTIC_READY_BARRIER_ACTUAL_V1.json。


### V717 — V716 补件重绑与实物核验入口

七件目标及输入计划完全沿用 V708。V716 改绑 PID 11848 及 V715 的实际成功回证，普通预检和过期意图拒绝对照通过。V717 等待发布终态及独立回读。证据见 G2_V717_NATIVE_REBOUND_SUPPLEMENT_HANDOFF_ACTUAL_V1.json。


### V718 — V715 现场预检通过

四个诊断原进程均退出 0，双流 EOF 和监听器普通令牌有效权限 0 已核。Windows PowerShell Desktop 实际回证验证通过 V716 写入前置，等待同一窗口发布补件。证据见 G2_V718_NATIVE_V715_SITE_PASS_AND_V716_GATE_ACTUAL_V1.json。


### V720 — V716 保护补件和实际权源源码装载

V716 七件已保护发布并由普通令牌独立回读，V717 合并实物绑定通过。九模块同柄源码装载实测 174 次计费、141839 字节读请求、正式角色启动 0。R702 保护准备已重绑 PID 11848。证据见 G2_V720_NATIVE_V716_BOUND_AND_AUTHORITY_SOURCE_INTAKE_ACTUAL_V1.json。


### V721 — 权源联合时序和封存同窗

以九件保护源码和角色句柄代理验证封存峰值 35。普通工作和收尾的固定命名项分别为 515 和 292 次，变量项、启动器和全角色账另核。证据见 G2_V721_NATIVE_AUTHORITY_COHABITATION_BUDGET_ACTUAL_V1.json。


### V722 — Native 受核原件上下文交付签发方

manifest、plan、Commit 供件请求复用当次原柄身份及已验证的文件引用。五项模型覆盖不足证据、错误回证和传参篡改。正式签发未开始。证据见 G2_V722_NATIVE_DOCUMENT_ISSUANCE_CONTEXT_ACTUAL_V1.json。


### V723 — 独立 START 回执传输

使用 V645 实际长度帧和有界读取匹配同次请求摘要，在打开审批文件前拒绝过期或不符回执。九项内存对照通过，请求帧静态上界 559 字节。现场独立决定方仍待。证据见 G2_V723_NATIVE_INDEPENDENT_DECISION_RECEIPT_CHANNEL_ACTUAL_V1.json。


### V724 — 独立 START 决定接口双向对照

同一次原柄身份核验贯穿请求读取、决定前和回复前。十项模型通过；过期、身份变更和未出决定不产生批准回执。正式 Native 启动仍为 0。证据见 G2_V724_NATIVE_INDEPENDENT_START_PROTOCOL_ACTUAL_V1.json。


### V725 — 权源启动支持源码保护发布准备

五件固定源码的普通只读预检通过。实际合并清单的 Desktop 发布前置与回读关闭已核。待同一管理员窗口单次保护发布，正式角色 0 次。证据见 G2_V725_NATIVE_AUTHORITY_START_SUPPORT_PUBLICATION_ACTUAL_V1.json。


### V726 — V725 支持源码独立回读及实物装载

五件发布独立回读通过；四件支持模块和九件权源模块从已核原柄装载，V722 只读取一次。此预检未启动角色。证据见 G2_V726_NATIVE_V725_PHYSICAL_SUPPORT_AND_AUTHORITY_INTAKE_ACTUAL_V1.json。


### V727 — 管理器实际 V706 驱动绑定

实际清单的 V706 驱动被 V707 旧摘要拒绝。V727 只换一个冻结摘要。新驱动通过配置对照，错误观察者、旧驱动和缺 R3 继续拒绝。证据见 G2_V727_NATIVE_MANAGER_BOUND_DRIVER_SCOPE_ACTUAL_V1.json。


### V728 — Native 管理器控制入口

六项组合对照验证同一控制管道完成两轮登记，错原柄和单轮完成均拒绝。现场启动器仍待接入；证据见 G2_V728_NATIVE_MANAGER_CONTROL_ENTRY_ACTUAL_V1.json。


### V729 — Native 控制目录创建后的身份交接

管理器复用原创建路径所得的 File ID 和保护属性，首轮登记后由权源独立读回。不同路径、错误回执与无引用对照均已拒绝。证据见 G2_V729_NATIVE_CREATED_CONTROL_DIRECTORY_HANDOFF_ACTUAL_V1.json。


### V730 — 管理器与创建目录交接源码合批保护发布准备

四件源码已完成普通只读预检。V717 实际合并清单和 V726 支持回证在 Desktop 前置中通过。既有保护副本保留，后继待单次发布。证据见 G2_V730_NATIVE_MANAGER_HANDOFF_PUBLICATION_PREPARATION_ACTUAL_V1.json。


### V731 — 管理器支持件实物回证和准入计划后置绑定

V730 发布原进程退出 0，双流 EOF 和原柄关闭经保护回证确认。普通入口独立核对四件 File ID、字节、摘要和保护描述符。V731 两条内存模型通过 V729 配置门，十四条反例拒绝，输出仅变更三处动态字段。现场启动器、真实文书签发、Commit 后独立 START 及联合资源仍待。正式 Native 启动 0 次，余 1。证据见 G2_V731_PARTIAL_ACCEPTANCE_V1.json。


### V732 — Native 入口保护引用和预算前读取

按 V717、V726 和 V730 实物回证合并 16 个保护代码引用，V722 只计一件。普通只读组件执行 V729 的 exact 函数，SDK 请求 187149 字节、返回 187148 字节。该读及随后计划初读先于管理器预算构造；正式联合账须在外层覆盖。确认原控制台直接创建管理器以及管理器等待现场权源回证的先后约束。正式 Native 启动 0 次，余 1。证据见 G2_V732_PARTIAL_ACCEPTANCE_V1.json。


### V733 — Native 管理器延迟激活交接

先冻结分离声明，再接入 V729 就绪回证、V731 计划绑定和同柄分块回读。正常、满宽及十五项首失败模型通过。满宽组件上界 47 次及 141061 字节读请求，外层传输、发布、收尾和 R3 联合峰值另核。正式 Native 启动 0 次，余 1。证据见 G2_V733_PARTIAL_ACCEPTANCE_V1.json。


### V734 — Native 启动管道原柄互认实测

两名普通 Windows 夹具角色分别亲自打开连接。错误原柄仅发出 8 字节身份请求，正文读 0。READY、激活、ACK 通过，两原进程自然退出 0、双流 EOF、原柄关闭。正式 Native 0 次，余 1。证据见 G2_V734_PARTIAL_ACCEPTANCE_V1.json。


### V735 — Native 控制台直启与独立原对象终态核验

普通 Windows PowerShell 直接创建四个夹具角色。管理器和权源的原创建对象另交查询／等待副本，独立核查者与控制台的 PID、FILETIME、真实退出和关闭回证一致。委托叶退出 2，同 PID 错出生时刻在复制前拒绝。正式 Native 仍 0 次，余 1。证据见 G2_V735_PARTIAL_ACCEPTANCE_V1.json。


### V736 — Native 计划连续同物转交

满宽普通计划沿写柄、同物过渡柄和最终只读柄连续受持，下游共享只读打开成功，全长摘要和 EOF 已核。在原 SDK 只读打开路径发现未设置继承位，实测显式清单返回 87。正式 Native 0/余 1。


### V737 — Native 观察器两份原件继承位

V729 实测只读打开未设置继承位，首次显式清单拒绝。新候选仅在创建前设置并核查两份原柄的继承位，随后在正常或失败分支各清一次。五项模型通过，冻结 V729 保留。正式 Native 0/余 1。


### V738 — Native 启动构件合批保护发布准备

沿用 V730 已核发布与原进程终态回证，将六件 94805 字节的 V731–V737 构件冻结。普通源文件、六目标缺席及 Windows PowerShell Desktop 输入门均通过。发布尚未派发。正式 Native 仍 0/余 1，R702 现场回证未见。证据见 G2_V738_PARTIAL_ACCEPTANCE_V1.json。


### V739 — R56 当前 V619 四角色初始化来源及读量下界

四个普通原进程在 main 前封存来源、映像路径和双流 EOF。97 个当前文件原柄摘要与 V668 对应行一致。两件共有映像经 H、L、W 各全读，超过历史 32 MiB 参考 266584 字节。当前条件账 95487274 字节，正式核准值仍为空且实际超额 UNKNOWN。正式 Native 0/余 1。证据见 G2_V739_PARTIAL_ACCEPTANCE_V1.json。


### V740 — R56 共享原件与活体映像背板核验

一个普通持有者全读并持续持有 17 件原件。四个 V619 前缀共 68 项活体映像同物。W 同 SHA-256 异 File ID 对照被拒，四个原进程退出 0、双流 EOF。旧证书与准入未变。正式 Native 0/余 1。证据见 G2_V740_PARTIAL_ACCEPTANCE_V1.json。


### V741 — R56 共享同物证书候选接线

四个角色模型各关联 17 件经实际背板对照验证的来源，仍使用原读路径处理其余 289 项。13 项拒绝对照和三份临时副本补丁回放通过。冻结 V619、正式准入和次数保持。证据见 G2_V741_PARTIAL_ACCEPTANCE_V1.json。


### V742 — R56 普通签发线路和同次来源接入实测

独立夹具签发者核对持有者和接收原柄后发摘要。四个前缀完成 V741 接入与 289 项剩余正文回读。同 PID 错 FILETIME 控制退出 2，证书正文读 0；六个原进程和各自双流封存。正式 V619 准入未变，正式 Native 0/余 1。证据见 G2_V742_PARTIAL_ACCEPTANCE_V1.json。


### V743 — R56 同构建候选与装载计费

基于真实 V620 独立回读组装 19 件 V743 候选，ROOT/H/L/W 四普通前缀通过。新模块显式读请求合计增 60159 字节，正式启动门保持关闭。正式 Native 0/余 1。证据见 G2_V743_PARTIAL_ACCEPTANCE_V1.json。


### V744 — R56 下一级角色创建原柄交接

普通签发者从已核直接亲代的原句柄表取查询／等待副本。亲代关闭创建原柄时叶仍活，之后独立取得真实退出 0 与关闭，双路 EOF 完整。同 PID、错一个 FILETIME 的独立分支拒绝并关闭临时副本。正式 Native 0/余 1，证据见 G2_V744_PARTIAL_ACCEPTANCE_V1.json。


### V745 — R56 四层普通链的原柄交接

ROOT/H/L/W 各自打开独立控制线路，原 stdin 均保持。三次亲代关闭创建原柄前，独立端已取得同一原对象，后续核到真实退出和双流 EOF。正式受保护接线与完整终态预算仍待，Native 0/余 1。证据见 G2_V745_PARTIAL_ACCEPTANCE_V1.json。


### V746 — R56 三处挂起创建的授权接线

20 件候选保留原标准流与 Job。两个新增只读端、原柄先核后恢复及九项拒绝模型通过。真实普通挂起对照正常退出 0，错 FILETIME 分支恢复 0 次后由夹具收尾退出 91。正式 Native 0/余 1，证据见 G2_V746_PARTIAL_ACCEPTANCE_V1.json。


### V747 — R56 逐件交付首版 ABI 停点

四普通角色在首件权限查询时出现 NtQueryObject 名称缺失，退出及双流封存。保留 UNKNOWN，正式 Native 0/余 1。


### V748 — R56 串式映像原件两柄窗口

固定 ABI 槽 45 保留只读权限查询。四角色各完成 17 项，签发端逐件确认旧柄失效后发下一件。局部实测峰值 2 柄，正式资源及保护接线未变，Native 0/余 1。证据见 G2_V748_PARTIAL_ACCEPTANCE_V1.json。


### V749 — R56 串行原件核验接入同构建

20 件工作区候选精确装载。四角色各核 17 件、真实关闭与双流 EOF，局部峰 2 柄。额度 1 模型在来源请求前拒绝。正式授权与联合资源仍待，Native 0/余 1。证据见 G2_V749_PARTIAL_ACCEPTANCE_V1.json。


### V750 — R56 双发送者授权解析实测

既有 ABI 槽 53 核对独立服务端原进程。有效帧正常读取 338 字节；换对端及同 PID 错 FILETIME 在正文读取 0 字节处拒绝。九个普通夹具原进程及双流关闭完成，正式 Native 0/余 1。证据见 G2_V750_PARTIAL_ACCEPTANCE_V1.json。


### V751 — R56 普通串行组合停点

夹具父程序 read_ack 缺 time 导入，等待输出前仍持供件写端。独立核到本次普通接收进程出生与退出 96，其他完整双流保持 UNKNOWN。正式 Native 0/余 1。


### V752 — R56 已认证串行来源入口实测

普通 W 由 V749 实际准备入口解析双发送者后核对 17 件背板并释放。错路由在正文读取和来源请求之前拒绝。六个本轮普通原进程与双流闭合。V751 UNKNOWN 保留，正式 Native 0/余 1。


### V753 — R56 固定授权解析器同构建

22 件候选同时冻结。普通 W 用新构建固定解析器完成 17 件，错发送者正文与来源请求均为 0。旧代码与正式门保持，正式 Native 0/余 1。证据见 G2_V753_PARTIAL_ACCEPTANCE_V1.json。


### V754 — R56 V753 保护发布准备

复用 V620 发布和独立回读方法。22 件共 366214 字节，普通预检 26 柄、零写入，Desktop 现场命令语法通过。待现有管理员原控制台一次发布，正式 Native 0/余 1。证据见 G2_V754_PARTIAL_ACCEPTANCE_V1.json。


### V755 — 三项现场发布和当前物理构建回证

R702、Native 六件和 R56 二十二件的原发布终态及普通独立回读通过。Native 21 件从同柄核验，管理器选 V737。R56 物理保护构建普通 W 核验 17 件，错发送者不读正文。正式 Native 0/余 1。证据见 G2_V755_PARTIAL_ACCEPTANCE_V1.json。


### V756 — Native 管理器激活接收

真实保护文件身份与权限用于接收端核验，七项 V728 组合对照通过。正常接收新增元数据 12448 字节，新增正文读 0。实际主体、启动通道与资源仍待同次。正式 Native 0/余 1。证据见 G2_V756_PARTIAL_ACCEPTANCE_V1.json。


### V757 — Native READY 与激活接线

拼接实际冻结组件的五项内存 I/O 对照通过。正常帧 892、498、221 字节。错物无 ACK，证据保留 UNKNOWN。正式同次启动回证与联合资源仍待，正式 Native 0/余 1。见 G2_V757_PARTIAL_ACCEPTANCE_V1.json。


### V758 — R47 T20 关闭待确认保管

实文件正常回读 297 次、72757 字节请求，和 R702 一致。关闭模拟失败保留同物记录，无额外关闭。最终回报字段增量上界 199 字节。版本保护绑定与正式资源准入仍待，正式 Native 0/余 1。见 G2_V758_PARTIAL_ACCEPTANCE_V1.json。


### V759 — Native 与 R47 三件后继保护发布准备

冻结 V756、V757、V758 三件共 108100 字节。普通预检 107 次显式计费、139103 字节请求、峰值 9 柄且全闭合。只读核对 PID 11848 原控制台。现场准备发布 0/余 1，正式 Native 0/余 1。见 G2_V759_PARTIAL_ACCEPTANCE_V1.json。


### V760 — R56 当前保护构建同一普通 W

当前 V753 的单一普通 W 同次通过 17 项串行来源、六项 T01、20 变体、37 注入和 66 回调。持有者 23 件原件末态和关闭核验，W 真实退出 0 双流 EOF，77 件工作区文件独立回读。正式 R56 尚未启动，正式 Native 0/余 1。见 G2_V760_PARTIAL_ACCEPTANCE_V1.json。


### V761 — Native 当前权源九原件装载与首文书边界

当前九角色普通原件核验实际 174 次、144298 字节请求，已关闭全部原柄。两组旧输入均在源码打开前拒绝。文书夹具已到需要真实 manifest 引用的停点。正式 Native 0/余 1。见 G2_V761_PARTIAL_ACCEPTANCE_V1.json。


### V762 — Native START 响应原件引用

8180 字节决定可通过原文书检查，旧响应 8516 字节在发送前拒绝。后继单帧 460 字节，固定目录域上界 524 字节，观察者保留整文件回读。六项拒绝无 START，正式 Native 0/余 1。见 G2_V762_PARTIAL_ACCEPTANCE_V1.json。


### V763 — R47 普通 R7 输出与 CP312 停点

固定 CP312 的夹具在 T20 前因 runpy 所需 pkgutil 缺失退出 1，原句柄和双流 EOF 已封存。独立普通实文件对照短写 137 字节，完整未同步尾段 1737 字节，均保留已确认前缀 280 字节及 1737 字节请求，故障后该见证文件的最终回报写入 0。正式 Native 0/余 1。见 G2_V763_PARTIAL_ACCEPTANCE_V1.json。


### V764 — R47 固定 CP312 真实读回与 R7 对照

源字节直接装载夹具从固定 CP312 实际退出 0，双流 EOF。九文件 297 次、72757 字节、九次正常关闭。三份写出对照逐字节复现 CP314。V763 UNKNOWN 保留，正式 Native 0/余 1。见 G2_V764_PARTIAL_ACCEPTANCE_V1.json。


### V765 — R47 独立失败回证

固定 CP312 普通夹具原退出 1、双流 EOF，实际收到 614 字节失败帧，同一文件确认前缀 280 字节。结构完整的 1737 字节尾段保持未确认。候选独立额度 1024 字节，正式准入仍待。正式 Native 0/余 1。见 G2_V765_PARTIAL_ACCEPTANCE_V1.json。


### V766 — 当前六件单批保护发布准备

V756、V757、V762 三件和 V765 共 214282 字节，原控制台仍为 PID 11848。普通预检计 154 次、248816 字节请求、12 柄峰值及全闭合。V759 无发布意图，当前现场发布 0/余 1。正式 Native 0/余 1。见 G2_V766_PARTIAL_ACCEPTANCE_V1.json。


### V767 — 当前 Native 权源五帧容量

当前注册与文书格式夹具通过，共同请求整帧 702 字节、响应正文 828 字节。逐项一字节不足已定位对应拒绝。V766 发布现场仍待，正式 Native 0/余 1。见 G2_V767_PARTIAL_ACCEPTANCE_V1.json。


### V768 — R56 保护 V753 四级普通装载原件

当前四级流程同次原件验证，四原进程均退出 0，各自双流 EOF。已核具名装载请求 882198 字节，现有正式两发送者和联合账仍待。正式 Native 0/余 1。见 G2_V768_PARTIAL_ACCEPTANCE_V1.json。


### V769 — R56 W 正常产物与 H 累计写出边界

固定 CP312 写出两份 W 生产格式夹具记录，115535 和 13196 字节。预算摘要抄录拒绝保留，后续由冻结锁只读校对并验证 H 拒绝旧 L/W 独占 2 MiB 的输入。已列内层保留 1306624 字节，联合其他份额待证明。正式 Native 0/余 1。见 G2_V769_PARTIAL_ACCEPTANCE_V1.json。


### V770 — R56 授权读前直系父约束

固定 CP312 原子进程实际查询直接父 PID。相符进入既有端点判据，错父与预算拒绝均无授权正文读取。新增 3 项具名操作、52 字节，正式 Native 0/余 1。见 G2_V770_PARTIAL_ACCEPTANCE_V1.json。


### V771 — R56 直系父检查的固定后继装载

冻结二十二件共 367698 字节，V770 读取器纳入固定装载表。普通 CP312 在装载 18 件、132665 字节请求后因错父拒绝，授权正文/来源请求均为 0。正式 Native 0/余 1。见 G2_V771_PARTIAL_ACCEPTANCE_V1.json。


### V772 — R56 V771 保护发布准备

二十二件 367698 字节，普通预检 308 次、408664 字节请求、26 原柄峰值且全闭。已绑定管理员 PID 11848，V772 发布 0/余 1，V766 独立待现场。正式 Native 0/余 1。见 G2_V772_PARTIAL_ACCEPTANCE_V1.json。


### V773 — R56 发行方逐件租约保管

普通正常接收者完成十七件实物释放，提前确认的接收者被拒，第一件保持 UNKNOWN，后续发出零件。两原进程均有原终态和双流 EOF。正式 Native 0/余 1。见 G2_V773_PARTIAL_ACCEPTANCE_V1.json。


### V774 — 当前 R56 授权拼接的映像拒绝

W 已完成双来源授权读取 4442 字节，活体映像门拒绝，实际租约请求 0，原终态与双流完整保留。独立 CP312 证实读取器定义新增 11 个映像。V772 暂缓现场，V766 独立。正式 Native 0/余 1。见 G2_V774_PARTIAL_ACCEPTANCE_V1.json。


### V775 — R56 原生父查询与映像闭合对照

原 55 个 ABI 槽保留，追加零参数槽 55。普通 CP312 原进程退出 0、双流 EOF。原生父查询实测 17 件映像保持，错父及预算拒绝不读取授权正文。同构建重绑待，正式 Native 0/余 1。见 G2_V775_PARTIAL_ACCEPTANCE_V1.json。


### V776 — R56 原生修正后同一 W 完整普通合成

实际父进程与独立普通签发者共同完成授权，保持十七项映像及全部租约释放。同一 W 完成 20/37/66 和六项 T01，退出 0、双流 EOF、77 件输出独立回读。V774 UNKNOWN 保留，正式 Native 0/余 1。见 G2_V776_PARTIAL_ACCEPTANCE_V1.json。


### V777 — R56 V776 保护发布准备

二十二件 367268 字节，普通预检 308 次、408234 字节请求、26 原柄峰值且全闭。已绑定管理员 PID 11848，V777 发布 0/余 1，V766 独立待现场。正式 Native 0/余 1。见 G2_V777_PARTIAL_ACCEPTANCE_V1.json。


### V778 — 现场发布回证接续复核

R702 报错命令的摘要与冻结稿不符，断言停在执行前。历史发布及独立回读已通过。V766 与 V777 现场标记缺席，独立回读和正式启动均为 0。V778 两项内存正对照和五项拒收对照通过，未生成当前物理来源表。正式 Native 总计 0 次，余 1 次。见 G2_V778_PARTIAL_ACCEPTANCE_V1.json。


### V779 — R56 同次 W 追踪与封存差额

同一 W 原回证覆盖 20 变体、37 注入、66 回调、31,816 次追踪，比旧提案多 11,336 次。76 个用例文件与见证逐项对应，T06 和 T09 写前拒绝分别计费 2,597、16 字节。W 请求 192,793 字节，独立回读 190,180 字节，差额完整对应两项拒绝。外层夹具四份原流另保留 7,590 字节，正式联合账开放。V766、V777 待现场。正式 Native 0 次，余 1 次。见 G2_V779_PARTIAL_ACCEPTANCE_V1.json。


### V780 — R47 外层同物回读及短写准入

重用既有 Windows 原句柄打开方式，对存档执行有界复核，无夹具重启。V765 回读请求由 131,073 字节改为按长度请求 2,018 字节，含单独 EOF。V764 短写回证证明计费 2,017、文件 417、确认前缀 280，剩余 137 字节保持 UNKNOWN。现有 V765 夹具等长断言无法覆盖短写，正式外层入口及联合账待验。V766、V777 仍待现场，正式 Native 0 次，余 1 次。见 G2_V780_PARTIAL_ACCEPTANCE_V1.json。


### V781 — Native 启动与权源具名 R2 子账

九原件实测请求增加 2,459 字节。待发布权源后继同一路径条件加 96 字节。启动通道与权源端具名工作请求子账为 362,433 + 24P 字节，两方已列写入上界小计 16,460 字节。启动通道 512 次限制用于历史注册的 579 次 Peek 会短 67 次。现用 P、C、全角色与收尾仍待实测。V766、V777 待现场，正式 Native 0 次，余 1 次。见 G2_V781_PARTIAL_ACCEPTANCE_V1.json。


### V782 — 登记既有现场入口阻塞

V779 至 V781 与当前复查均缺 V766、V777 的发布及终态回证。当前 PID 11848 与出生时刻匹配，两个新保护目标范围尚空。普通工具进程与桌面自动化无法承担该终端派发。调度已为 blocked。正式 Native 0 次，余 1 次，两个正式回归待执行。见 G2_V782_PARTIAL_ACCEPTANCE_V1.json。


### V783 — V766、V777 现场发布和真实来源接续

两次原发布进程实际退出 0、双流 EOF、原柄关闭及独立普通回读，V766 六件和 V777 二十二件均同物。当前 Native 九件权源持原柄装载，实测 174 次、144,394 字节读取请求，全部关闭；未进入权源会话。R56 现保护树 21 条加载表与第 22 件加载器匹配；正式加载门保持关闭。R47 绑定 V765 同物后继。正式 Native 0 次余 1，两套正式回归待。见 G2_V783_PARTIAL_ACCEPTANCE_V1.json。


### V784 — Native 观察器配对修订

实际 V762 管理器要求 V762 观察器，实际 V706 驱动仍要求 V688。提取原定义对照确认旧配对进入驱动即拒绝。仅改驱动及其管理器的两处摘要，匹配组通过，三项混版拒绝；167 件运行时和保护角色清单同步换入 V762 同物，正文增加 377 字节。两后继 106,473 字节待一起保护发布及独立回读。本轮未启动角色。Native 0 次余 1，正式两回归待。见 G2_V784_PARTIAL_ACCEPTANCE_V1.json。


### V785 — Native V784 成对保护发布准备

冻结 106,473 字节的驱动与管理器，沿用 V766 原句柄退出及双流 EOF。普通预检实测 71 次工作调用、129,846 字节请求、1 次收尾调用，峰 6 且句柄归零。Desktop 解析、四项拒收对照通过。PID 11848 原窗口在线。发布 0 次余 1 次，正式 Native 0 次余 1 次。见 G2_V785_PARTIAL_ACCEPTANCE_V1.json。


### V786 — Native V784 成对回证接续准备

现版接续器核对同次发布摘要、原进程身份、退出、双流和两件 File ID。一个内存正对照与六项拒收对照通过，包含真实旧 V766 回证的错批拒收。V785 尚未派发，未形成现版物理来源表，正式 Native 0 次余 1 次。见 G2_V786_PARTIAL_ACCEPTANCE_V1.json。


### V787 — R47 V765 启动前读取下界

152 件目录扫描请求 47,555,153 字节。按当前代码五件再次核验和 70 字节 PE 头另计 602,631 请求字节。已知请求下界 48,157,784，返回准入下界 48,157,472。32 MiB 和仅目录扫描额度的拒绝已用原计数器内存推演。正式完整上限仍待，V785 待现场，Native 0 次余 1 次。见 G2_V787_PARTIAL_ACCEPTANCE_V1.json。


### V788 — R56 当前 CLI 的原始上下文缺口

核准三子角色调用点仍以 CLI 进入，读取端编号无独立父／发行者上下文。原门内存对照零源码读取。假设只开布尔开关，ROOT 在 95 具名次、199,892 字节后缺 shared runtime，H／L／W 各在 90 具名次、132,235 字节后缺认证上下文，均无角色 main。V785 仍待现场；正式 Native 0 次余 1 次。见 G2_V788_PARTIAL_ACCEPTANCE_V1.json。


### V789 — R56 两路授权读取端可达预算

复用 V776 档案 44 次、4,439 帧字节、748 元数据请求。现保护代码模型每边有效授权正文最大 272，与 16,384 正文及双前缀共 16,664 字节。失败整宽授权无正文消费。512 次正量 Peek 对照达到每边 1,060 调用和 19,444 读取请求字节。三边子账 3,180 次和 58,332 字节。正式同链与联合账待，V785 待现场，Native 0 次余 1 次。见 G2_V789_PARTIAL_ACCEPTANCE_V1.json。


### V790 — R56 租约退休查询后复核接收进程原件

仅新增一行保护门。查询间退出的内存对照中，旧组件确认第一租约，新组件保留 UNKNOWN 与待保管第一件，后续复制 0。正常 17 件均通过，增加 17 次活体回调。按原回调约束为 51 次具名 Windows 调用。正式同链与 V785 现场待，Native 0 次余 1 次。见 G2_V790_PARTIAL_ACCEPTANCE_V1.json。


### V791 — R47 外层失败归档验证

V765 真实归档的原监督器退出及双流回证，配合同句柄见证读回，保留 280 确认前缀和 1,737 字节 UNKNOWN。V764 短写真实文件与明确的内存回报通过，区分 2,017 计费、417 留存、280 确认和 1,600 未出现在文件。七项拒收对照通过。无实际新运行。V785 仍待现场，正式 Native 0 次余 1 次。见 G2_V791_PARTIAL_ACCEPTANCE_V1.json。


### V792 — R47 正常末条的原件身份

两份 2,017 字节的同摘要归档实际 File ID 不同。V792 在正常末条提交已有的同句柄设备号及文件索引，退出判据明确要求末条提交和关闭返回。验证三项拒收与正常内存对照。增量最多 112 序列化字节，额外系统调用 0，候选尚未发布。V785 待现场，正式 Native 0 次余 1 次。见 G2_V792_PARTIAL_ACCEPTANCE_V1.json。


### V793 — R47 正常末条与子双流的归档核验

新外层读取器同柄核对 V792 末条原件、输入范围、哈希链和输出双流字节回读。正常形状内存正对照及八项拒收通过。复核真实 V765 失败归档仍 UNKNOWN。尚缺同构建实际正常回证与外层合格入口。V785 待现场，Native 正式 0 次余 1。见 G2_V793_PARTIAL_ACCEPTANCE_V1.json。


### V794 — R47 普通正常归档夹具的导入拒绝

唯一普通夹具原 PID 28636 实际退出 1、双流 EOF、原柄关闭。CP312 顶层 concurrent 导入缺失，见证输出目录未建立，监督器候选未执行。保留实际 stderr。后继把导入移至 CP314 收集函数，只验语法。旧夹具 1/余 0，正式 0。V785 待现场。见 G2_V794_PARTIAL_ACCEPTANCE_V1.json。


### V795 — R47 原 CP312 修订入口导入预检

一个独立普通导入探测实际载入修订稿、R792 写入器定义与 V793 归档器定义。原进程退出 0，双流 EOF，原句柄关闭。V794 不重跑、见证未写，正式角色 0。V785 待现场，正式 Native 0 次余 1 次。见 G2_V795_PARTIAL_ACCEPTANCE_V1.json。


### V796 — R47 普通二进制双流正常见证实测

新普通夹具 PID 16424 原进程退出 0、双流 EOF、原柄关闭。两条真实管道各 7 字节四段，写入者 72 次具名操作、14 字节请求、见证 5,670 字节，独立同柄回读请求 5,671 字节。V794 未重跑，内部 Job／T20 为模型。原 28／54 与 Native 正式均未启动。V785 待现场。见 G2_V796_PARTIAL_ACCEPTANCE_V1.json。


### V797 — R47 R792／V793 成对保护发布准备

两件 115,886 字节真实普通预检通过，工作 96 次、读取请求 151659 字节，峰值 8 个句柄且已全部关闭。V797 和 V785 各待现场一次。正式 Native 0 次余 1 次。见 G2_V797_PARTIAL_ACCEPTANCE_V1.json。


### V798 — R47 当前配对物理回读接续

新读取器要求本次发布原进程、双流 EOF、同时两件 ordinary 回读和 V796 源码配对。一个内存正对照和八个拒收通过，含真实旧 V766 回证。V797、V785 现场仍空。正式 Native 0 次余 1 次。见 G2_V798_PARTIAL_ACCEPTANCE_V1.json。


### V799 — R56 最后一件租约的真实放行窗口

同一普通原进程 17 件关闭与 68 次活体检查均完成，单次 12 字节确证放行后退出 0、双流 EOF、原句柄关闭。源原件回读请求 21,391,961。正式发行、同链及联合资源待。V785 和 V797 待现场；Native 0 次余 1 次。见 G2_V799_PARTIAL_ACCEPTANCE_V1.json。


### V800 — Native V785 物理绑定及 R56 整次截止

V785 原发布进程退出 0，双流 EOF，普通独立回读两件，V784 驱动及管理器实际 File ID 写入候选来源表。R56 模型复现旧按条模式 136 秒，90 秒共享门在 11 件确证后停止，不发放行。已更正聊天抄录的 V797 摘要，冻结文件相符。V797 待现场。Native 正式 0 次余 1 次。见 G2_V800_PARTIAL_ACCEPTANCE_V1.json。


### V801 — Native 当前 167 件运行时同柄只读预检

复用已发布 V784 管理器的原件核验函数，普通主体实测 167 文件、27 父目录、8 描述符检查。运行时段 2,425 次与 43,208,651 请求字节，末段与驱动后峰 197 个且最终 0。无角色创建或保护写入，正式 Native 0 次余 1 次。V797 待现场。见 G2_V801_PARTIAL_ACCEPTANCE_V1.json。


### V802 — Native 计划交接中的四次全文请求

计划全文分别由外层、管理器两次及观察器引导读取；激活 ACK 前另做同物元数据，不再计一次正文。按 131,072 字节上限为 524,292 字节。加当前 V801 运行时具名读及已列驱动、SDK，部分请求小计 44,005,568。当前未签正式计划，未定联合值。V797 待现场。见 G2_V802_PARTIAL_ACCEPTANCE_V1.json。


### V803 — R56 实际普通租约共享截止

原接收者 PID 33968 在 8 秒同窗内完成 17 件、68 次活体核对。129 次 Peek、34 次数据读取请求 170 字节、最终一次 12 字节放行。真退出 0，双流 EOF，原句柄关闭。正式同链和 V797 现场继续开放。见 G2_V803_PARTIAL_ACCEPTANCE_V1.json。


### V804 — Native 管理器 R2 默认额度拒绝

现版 SDK 的管理器 20 MiB 在内存请求回放中拒绝。V801 运行时实测多于该额度 22,237,131 字节。已列的管理器部分按计划最大为 43,382,462；保留旧其他主体的全局条件小计 55,310,014。独立权源与收尾未齐，正式值仍空，V797 待现场。见 G2_V804_PARTIAL_ACCEPTANCE_V1.json。


### V805 — Native 原管理员控制台与未批准底稿

当前原 PID 11848 同创建时刻、提升主令牌、Job 外；原查询句柄全部回收。基于 167 件实际来源的未批准底稿 46,281 字节。默认拒绝；模型只开派发位仍在资源门拒绝。V797 待现场，Native 正式 0 次余 1 次。见 G2_V805_PARTIAL_ACCEPTANCE_V1.json。


### V806 — Native 管理器共享绝对截止

40 秒启动延迟对照中 V784 工作及收尾均延后 40 秒。V806 保留同一绑定绝对值，沿用原入口五参数。错管道、错原进程、不一致时间窗及超时等六项拒收通过。新管理器待保护发布与实测。V797 待现场，正式 Native 0 次余 1 次。见 G2_V806_PARTIAL_ACCEPTANCE_V1.json。


### V807 — R47 保护配对与 Native 实钟配置

V797 原发布进程退出 0、双流 EOF。普通独立回读绑定 R792 监督器和 V793 归档器两件实物。保护归档器复核旧 V796 普通见证，未重跑。V806 使用 SDK 实钟的配置对照维持共享绝对边界。正式角色未开始，Native 0 次余 1 次。见 G2_V807_PARTIAL_ACCEPTANCE_V1.json。


### V808 — V806 管理器保护发布准备

冻结单件 64,716 字节，普通预检 58 次、84812 字节请求，峰 5 个句柄且最终全闭。沿用 V785 实际驱动原件。V808 待原窗口单次发布。R47 V797 已物理绑定。正式 Native 0 次余 1 次。见 G2_V808_PARTIAL_ACCEPTANCE_V1.json。


### V809 — R47 同一次夹具调用差额

V796 原回证的 72 次显式 I/O 和 27 次管道调用有 8 次 ReadFile 重叠，合并为 91 次。另有源码可定位的 3 次成功夹具调用。内层和独立归档回读的已列请求为 5,685 字节。外层缓冲读取的逻辑请求单列，底层原生费用待实测。既有首次失败资料保留 UNKNOWN。普通夹具的重复等待及线程池退出缺少统一上界，正式收集仍待合格入口。V808 现场终态待回传。正式 Native 0 次余 1 次。见 G2_V809_PARTIAL_ACCEPTANCE_V1.json。


### V810 — R47 当前保护构建的普通首次失败回证

单次普通 CP312 夹具从保护路径加载 R792，原进程 28464 退出 1，原句柄关闭、双流各达 EOF。V793 同柄回读 814 字节，只确认前缀 282，后缀 532 保留 UNKNOWN。只发一条失败帧。外层读取请求 623 字节，另有见证回读请求 815 字节。普通夹具额度用完，正式 Native 0 次余 1 次。见 G2_V810_PARTIAL_ACCEPTANCE_V1.json。


### V811 — R47 历史输入的实际准入拒绝

固定 CP312 读取现版 R792，R42 清单在 SOURCE_FILE_IDENTITY 被拒。五份历史输入实有两个硬链接，协议前缀还在扩展名门 INPUT_KIND_SCOPE 被拒。原路径及内容保留。若沿用历史 152 件路线并修复输入路径，补计八项驱动输入后的已列请求下界为 48,918,074 字节。正式额度仍待实测闭合，Native 0 次余 1 次。见 G2_V811_PARTIAL_ACCEPTANCE_V1.json。


### V812 — R47 五份历史输入重新绑定

本地五份逐字节相同的独立单链接副本通过原读取器，协议前缀使用既有允许的 .txt 类型。Driver 与监督器只改来源路径和受影响的 Driver 摘要，保留 28 项顺序和现有 Runner。七件合计 628,312 字节，均待保护发布和实际同物回读。V808 继续待现场。正式 Native 0 次余 1 次。见 G2_V812_PARTIAL_ACCEPTANCE_V1.json。


### V813 — R47 七件保护发布预检

七件 628,312 字节，普通原句柄预检通过。收尾记录前工作 168 次、读取请求 667,952 字节，峰 13 柄、末态 0。冻结管理员原窗口单次发布，另留一次普通同物回读。V808 现场回证仍空。Native 正式 0 次余 1 次。见 G2_V813_PARTIAL_ACCEPTANCE_V1.json。


### V814 — R56 最终放行进入目录验收

内存对照复现 V776 在最终放行缺失时继续正文读取。两份候选使 ROOT/H/L/W 在目录成功前各核对一次现有 12 字节放行，空、截断、计数错、超长、标记错、超时及缺读端均拒绝。真实发行者通道和保护装载待接。V808/V813 现场回证仍空。正式 Native 0 次余 1 次。见 G2_V814_PARTIAL_ACCEPTANCE_V1.json。


### V815 — R56 放行接收夹具在固定解释器导入失败

接收者在顶层 uuid 导入退出 1，发行者因缺接收终态放行也退出 1。两个真实原句柄均已关闭，保全已得原始失败回证。发行者部分启动 stdout 未进入异常封存。普通夹具额度用完，正式额度保持。见 G2_V815_PARTIAL_ACCEPTANCE_V1.json。


### V816 — R56 固定 CP312 的修订夹具导入回证

修订后固定 CP312 3.12.14 加载夹具定义、两份候选与保护 ABI。修正抄录摘要后按同一候选账校验。补齐异常中的发行者先期 stdout 和终态封存。本轮发行者及接收者各零次。V808/V813 现场回证仍空。正式 Native 0 次余 1 次。见 G2_V816_PARTIAL_ACCEPTANCE_V1.json。


### V817 — R56 双来源授权及真实发行者放行回报

一对普通原进程真实完成合成授权和同发行者 12 字节放行。读前后各核服务器及原件，选定最终读端收费 16 次、320 请求字节，其中线帧 12 字节。重复调用无新增读，借用句柄 5 个均关闭。两个原进程均退出 0，双路 EOF。普通额度用完，正式 Native 0 次余 1 次。见 G2_V817_PARTIAL_ACCEPTANCE_V1.json。


### V818 — R56 同一发行者整段夹具停在首个租约回收

原发行者实际送出首件租约，收到两条共 10 字节请求。回收探测仍返回句柄，该句柄对应对象缺证，已确认回收 0 件，最终放行 0 次。发行者和接收者两原句柄均已关闭，原始失败流保全。普通额度用完，禁止重跑。见 G2_V818_PARTIAL_ACCEPTANCE_V1.json。


### V819 — R56 同号异物实际对照

本机普通诊断实测编号关闭后即复用到同一路径的独立打开，旧复制探测仍返回句柄。同原物比较返回相同，空位返回 6，同号新原物返回 1656。诊断 6 柄全闭。V818 未保存其探测对象身份，保留 UNKNOWN。正式 Native 0 次余 1 次。见 G2_V819_PARTIAL_ACCEPTANCE_V1.json。


### V820 — R56 同一普通发行者的 17 件原物回收和最终放行

双来源授权与 17 份实际只读文件租约在一个普通原进程对内贯通。17 次远端探测均有本地返回、真实比较为非同物 1656 且全部关闭。发行者仅一次 12 字节最终放行，接收者只读一次。文件原件保管至同一接收者终态。原进程退出均为 0，双路 EOF。V818 独立 UNKNOWN 保留，本次普通额度用完。正式 Native 0 次余 1 次。见 G2_V820_PARTIAL_ACCEPTANCE_V1.json。


### V821 — V808/V813 实际保护发布及独立读取

两个原发布进程均退出 0、双流 EOF、原句柄关闭。普通回读实际核对 V808 管理器 1 件、V813 七件。R812 固定 CP312 实际通过七件选定输入原门，计 169 次、628,326 请求字节，原 28 项顺序保持。两批发布和独立读取额度均用完。正式 Native 0 次余 1 次，正式 R56、原 28／54 仍待。见 G2_V821_PARTIAL_ACCEPTANCE_V1.json。


### V822 — R56 同一普通 W 完整工作负载

同一已核 W 完成 17 件映像原物核验与真实租约退休，在一次认证最终放行之后实测 20 变体、37 注入、66 回调。T01 四份正文与两份扩展均在发行者 23 件原件连续保管窗内联证。两原进程退出 0、双流 EOF、原柄关闭。独立清点 77 文件并回读 20 条见证。正式 R56 未开始，Native 0 次余 1 次。见 G2_V822_PARTIAL_ACCEPTANCE_V1.json。


### V823 — R56 同一普通四层链的三条授权边实测

现有受保护 V776 装载前缀在同一四层链执行。H、L、W 按各自的实际直接父进程与同一发行者核对帧和查询等待原件。三边各读取一次，四角色均退出 0，原柄关闭且双路 EOF，双流分别归档。完整 W 工作负载仍是另一条 V822 回证。正式 Native 0 次余 1 次。见 G2_V823_PARTIAL_ACCEPTANCE_V1.json。


### V824 — R56 合并夹具发行者类型绑定失败

四个普通原进程已发出。ROOT/H/L 前缀已落盘，W 创建原件已交接。发行者在首次发放前因未绑定 wintypes 退出，原进程终态和 EOF 缺证，保留 UNKNOWN。普通夹具次数耗尽，正式 Native 0 次余 1 次。见 G2_V824_PARTIAL_ACCEPTANCE_V1.json。


### V825 — R56 同一普通四层链完整 W 实测

修正 V824 发行者比较器类型依赖后，新原进程链的三条授权边、17 件原物回收和最终放行与同一 W 联证。W 完成 20 变体、37 注入、66 回调。T01 六件在 23 件文件保管窗核对；四角色均退出 0，原柄与双路 EOF 完整。独立核对 77 文件。正式 Native 0 次余 1 次，正式 R56 未开始。见 G2_V825_PARTIAL_ACCEPTANCE_V1.json。


### V826 — R47 当前 R812 运行时及固定读取的实测账

实际 CP312 按原 R812 门读取 152 件运行时原件。PE 头实读 70 字节并关闭，包装器误认状态名称后停止，原 UNKNOWN 记录保留。余项另做只读回证。两个不重叠实测段合计 4,625 次、48,918,774 字节读取请求。正式外层、策略凭证及收尾费用待核。正式 Native 0 次余 1 次。见 G2_V826_PARTIAL_ACCEPTANCE_V1.json。


### V827 — R47 首条入场见证的容量实测

保护 R812 对 166 条已测读取行产生 78,764 字节的受控 ADMITTED 记录。8 KiB、记录少 1 字节、扣除失败预留后空间少 1 字节，均在真实写入之前拒绝。当前首条和最低失败份额合计至少 157,528 字节。首次关闭夹具签名误配保留 UNKNOWN，修订对照另证写入及关闭。正式 Native 0 次余 1 次。见 G2_V827_PARTIAL_ACCEPTANCE_V1.json。


### V828 — R47 当前普通 R812 有界外层与同物归档

独立外层从创建前用同一绝对时限持有普通 CP312 原柄，退出 0、外层两段均 7 字节并各达 EOF。R812 首条 78,838 字节，归档实读 84,219 字节。V793 回读确认内层双流及见证原物。两次同柄内存查询实际返回，终态工作集峰 34,177,024、提交峰 25,632,768 字节。正式 Native 0 次余 1 次。见 G2_V828_PARTIAL_ACCEPTANCE_V1.json。


### V829 — R47 EOF 迟返普通夹具异常形态不符

有界循环实际到了工作截止，原进程退出 37、原柄关闭。夹具把 ValueError 写成 RuntimeError，截止原流和逐路 EOF 缺证，保留 UNKNOWN。普通次数用完，正式 Native 0 次余 1 次。见 G2_V829_PARTIAL_ACCEPTANCE_V1.json。


### V830 — R47 同一原进程截止及迟返 EOF 实测

独立修订夹具在 1.250384 秒记录 UNKNOWN，两路各保全 7 字节。已知原进程退出 37，stderr EOF、stdout 未达。关闭外层已拥有的 stdout 写端后，尾段一轮、一次 Wait、一次新增 Peek、零新增 ReadFile，再证同一原终态、双 EOF 及关闭。初始 UNKNOWN 保留。正式 Native 0 次余 1 次。见 G2_V830_PARTIAL_ACCEPTANCE_V1.json。


### V831 — R47 真实 Job 起点及排他目录拒绝

原子进程挂起时属于实际私有 Job，随后模型包装器先建父目录，Driver 按原排他门拒绝，子退出 2。Job 读到 2 件累计、1 件活动，尚缺成员身份，V831 次数用完。见 G2_V831_PARTIAL_ACCEPTANCE_V1.json。


### V832 — R47 同次真实 Job 的普通模型、八相及额外成员实测

同一 R812 执行完整 28／54 普通模型并读回八相，297 次、72,433 字节请求。保护来源 157 件同窗保管，外层原进程退出 0、双 EOF。Job 真实列表先有模型子进程，后多出 PID8084，原子退出后该成员仍在，尾段复查清空。该 PID 的映像与出生来源缺证，正式成员准入保持 UNKNOWN。见 G2_V832_PARTIAL_ACCEPTANCE_V1.json。


### V833 — R47 同一真实 Job 中额外控制台宿主的身份

普通模型仍完成 54 变体，新实测额外成员 PID5304 为 C:\Windows\System32\conhost.exe。已按其查询等待原柄核对出生、映像和同时在同一 Job，原柄关闭。尾段列表清空。V832 的 PID8084 保持 UNKNOWN，正式成员范围未放宽。Native 正式 0 次余 1 次。见 G2_V833_PARTIAL_ACCEPTANCE_V1.json。


### V834 — R47 分离控制台对照保持单一 Job 成员

仅将子创建的 CREATE_NO_WINDOW 更换为 DETACHED_PROCESS，显式 Job 和句柄清单、提交限额未变。14 次采样累计一直为 1，终态成员列表为空。28／54 模型与 T20 八相同次通过，外层退出 0、双 EOF。候选待保护发布与正式联合准入。Native 正式 0 次余 1 次。见 G2_V834_PARTIAL_ACCEPTANCE_V1.json。


### V835 — R47 分离控制台监督器单件发布准备

V834 候选只重绑自路径，准备一件 101,904 字节。普通原柄预检 83 次、137,222 读请求字节，峰值 7 柄，末态 0。原管理员 PID11848、一次发布和一次独立回读均固定。正式 Native 0 次余 1 次。见 G2_V835_PARTIAL_ACCEPTANCE_V1.json。


### V836 — R47 分离控制台 R834 实际绑定与正式草稿预检

V835 保护发布原进程退出 0、双 EOF 并关闭。普通独立回读绑定 R834 的实际 File ID。正式草稿按八件 Driver 固定输入和原 28 项顺序建立，资源仍待决。真实 R834 仅实际读取一个文件便以 RESOURCE_LIMIT_NOT_APPROVED 停止。正式 Native 0 次余 1 次。见 G2_V836_PARTIAL_ACCEPTANCE_V1.json。


### V837 — R47 当前 R834 失败 stdout 帧最大字段对照

真实保护 R834 对 PID、FILETIME、File ID 和 T20 待关闭项的保守联合宽度只发出一条 865 字节原始帧，距 1,024 字节上限余 159。重复发出在写入前拒绝，原进程双 EOF 和终态已核。正式 Native 0 次余 1 次。见 G2_V837_PARTIAL_ACCEPTANCE_V1.json。


### V838 — R47 同次见证容量与外层收尾边界

V834 普通见证逐帧回读，首条 84,354 字节，非末条合计 109,140，最终回证 18,051。同一记录形态按 R834 预留规则至少需 193,494 字节。R2 的 393 次已含 T20 的 297 次，外层两次见证回读共请求 254,384 字节。关停未确认时，最终见证与独立失败 stdout 可同次计费。普通外层异常等待无绝对截止，归档也超出该夹具的监督截止覆盖。正式 Native 0 次余 1 次。见 G2_V838_PARTIAL_ACCEPTANCE_V1.json。


### V839 — R47 归档同次读取回放

V839 uses the V793 verified pass to deliver the V834 Job/T20 join. Read-only CP312 replay preserved the 14 Job samples, eight T20 rows and old normal/failure results. Witness requests dropped from 254384 to 127192 bytes and from 3 to 2 calls. The current live external absolute-deadline and first-failure custody gates remain open. Formal Native 0 starts, 1 remaining. See G2_V839_PARTIAL_ACCEPTANCE_V1.json.


### V840 — R47 失败诊断编码前限宽

固定 CP312 对照中，4096 个补充平面字符的异常消息转义由 49,152 字节降至 1,536。完整诊断对象上界 3,694 字节。保留 V834 其他字段的 18 处诊断投影为 84,615 字节，距普通夹具记录上限 98,304 余 13,689。R840 本地候选未发布，正式完整失败见证与外层收尾仍待。Native 正式 0 次余 1 次。见 G2_V840_PARTIAL_ACCEPTANCE_V1.json。


### V841 — R47 已提交见证与外层归档未知

一次普通 R840 夹具的写端实测 564 字节见证、两次同步、底层关闭返回及关闭确认失败，随后一次失败 stdout 写入返回 609 字节。独立回读核对两条链记录。外层误复用 V810 固定保存路径，排他写拒绝，旧文件摘要一致。原始双流与终态记录缺失，V841 保持 UNKNOWN，额度用完。V842 修正路径仅作源码和数据级对照。正式 Native 0 次余 1 次。见 G2_V841_PARTIAL_ACCEPTANCE_V1.json。


### V842 — R47 关闭未确认的原件与双流归档

V842 独立普通夹具实测同一原进程退出 1、原柄关闭和双 EOF。封存 stdout 609 字节、stderr 8 字节及同物回读 564 字节见证。关闭确认失败后保留 UNKNOWN_NO_RETRY。V841 同字节异物被拒绝，历史结果保持。创建前至归档核验实测 0.390 秒，末条汇总在该时点之后生成。已列费用 82 次具名调用。V842 普通额度用完，正式 Native 0 次余 1 次。见 G2_V842_PARTIAL_ACCEPTANCE_V1.json。


### V843 — R47 同域绝对时钟准入

R843 本地候选复用外层 QPC 起点，固定 CP312 组件控制在 40 秒准备后只余 50 秒工作，较旧实现消除 40 秒延期，90/115/120 秒精确门和频率拒绝通过。一个普通时钟采样子进程返回同频夹窗，无正式或 G2 角色启动。实际外层权源、起点绑定、前置读取与完整归档费用仍待。正式 Native 0 次余 1 次。见 G2_V843_PARTIAL_ACCEPTANCE_V1.json。


### V844 — R47 前置读取工作截止

R844 本地候选在策略及运行时前置 I/O 发出前检查共用工作截止。真实文件首块跨截止后已记 65,536 字节，下一次请求拒绝，原柄关闭成功。真实未获批策略在未过期时仍按原资源门拒绝，过期时未进入路径检查。V826 具名路线条件新增 4,461 次时钟调用，合并同一监督器账。正式 Native 0 次余 1 次。见 G2_V844_PARTIAL_ACCEPTANCE_V1.json。


### V845 — R47 同原进程前置拒绝回证

固定 CP312 普通原进程在真实 V836 未获批策略处拒绝，原 stdout 单帧 408 字节，原 stderr 0，退出码 1、双 EOF、原柄关闭。本次同帧确认 40 次前置 I/O、4,424 字节读取请求及 41 次时钟查询。创建前至原始双流归档实测 323.9479 毫秒，末条汇总另计。控制最大帧 771 字节。普通次数用完，正式 Native 0 次余 1 次。见 G2_V845_PARTIAL_ACCEPTANCE_V1.json。


### V846 — R47 前置时钟与文件读取同次计费

固定 CP312 同次完成 152 个运行时文件、13 组控制读取和 1 组 PE 头读取，共 166 次关闭，读取请求 48,926,803 字节，显式 I/O 4,628 次和时钟查询 4,464 次。比 V826 多 8,029 字节及 3 次元数据检查，与本地后继自读项长度和路径层级一致。与 V834 普通监督账的条件原生小计 5,170，正式整案仍待。Native 正式 0 次余 1 次。见 G2_V846_PARTIAL_ACCEPTANCE_V1.json。


### V847 — R47 监督器与归档器保护发布预检

R845 监督器和 V839 归档器共 125,794 字节，两件源同柄普通预检通过，两目标及保护终态回证尚未创建。前置 96 次、159,017 请求字节，峰 8 柄，末态 0。原管理员控制台 PID 11848 创建值仍一致，现场命令已冻结。发布 0 余 1，独立普通回读余 1。Native 正式 0 次余 1 次。见 G2_V847_PARTIAL_ACCEPTANCE_V1.json。


### V848 — R56 同次普通保管和读取归因

R56 对 V825 同次原始回证独立核对。W 放行前普通发行者具名句柄下界 42，确定可分的已列读取请求合计 23,563,786 字节，77 文件及双流已列留存 188,900 字节。V776 正式入口仍关闭，正式 ROOT 与独立发行资格及联合账待证。V847 现场意向及终态未落盘，发布和回读各余 1。正式 Native 0 次余 1 次。见 G2_V848_PARTIAL_ACCEPTANCE_V1.json。


### V849 — R47 两件保护代码及当前草稿绑定

V847 发布原进程退出 0、双 EOF、原柄关闭。R845 监督器及 V839 归档器独立回读匹配发布 File ID 和摘要。R849 草稿接入实际监督器摘要及后继 Driver 锁。发布和独立回读各用 1 次，正式资源和外层仍待。Native 正式 0 次余 1 次。见 G2_V849_PARTIAL_ACCEPTANCE_V1.json。


### V850 — R47 三种终态归档分支

V850 外层归档组件以已发布 V839 回放 V834 正常和 V842 监督失败，保持原判定和同柄读取。V845 前置拒绝另核原进程、双 EOF、外层 QPC 与同帧计数，见证读取 0。错 PID、错起点、缺 EOF 等六项均拒绝。正式 Native 0 次余 1 次，R47 合格外层仍待。见 G2_V850_PARTIAL_ACCEPTANCE_V1.json。


### V851 — R47 保护前置拒绝至汇总关闭

V851 使用保护 R845／V839 与 R849 未获批草稿，原进程退出 1、双 EOF、原柄关闭。V850 归类前置拒绝，保留 408 字节原 stdout 和 0 字节 stderr，见证读取零。创建前至归档汇总同步关闭及持有源全部释放实测 349.984 毫秒，另行审计记录自写不计入。本案普通次数用完，正式 Native 0 次余 1 次。见 G2_V851_PARTIAL_ACCEPTANCE_V1.json。


### V852 — R47 同一 QPC 起点下的迟返 EOF 与归档

同一原进程在原始 QPC 工作截止时退出 37，stderr 已 EOF，stdout 未 EOF，首次保持 UNKNOWN。在同一 3.25 秒整窗内关闭保留的测试写端，实际一 Wait、一 Peek、零新读补齐 EOF。自创建前到汇总关闭 1261.852 毫秒；若按旧法在首次档后重开两秒尾窗，将延后 8.8127 毫秒。普通诊断额度用完，正式 Native 0 次余 1 次。见 G2_V852_PARTIAL_ACCEPTANCE_V1.json。


### V853 — R47 外层运行时原件同次保管

V853 在创建前持有 152 项运行时原件，按 File ID、SHA 和 EOF 核对，保护前置拒绝归档后逐柄复核并关闭。980 次读取请求 47,553,320 字节，304 次 File ID 查询。外内层同窗的具名文件句柄下界 159；如两个独立全文读次均保留，条件请求小计 96,480,123 字节。正式 Native 0 次余 1 次。见 G2_V853_PARTIAL_ACCEPTANCE_V1.json。


### V854 — R47 普通映像目录外项

32 个已列实载映像同物通过，另有 shell32 与 Windows.Storage 两项在目录外，V854 保留 UNKNOWN 且额度用完。正式启动 0。


### V855 — R47 普通主令牌查询与实载同物

独立查询对照复现 V854 的两个 shell32 额外映像。新普通追随案仅用主令牌查询，32 个实载映像同物通过，无目录外原生映像；50 个 Python spec 路径均在目录内。原进程退出 1、双 EOF、原柄关闭。正式 Native 0 次余 1 次。


### V856 — R47 保护 R845 与真实 Job 普通模型联测

保护 R845 与 V839 同次普通模型完成 28 案、54 变体、T20 八相及单成员真实 Job，16 项样本，原监督进程双 EOF 退出 0 并关闭。前置 48,926,803 请求字节，4,461 次时钟查询已含在末条序列化前的 5,213 次监督器原生调用。见证 130,423 字节，共同时钟自创建前至归档关闭 3.6726888 秒。正式 28/54 仍待，Native 正式 0 次余 1 次。见 G2_V856_PARTIAL_ACCEPTANCE_V1.json。


### V857 — R47 当前保护构建末条短写

保护 R845 同一普通固定模型完成 28 案、54 变体及 T20 八相后，末条请求 18,051 字节、实际写入 512。前缀 112,373 字节确认，末条未提交，665 字节独立 stdout 与原监督进程退出 1、双 EOF、原柄关闭同次核对。外层保持 UNKNOWN_NO_RETRY，见证同柄回读 112,886 请求字节。正式 Native 0 次余 1 次。见 G2_V857_PARTIAL_ACCEPTANCE_V1.json。


### V858 — R47 资源字段与同版回证候选账

按保护 R845 源码核对 R1–R8 的 36 个具名限值字段，合并 V856 正常、V857 短写及外层同物实际。已观测形态要求见证至少 196,866 字节，现有内层联合账允许见证至多 1,162,240 字节。此差不是整案余量，外层归档、来源与联合上界待证。所有正式批准仍为 null。Native 正式 0 次余 1 次。见 G2_V858_PARTIAL_ACCEPTANCE_V1.json。


### V859 — Native 独立权源同窗容量核验

当前保护 SDK 的 R3 固定同窗未遍历独立权源。保持旧同窗 3,932,160 字节与 4 MiB 对照，新组件核对 262,144 字节同窗恰好及多 1 字节超限。V761 实测源项代入旧权源固定阶段后，条件读请求小计 327,003 字节。实际正式权源窗口和上界仍待。正式 Native 0 次余 1 次。见 G2_V859_PARTIAL_ACCEPTANCE_V1.json。


### V860 — Native 计划同窗容量门与重启后宿主

V860 本地经理候选在预算构造前核验经理、观察器和独立权源的登记同窗。容量边界、错误拆窗和超一字节拒绝均完成组件核验，实际权源和获准上界仍待。重启后 PID 15876 原进程存活、提升主令牌并处于 Job 中，未作为 G2 正式宿主。Native 正式 0 次余 1 次。见 G2_V860_PARTIAL_ACCEPTANCE_V1.json。


### V861 — 重启后正式宿主复核与 V860 发布预检

重启后实际绑定 PID 5896，原柄核对 FILETIME、映像、同属、提升主令牌及脱离 Job，未获批经理草稿只补当前控制台与具名容量待填项。V860 单件普通预检 59 次、87,128 请求字节，峰 5 柄，末态 0。保护发布和普通回读各余 1，正式 Native 0 次余 1 次。见 G2_V861_PARTIAL_ACCEPTANCE_V1.json。


### V862 — R47 计时后具名显式调用上界

保护 R845 源码核出同一监督器的计时后显式 I/O 上界 A-P+28。28 包括至多 18 项建见证前置 I/O、9 次 T20 关闭及失败输出的额外一项。普通 8,192 次保护调用上限、同案前置已计 4,461 次时，条件上界为 3,759。V861 现场意向及终态仍无，发布和回读各余 1。Native 正式 0 次余 1 次。见 G2_V862_PARTIAL_ACCEPTANCE_V1.json。


### V863 — Native V860 保护回读与 R47 读取请求上界

V861 发布原进程退出 0、双 EOF 和原柄关闭，V860 经理同物回读通过，沿用 V784 Driver 与 V762 观察器。R47 联测配置计时后管道和 T20 请求上界 2,043,913 字节，含两次可能未完成读取序列的保守上界；其余所有者另计。正式 Native 0 次余 1 次。见 G2_V863_PARTIAL_ACCEPTANCE_V1.json。


### V864 — Native 观察器与联合预留逐维核对

已核经理联合表与观察器本地表的独立读取。旧默认对照中观察器本地读取多 1 字节被核算为超额；真实底稿两表仍为 null。未启动正式角色。


### V865 — Native 计划绑定前的观察器预留门

本地 V865 保留原审批检查，在原柄查询前核对观察器两张表。单字节超额和缺表对照拒绝，真实未获批底稿仍在原派发门拒绝。V865 未发布，正式 Native 0 次余 1 次。


### V866 — Native 发行者文书边界与编译栈帧

本地后继只给 Commit 和独立 START 文书数组各留一个终止字节。静态关系确认 8,191 字节均允许、8,192 字节在新数组允许、8,193 字节仍拒绝。旧版和候选均按原 MSVC 选项编译通过。两个显式栈帧分别增加 16 字节，顺序调用时新增并存为 16 字节。PID 5896 与 V861 创建时间一致。未发布、未启动角色。正式 Native 0 次余 1 次。见 G2_V866_PARTIAL_ACCEPTANCE_V1.json。


### V867 — V860 现选管理器同次来源回读

普通只读核验同窗持有保护 V860、V784 Driver 与 167 项运行时来源；V762 Observer 已包含在其中。运行时段 2,425 次、43,208,651 请求字节，具名句柄峰 198，最终活柄 0。源证清单现指向 V860；该管理器随后还会独立重开读取 V762 观察器，计 32,072 请求字节。正式 Native 0 次余 1 次。见 G2_V867_PARTIAL_ACCEPTANCE_V1.json。


### V868 — 重启后管理员控制台只读重绑定

现存 PID 32396，创建 FILETIME 134412566115140051。原进程句柄核对 Windows PowerShell 映像、同属提升主令牌、存活且不在 Job 中。只更新未获批底稿中的控制台三字段。正式 Native 0 次余 1 次。见 G2_V868_PARTIAL_ACCEPTANCE_V1.json。


### V869 — Native 观察器原件正文复用

本地候选沿用 167 项来源回读，保留同一观察器原件的已核正文供编译。只读对照证实旧式重开请求 32,072 字节，候选移除该次重开，当前正文提前保留 32,071 字节。错误原件、超单分块、短读和坏摘要均拒绝。未发布或启动 G2 角色。窗口 32396 已回报 G2_CONSOLE_OK。正式 Native 0 次余 1 次。见 G2_V869_PARTIAL_ACCEPTANCE_V1.json。


### V870 — Native 经理及计划绑定器两件保护发布预检

V869 和 V865 原稿共 74,435 字节。普通同柄预检通过，72 次工作调用、95,215 请求字节，峰 6 柄，终态 0。Windows PowerShell Desktop 5.1 核对包装与现场整行语法通过。PID 32396 的一次发布及普通独立回读待执行，当前保护选择保持不变。正式 Native 0 次余 1 次。见 G2_V870_PARTIAL_ACCEPTANCE_V1.json。


### V871 — Native 两件保护回读及 R56 具名启动来源

V870 发布原进程退出 0、双 EOF，原柄关闭。V869 管理器和 V865 计划绑定器均以同一 File ID、权限、长度及摘要独立回读，候选来源路线重绑定。R56 同窗只读持有 30 项，共 627 次及 1,039,416 请求字节，峰 36 柄，终态 0。正式 Native 0 次余 1 次。见 G2_V871_PARTIAL_ACCEPTANCE_V1.json。


### V872 — Native 当前启动来源共同持有

同次普通预检持有含管理器、权源和解释器在内的 27 项来源，文件正文与 EOF 请求 586,817 字节。该窗口 501 次、781,609 请求字节，读测具名句柄峰 31，所有句柄关闭。旧经理 File ID 与新路径交叉在正文读取前拒绝。正式 Native 0 次余 1 次。见 G2_V872_PARTIAL_ACCEPTANCE_V1.json。


### V873 — 当前 Native 真实 READY 单次诊断就绪

沿用现有控制台直接创建和查询等待副本。准备 V729 三监听器、V734 READY 及 V733/V865 未获批底稿首拒。十份保护组件语法和 Desktop 5.1 入口通过，普通窗口实测拒绝。现场实际 READY 尚未启动，正式 Native 0 次余 1 次。见 G2_V873_PARTIAL_ACCEPTANCE_V1.json。


### V874 — Native 实际 READY 与 R47 固定源增量上界

V873 三个诊断原进程退出 0，双 EOF、原柄关闭。真实 READY 绑定两端 PID 和原柄，三监听器普通最大权限为 0。V865 在计划发布和激活前拒绝未获批底稿。R47 固定 28／54 推导 23 次回调注册、68 次时钟写入、夹具与锁各 55，目标模块八项配置安装恢复上界 880。正式 Native 0 次余 1 次。见 G2_V874_PARTIAL_ACCEPTANCE_V1.json。


### V875 — 独立预 Commit 引用通道及真实 READY 具名计费

三步引用接口复用 V645 帧，回覆绑定请求摘要，陈旧回覆在读取正文前拒绝。固定模型请求 2,449 字节、响应 1,413 字节。V873 实际 READY 的已列读取请求合计 1,128,228 字节，正式发布者、源与全资源未闭。未签发文书或启动正式角色。正式 Native 0 次余 1 次。见 G2_V875_PARTIAL_ACCEPTANCE_V1.json。


### V876 — 预 Commit 真实管道诊断预检

当前 V875、V645 和监听器来源按实际冻结。独立次数内用现有控制台直启两个诊断进程，在两个私有管道检验三步引用与陈旧回应拒绝。Desktop 5.1 语法和普通宿主拒绝通过，现场尚未启动。正式 Native 0 次余 1 次。见 G2_V876_PARTIAL_ACCEPTANCE_V1.json。


### V877 — 预 Commit 真实管道及 R47 原生预留

V876 两真进程退出 0、双 EOF、原柄均关闭。三步合成引用 2,667 请求字节和 1,545 回覆字节，第二私有通道拒绝陈旧摘要。未签发或读取文书正文。R845 具名原生收尾最多 30 次，原 32 预留余 2。真实迟到 EOF 与末条短写的历史 UNKNOWN 保留。正式 Native 0 次余 1 次。见 G2_V877_PARTIAL_ACCEPTANCE_V1.json。


### V878 — 独立已发布引用的同柄回读

在 6,476 字节 V865 保护副本上复用原读柄，正文和 EOF 请求 6,477 字节，核验中重开 0 次，错 File ID 在正文前拒绝。三步引用及陈旧摘要拒绝通过内存对照。候选未发布、未签发正式文书。正式 Native 0 次余 1 次。见 G2_V878_PARTIAL_ACCEPTANCE_V1.json。


### V879 — 独立授权精确正文的发布交接

实际未获批底稿在任何创建前拒绝。内存对照使用保护 V736 确认三份精确正文的连续租约，陈旧请求与拒绝决定零创建，短写保全写柄并拒绝再派。正式文书未签发，正式 Native 0 次余 1 次。见 G2_V879_PARTIAL_ACCEPTANCE_V1.json。


### V880 — 预 Commit 连续发布、回读和引用链模型

V879/V736、V878、V875/V645、V722 同一模型联验。正常三份交接及第四份出生回证均独立核验，陈旧回覆、首个短写、收件字节变化与拒绝计划未进入后续创建。两端正文及 EOF 显式请求上界分别 73,731、81,924 字节，尚缺其余所有者和正式签发。未创建正式文书。Native 正式 0 次余 1 次。见 G2_V880_PARTIAL_ACCEPTANCE_V1.json。


### V881 — 三份预 Commit 源码保护发布预检

V875、V878、V879 共 21,764 字节，普通原件预检通过。工作调用 84 次、读取请求 44,251 字节，峰值 7 柄、收尾活柄 0。Windows PowerShell Desktop 5.1 入口核验通过。PID 32396 的现场发布和独立回读各余 1。正式 Native 0 次余 1 次。见 G2_V881_PARTIAL_ACCEPTANCE_V1.json。


### V882 — R47 当前失败 stdout 固定帧上界

R845 当前回报在最大数字文字与最长 T20 待关闭叶名下，UTF-8 加换行上界 865 字节。原 1,024 字节槽余 159，V857 实际 665 字节在界内。其余见证及外层归档容量仍待，V881 发布待现场。正式 Native 0 次余 1 次。见 G2_V882_PARTIAL_ACCEPTANCE_V1.json。


### V883 — R47 失败见证前缀逐条核验

V857 同一个 112,885 字节见证给出相同 UNKNOWN_NO_RETRY，保留 512 字节未确认后缀。按原始字节对象，前缀扫描由 337,631 字节降到最多 197,378 字节，普通 CPython 局部分配峰由 588,518–588,534 字节降到 447,380 字节。本地候选未发布。正式 Native 0 次余 1 次。见 G2_V883_PARTIAL_ACCEPTANCE_V1.json。


### V884 — R47 失败记录切片前容量门及资源合账

V856 正常与 V857 失败原回证均保持。98,304 字节记录通过，多 1 字节样例在取行前拒绝。固定普通配置下，载入见证加当前记录的原始缓冲上界收紧到 622,592 字节。合并八维已核分项，尚未签发正式限值。Native 正式 0 次余 1 次。见 G2_V884_PARTIAL_ACCEPTANCE_V1.json。


### V885 — R56 当前物理启动来源与单链接门

106 个具名来源同窗通过 File ID、长度、完整 SHA-256 和 EOF，正文与 EOF 请求 24,262,091 字节。12 个系统映像各有两个链接，均与 V740 四角色旧前缀共享映像证据同一 File ID、长度和摘要。正式时仍需当前活体持有者和四角色独立映像绑定。正式 Native 0 次余 1 次。见 G2_V885_PARTIAL_ACCEPTANCE_V1.json。


### V886 — R56 当前 V776 四前缀共享映像实测

同一持有者连续保管 17 项原件，四组普通前缀各确认同一背板，覆盖 V885 的 12 双链接系统映像。各组双 EOF、原进程退出 0、原柄关闭。持有者正文与 EOF 请求 21,391,961 字节，正式门未开放。正式 Native 0 次余 1 次。见 G2_V886_PARTIAL_ACCEPTANCE_V1.json。


### V887 — R56 当前四前缀的联合读取路径账

V886 与 V885、同 W 的六项 T01 按物理对象分区。四角色各自完整读条件小计 92,909,679 字节；一位持有者加每角色本地读取及具名启动费 29,782,402 字节；若外层还先读全部 106 项，具名小计 32,652,532 字节，距历史 32 MiB 余 901,900。正式未派发，Native 0 次余 1 次。见 G2_V887_PARTIAL_ACCEPTANCE_V1.json。


### V888 — 三份 Native 保护组件回读及 R56 当前 ROOT 预初始化载体

V881 三份保护件以同一 File ID、长度、SHA 和权限独立回读，发布原进程退出 0、双 EOF、原柄关闭。R56 普通 ROOT 前缀在创建前已持 106 个文件源，真实继承摘要同物，7 次及 121 请求字节，释放前 17 个映像同背板。原进程退出 0，双流与关闭完善。正式 Native 0 次余 1 次。见 G2_V888_PARTIAL_ACCEPTANCE_V1.json。


### V889 — R56 归档单次读取与必读证书差额

V825 原 77 件输出同柄回读，20 条见证顺序通过，后置请求由 704,111 降到 179,822。以 V888 外层实测替换 V887 正文估项，加当前清单下必读证书的最短正文 80,041 字节，条件合计至少 33,586,275 字节，超历史 32 MiB 31,843 字节。正式实际超限保持 UNKNOWN，正式 Native 0 次余 1 次。见 G2_V889_PARTIAL_ACCEPTANCE_V1.json。


### V890 — Native 边界修订的四角色本地同构建

V866 两处终止位修订与当前四角色构建闭合，11 项映像路径中 5 项带精确摘要。四件映像大小、PE 栈预留与提交参数未变。现选保护路线保持 V688，观察器、Driver 和管理器待新同构建重绑。正式 Native 0 次余 1 次。见 G2_V890_PARTIAL_ACCEPTANCE_V1.json。


### V891 — V890 同构建七件发布准备

观察器、Driver 和管理器按依赖顺序完成字面路径及 SHA 重绑，七件 1,237,423 字节。普通原件预检 152 次、1,265,150 请求字节、峰 11 柄、终态 0，Desktop 5.1 包装和现场命令解析通过。发布和独立回读各余 1。正式 Native 0 次余 1 次。见 G2_V891_PARTIAL_ACCEPTANCE_V1.json。


### V892 — 同构建七件实际回读后的清单更新门

合成物理回证通过三张表各五项和 Driver 的原钉核对及同步重绑；当前 167 项总数、未获批底稿和正式资源空值保持。缺件、旧摘要、别名及权限变化均拒绝。现场 V891 尚未落盘，未生成新物理路线。正式 Native 0 次余 1 次。见 G2_V892_PARTIAL_ACCEPTANCE_V1.json。


### V893 — V891 七件同构建保护身份及未获批来源清单

七件独立回读通过，发布原进程退出 0、双 EOF、原柄已关。167 项运行时来源中的五项映像和代码记录与观察器表、保护表同时重绑，Driver 引用同步。未启用派发，正式 Native 0 次余 1 次。见 G2_V893_PARTIAL_ACCEPTANCE_V1.json。


### V894 — V891 当前 Native 启动与运行时来源同窗

实际保护管理器的读取定义核验 167 项，附具名外层启动组件共持有 194 个不同文件原件。运行时请求 43,208,651 字节，全部所列读窗口 43,742,485 字节，峰 223 柄、最终 0。无正式角色启动，Native 正式 0 次余 1 次。见 G2_V894_PARTIAL_ACCEPTANCE_V1.json。


### V895 — 当前保护发布链真实文件对照准备

已冻结单次现场诊断，先拒绝真实未获批底稿，再只在专用目录对三份无授权正文完成实际文件交接。当前入口普通宿主拒绝与 Desktop 5.1 语法核验通过。现场尚未执行，正式 Native 0 次余 1 次。见 G2_V895_PARTIAL_ACCEPTANCE_V1.json。


### V896 — R47 共同时钟外层归档截止

真实 V856 正常归档关闭在硬截止前；真实 V857 短写即使关闭及时仍保留 UNKNOWN_NO_RETRY。观测恰在收集或硬截止时拒绝及时性，QPC 框不一致也拒绝。尾标记自身关闭还待独立证据。Native 正式 0 次余 1 次。见 G2_V896_PARTIAL_ACCEPTANCE_V1.json。


### V897 — R47 尾标记写柄关闭夹具

同一普通写方为两件 584 字节标记各取同物与双读证据。正常组独立打开在截止前 2,999.3626 毫秒返回，迟组在截止后 0.5323 毫秒发起冲突探测并返回 Win32 32。两组同物读回时写方仍在线，原写方退出 0，stdout 和 stderr 各自 EOF。两件读请求共 2,344 字节，限固定夹具。V857 保留 UNKNOWN_NO_RETRY。正式 Native 0 次余 1 次，两套正式回归待。见 G2_V897_PARTIAL_ACCEPTANCE_V1.json。


### V898 — V895 现场 UNKNOWN 与嵌套句柄计数修订

V895 诊断用尽。原进程 PID 6124 退出 2，双路 EOF，外层原句柄已关，stderr 保全 V895_CLOSURE_OR_CREATION_COUNT。普通令牌枚举夹具目录返回 Win32 5，历史原件清单及失败点计数保持 UNKNOWN。V898 七柄外层与五柄内层的真实事件夹具为 7→12→7→0。旧绝对归零拒绝合法的七柄边界，修订在相同边界通过，多一柄、少创建一件及留存标志均拒绝，最终归零保留。创建账为模型，V898 无发布和现场启动。正式 Native 0 次余 1 次，两套正式回归待。见 G2_V898_PARTIAL_ACCEPTANCE_V1.json。


### V899 — R47 两条原始归档路由的尾标记同钟回读

回放时钟只覆盖当前归档和收尾。V856 正常回证在 22.5246 毫秒内完成独立尾标记读回关闭；V857 在 21.981 毫秒内完成同样观测，仍保留 512 字节未证实后缀和 UNKNOWN_NO_RETRY。每件 239 字节，读请求 240 字节，具名读方文件调用 5 次、QPC 2 次。等于硬截止、错原件、错时钟均拒绝。普通写方退出 0、双 EOF，正式 Native 0 次余 1 次，两套正式回归待。见 G2_V899_PARTIAL_ACCEPTANCE_V1.json。


### V900 — Native 嵌套保管的独立现场诊断入口

新入口仅绑定原管理员控制台、V898 候选与空夹具。V895 原意图和终态按冻结摘要保全，旧槽余 0。在普通 Windows PowerShell Desktop 中核对了整行语法、摘要和错控制台拒绝。新现场派发仍 0，正式 Native 0 次余 1 次，两套正式回归待。见 G2_V900_PARTIAL_ACCEPTANCE_V1.json。


### V901 — R56 ROOT 原件再读与同柄核对

V776 的 67,656 字节 ROOT 源码原件在普通权限下完成同物对照。第二次打开加散列为 23 次调用、75,033 字节读请求，沿用原件核对为 12 次、6,248 字节，错 File ID、错摘要、原件已关闭均拒绝，最终归零。67,657 字节正文及 EOF 的扣减限条件模型。正式同次接管和联合账尚未核证，正式折抵为 0。Native 0 次余 1 次。见 G2_V901_PARTIAL_ACCEPTANCE_V1.json。


### V902 — R56 真实加载器首读原件的元数据移交

V776 实际首读申请 67,657 字节。首读描述符关闭前验证复制件与它是同一 Windows 打开对象。同路径重开具有同 File ID，却被对象比较拒绝。复制件仅获 0x120080，首读描述符关闭后以 12 次调用和 6,248 字节元数据请求完成复核，正文请求 0，句柄最终归零。正式账未折抵，Native 0 次余 1 次。见 G2_V902_PARTIAL_ACCEPTANCE_V1.json。


### V903 — ROOT 清单同一原件的实际代码接入

在工作区生成 22 件闭合源码集。ROOT 运行时清单沿用 Manifest 中已散列并保管的原件。普通 cp312 文件接口实测第二阶段 13 次调用、9,472 字节元数据、0 字节正文。四种错绑定拒绝，句柄最终归零。首个夹具不兼容计数锁退出 -1，证据保全，换用真实 ROOT Bridge 后通过。候选未发布，正式 Native 0 次余 1 次。见 G2_V903_PARTIAL_ACCEPTANCE_V1.json。


### V904 — V900 管理员控制台诊断实际通过

原进程 PID 20956 退出 0，双路 EOF、原句柄关闭，三份分别重算正文摘要一致。内层计数 7→7、整进程归零；进程回报前 528 次调用、302,853 字节读请求、24,317 字节写请求，峰值 17 柄。真实未批计划仍拒绝，通过仅覆盖夹具。普通令牌独立枚举报 Win32 5。现场诊断额度用完，V895 仍 UNKNOWN，Native 正式 0 次余 1 次。见 G2_V904_PARTIAL_ACCEPTANCE_V1.json。


### V905 — V903 保护发布及独立回读准备

从 V777 实测发布器重绑 V903 的 22 件、368,693 字节，目标为一个新目录。普通预检实际源与父锚匹配，317 次调用、412,331 字节读请求、峰值 26 柄，关闭后归零。错误控制台与原进程终态未到时均拒绝。绑定现场发布 1 次余，自动重试 0；仍无发布或正式角色启动。Native 正式 0 次余 1 次。见 G2_V905_PARTIAL_ACCEPTANCE_V1.json。


### V906 — 当前 Native 管理者的创建前正文读下界

按 V891 管理者源码与 167 件当前清单逐件重算，运行时正文和 EOF 共 42,832,395 字节，另有 42,738 字节独立 Driver 请求，合计最低 42,875,133 字节。SDK 默认管理者账及全局默认账均低于此值。V894 运行时含元数据实测单列，实际批准计划、其他阶段和失败开销仍缺，R1–R8 无新批准。Native 正式 0 次余 1 次。见 G2_V906_PARTIAL_ACCEPTANCE_V1.json。


### V907 — R47 三条既有归档路径实际保留量

只读核对 V851、V856、V857 原进程、双路 EOF、摘要与标记引用。三案已列实际留存 5,612／186,806／136,564 字节。V851 未批拒绝且零见证读请求；V857 仍 UNKNOWN，未确认后缀 512 字节。V899 的新回放时钟不能补旧尝试尾标记自身关闭。无新角色启动、保护写入或正式资源批准。Native 0 次余 1 次。见 G2_V907_PARTIAL_ACCEPTANCE_V1.json。


### V908 — V905 的 V903 发布与独立回读

原发布进程 PID 30016 退出 0，双路 EOF、原柄关闭。逐件 CREATE_NEW 日志、原回证与普通权限回读一致。新目录一个、22 件正文共 368,693 字节。普通回读 464 次调用、540,987 字节读请求，最终活柄与写请求均为 0。V905 发布额度用完，R56 正式装载门仍关闭。Native 正式 0 次余 1 次。调度状态仅观察为 blocked。见 G2_V908_PARTIAL_ACCEPTANCE_V1.json。


### V909 — V903 R56 启动来源清单重绑

同窗只读核验 106 个实际原件。V903 替换 22 个 V776 条目，ABI 字节相同但物理标识改变，故旧映像见证不转移。两类双链接分别核对，12 项继续等待共享映像见证，apphelp.dll 按现有精确条目核验。正文及 EOF 24,263,516 字节，总具名读请求 25,018,732 字节，峰值 119 柄、最终 0。未启动角色，正式资源折抵为零。见 G2_V909_PARTIAL_ACCEPTANCE_V1.json。


### V910 — V903 R56 重绑后的具名 R2 条件账

同 V889 选定范围重算，源持有、ROOT 加载、ROOT 运行时各增加 1,425 字节，证书紧凑正文不变。即便按 V903 夹具计入 ROOT 再读折减，加入 V825 同 W 活体见证读取后所列条件请求仍为 33,659,088 字节，比历史 32 MiB 参考高 104,656 字节。历史样本和当前夹具范围分别保留，正式资源折抵为零，正式实际超限状态仍 UNKNOWN。见 G2_V910_PARTIAL_ACCEPTANCE_V1.json。


### V911 — V903 四个普通前缀同窗映像及来源保管

从第一次创建前到最后一组终态持续保管 106 项来源。四前缀各 17 项同物，均匹配 V903 ABI 的新物理标识，原进程退出 0、双路 EOF、原柄和复制件关闭。所列同次读片合计 26,012,443 字节，范围为持有者、加载正文和映像元数据。普通组额度耗尽、正式额度保持。正式加载门、正式授权资源及同次发行者仍缺。见 G2_V911_PARTIAL_ACCEPTANCE_V1.json。


### V912 — R56 发行者最终放行接回受控候选

V903 已发布版只核对本地租约关闭，V825 既有同 W 实测使用过额外最终放行校验模块。V912 将三份已留档模块重绑进闭合暂存源码集，正式装载门仍关闭。四角色内存正例通过，缺失、截断、错计数均在后续正文读取前拒绝；错回复端在读之前拒绝。未发布或派发角色，实际合格回复端、联合账和正式前置仍待。见 G2_V912_PARTIAL_ACCEPTANCE_V1.json。


### V913 — V912 保护发布准备及普通权限预检

沿用 V905 已实测方式。发布范围一个新目录、22 件、370,391 字节。普通预检匹配 22 个来源和父锚，317 次调用、414,029 字节读请求、零写请求、最终活柄归零。未经绑定的控制台和在原终态之前尝试回读均拒绝。现场发布余 1 次，未派发正式角色。见 G2_V913_PARTIAL_ACCEPTANCE_V1.json。


### V914 — R47 原始流见证记录的条件上界

按 R845 源码核对完整记录最少 8 次工作 API、首个未确认写入最少 6 次。V856 夹具条件下，原始流记录上界为 314,968 字节；若保留该案已经入账的 4,461 次预检调用，上界为 160,588 字节。归档样本的 109 字节原始流实际形成 417 字节记录。非流记录与正式综合 R7 仍未批准。本轮仅复核，未派发角色。见 G2_V914_PARTIAL_ACCEPTANCE_V1.json。


### V915 — R47 原始流和资源采样的共同工作额度

按 V856 条件，将两类记录置于同一工作额度并保留至多一次未确认写入。条件上界 343,351 字节，比两个分立上界相加低 61,976 字节。非最终见证剩 82,633 字节；若固定取 V856 其他非最终记录的已见 87,228 字节，证明仍差 4,595 字节。该差额只描述条件上界，未推断实际超限。正式综合 R7 未批准，无新角色。见 G2_V915_PARTIAL_ACCEPTANCE_V1.json。


### V916 — R47 循环等待和终态分支收紧非最终见证上界

将实有循环时钟与等待计入共享额度，并按源码排除内存未知分支的 T20 读取。固定 V856 的其他非最终记录大小时，上界收紧至 415,839 字节，距非最终夹具额度余 10,145 字节。换用正式策略后辅助记录上界、最终回证与外层归档仍待核定。无新角色或正式批准。见 G2_V916_PARTIAL_ACCEPTANCE_V1.json。


### V917 — T20 九件读回与 R47 终态记录的路径绑定

R849 既定草稿路径为七组件，T20 九件上界 270 次、文件回读 QPC 271 次；V856 较深模型路径实测 297 次。正文及 EOF 上界 131,081 字节。绑定草稿三项记录的序列化条件上界后，ADMITTED 在 V916 条件内至多 94,510 字节才由该包络证明容纳。R2、R7 未批准，无新角色。见 G2_V917_PARTIAL_ACCEPTANCE_V1.json。


### V918 — R47 ADMITTED 成功预检记录序列化上界

正式成功路径累计 20 项控制读、一个 PE 头记录、19 个预检调用点。按 152 个不同运行时路径及 V856 的具名额度，ADMITTED 上界 89,521 字节，V917 其余记录条件不变时余 4,989 字节。允许重复系统路径的保守形态上界 95,501 字节，条件证明缺口 991 字节。未批准正式 R7，未派发角色。见 G2_V918_PARTIAL_ACCEPTANCE_V1.json。


### V919 — R47 最终回证与内部见证条件上界

将可达 T20 与终态内存错误分支分开，按固定调用表、清理错误上限和字段宽度计算。最终记录条件上界 91,801 字节，落在已有 98,304 字节夹具预留内。结合 V918 后内部见证条件上界 512,796 字节，仍须另证外层归档与正式 R7。未派发角色。见 G2_V919_PARTIAL_ACCEPTANCE_V1.json。


### V920 — R47 外层归档额度与 V913 控制台消失

仅用工作区旧回证回放。外层各槽全保留预留 194,560 字节，合上夹具内层预算为 1,653,760 字节，距 2 MiB 余 443,392。665 字节请求短写实际留 664 字节，仍计完整请求，同名重试拒绝。未触发正式角色。系统重启后 PID 32396 不存在，V913 无意图或目标目录，现场额度仍余 1 次，需新控制台原身份。见 G2_V920_PARTIAL_ACCEPTANCE_V1.json。


### V921 — R47 原终态收集函数接入归档额度

按 V842 冻结的 archive_lanes 实际执行两条工作区回放。正常路线关闭双路本地描述符；短写路线保留两路前缀，随后保存不明终态，共留存 2,641 字节、记账 2,642 字节。归档槽预留仍 194,560 字节。无角色派发或保护写入。正式外层活体与同次终态仍待。见 G2_V921_PARTIAL_ACCEPTANCE_V1.json。


### V922 — R47 同次终态归档门的对照

用真实历史归档再核正文与终态，另用标记夹具时钟接入同次校验。匹配的预检拒绝和成功摘要保持相应分类，V857 仍 UNKNOWN。另一回放时钟、另一原始流或原件均被拒绝，恰到硬截止保留 UNKNOWN。不补记历史现场标记，不派发角色，正式外层资格仍待证。见 G2_V922_PARTIAL_ACCEPTANCE_V1.json。

### V924 — R47 实际归档文件回读与 Python 3.14 参数修正

V923 首次工作区夹具在 CreateFile 参数检查处退出 1。保留已写的 V856 五件文件。V924 在新目录用整数空值打开只读柄，实测两案各五件的 File ID、长度、SHA-256、EOF 和读柄关闭。V856 回读在本次夹具截止前完成，V857 仍为 UNKNOWN_NO_RETRY。等字节且同摘要的另一尾标记因 File ID 不同被拒绝。本次时钟仅覆盖新夹具，历史关闭不补记，正式外层资格和 R7 仍待证。没有保护写入或角色派发。见 G2_V924_PARTIAL_ACCEPTANCE_V1.json。

### V925 — R47 回读报告占槽与短写保全

普通工作区使用 V856 原始归档构造两次新夹具。最终报告完整返回 1,615 字节，同一 QPC 起点下完成原件 EOF 和读柄关闭。短写返回 1,614 字节，保存前缀并计完整申请 1,615 字节，维持 UNKNOWN_NO_RETRY。六槽正文和 EOF 请求上界条件值为 157,702 字节，正常夹具实测 4,759 字节。报告复用 65,536 字节预留，外层 194,560 字节及条件合计 1,653,760 字节保持。报告关闭后的审计文件另计。阻塞 I/O 强制截止及正式外层资格仍待，角色派发和保护写入均为零。见 G2_V925_PARTIAL_ACCEPTANCE_V1.json。

### V926 — Native V891 管理器创建前具名请求账

按冻结清单与 SDK 计费序列重算，运行时子账精确复核 V894 实测 2,425 次、43,208,651 字节。创建目录前的选定管理器计量前缀为 43,263,886 加计划正文长度，合法最大宽度时 2,459 次、43,394,958 字节。模型中此值恰好通过，少 1 字节在 Driver 末次元数据查询前拒绝。管理器计量器建立前两笔 SDK 和首次计划读取合计为 187,150 加计划长度；最大宽度时两段所列合计 43,713,180 字节。管理员与权源元数据、目录创建后的控制读、其他角色、失败收尾、隐式 I/O 和正式 R2 仍待。同版准入未通过，正式 Native 0 次余 1 次。见 G2_V926_PARTIAL_ACCEPTANCE_V1.json。

### V927 — Native 管理器首次读取在通道预算前置计费

工作区候选把 SDK 及首次计划的具名费用交给既有绑定通道预算。普通未批准夹具核对真实文件打开。V891 对照打开两文件而该通道记零。候选余 318,222 字节时在打开之前分别完整收费，合计 6 次，原计划批准门拒绝。少 1 字节时只打开 SDK，缺具名主体或进入收尾则两次均不打开。坏摘要时计完整已申请费用。候选未发布，正式通道主体、资源合账和独立发行者仍待，正式 Native 0 次余 1 次。见 G2_V927_PARTIAL_ACCEPTANCE_V1.json。

### V928 — Native 控制通道具名预留与计划发布前准入

真实 SDK 双计量器对照在一份 318,222 字节预留下合计收费 636,444 字节。V928 工作区两件候选给管理器传输通道独立预留，计划绑定前核对联合 R2、R6，绑定后按实际计划宽度核对早期读取预留。合成账在精确边界通过，联合读或写少一字节、绑定后少一字节及管理器角色别名分别拒绝。当前真实未获批草稿保持原早拒绝。候选未发布，无正式启动或真实正式计划，联合上界与独立正式发行者仍待。见 G2_V928_PARTIAL_ACCEPTANCE_V1.json。

### V929 — Native V928 两件保护发布普通权限预检

在同一持有窗读回两件候选和两个当前保护原件。四个 File ID 各异，候选摘要、旧原件身份及保护描述符、两级父锚匹配，三个目标叶明确未占用。具名窗口实测 134 次、196,600 字节读请求，全部原柄已释放，保护写入和角色启动为零。暂存输入两件共 77,585 字节，独立退出及现场保护回读通过后仅切换启动清单两项，当前 167 项运行时清单保持。新控制台仍待，正式 Native 0 次余 1 次。见 G2_V929_PARTIAL_ACCEPTANCE_V1.json。

### V930 — R56 V912 源码及发行者最终放行的 R2 条件账

三项源码正文净增 1,698 字节，在持有、四装载及四角色独立正文共计 15,282 请求字节。紧凑目录和 ROOT 既有复用量保持。H、L、W 的发行者端点比较与放行读取内存对照一轮各 320 请求字节，末条短读 168 字节并保留 UNKNOWN，错对端在正文读取前拒绝。同 W 见证沿用一次，合并条件小计 33,675,330 字节，距历史 32 MiB 证明差 120,898 字节。ROOT 实际回复、其余外层费用与正式上限待证，实际超限状态 UNKNOWN。无新角色启动。见 G2_V930_PARTIAL_ACCEPTANCE_V1.json。

### V931 — R47 挂起读截止和同一归档原件保管

两个普通夹具都由 Windows 确认重叠读已挂起。正常组在 0.2885 毫秒完成原档案回读和关闭。迟返组截止 250 毫秒，255.1045 毫秒仍为 I/O 未完成，原件拒绝不兼容打开，先封存 UNKNOWN，再补齐输入、原件同一身份、摘要和 EOF，260.4358 毫秒关闭。首次状态不回填。使用普通本地管道受控挂起，不推断磁盘阻塞可强制截止。无正式外层资格、保护写入或角色派发。见 G2_V931_PARTIAL_ACCEPTANCE_V1.json。

### V932 — R47 实际六槽重叠回读与绝对截止

对 V925 六件已存原档案再次独立读原件，正文和固定偏移的 EOF 分开请求，均收到实际 Win32 EOF。10 次提交共请求 4,759 字节，按新夹具时钟按期关闭。过期提交原始 ReadFile 为零。延迟观察组真实磁盘读提交返回 997，逾期才观察，先保存 UNKNOWN_NO_RETRY，再核原件正文、EOF 和读柄关闭。未观察磁盘在截止时仍挂起或前置 Open 的截止，正式外层仍待。无角色或保护写入。见 G2_V932_PARTIAL_ACCEPTANCE_V1.json。

### V933 — CC01 与现构建 Native B–H 条件账

按 V890 当前编译的 ROOT/S 接收宽度更新六路及发行者保留，选定 1,331,771 字节。加入五件独立控制文书槽后余 19,909 字节。再计管理器保留的观察器双流与观察器结果，所列合计 1,495,611 字节，条件证明差 53,819 字节。用 V596 原 stderr 以实际值替换外层槽，旧相邻的两个迟失败夹具重算分别差 2,555 和 2,562 字节，仍属条件组。首次检查查错六路文件名所在源，按实际编译 include 更正后完成。当前路径实际最大与正式 R6/R7 待证，实际超限 UNKNOWN，未启动角色。见 G2_V933_PARTIAL_ACCEPTANCE_V1.json。

### V935/V936 — 重启后 R56 与 Native 的原管理员控制台重新绑定

用户指定 PID 14520。普通只读原进程查询核得创建 FILETIME 134413599898703617、Windows PowerShell、提升主令牌及 Job 外。R56 V935 保留 V913 的原发布计划、发布器和 22 件目标，当前预检 317 次、414,029 请求字节，错控制台与过早独立读回均拒绝，原一次准备额度未用。Native V936 两件 77,585 字节通过当前普通预检，72 次、100,518 请求字节，Desktop 包装解析通过。两套现场入口均已冻结，各待当前已核控制台一次保护发布及独立回证。正式 Native 0 次余 1 次，两个正式回归均未启动。见 G2_V936_PARTIAL_ACCEPTANCE_V1.json。

### V937/V938 — 两项保护发布实证、启动原件重绑和重启来源差异

V935 R56发布原进程退出0、双EOF及原柄关闭，22件保护对象独立回读。V936 Native发布原进程同样关闭并独立回读两件 V928。两发布各消费一次，Native两个启动件切换至准确新 File ID，正式草稿仍未获批。V937 R56全来源观察首次在原身份或长度门拒绝，保持 UNKNOWN。V938 单独核对两个目录内261条唯一固定路径，R56 106项中12项内容更新，Native 167项中18项内容更新，合计19个不同的物理路径。R56 固定两链接 apphelp.dll 的 File ID、长度与摘要已变。当前停止于来源准入，Native正式0次余1，两正式回归未启动。见 G2_V938_PARTIAL_ACCEPTANCE_V1.json。

### V939/V940 — 当前 Windows 签名来源与 Native 同窗

V939 复核19件变更系统文件的读柄、SHA、描述符和 Windows Catalog 签名。首轮 Desktop 子查询找不到兼容安全模块，显式使用系统模块后通过并保留失败简报。R56 apphelp.dll 两个链接及实际 NTFS 同一 File ID 均核实，候选仍待重绑。Native 更新18项无审批草稿。V940 对同构建新启动件和 167 项当前运行时同窗核对，实际194文件、峰值223柄、3611次及43,737,803字节读请求，全部关闭。更新当前保护来源表，正式来源、独立发行者、B–H/R1–R8仍待。正式 Native 0次余1。见 G2_V940_PARTIAL_ACCEPTANCE_V1.json。

### V941 — R56 当前 apphelp.dll 与准备发布入口

V935 已独立确认的 22 件源作为输入，V939 实际双链接签名原件接入固定 pin。四件源码发生必要重绑，载入表闭合且正式启用条件保持 false。当前原件、旧原件和多一链接的输入通过预定的正反边界对照。普通预检 317 次、414,029 字节，目标缺失，错误控制台和过早读回拒绝。现场入口绑定活体 PID 14520、FILETIME 134413599898703617，保护准备一次剩余。正式 Native 0次余1，两套正式回归未启动。见 G2_V941_PARTIAL_ACCEPTANCE_V1.json。

### V942 — R56 V941 发布验收与当前 106 原件同窗

V941 发布原进程退出 0、双 EOF 及原柄关闭。22 件保护源经普通独立回读确认。把 V941 物理对象和 12 项已核 Windows 原件接入未获批清单，同窗实测 106 项，包括六项 T01 原件和当前双链接 apphelp.dll。正文及 EOF 请求 24,265,598 字节，具名总读请求 25,020,814 字节，峰值119柄且最终归零。装载门依旧关闭；真实发行者、同次加载、W 正式判据和联合资源仍待。本次发布一次已用，独立回读一次已用。正式 Native 0次余1，R56及R47正式回归均未启动。见 G2_V942_PARTIAL_ACCEPTANCE_V1.json。

### V943/V944 — R56 普通同 W 夹具前置解释器停止及修正预检

V943 在创建任何角色之前，外层精简 CP312 缺 concurrent，原意图及 UNKNOWN 保留，普通诊断一次用完且角色实际0。V944 单独以普通完整 CP314 外层调用同一冻结源持有逻辑，106件、17共享、6 T01，正文含 EOF 请求24,265,598字节，550次读并全部关闭。没有重启原尝试；后续新的同 W 夹具应分别冻结 CP314 外层和 CP312 角色。正式启动及保护写入0，Native余1。见 G2_V944_PARTIAL_ACCEPTANCE_V1.json。

### V945/V946 — R56 实际三前缀通过，发行者源形状停止后预检

V945 的 CP314 控制器创建四个普通角色，当前 V941 ROOT/H/L 前缀回证已落盘。W 接到原件后在首租约前因源列表未封为 tuple 停止，保留 UNKNOWN_NO_RETRY。后查四 PID 均已消失，原进程终态与双流没有完整回证。V946 修正工作区候选，在真实 106 原件窗用冻结 V820 构造器确认 tuple 接受17项，list 拒绝，无新角色、无租约发放。正式 Native 0次余1，R56及R47正式未运行。见 G2_V946_PARTIAL_ACCEPTANCE_V1.json。

### V947 — R56 当前 V941 普通同 W 与实际租约

独立冻结的普通合成四进程通过。106件源保管至最后终态，17份映像租约关闭及实际最终回复确认。当前同一 W 完成14类20变体、37次故障注入、66回调，T01 四项 Python 正文和两项实载扩展原物复核。四原进程退出0、双 EOF、关闭，独立保全八路原始字节和20条见证。普通夹具额度已使用一项，正式装载门仍关闭，正式外层和预算仍待。Native 正式0次余1，R56和R47正式未启动。见 G2_V947_PARTIAL_ACCEPTANCE_V1.json。


### V961 — R957 保护发布回读与 Native 留存边界

V959 单次发布完成。发布进程 PID 1944 原句柄终态、退出 0、双 EOF 和关闭均已核对；同物回读 109,933 字节，SHA-256 与冻结源码一致。发布余 0，R47 正式外层实载和联合准入待验。V960 用已发布 Observer 源函数归档独立 stderr；2,789／2,790／8,192 字节均通过 EOF、写入、关闭与回读，8,193 字节在归档前触发流宽限制。代入 V950 条件账余 0／差 1／差 5,403 字节，正式实际超限 UNKNOWN。Native 正式 0 次余 1 次，R56 和 R47 正式均未运行。见 G2_V961_PARTIAL_ACCEPTANCE_V1.json。


### V964 — R47 实载来源与策略根目录门

V962 原进程 22396 退出 1、双 EOF 和关闭齐，32 件实载映像同物，152 件初始运行时原件读取和关闭。实际拒绝 POLICY_ROOT，缺原次归档尾标记及归档后原件复核，保留 UNKNOWN_NO_RETRY，普通余 0。V963 使用已发布 R957 完整只读验证器并排复核旧策略位置和项目直属后继目录。旧位置正文实读 0 字节，后继位置实读 4,697 字节并关闭，在 RESOURCE_LIMIT_NOT_APPROVED 拒绝。正式资源八项仍为空，Native 0 次余 1 次，两套正式回归均未运行。见 G2_V964_PARTIAL_ACCEPTANCE_V1.json。


### V966 — R47 绝对时钟六槽回读组件

V965 用同一批六件真实归档验证外层工作窗。外层已截止时旧入口仍读六件，新入口开柄0。正常六件均在工作截止前取得EOF并关闭，正文及EOF请求4,759字节，等待循环30笔选定调用。工作额度耗尽后，同一未决读续收并确认EOF，首次UNKNOWN_NO_RETRY原文保全。待接入V963策略的R957外层；同步Open硬时限和正式联合资源仍开放。正式Native 0次余1次。


### V968 — R957 普通拒绝的同次外层封存与来源复核

V967 使用 V963 未批准策略，原进程退出 1，stdout 408 字节、stderr 0 字节，双 EOF 及原句柄关闭。普通窗口内确认 32 个实载映像、六槽独立读柄及 152 个运行时原件归档后复核与关闭。等字节不同物尾标记被拒绝。读取五组选定请求共 47,569,104 字节，六槽读取 11,253、归档写入选定 12,068。本次普通额度余 0，V962 原 UNKNOWN 保留。正式 Native 0 次余 1 次，两正式回归待。见 G2_V968_PARTIAL_ACCEPTANCE_V1.json。


### V970 — Native B–H 多主体普通留存反例

V969 使用当前已发布 Manager/Observer 的两个原局部写门，在同一普通目录实际留存16,384字节，夹具容量16,383字节。联合组件在创建前拒绝，等边界通过。把所选本地预留、V933非本地槽及V950历史合成文书宽度放入同一条件账，证明缺口87,324字节。按四外部接收槽上界则缺136,735字节。仍有控制和首败产物待同次计入，实际正式超限UNKNOWN。正式Native 0次余1次，R56/R47均未正式运行。见 G2_V970_PARTIAL_ACCEPTANCE_V1.json。


### V972 — Native 发行者归档授权与 V971 同构建

早拒绝路径的 trace 写入候选增加已验证原目录、源及合同、显式私有描述符和前序关闭检查。纯条件控制16项，仅1项允许创建，控制自身文件系统操作0。四个 Native 角色离线构建和路径/摘要闭合，PE映射及栈大小差0。Observer、Driver、Manager已在工作区重绑引用。现保护路线仍按V890审计，新构建未保护发布，完整联合资源与独立签发回证仍待。Native正式0次余1次，R56/R47未正式运行。见 G2_V972_PARTIAL_ACCEPTANCE_V1.json。


### V974 — V973 七件同构建保护发布准备

V971 七件候选共1,239,269字节，普通权限核对各原件、保护父目录和新目标缺失，Windows PowerShell Desktop 语法检查通过。V973与PID 14520及原创建时刻绑定，现场发布0/余1，独立回读余1，正式Native 0次余1次。见 G2_V974_PARTIAL_ACCEPTANCE_V1.json。


### V976 — R56 同次授权元数据及双向控制读取

V975 从 H/L 各44笔授权调用复核四次探测、四次正文读取，补计元数据各748字节。独立核对四角色回证与发行者相对方向，补计角色控制读取11,554字节。同次普通选定读取小计27,060,286字节，W最终放行请求可定位在320至324字节且仍计一次。正式外层、ROOT授权、H/L完整路径、隐式I/O和首次失败继续待验，正式实际超限UNKNOWN。V973现场发布输入沿用已冻结包，正式Native 0次余1次，两正式回归待。见 G2_V976_PARTIAL_ACCEPTANCE_V1.json。


### V978 — R957 当前模型正向与首次短写同构建回证

V977两个独立普通诊断槽均完成28案、54变体和8相T20。监督器原件退出0／1，双EOF和关闭齐。两次前置选定读取请求均48,923,155字节；首败末条请求18,080字节，实际512字节，用V839核对110,852字节确认前缀的哈希链，UNKNOWN_NO_RETRY保留。当前联合树峰、原次尾标记独立关闭与正式整案联合资源仍待。Native正式0次余1次，R56和R47未正式运行。见 G2_V978_PARTIAL_ACCEPTANCE_V1.json。


### V980 — R957 正向及首次失败普通模型的同次尾标记

V979两份尾标记分别在同次外层QPC起点后3.6051971及3.7480166秒确认独立同物读和关闭，读取请求602和578字节；模型各28案54变体8相，监督器退出0／1和双EOF齐。首败UNKNOWN_NO_RETRY继续保留，不回填此前历史时钟；正式外层和联合资源待验。Native 0次余1次，R56及R47未正式派发。见 G2_V980_PARTIAL_ACCEPTANCE_V1.json。


### V982 — R47 R5 两原件上界与 Job 提交限制

V981 两个空 Job 控制回读 0x2308／0x2008，开启组进程及 Job 提交上限均为256 MiB，两组均无工作集限制位，原 Job 句柄均关闭。V979 正向与首败各在同一原次由原进程峰值给出两进程工作集之和的上下界，上界分别94,035,968和93,691,904字节。实际同时峰值未知，外层归档及正式Driver仍待R5覆盖，正式决定空。Native正式0次余1次，R56/R47正式未运行。见 G2_V982_PARTIAL_ACCEPTANCE_V1.json。


### V984 — R47 两条当前普通路径的具名资源对照

V983复核V979两组原件。正向／首败五组选定R2读取请求49,125,101／49,108,191字节，物理留存选定237,163／215,748字节。首败末条申请中17,562字节没有对应实物留存，仍计请求。正式资源覆盖与当次发布均待。Native正式0次余1次，R56/R47未正式运行。见 G2_V984_PARTIAL_ACCEPTANCE_V1.json。


### V986 — Native B–H 晚绑定计划的发布前检查

V985 工作区后继把V969联合留存接入V928原R2/R6检查之后，在访问原权源与序列化计划前验证Manager、Observer和六组非局部留存。六项普通对照通过，包括恰好、超1字节、缺组、未知额度、旧行形状及缺观察器。现行未获批底稿仍在原派发门拒绝，候选未保护发布。正式Native 0次余1次，两正式回归待。见 G2_V986_PARTIAL_ACCEPTANCE_V1.json。


### V989 — 当前 Native 四角色 R3 编译下界及同窗门

V987 从当前V971相同编译器选项的COFF常量复核 S、ROOT、Entry、issuer 具名加栈预留各2,201,888／2,209,215／2,234,152／2,378,602字节。四者同窗合计9,023,857字节。V988晚绑定候选在发布前拒绝拆窗、角色少1字节及总量少1字节；旧未获批底稿仍拒绝。具体同窗和全角色资源合计待现场核，未正式批准。Native正式0次余1次。见 G2_V989_PARTIAL_ACCEPTANCE_V1.json。


### V992 — 当前 Native Y Job 的普通原柄 R5 边界

V990 在末份报告生成时停止并保留UNKNOWN。V991一个全新空Job原柄，先设置6成员、128MiB进程、768MiB提交量，试加V971工作集位得Win32 1314，原提交量与标志回读一致，原柄关闭。该结果只覆盖当前普通工具令牌，正式权限、Y／Guardian同次有效额度及Job外角色证据继续待。Native正式0次余1次，R56/R47未正式运行。见G2_V992_PARTIAL_ACCEPTANCE_V1.json。


### V996 — R957 实际工作截止与失败帧缺口

V993旧外层短轮询在监督器21.8203016秒停止，双EOF缺失，保留UNKNOWN。V994独立250ms上限轮询夹具在90.0087092秒实发自有Job处置，返回90.0087703秒，原监督器与模型子进程双EOF与终态闭合。1退出且见证完整，缺独立失败stdout，原尾标记UNKNOWN保留。V995同退出判据的失败帧后继已通过四项纯状态对照，未发布。正式Native 0次余1次，R56/R47未正式运行。见G2_V996_PARTIAL_ACCEPTANCE_V1.json。


### V999 — R997 现场队列及普通失败尾标记

V997工作区原件的新普通模型在真实90秒处置后发出628字节独立失败帧，同次尾标记独立读柄在90.8798772秒关闭，UNKNOWN_NO_RETRY保持。R997未获批草稿在资源准入首拒绝。V998单件保护和独立退出回证完成普通预检及语法验证，现场余1；V973另待现场。正式Native 0次余1次，两正式回归未运行。见G2_V999_PARTIAL_ACCEPTANCE_V1.json。


### V1001 — R56 当前发行者短放行与原件保管

V1000当前V941读取器在17项租约关闭后实际接收11/12字节，回复原端确认已读后关闭。接收端R56_GRANT_FRAME_PEEK，UNKNOWN_NO_RETRY保持，所选最终放行读取请求179字节；106原件持有到接收原终态，两普通原进程双EOF与关闭齐。正式外层资格、合账和同W原次继续待，Native正式0次余1次。见G2_V1001_PARTIAL_ACCEPTANCE_V1.json。


### V1003 — R56 V941 当前来源替换后的条件读取拓扑

V1002 按V930原分组重绑当前V941来源：持有者正文及EOF增加384字节，其余选定loader、角色正文、紧凑清单、后置归档宽度无差。W末放行实测推导区间320至324替代原单点，条件选定总额33,675,714至33,675,718字节，历史32MiB对照缺121,282至121,286字节。V947普通正向与V1000独立首败不混账，真实正式超限UNKNOWN。Native正式0次余1次。见V1003验收。


### V1005 — V1003 截面论文工程证据 V4

核对16份冻结根回证及正文16个链接，生成V4草稿与独立可重复验证索引。覆盖冻结CC02、来源诊断、R56/R47普通对照、Native R3/R5/B–H条件范围及保留反例。复核启动实验0次，未完成正式整案不作通过主张。Native正式0次余1次，两正式回归待。见G2_V1005_PARTIAL_ACCEPTANCE_V1.json。


### V1008 — Native Commit / START 轮询可覆盖性

V1006 实编当前发行者头文件，复现V928生成形式有效但早就绪接收不可覆盖的时窗。V1007候选在权源原柄与发布计划前拒绝无覆盖、早1ms、最迟到截止和缺区间，既有未批准另在原门停止。实际权源和外层须证明就绪边界、全联合账及正式权限。Native正式0次余1次。见G2_V1008_PARTIAL_ACCEPTANCE_V1.json。


### V1011 — 现有绑定主令牌与两项现场发布

V1009只读复核14520的原出生、映像、Job外提升主令牌及SeIncreaseBasePriorityPrivilege存在／禁用，原进程和令牌查询柄均关闭。V1010将V973与V998已冻结原命令按顺序交接，设置保持各自一次，桌面语法通过。当前未保护发布，正式R5仍待，Native 0次余1次。见V1011验收。


### V1021 — Manager 回证写入与关闭的部分验收

V1012–V1019 核对已发布计费、失败回证与 Manager SDK 按所声明的 R7 容量及 ACK 预留 R6 的工作区候选。V1020 使用普通 Windows 目录实测所选回证收尾。正常段 34 次调用，首败 42 次；41 次对照仍取得同一份失败正文，管理侧的原写柄关闭未确认。独立回读另计。正式来源、B–H 及 R1–R8 同次联合账继续待证，V973／V998 各余一次保护发布与独立回读。Native 正式 0 次余 1 次，R56 与 R47 正式回归待。见 G2_V1021_PARTIAL_ACCEPTANCE_V1.json。


### V1030 — V971 Manager 双流计费的部分验收

V1022 将首败封存修复接到 V971 消费端，V1023 核对 Manager 来源复核和关柄条件账。V1024–V1029 归档双流分片、截止、显式输出和工作区改动。1,024 字节逐片对照中，双流档原文字节保持，候选少请求 516,545 字节，多 2,050 次调用，其空探查和壁钟等待进入条件账。正式联合 R1–R8 仍待，V973／V998 各余一次保护发布和独立回读。Native 正式 0 次余 1 次，R56 与 R47 正式回归待。见 G2_V1030_PARTIAL_ACCEPTANCE_V1.json。


### V1044 — 重叠管道接入与论文补充证据

归档 R56 同一 W 的控制探查补账，R47 R997 普通超时的同次预算，及 V5 补充稿审计。V1041 实测完整分片，V1042 将重叠读接到 V971 绑定的工作区 Manager。普通第二路写端失败时四个已开柄均在清单并关闭。V1043 的原挂起请求阻止提前关闭，后来补证 EOF 仍保留首次 UNKNOWN。历史 V1037 与 V1039 原失败保留。Native 正式 0 次余 1 次，R56 与 R47 未正式运行。V973／V998 尚待现场。见 G2_V1044_PARTIAL_ACCEPTANCE_V1.json。


### V1054 — 同一 V1052 Manager 的正向与首败回证

V1045–V1048 归档时钟读取反例、事件复用修订及条件资源账。V1049–V1053 归档七槽真实普通子进程和两路挂起读取。同一 V1052 代码下，普通正向收齐 8,192 字节 stderr、双 EOF、原柄关闭与线程退出。普通首败保留两笔原请求，后补 EOF 时首次 UNKNOWN 保留，夹具释放门仅用于测试。V973 包仍固定 V971 Manager；当前后继的正式保护物理身份与同次资源待证。Native 正式 0 次余 1 次，R56 与 R47 未正式运行。见 G2_V1054_PARTIAL_ACCEPTANCE_V1.json。


### V1063 — V1058 同进程时钟账与后继候选

V1056 重算 Manager 启动前工作段容量，V1057／V1058 核对两个 SDK 实例与同进程时钟计费。V1059 普通正向中 Manager 与传输账同示 32,819 次，双流 EOF、原柄关闭。V1060 保留首次截止，汇总缺失。V1061 独立普通首败保持 UNKNOWN，同时补齐两笔原请求的迟返 EOF。V1062 仅将后继准备指向 V1058，沿用冻结 V973 的六个配套角色。正式 Native 0 次余 1 次，两正式回归未运行。见 G2_V1063_PARTIAL_ACCEPTANCE_V1.json。


### V1069 — R997 同构建普通正常、短写和超时

V1064 校正 R56 和 R47 的 CPython 管道探查计费。V1065／V1066 归档 Native 后继普通复制及条件准备账。V1067 同一工作区 R997 正常及短写原进程分别退出 0 和 1，双 EOF 与原柄关闭均有回证。两普通模型均完成 T20 八相，短写保留 512 字节及 UNKNOWN。V1068 将两次普通结果和既有超时对照按共同读取项列账。正式 Native 0 次余 1 次，两正式回归待，V973／V998 仍待现场发布。见 G2_V1069_PARTIAL_ACCEPTANCE_V1.json。


### V1072 — R997 普通同次尾标记独立关闭

两次新普通试验复用固定模型和 R997。独立尾标记关闭分别为 3.5356152 秒和 3.6700604 秒，均绑定同一写入原件、摘要、EOF 和同一时钟。短写保留 UNKNOWN。两新槽各一次已用，历史 V1067 和超时回证未重跑。正式 Native 0 次余 1，两正式回归未运行。V973／V998 尚待现场。见 G2_V1072_PARTIAL_ACCEPTANCE_V1.json。


### V1076 — R47 和 R56 关键来源的物理复核

V1073 复核 R47 八个 Driver 固定输入及解释器配置，现有物理来源与历史回证匹配。V1074 保留未批准的 V998 回证接入模板。V1075 同窗保持 R56 T01 六项原件、apphelp.dll 和 V941 入口，摘要、文件身份和链接数匹配后全部关柄；同次正式加载与发行者资格仍待。正式 Native 0 次余 1，两正式回归未运行。V973／V998 尚待现场。见 G2_V1076_PARTIAL_ACCEPTANCE_V1.json。


### V1079 — V1010 两包发布与独立回读归档

V1078 汇合 V973 七件和 V998 一件的独立回读。两次发布者原进程均退出 0，双流均取得 EOF。各发布和独立回读额度均已耗尽。V1058 后继目标仍待单文件保护发布，R47 运行时来源记录仍未批准。正式 Native 0 次余 1，两项正式回归未运行，R1–R8 正式批准值均为空。见 G2_V1079_PARTIAL_ACCEPTANCE_V1.json。


### V1082 — V1058 保护原件及现行来源清单

V1080 发布进程 20436 退出 0，双流 EOF 与关闭实测。独立回读验证 V1058 的 80,335 字节原件、六件 V973 原件及发布证据。发布与回读各耗一次。V1081 将五件角色在三张来源表内重绑，接入当前 Driver 与 Manager 身份，保留 162 个其余运行时条目。167 件的正文与各一次 EOF 请求账为 42,824,563 字节，仍属条件下界。正式 Native 0 次余 1，两正式回归待。见 G2_V1082_PARTIAL_ACCEPTANCE_V1.json。


### V1085 — 当前 Native 来源持有窗与 READY 入口

V1083 同窗核对 194 件物理原件，读请求 43,748,333 字节，3,611 次调用，峰值 223 柄，全部关柄。其中 167 件运行时原件读请求 43,200,819 字节。V1084 单次准备在绑定管理员控制台上独立见证当前七件来源与 READY，止于拒绝未批准的计划。普通预检和 Desktop 语法检查通过，现场余 1。正式 Native 0 次余 1，两项正式回归待。见 G2_V1085_PARTIAL_ACCEPTANCE_V1.json。


### V1087 — 受保护 R997 的实际普通拒绝及来源归档

V1086 原进程 41356 在 RESOURCE_LIMIT_NOT_APPROVED 退出 1，双流 EOF 及原柄关闭。152 件运行时封存至六槽归档独立回读后，覆盖 32 个映射原件。独立尾标记原柄关闭在外层起点后 0.7025968 秒，全部来源关闭在 0.7203090 秒。选定读请求共 47,566,375 字节，属该普通拒绝路径。V1086 普通槽已用，V1084 仍待现场。正式 Native 0 次余 1，两项正式回归待。见 G2_V1087_PARTIAL_ACCEPTANCE_V1.json。


### V1089 — 当前七件 Native 来源与实际 READY

V1084 在原管理员控制台单次启动三个诊断进程并取得实际 READY。V1088 从原始记录独立还原六路流，七件来源 File ID 前后相同。计划停于 LATE_PLAN_EXISTING_DISPATCH_SCOPE，三个诊断原进程退出 0、双流 EOF 并关闭。V1084 诊断额度已用，正式 Native 0 次余 1。R56 和 R47 正式均待。见 G2_V1089_PARTIAL_ACCEPTANCE_V1.json。


### V1092 — 当前 Manager 前置控制文件的容量反例与检查

V1090 固定同一合成输入，V1019 接受 42,125 字节而 V1058 在 stderr 封存前拒绝，选定输入共需 45,200 字节。V1091 在权源原进程核验及序列化之前检查四份控制文件与原双流预留。示例加既有缩减结果与 UNKNOWN 底值共 48,309 字节，保留全量结果和联合账的未证项。正式 Native 0 次余 1，两正式回归待。见 G2_V1092_PARTIAL_ACCEPTANCE_V1.json。


### V1095 — 末结果／UNKNOWN 共存与同一 Y 原件诊断

V1094 用同一 V1058 生产函数验证结果与 UNKNOWN 文件各 524,288 字节的生产限和一字节边界。晚期关柄失败时两件可以共存，当前列明的 Manager 容量组合为 1,096,567 字节，独立 ACK 加 1 字节。V1093 原样复用 V971 Y 配置函数，普通拒绝及 Windows PowerShell 解析通过，管理员现场余 1 次。正式 Native 0 次余 1，两项正式回归待。见 G2_V1095_PARTIAL_ACCEPTANCE_V1.json。


### V1097 — 同一空 Y 原件的对照反例

V1093 的普通属性与范围设置均返回 0 错误。范围设置后空 Job 的工作集、单进程提交及 Job 提交值匹配。诊断仍因先前预测未出现而退出 2，双流 EOF、令牌恢复和关闭均核实。原 UNKNOWN 保留，诊断槽已用，正式 Native 0 次余 1。见 G2_V1097_PARTIAL_ACCEPTANCE_V1.json。


### V1099 — 当前 V941 ROOT 普通前缀中的硬工作集限制

V1098 普通原进程 43548 在恢复前与活体前缀均读回 64 MiB 硬工作集上限，并核实在自有嵌套 Job 内。同次保管 106 项来源、17 件同背板映像和只读摘要载体，原进程退出 0、双 EOF 和关柄。普通前缀槽已用，正式 Native 0 次余 1，R56 与 R47 正式待。见 G2_V1099_PARTIAL_ACCEPTANCE_V1.json。


### V1102 — 当前 Manager 与权源终态保留容量

V1100 以真实普通 READY 流和同一合成结果的文件及 stdout 序列化核对外层归属。已定上限的外层组增加 589,825 字节。V1101 将 Manager 末结果／UNKNOWN 和已定外层组成纳入候选准入，足额通过而少一字节拒绝。选定条件联合账 3,223,958 字节；完整外层与首败费用仍待。正式 Native 0 次余 1，两正式回归待。见 G2_V1102_PARTIAL_ACCEPTANCE_V1.json。


### V1104 — V1101 终态预算绑定器的单文件发布预检

V1103 读取当前七件保护原件并复核 V1101 的 19,545 字节源码，普通预检及 Desktop 语法通过。现场保护发布和独立回读各余一次。正式 Native 0 次余 1，两项正式回归待。见 G2_V1104_PARTIAL_ACCEPTANCE_V1.json。


### V1106 — V1101 保护发布回证及当前未批准来源

V1103 发布原进程 41544 退出 0，双流 EOF 并关柄。V1105 核对单件 19,545 字节原件及独立回读，将 V1101 接入当前八件来源。原未批准计划在实际保护源码的入口判据拒绝。发布与回读额度已用。正式 Native 0 次余 1，两项正式回归待。见 G2_V1106_PARTIAL_ACCEPTANCE_V1.json。


### V1108 — 当前 Native 源原件与双流的同 SDK 时钟实测

V1107 正常与首次截止均在创建前持有当前 167 项原件。正常子进程原退出 0、双流 EOF、同原复核与关柄，SDK 进程时钟 35,824 次。首次截止存活 202 柄并保留两路请求，随后独立账户取得原请求 EOF 与原终态，首次 UNKNOWN 保留。两普通槽已用。正式 Native 0 次余 1，两项正式回归待。见 G2_V1108_PARTIAL_ACCEPTANCE_V1.json。


### V1110 — 当前独立 START 模块的现场合成管道前置

V1109 核对当前六件保护输入及原工具会话的入口拒绝，通过 Desktop 语法检查。现场只覆盖正常合成引用、关联摘要不符及过时答复，余一次。正式 Native 0 次余 1，两正式回归待。见 G2_V1110_PARTIAL_ACCEPTANCE_V1.json。


### V1114 — R47 Driver 首次采集停止与碎片回归

V1112 只启动一次受保护 Driver，错误流触及采集请求限制。当前子 PID 不在进程表，原外层仍持有文件与原柄，未独立确认退出码、错误流 EOF 或首拒错误。V1113 在内存复核六个单字节片段和正文上限边界。原 UNKNOWN 保留。正式 Native 0 次余 1，两项正式回归待。见 G2_V1114_PARTIAL_ACCEPTANCE_V1.json。


### V1116 — 保管中的原 Driver 终态补证

V1115 在同一活体保管进程的句柄元数据中找到同 birth 的 Driver 原件，只读副本回报退出 1 并关闭。本次未再次启动 Driver。原 UNKNOWN 及未封存双流保留，正式 Native 0 次余 1，R56 和 R47 正式待。见 G2_V1116_PARTIAL_ACCEPTANCE_V1.json。


### V1122 — R56 H 首租约停止与夹具映像边界

V1117 在 H 首租约前停止，首次 UNKNOWN 和原发行者保管保留。V1118 证实 ROOT、H 原件均退出 1，L 未创建。V1120 在只读前缀中捕获夹具额外的 _ctypes.pyd，V1121 只移除该夹具导入并保持真实映像门，17 项准确匹配，停在租约借用哨兵。正式 Native 0 次余 1，两项正式回归待。见 G2_V1122_PARTIAL_ACCEPTANCE_V1.json。


### V1125 — 当前 R56 H／L 同发行者的实际放行

V1123 把 ctypes 保留在外层发行者。H、L 各实测 17 项同物租约和退休，完整收到 12 字节最终帧。ROOT、H、L 原进程各退出 0，双流 EOF 与关柄核实。V1124 以实际 H/L 放行区间更新条件 R2 为 33,675,714–33,675,726 字节。V1117 首次 UNKNOWN 及既有 W 回证保留。正式 Native 0 次余 1，两项正式回归待。见 G2_V1125_PARTIAL_ACCEPTANCE_V1.json。


### V1129 — R56 当前四角色同一次发行与完整 W

V1126 在任何角色创建前停于局部变量遮蔽，首次回证保留。V1127 修正后在独立普通窗口取得四原件终态、51 项租约退休、一个 W 的 14 模板／20 变体／37 注入／66 回调及 T01 六项物理回证。ROOT 的 64 MiB 硬工作集恢复前及活体读回相符，Job 同窗提交峰值 70,189,056 字节。正式 Native 0 次余 1，两项正式回归待。见 G2_V1129_PARTIAL_ACCEPTANCE_V1.json。


### V1132 — 当前 H 的短放行首败与下游零启动

V1130 验证 H 退回 17 项租约后仅收 11 字节，发行者收到读回 ACK 后关闭原回复端。H 首拒 R56_GRANT_FRAME_PEEK，L/W 启动 0。ROOT/H 原终态、双流 EOF 和关闭已核，保留拒绝的 UNKNOWN。正式 Native 0 次余 1，两项正式回归待。见 G2_V1132_PARTIAL_ACCEPTANCE_V1.json。


### V1135 — 当前 R56 出生后未批准 manifest 与恢复前守卫

V1133 持有 106 个来源原件，ROOT 普通原进程出生后写 273 字节未批准 manifest 与 64 字节载体，恢复前建立同物拒写守卫并实测 Win32 32。原进程消费同一摘要和出生身份，17 映像同物、退出 0、双流 EOF 和关柄实测。普通槽已用。正式 Native 0 次余 1，两项正式回归待。见 G2_V1135_PARTIAL_ACCEPTANCE_V1.json。


### V1138 — 同次普通 R56 四角色、出生后 manifest 与完整 W 回读

V1137 从 V1136 的原始回证核实四个原进程退出 0，归档四组 stdout／stderr 及各自 EOF。同次确认 106 个来源保管至终态、51 项租约退回和单一 W 的 14 模板／20 变体／37 注入／66 回调。未批准 manifest 的同物回读、写入拒绝及终态守卫复查已记录。ROOT 夹具硬工作集上限为 64 MiB，Job 提交峰值为 70,782,976 字节。本次归档启动实验 0 次。正式 Native 0 次余 1，两个正式回归待验，R1–R8 待批准。见 G2_V1138_PARTIAL_ACCEPTANCE_V1.json。


### V1140 — R56 普通正常段与 H 首败段的同次 R2 归因

V1139 以原始回证归因两个独立夹具的已计读取请求。V1136 正常段为 25,233,798 字节，包含 manifest 和载体的 733 字节读取请求；V1130 的 H 首败段为 24,709,722 字节，含发行者 ACK 侧 9 字节。共享来源每次只计一次。首败保持 UNKNOWN_NO_RETRY，L/W 启动为 0。正式 R2 上限与超限状态待证，正式 Native 0 次余 1，两项正式回归待验。见 G2_V1140_PARTIAL_ACCEPTANCE_V1.json。


### V1142 — R47 采集器真实匿名管道分片与双流边界

V1141 中 V1112 的固定采集在第 5 次读取后拒绝，V1113 用 7 次读取收齐六个单字节片段并确认 EOF。两条真实管道共 32,770 次读取，计入 4 次关柄为 32,774 次收尾调用；正好 16,384 字节的一路通过，超一字节的一路保留前缀并拒绝。相对候选 36,000 次收尾上限余 3,226 次供其他收尾操作，正式整个链路预算待证。历史 V1112 保持 UNKNOWN_NO_RETRY，Driver 和正式启动均为 0。正式 Native 余 1。见 G2_V1142_PARTIAL_ACCEPTANCE_V1.json。


### V1144 — R47 同步采集在真实管道上接受迟到 EOF

V1143 的正常对照在截止前返回。迟到分支在截止前发起原始读取，截止后仍挂起，写端关闭后晚 90.1991 毫秒返回 Win32 109，V1113 仍记录 EOF 并正常返回。V1113 的分片和字节上限回证保留，独立 R8 按时性仍须以实际完整链路证明。后续须保持首次 UNKNOWN，分账保管原操作与迟到完成。历史 V1112 保留 UNKNOWN，Driver 和正式启动均为 0，正式 Native 余 1。见 G2_V1144_PARTIAL_ACCEPTANCE_V1.json。


### V1147 — R47 工作区候选守住绝对 EOF 截止

V1146 真实普通匿名管道对照中，V1145 按时 EOF 通过。迟到分支在截止记录原读取仍挂起，独立夹具保管者关闭写端后，读操作晚 87.7138 毫秒返回，迟到拒绝另存。双路边界为 32,770 次读取、含四次关柄 32,774 次尾部调用。本轮 Driver 和正式启动均为 0，正式 Native 余 1。候选未发布，同次 Driver、合格外层与独立迟到保管仍待核。见 G2_V1147_PARTIAL_ACCEPTANCE_V1.json。


### V1149 — R47 普通子进程双流、绝对截止与独立原柄保管

V1148 正常案与迟到案各一次新良性子进程。两案原进程身份与退出 0、stdout/stderr 原始记录和关闭回证均复核。正常案双 EOF 与原柄关闭在截止前。迟到案先封存 UNKNOWN_NO_RETRY，两路读仍挂起、四个原柄由独立夹具保管者沿原对象接续；两路晚约 29.4 毫秒确认 EOF。独立保管段 10 次尾部调用、40 请求字节。Driver 启动 0，历史 V1112 保留，正式 Native 0 次余 1。正式保护入口、迟到保管授权及全链资源待验。见 G2_V1149_PARTIAL_ACCEPTANCE_V1.json。


### V1153 — 当前 Native 控制台与来源、八项资源和论文 V6

V1150 修正 V1081 待批准底稿的 PID 和创建时间，194 个来源文件同窗核对文件身份、长度、摘要、EOF 和末次状态后关闭。原 V1112 保管进程本次未见，历史退出码 1 与 UNKNOWN_NO_RETRY 保留，原关闭与 stderr 仍未知。V1151 逐行复核普通 W 的 20 个变体、37 个故障事件和 66 个回调。计费与实有字节相差 2,376，分别来自 T06 与 T09。R47 两普通模型各八个 T20 阶段均可复核。V1148 迟到收尾属同进程分账，跨进程接管仍待证。V1152 汇入同次 Native 普通夹具正常与迟到路径的计数，八项正式数值仍待定。V1109 等待现场，正式 Native 启动 0 次余 1，R56 与原 28／54 正式均待验。见 G2_V1153_PARTIAL_ACCEPTANCE_V1.json。


### V1156 — V1109 三项传输诊断与当前权源模块回读

V1154 从现场两端七条 stdout 记录还原三次请求与两次应答的帧摘要。正常合成引用通过，关联摘要错误被拒，逾时双方拒绝且提供端无回复。两原进程退出 0，四条流 EOF，原柄均关闭。V1109 余 0。V1155 实测精简清单缺失既有读回字段，原加载器在 AuthorityRegistration 首拒。沿用 V786 匹配的完整回证并复查当前原件，九模块加载通过，另四项支持源码核验，峰 17 柄，结束 0。两支各自计量。正式 Native 0 次余 1，两项正式回归待验。见 G2_V1156_PARTIAL_ACCEPTANCE_V1.json。


### V1159 — 当前双流单字节采集、两轮来源复查与登记时钟

V1157 普通进程在 167 件运行时来源同窗内完成两轮复查，以 445 字节合成双事件和 8,192 字节 stderr 逐字节采集。两原始流 EOF、两读线程结束、最终活柄 0。一次共享 SDK 时钟为 38,013，余 1,987。V1158 复核固定计数下两次成功登记的选定时钟为 45 加三倍合计轮询数。若其余成本净变化为零，两次各 323 轮余 4，各 324 轮证明差 2。正式实际超限 UNKNOWN。V1109 与本次普通槽均已用，正式 Native 启动 0 次余 1，两项正式回归待验。见 G2_V1159_PARTIAL_ACCEPTANCE_V1.json。


### V1161 — Native 激活、两次登记及最终回证时钟复算

复用 V1157 读、取结果与等待的 34,532 次时钟计数，以当前源分别计入激活、来源、登记外层、进程观察及收尾。已列固定项为 38,400 次。各 256 轮时，小结果且无额外包字段计费的情形余 63 次。结果与首次关闭失败后的 UNKNOWN 均按最大预留，另计八次可能的包字段开销，条件证明差 80 次。实际正式超限为 UNKNOWN。未新增角色或正式尝试，正式 Native 0 次余 1。见 G2_V1161_PARTIAL_ACCEPTANCE_V1.json。


### V1165 — R997 当前清单引用与 R56 T01 证书字段

V1162 单独生成 R997 待批准策略，引用 V1078 的运行时记录，158 个文件原件同窗通过回读并关闭。V1163 原只读准入首拒 RESOURCE_LIMIT_NOT_APPROVED。策略与清单读取差额为 598 字节，三个独立读取样本合计 48,977,672 字节。V1164 将同次 T01 六项 File ID 补入角色来源投影，原 ROOT 与 L/W 纯校验函数通过，12 项身份错配均拒绝。旧拓扑按四次相关读取增加 1,488 字节，相对历史 32 MiB 的条件证明缺口为 122,770–122,782 字节。正式超限 UNKNOWN，V1109 余 0，正式 Native 0 次余 1，两项正式回归待验。见 G2_V1165_PARTIAL_ACCEPTANCE_V1.json。


### V1167 — 现场决定人指定

研究者回复“本人现场”。已登记由研究者在真实 Commit 后作出独立决定。现场 PowerShell PID 14520 与创建时间匹配。签发进程尚待单独绑定，当次决定留空。V1109 合成诊断已用完，正式 Native 启动 0 次余 1，两项正式回归均待执行。登记时调度状态为 blocked。见 G2_V1166_NATIVE_IN_PERSON_DECISION_OWNER_V1.json。


### V1171 — 现场计时准备与当前 Manager 最终回证费用

目标恢复为 active。V1168 的普通核对窗口在观察时等待开始，练习只用归档公开摘要。V1169 在内存复核 66 种错误组合，最终失败摘要最多 269 字节。V1170 以八项选定来源和限定字段宽度估算成功回证至多 44,798 字节，分 6 次写入。两次登记各 256 轮，已列成功项余 50 次时钟，若随后关柄失败再写错误回证则余 41 次。完整正式费用与实际是否超限仍待证。正式 Native 启动 0 次余 1，R56 及原 28／54 均待执行。见 G2_V1171_PARTIAL_ACCEPTANCE_V1.json。


### V1173 — 单次核对结果及绝对时钟对照

V1171 记录窗口先前的等待状态。V1168 后续完成，现场核对归档值匹配，用时 19.2491981 秒，剩余练习次数 0。未签发任何正式决定。按接收就绪时开始核对的假设，原有示例差 10.2491981 至 18.9991981 秒。V1172 在同一模拟时钟下交叉核对当前 Manager、Observer、LateManagerPlan 和三个原始 C 头文件的时间函数。仅把审批截止调整到第 42 秒并扩大轮询间隔会使最晚审批晚于 S 工作截止 17 秒。若同时平移后续四个角色，S 名义上还剩 5 秒。原样本在原最晚就绪点起算余 3.0008019 秒，尚需覆盖人工界面、文书、传输、验收和收尾。正式 R1 至 R8 均待决定，Native 0 次余 1，R56 与原 28／54 均未正式运行。 见 G2_V1173_PARTIAL_ACCEPTANCE_V1.json。


### V1178 — 两套回归的归档复核与 Native 收尾对照

V1174 用当前 R997 判据核验两案共 16 份 T20 阶段文件。短写的 512 字节留存尾段仍未确认，已计费但未留在文件中的部分为 17,549 字节。V1175 和 V1177 合并 R56 各分支的显式读取账。在归档依赖一致的条件下，正常案 27,728,763 字节，首次失败案 25,123,314 字节。两案的 CPython 3.14 查询分别 293 和 85 次，费用待定。V1176 以测试替身确认 9 个超时或到界情形保留 UNKNOWN。对 Manager 十种原因分别模拟写入成功与失败，均截获无时限等待请求。正式 R8 需验证外部接管。论文补充稿及索引在 G2_V1177_THESIS_EVIDENCE_V7。正式 Native 0 次余 1。R1 至 R8 正式值仍为空，正式 R56 和原 28／54 均待执行。 见 G2_V1178_PARTIAL_ACCEPTANCE_V1.json。


### V1187 — 双路迟到正文与工作区读取器对照

V1179 在预置 8 秒工作及 12 秒收尾窗内启动一个普通子进程。首次截止有 202 个 Manager 句柄及两份原读取，各在原线程回收 512 字节。stdout、stderr 最终 764 和 1,038 字节，双 EOF，退出 0，外层等待返回距截止 11.906959 秒。V1180 复核 12 份归档、首次 UNKNOWN 及字节连续性。V1181 至 V1185 为工作区维护与本地管道对照。V1183 的合并等待和结果调用在逐字节 445 与 8,192 字节输入下整组实测使用 38,031 次时钟。过期对照 777 与 1,296 字节落盘，迟到事件接受数 0。V1186 七个内存边界对照通过。替换既有条件账的采集项后正常和关柄失败余 32 和 23 次时钟。其余开销及无返回路径待证。无受保护发布，全部新普通额度用完。正式 Native 0 次余 1，R56 和原 28／54 仍未正式运行。 见 G2_V1187_PARTIAL_ACCEPTANCE_V1.json。


### V1197 — 外层正常归档与双路静默实测

V1188 在创建测试进程前退出 1，原始错误保留且没有重跑。V1190 实测在真实 SDK 创建环境前核验普通主令牌，拒绝 PID 错配。独立 V1191 正常对照的两个普通进程退出 0，外层在收集端仍存活时完成三文件回读，V1192 核对 18 个归档和八个反例。V1193 同时测得两路静默下旧参数 38 次中途超时、修订组零次。V1194 在工作区读取器与受保护 V1058 来源共同保管下完成 19.2496525 秒静默和 8,637 次单字节到达，SDK 时钟 38,040／40,000。V1195 选定登记及封存条件账正常余 23 次，关柄失败余 14 次。全路径实际超限 UNKNOWN。V1196 第八版论文证据稿已复核。正式 Native 0 次余 1，两套回归均未正式运行，R1 至 R8 仍待决定。 见 G2_V1197_PARTIAL_ACCEPTANCE_V1.json。


### V1205 — R56 跟踪与读取开销、原 28／54 资源字段

V1198 退出 2，未重跑。V1199 核实内存元组与监督器 JSON 数组口径差异，56 项阶段形状复核通过，计入监测后联合状态文件条件长度 72,851 字节。V1200 对齐 R997 的 36 个字段与 9 个 Driver 映射，均保留批准为空。V1201 三份 W 原始输出中的跟踪量为 31,856、32,036、32,116 次，见证正文相同。整套共享的冻结提案为 20,480 次，计数器对照第 20,481 次拒绝。V1202 三组原读取器实测 4,086 次调用，7,615,749 请求字节。V1203 补入独立读取后，32 MiB 对照证明缺口 2,318,842 至 2,318,854 字节，正式实际超限仍为 UNKNOWN。V1204 第九版证据稿已复核。正式 Native 启动 0 次余 1，R56 和原 28／54 仍未正式派发。 见 G2_V1205_PARTIAL_ACCEPTANCE_V1.json。


### V1225 — 跟踪计费、Driver 原件与映像差异

V1206 至 V1220 以现有 Python 3.12 接口对照全局及局部观察。V1219 真实普通 W 完成 14 个模板、20 个变体、37 个预设故障和 66 个合成回调，6,138 次跟踪交付。V1136 的 20 个结果和 1,121 条事件逐项相同。一次 Driver 正文加原件身份查询请求 61,799 字节，外侧保管 112 件至子进程终态。V1216 耗尽时多尝试 4 次，V1218 的两项同类边界控制均在上限内停止。V1221 的 17 项组被拒绝，18 项组完成同物比较。子进程退出 0，包装层旧标签导致退出 2，原件保留且未重跑。V1223 仅在工作区重建 22 件，17 项参考场景仍缺 2,650,035 至 2,650,047 字节。不同映像情景分别核算，正式超限未知。第十版论文记录已复核。正式 Native 启动 0 次余 1，两套正式回归待执行。 见 G2_V1225_PARTIAL_ACCEPTANCE_V1.json。


### V1234 — R56 普通分组读取与初始 SDK 反例

V1227 和 V1230 两次独立普通批次均已使用各自唯一额度。V1230 两路各散列 8,261,444 字节，含身份查询的读取请求相差 6,285,951 字节。补计 ROOT 和 SDK 成本 2,136,693 字节后，从原正文项单独计算分组路径的条件净节省 4,915,705 字节。原 17 项假设若保留 H、L 启动时的两次 SDK 读取，仍缺 245,321 至 245,333 字节。184 个离线异常对照全部拒绝。论文第十一版九处链接已核验。正式实际超限保留 UNKNOWN。正式 Native 启动 0 次余 1，两套回归待执行。 见 G2_V1234_PARTIAL_ACCEPTANCE_V1.json。


### V1241 — Native 单路挂起收尾与最终封存回报

V1235 实测 stderr 达到 8,192 字节并先结束，stdout 超时保管 73 字节和一个未完成读取。外层保管 204 件来源相关句柄，确认两子进程的非零终态。汇总回读相对工作截止用时 121.2954 毫秒。首错保持 UNKNOWN_NO_RETRY。V1237 仅修订工作区最终通知，三个普通文件均为 3,755 字节，正常返回的回执为 538 字节，两个返回异常的通知各为 90 字节。V1239 拒绝 15 个不匹配证据组合。第十二版论文九处链接通过。正式 Native 启动 0 次余 1，正式回归待执行。 见 G2_V1241_PARTIAL_ACCEPTANCE_V1.json。


### V1245 — Native 双路迟返与封存返回

V1242 两路原操作分别迟返 3 字节和 253 字节，各追加一次读取确认 EOF。原始双流逐字节差异为零，迟到事件交付为零。外层在收集端存活时核对最终报告和收尾计数。总计四份收集端文件 6,555 字节，最后报告增量 10 次调用、1,080 读取请求字节和 4,730 写入请求字节。写端自行退出 73，收集端处置码 185，外层退出 0，首次截止 UNKNOWN_NO_RETRY 原样保留。论文第十三版八条链接通过。正式 Native 启动 0 次余 1，R56 和 28／54 正式均待执行。 见 G2_V1245_PARTIAL_ACCEPTANCE_V1.json。


### V1249 — 原 28／54 的监督器失败帧及诊断双份存储

R997 固定失败槽 1,024 字节，V1086 及 V997 两份历史原始帧重编码一致。预检与运行中监督失败互斥，按联合限制的最大见证宽度取上界 865 字节。R812 在保留同一份诊断且 EARLY_FAILURE 符合原限制时，结果文件至多 67,029 字节，两份合计至多 132,565 字节。外层异常覆盖引用的内存编码反例为 125 和 524,300 字节，真实可达性保留 UNKNOWN。原超时尝试未重跑。第十四版论文五处链接通过。正式 Native 启动 0 次余 1，R56 及原 28／54 正式均待执行。 见 G2_V1249_PARTIAL_ACCEPTANCE_V1.json。


### V1256 — 启动与注册读、双流采集及满额记录

V1250 三十例读循环获得 18 个完成及 12 个预期拒绝。V1252 同一普通进程 SDK 共用 39,519 次时钟，两个所有者合计 21,569 次调用、48,048,301 读取请求字节及 1,057,213 写入请求字节。四份原件独立回读通过。V1254 取合同上限时所列联合容量为 3,230,797 字节，两位所有者按选定路径的写入小计为 1,105,025 字节，正式超限未知。两项普通额度均已用。论文第十五版六处链接通过。正式 Native 启动 0 次余 1，R56 和 28／54 正式均待执行。 见 G2_V1256_PARTIAL_ACCEPTANCE_V1.json。


### V1264 — R56 初始原件与末次映像差异

V1257 初始匹配 68 项次，外层关闭 116 件原件。T01 四份源码和两项扩展在同一 W 核验。三个父进程末次出现 kernel.appcore.dll 名称，历史身份保持未知。V1260、V1261 两次独立对照均核对该映像与文件背板。V1261 同步读取结束后仍有 17 项，单独启动测试线程时首次观察到第 18 项。旧计数器若扣除 64 次诊断枚举后另承担完整 19 项末次核验，则条件需求为 526 次。V1258 初版检查和 V1259 原路径比较均退出 1，修订版分别核对完整回证和同一文件标识。没有重跑现场批次。论文第十六版八处链接复核。正式 Native 启动 0 次余 1，两项正式回归待执行。 见 G2_V1264_PARTIAL_ACCEPTANCE_V1.json。


### V1272 — R47 文件关闭前额度修订及候选来源

原 R812 三例已写完后在发出关闭前触发计费异常，三件原文件由夹具另行关闭。R1266 在工作区修订，108 个输入中 104 例创建前拒绝，4 例写完关闭。16 个容量试件共写入 933,888 字节，两项最末少一次对照均在第 16 件创建前停止，50 件实体均复核。160 件来源同窗核验结束。按 154 条候选运行时清单和指定读取模型，准备读取请求估计为 67,060,559 字节。三份草案的执行和批准均关闭。论文第十七版七处链接通过。正式 Native 启动 0 次余 1，两套正式回归待执行。 见 G2_V1272_PARTIAL_ACCEPTANCE_V1.json。


### V1275 — R1266 真实策略拒绝和配对发布准备

V1273 只运行候选 PolicyValidator，未批准草案按原判据在 RESOURCE_LIMIT_NOT_APPROVED 停止。V1274 普通预检核对候选源码、父目录及目标空缺，已验证两个源身份，Core 与 Desktop 语法解析均通过。普通预检额度已用尽。此时现场发布和独立回读尚未开始，两项额度各为 1，需以实际意向及现场回证为准。正式 Native 启动 0 次余 1，两项正式回归待执行。 见 G2_V1275_PARTIAL_ACCEPTANCE_V1.json。


### V1282 — R56 成功回报前的完整映像校验与新工作区 W

V1277 保留旧装入关闭开关与初始判据，增加末次固定集合检查。V1278 共 33 个边界对照。V1279 五个测试进程累计关闭 128 件外层原件，四个正常角色完成 70 项次末次映像同物比对，额外映像负例拒绝。一个普通 W 完成 20 个变体、37 次故障、66 次回调，判定及 1,121 条事件与 V1219 一致。实测跟踪交付 6,618 次，异常与展开合计增加 480 次，原因未定。V1280 首次检查的清单变量被覆盖，离线修订后独立回读通过。未重复现场尝试。论文第十八版七条链接通过。三项正式运行均未启动，正式 Native 余 1。 见 G2_V1282_PARTIAL_ACCEPTANCE_V1.json。


### V1290 — P14 普通同窗保留及屏障容量

V1283 本地草案改用 P14 与当前 S 的摘要，保留未批准状态。V1284 四个普通助手各保留 4,197,170 字节源码对象，实测同窗 16,788,680 字节，四个原进程均退出 0。V1285 独立复核 22 份回证及 65 份源码。11 方示例配置分窗为 9,023,857 字节，共同保留为 26,467,897 字节。V1287 对应候选绑定器和 Manager 在 1,023 个二分测试中均拒绝拆窗，旧版在总量给足时接受 31 个。该差额是示例声明的计算反例。论文第十九版八处链接通过。正式 Native 启动 0 次余 1，R56 和原 28／54 正式均待执行。 见 G2_V1290_PARTIAL_ACCEPTANCE_V1.json。


### V1300 — 确认时点与原进程保管

第 64 次查询返回空后才送入的确认未被接收。V1295 编译对照与 V1296 工作区候选在 5,000 个整数输入上一致。V1297 普通原进程的默认等待在 60.0021399 秒超时，显式长窗在 62.9246938 秒返回成功。两原件均自然退出 0，超时原判保留。V1298 核查 12 份记录，V1299 按严格截止复核并保留初稿审计 WARN。正式 Native 启动 0 次余 1，R56 和原 28／54 正式均未执行。 见 G2_V1300_PARTIAL_ACCEPTANCE_V1.json。


### V1309 — R56 扩展计费与 Native 观察器文件预留

V1301 复核原 W 漏列的 43,204 字节。V1302 工作区候选保持正式入口关闭。V1303 通过 511 个模块数边界及 28 处首次失败和少额检查。V1304 单次普通组件实测 19 个模块，28 项请求全部读前计费，原进程退出 0，116 件原件关闭。V1306 两组各请求 262,144 字节，一组短写后留存 253,955。V1307 按接口宽度与 16,384 字节预扣回放，分项所有者表为 315,389 字节，联合保留条件数值为 3,369,066 字节。V1308 论文补充第二十一版 10 处链接通过。本次无批准，正式 Native 启动 0 次余 1，正式 R56 和原 28／54 均未执行。 见 G2_V1309_PARTIAL_ACCEPTANCE_V1.json。


### V1315 — 四层普通嵌套、共同 Job 与 ROOT 保管

V1311 采用 V1302 固定候选。四原进程均退出 0，八路 EOF 独立记录，134 件原件均释放。初始匹配 68 项，末次 70 项。同一 W 完成 14 模板、20 变体、37 次故障注入、66 次合成回调。V1312 复核 129 份文件，1,121 个事件与旧日志逐项相符。共同 Job 提交峰值 73,641,984 字节。V1313 按 8 份最小来源与标准输入摘要载体，ROOT 在消费前至少需要 104 个位置。仅为下界，未改正式批准值。论文补充第二十二版九处链接通过。正式 Native 启动 0 次余 1，两套正式回归仍未运行。 见 G2_V1315_PARTIAL_ACCEPTANCE_V1.json。


### V1323 — 封存字段、六路原始记录与授权进程尾段

原生产端的状态覆盖和两条缺失路径均由原消费者复现拒绝。V1317 修改生产端并重绑驱动与管理器，原验收器无需补写即接受六路模型。普通原始文件及轨迹共 569,344 字节，独立读回取得九次 EOF，SDK 最终在用句柄为零。54 项错误输入和 7 项保留字段覆盖均拒绝。V1320 条件尾段计费包含源句柄关闭，319 次时即使两份模型记录都已写出仍缺最后关闭。联合保留示例调整为 3,369,067 字节。论文第二十三版十处链接通过。未发布受保护文件，正式 Native 启动 0 次余 1，R56 和原 28／54 均未正式派发。 见 G2_V1323_PARTIAL_ACCEPTANCE_V1.json。


### V1327 — 两项发布的现场入口及交叉核对

V1324 对四件 Native 源码核对 196,097 字节及八件原件。普通预检已用完，未发起受保护写入。V1325 将其与 V1274 的两个 R47 源码组成一次现场操作，合计 374,327 字节。两个版本的 PowerShell 均完成解析和只读输入核验。20 个已有记录位置模拟均触发保护。V1326 在两套历史回证上核对了 22 个错配控制。提交前两个包均无现场记录，发布和独立回读各余一次。正式 Native 启动 0 次余 1，两套正式回归继续保持未运行。 见 G2_V1327_PARTIAL_ACCEPTANCE_V1.json。


### V1335 — 两项现场发布、同窗来源和原 28／54 计量

V1328 三个普通角色重现了清单未列加载器和辅助模块的问题。V1329 原检查函数在补齐显式来源后通过，按变体频次合成的样本缺口为 1,042 次。V1324 和 V1274 两项发布完成，六份源码共 374,327 字节。两个原发布进程及各自的独立回读均退出 0，原件、双流与 24 条日志已核对。两项发布和独立回读额度均为 0，禁止重发。V1332 同窗核对 327 件原件并全部关闭。V1333 已发布 R1266 原读取器观测 171 个打开位置、4,742 次成功和 49,159,022 字节请求。四阶段正式 Native 启动 0 次余 1，R56 与原 28／54 均未正式派发。 见 G2_V1335_PARTIAL_ACCEPTANCE_V1.json。


### V1341 — 已发布源码、来源清单与 R56 读取修订

V1336 的 5 个路径组件在原函数中有 10 次元数据调用。V1337 更新工作区两个路径检查函数与相关摘要，保留 V1302 旧版。V1338 两版在相同的 280 个读取位置、76 份原产物与固定路径样本上分别发出 8,162 和 4,981 次调用，各请求 8,057,371 字节。V1339 核对 181 件原件和 152 项边界对照，原双链接保留。正式路径深度情形推得已列项目 8,205 次，其他启动、监督、失败费用仍需覆盖。V1340 第二十四版 15 处引用已核验。正式 Native 启动 0 次余 1，正式 R56 与原 28／54 均未启动。 见 G2_V1341_PARTIAL_ACCEPTANCE_V1.json。


### V1350 — Native 必需预留与 P14 成功路径下界

V1342 已发布绑定器只计管理器和外层时已高出 237,569 字节。V1343 末端处理器的 84 个宽度样本覆盖 264 和 269 字节两类上界。V1344 本地候选保留旧模式与单件上限。V1345 至 V1346 验证 23 件普通文件、64 个首次短写位置及 29 个拒绝输入。新顺序预留在所列场景减少 524,019 字节。V1347 至 V1348 核对 P14 的四件不同输出至少 230,363 字节。按本轮不同生产方分别预留的口径，放宽后仍至少缺 9,449 字节。真实超限为 UNKNOWN。V1349 论文第二十五版十二处引用通过。未发布新代码，正式 Native 启动 0 次余 1，R56 和原 28／54 均待正式准入。 见 G2_V1350_PARTIAL_ACCEPTANCE_V1.json。


### V1361 — 来源拒绝、独立编码文件核验与监督器时钟费用

V1351 至 V1352 核对终态字段与两次封存。固定其余五组预留后加 P14 已证内容，忽略三组仍有 202,262 字节条件差额。V1353 保留 UNKNOWN_NO_RETRY，ROOT 和 H 均退出 2，双流均结束，131 件原件释放，L 和 W 未启动。V1354 两份摘要重建锁定 H 的 encodings.utf_16_le。V1355 离线读取进程退出 0，124 件原件释放。V1356 新增当前编码文件的未批准清单。V1357 核对 79 件来源的分组数据，未作正式扣减。V1358 至 V1359 核对 R1266 采样零等待反例与两次工作期限检查。V1360 第二十六版的 14 处引用已复核。正式 Native 0 次余 1，R56 与原 28／54 均未正式启动。 见 G2_V1361_PARTIAL_ACCEPTANCE_V1.json。


### V1370 — P14 逐跳请求、原始管道与末端同步失败

V1362 对管理器和 P14 采用独立写入预留时，固定 S 草案的 R6 条件差额为 48,490 字节。V1363 至 V1364 核对八文件和十四笔发送，35,088 组三元组的因果上界缩减 75,609 字节。V1365 至 V1366 普通数据进程退出 0，十九件原件均已关闭，截断保留 993 字节，分段额外请求 989 字节。V1367 至 V1368 两次预定同步错误各退出 1，实际 stderr 分别 299,326 和 563,822 字节，22 件原件释放。同步失败后的持久化均为 UNKNOWN。V1369 第二十七版 13 个链接已核验。正式 Native 0 次余 1，R56 和原 28／54 均未正式启动。 见 G2_V1370_PARTIAL_ACCEPTANCE_V1.json。


### V1385 — R56 分组归档、T01 首次来源拒绝和 ROOT 回读

V1371 至 V1372 四个普通读取器均退出 0，核验 308 个位置。V1373 入口因缺少 sys 在创建前退出，V1374 仅修正导入，九份文件留存，七项失败对照均拒绝。V1376 新组合测试的 W 在 T01 后首次遇到未列模块，四进程均退出 2，141 件原件释放，保持 UNKNOWN_NO_RETRY。V1377 三张模块表均与摘要一致。V1378 至 V1381 独立核对三项来源及冻结解释器，当前清单 92／96／105／105，未授权。V1382 至 V1383 实测 SDK 回读，换算 20 变体与两份汇总后条件差额为 71,828 字节。V1384 论文第二十八版 17 处引用已核验。正式 Native 启动 0 次余 1，R56、原 28／54 均未正式运行。 见 G2_V1385_PARTIAL_ACCEPTANCE_V1.json。


### V1395 — 同一 W 完整对照和独立产物读取

V1386 至 V1387 核对两份离线验证数据，九次读取请求减少 100,738 字节。V1388 七个有界控制文件通过，另有 70 项拒绝。V1389 至 V1390 当前普通树四个原进程退出 0，八路 EOF，145 件原件释放，W 完成 14 模板、20 变体、37 注入、66 回调及 1,121 个有序事件。V1391 至 V1392 在独立进程上核对真实 76 件产物，1,155 次 SDK 调用，175,783 字节。V1393 四个固定读取位置每角色单列，只计已接入清单时条件差额仍有 691,784 字节。V1394 第二十九版的 11 处引用已核对。正式 Native 启动 0 次余 1，R56 和原 28／54 仍未正式启动。 见 G2_V1395_PARTIAL_ACCEPTANCE_V1.json。


### V1403 — 固定位置和原句柄对照

V1396 至 V1397 新增分组内独立摘要计量与 60 个拒绝对照。V1398 至 V1399 三个普通资料读取器均退出 0，六路 EOF，129 件原件释放。每位置集合原额外请求 365,773 字节，另计分组时附加正文请求为零。V1400 至 V1401 直接 SDK 对照 67 件原件，124 件外层原件释放，七项内存反例拒绝。保留 ROOT 独立读取的情形仍有 1,042,872 字节条件差额。未作正式抵扣。V1402 第三十版八处引用已核验。正式 Native 0 次余 1，R56 和原 28／54 均未正式运行。 见 G2_V1403_PARTIAL_ACCEPTANCE_V1.json。


### V1415 — 原句柄等待与 T20 收尾

V1404 至 V1407 保存事前比较、工作区候选、32 组监督器模型和 21 个门限对照。V1408 至 V1409 普通进程实测，0.9412 毫秒请求对应 11.9093 毫秒观测间隔。V1410 条件估算单列分片。V1411 至 V1413 核验九份历史数据副本，T20 从回读到末次空 Job 查询恰为 282 次。两个现场普通批次均用尽。V1414 第三十一版 13 处引用已核对。部署仍为 R1266，正式 Native 0 次余 1，R56 和原 28／54 仍未正式运行。 见 G2_V1415_PARTIAL_ACCEPTANCE_V1.json。


### V1420 — 真实双流与同量分片

V1416、V1417 单个普通解释器中两路 24,576 字节原文均逐帧还原，连续交付 2 帧，分批交付 462 帧，失败收尾函数 2 帧。增加 4,140 次封装调用及 124,400 字节见证，批次余 0。V1418 修正离线门限计算，12,288 次及 655,360 字节为条件测算。V1419 第三十二版八处引用通过。正式额度和历史 UNKNOWN 原样保留。 见 G2_V1420_PARTIAL_ACCEPTANCE_V1.json。


### V1425 — P14 数值归因与管理器联合约束

V1421 复核两组各八件历史模型的 SHA-256，账本形状差 34,049 字节。V1422 选定 128,000 字节输入对和对应文件宽度，现管理器在 S、同伴及控制均免费时仍有 31,860 和 443,240 字节证明缺口。V1423 观察器与管理器窄化方案的较窄组仍差 252,077 字节。均属条件测算。V1424 第三十三版六处引用已核验。历史状态未改，正式 Native 0 次余 1，R56 和原 28／54 正式未运行。 见 G2_V1425_PARTIAL_ACCEPTANCE_V1.json。


### V1437 — R56 原件末端与 SDK 核验

67 件原件各确认两次 EOF。101 件单链接原件的描述符两次完整读取一致，22 件暂存源码仍欠保护资格。H 和 L 共补计 374,298 字节。三资料进程退出 0，原件保管至终态，组合解码器的跨接口内存对照通过。较小条件方案余 40,808 字节，ROOT 直接全文方案仍差 936,397 字节。V1436 第三十四版 11 处引用核验通过。正式 Native 0 次余 1，R56 及原 28／54 均未正式运行。 见 G2_V1437_PARTIAL_ACCEPTANCE_V1.json。


### V1443 — R56 统一数据窗口和末次回报

V1438 至 V1439 四个普通进程均退出 0，八路 EOF，128 件外层原件释放。ROOT 保留 72 件原件，139 次物理文件 EOF。V1440 校正配置和握手。V1441 保留原始双流，四件末次回报均逐字节还原，32 个错误对照拒绝。较小条件方案采用历史副本实长余 80,505 字节，按四个包上限则差 164,864 字节。V1442 论文第三十五版七处证据链接核验通过。正式 Native 0 次余 1，R56 和原 28／54 正式运行均未启动。 见 G2_V1443_PARTIAL_ACCEPTANCE_V1.json。
