# G4 物理 ZIP 归档与成员来源合同

## 当前裁决和边界

保持 R62 精确路径规则时，归档成员的绝对虚拟路径无法通过原 `pinned` 和 `verify_module_origins` 的组合。把 ZIP 纳入试验需要显式审定来源关系、真实读取阶段和失败语义。以下纸面合同保留正式原件的读取门和晚时点对物理归档的真实全文读取。原逐文件 I/O 轨迹与归档轨迹有差异。完整 R62 等价、来源、R1–R8 预算和四角色真实载入尚待证明。工程源码、解释器、准入文件和审批包均保持原字节。 [原路径冲突实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_ZIPIMPORT_ORIGIN_PATH_RESULT.json) · [冻结来源检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:154)

## 归档与成员的两类身份

| 层次 | 最小核验材料 | 可判定结果 |
|---|---|---|
| 物理归档 | 实际规范路径、卷、File ID、流身份和长度。受信来源放行时的整档 SHA、实际返回及关闭结果。描述打开者的实际 Win32 令牌、阶段及保护区间。 | 一笔晚读只核定该角色实际打开和返回的那一版归档。新鲜打开、容量、短读、EOF、关闭与拒绝都以当次结果计。 |
| 成员名与表 | 绑定模块名、包标志、规范成员名、同一目录表版本、字节范围、编码法、压缩与解码长度、解码原文摘要。具名 ZIP 只含固定的 46 项，纸面验收要求每个模块到允许的目录成员唯一。 | 目录记录与局部头描述同一范围。重名、路径歧义、非预期数据或越界即拒绝。成员标签只能通过既批准的物理归档解释。 |
| 实际生产关系 | 对 P、H_s、L_s、W_s 分别登记 Attempt、PID、出生时刻、父授权缘、实际二进制和角色令牌。区分目录表、`get_filename` 路径计算、实际代码供给和后续回读。 | 绑定实际打开的物理对象、版本、解码结果及真正供给编译或执行的原文。只看 `__file__`、缓存目录表或晚读整档 SHA 无法建立此关系。 |
| 来源与原件授权 | 早期来源计划只覆盖独立获准的运行时归档及其护持责任。Policy 与 Approval 内容保持原读取方、阶段、准入和不可提前读取责任。 | 四角色实际经过原件阶段门后，各自真实打开并全文核验物理归档，保留原输入证据和失败前缀。早期来源回证不会替代后来实际 I/O，也不能授予原件访问。 |

标准 `zipimport` 把目录表按路径缓存。实际成员数据由 `_get_data` 每次按该路径重新 `open_code` 后取得。目录表和两次成员加载、预初始化证明及晚时点全文读使用同一归档字符串时，仍可能覆盖两个文件版本。可在纸面上取同名、同成员长度和目录布局的两个不同正文版本。仅给晚时点整档 SHA 与模块名无法区分前面取的是哪个版本。即使早晚都得到同一 SHA，中间真实读取仍须由实际句柄与版本保护覆盖。要使这条绑定成立，需要每次取得的物理流与受保护版本相同，且保护连续、路径不可被重定向、实际解码满足同一已批准成员表。目录表的存在和 CRC 字段只作格式信息。它们无法替代对实际原文和使用点的认证。 [旧实测句柄与实际编译输入原则](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_RECEIPT_BINDING_AND_COMPILER_PATHS.json) · [本机 zipimport 数据读取](C:/Users/a1887/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/Lib/zipimport.py:521)

旧 R62 能逐文件观察拒绝。共享归档把物理故障域合并，因此原独立文件的访问失败和顺序需要逐条映射，无法凭账面节省推定等价。在本候选布局内，前置保护期间的失败应单独记录。真实晚时点保留对整个对应归档的普通打开、读、EOF、摘要和关闭，包括与早期保护无关的真实 I/O 失败。上个实验已证明同一版本的早读和晚读可能取得不同结果。归档门需要新的来源授权决定和清晰的故障观察合同。本文未生成审批事件。 [现时真实 I/O 义务](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_LATE_READ_COVERAGE_AND_SOURCE_LAYOUT.md)

## 真实标准导入和 46 项请求计费

准备目录的同一 D 解释器以普通启动分别成功导入持有者新建的 ZIP_STORED 与 ZIP_DEFLATED 合成模块。两次普通导入均观察到三次归档打开和两次编译，其中一次打开读取目录表，另外两次由规范路径计算和实际代码加载触发。本机 `zlib` 已内置，实测运行库为 1.3.2。默认 `open_code` 返回 BufferedReader。一次 30 字节逻辑读实际推进底层 FileIO **8,192 字节**。因此只数压缩后有效负载会漏计重新打开后的缓冲读。 [单模块原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_ZIPIMPORT_OPEN_AND_DEFLATE_COMPONENT.json)

46 项具名普通源码共 **1,166,772 字节**。按上轮四角色各承担一份实际编译来源和一份逐项正文 pin，原账可替换正文为 **9,334,176 字节**。具名双 OLE 账在其它条件相同且补固定四读后缺 **3,653,760 字节**，因此归档替代项总共至多 **5,680,416 字节**。这是研究下界比较的剩余额度，正式资源额度仍待批。 [前一组独立读账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_DIRECT_D_PE_PATH_AND_CTYPES_READ_BOUND.json) · [含固定四读的验收账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md)

对具名 46 项公开库源码只生成两个临时数据归档，调用标准 `zipimport` 的 `get_filename` 与 `get_code`，未执行这些归档模块。在实际普通打开得到的 FileIO 上计数。缓冲回放重建同一实测的 8,192 字节 BufferedReader，非缓冲回放则只使用实际裸流。两者各是一个角色、93 次归档打开的正常编译读取观测。第一个缓冲诊断误用了 `_io.RawIOBase`。保留该失败日志，改用公开 `io.RawIOBase` 后取得结果。归档和临时目录均已回收。 [初次诊断失败](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ZIP_46_MEMBER_BODY_AND_BUFFER_COST.json) · [缓冲请求回放](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ZIP_46_MEMBER_BODY_AND_BUFFER_COST_REPLAY.json) · [非缓冲请求回放](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ZIP_46_MEMBER_BODY_AND_UNBUFFERED_REPLAY.json)

设物理归档大小为 (A)，每角色回放请求为 (N)。四角色资格比较用 (4N+c(A+1))。(c=4) 保留四个晚时点全文读取，取一个哨兵。(c=5) 另计供四角色共用的一次前置全文验证，仍需要可证明的版本连续权源。(c=8) 为四角色各自前置全文验证，后来各自再读。表的余量为 5,680,416 减列明请求，仍未计全部额外费用。

| 布局与流 | 归档 (A) | 每角色 (N) | 四次全文后余量 | 五次全文后余量 | 八次全文后余量 |
|---|---:|---:|---:|---:|---:|
| Deflate 9、默认缓冲回放 | 292,764 | 1,040,384 | 347,820 | 55,055 | -823,240 |
| 三个编码成员储存、其余 Deflate 9、默认缓冲回放 | 309,764 | 1,056,768 | 214,284 | -95,481 | -1,024,776 |
| Deflate 9、非缓冲回放 | 292,764 | 581,693 | 2,182,584 | 1,889,819 | 1,011,524 |
| 三个编码成员储存、其余 Deflate 9、非缓冲回放 | 309,764 | 615,693 | 1,978,584 | 1,668,819 | 739,524 |

极乐观的全储存布局仅四次全文核验与最少八份成员压缩域正文就需 **14,019,984 字节**，超 5,680,416 至少 **8,339,568 字节**。全 Deflate 默认缓冲即使只增一次全文验证，仍仅余 55,055。若继续单付 D 盘实际使用的 `vcruntime140.dll` 一次全文验证 124,544，则至少欠 **69,489 字节**。该 DLL 与早期 System32 同摘要对象的 File ID 不同。两项开销采用的独立正文语义需保持一致。 [物理对象对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_DIRECT_D_PE_PATH_AND_CTYPES_READ_BOUND.json)

非缓冲的全 Deflate 回放中，(N=581693) 等于两次成员读取 (2(30×46+288084)) 加上目录的 2,765 字节请求。该流每角色记录 **324 次**原始读取请求，包括零宽请求，另有真实开、关、元数据和定位开销。接受四次独立前置、四次晚时点全文读后，余 1,011,524 字节。若再计当前所列独立 `vcruntime140.dll` 与 `libffi-8.dll` 两份正文，共 168,368 字节，则尚余 **843,156 字节**。缓存预读、证书序列化、额外映像、外层监督、控制通道、错误取证与正式 R3/R5/R8 均须继续计。非缓冲结果提供一个具名正返回账，尚无完整上界，也暂无真实四角色运行。 [非缓冲逐次请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ZIP_46_MEMBER_BODY_AND_UNBUFFERED_REPLAY.json)

### 八次核验时至少三个角色需实际选择非缓冲读取

全 Deflate 回放中，单个角色从非缓冲变为默认缓冲就多出 **458,691 字节**。在上述 843,156 字节余量内，至多允许一个角色采用默认缓冲。两个角色已超 **74,226 字节**，其余开销尚未加。只给 P 配置非缓冲，三个子角色照常使用，至少超 **532,917 字节**。这是对该具名路径的必要角色数，正式源闭包不同则重新计费。

现有普通探针在自身进程预初始化前登记 `PyFile_SetOpenCodeHook`，随后观察实际文件柄。P 里的回调只在 P 本进程生效，冻结 `spawn` 使用明确的 Python 应用程序和独立参数启动三个 Windows 进程。仅改变外层观察器或 P 不会让三个新解释器沿用已安装的回调。改用嵌入式映像仍须核定冻结的 `admit` 路径和散列、`Native.identity` 的原生实际映像、三个 `CreateProcessW` 应用程序参数、父子身份和真正限定的环境。旧普通 C 启动器的存在不能完成这四条角色边的证书。 [预初始化实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PYTHON_CODE_HANDLES.json) · [身份核定](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:609) · [三个子进程启动](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803)

## 下一项决定性工作

保持四个晚时点完整读。先静态核定已有 CPython 原生 `open_code` 前置接口能否在四角色的真实启动边上合法采用具名非缓冲流，同时闭合每次流与同一物理归档保护期的绑定。以 843,156 字节为所列布局的剩余额度，再核首次解释器载入到最后消费的证书、句柄、原生读错误和终止开销。若接口只在另一个嵌入式映像可设，须同时核真实解释器 ID、对子角色的 spawn 传播及正式准入契约。当前工作只有纸面规格与普通诊断。正式 Policy、Approval、CC02、目标 Job、业务回归全未执行。 [已有 pre-init 接口证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PYTHON_CODE_HANDLES.json)
