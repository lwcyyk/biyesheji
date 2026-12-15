# R62 的 SHA-256、parser 与外部 PE 同分支合账

已在同一 W 晚来源拒绝账中核定第二项具体来源差额。SHA 后端和固定宽度 parser 的已列文件集合不交叠，合账无需重复扣费。沿用小型 E4／E7 认证子集时，给定最大 S、C 终端尾部和指定存档预留之后仍有条件余量。若 25 个已观察的外部 PE 均需独立完整认证，两个布局仍超 32 MiB。后者的排除还可以在给其它所有模块读、旧 Claim 和终端读取零之后证明。没有正式引擎变更、签发或真实角色运行。 [旧统一故障账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md) · [上轮 parser 差额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_SOURCE_SAME_READ_REUSE_FRONTIER.md)

## 1. 摘要语义及真实来源

只读查冻结 R62 的 AST。`hashlib` 的六个属性使用均为 `sha256(raw_bytes).hexdigest()`，在 **159、214、217、228、262、343** 行。覆盖原 pin、Approval 与 Policy 摘要、实现授权、运行元数据和 R61 事件。未见流式 SHA 调用、其它算法、同一后端的状态接口或 `usedforsecurity` 参数。对已获实际的原字节保持相同 SHA-256 十六进制结果即可保持这些判断。实际路径仍需完整通过读前授权、正量读回、关闭和后一 stat。 [原六处检查入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:154) · [原 Approval 读取及 pin](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:208)

本轮用确切 C 盘 CPython 3.12.14，解释器 SHA-256 `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869`，在一个普通只读比较进程分别调用当前 `hashlib.sha256` 和标准内置 `_sha2.sha256`。实测前者来自 `_hashlib`，后者的来源为 `built-in` 且无 `__file__`。两者对 12 个输入逐字给出相同的 64 个小写十六进制字符，包括空、`abc`、55/56 及 63/64/65 字节边界、既有 72,802 字节冻结源码和 128,000 字节合成正文。`abc` 同时与标准已知值核对。没有导入冻结目标模块或构造实际 Policy/Approval。此试验在同一普通进程同时调用两个后端，只验证使用的摘要接口。实际部署中消除 `_hashlib` 的效果仍来自独立历史条件样本。 [既有 C fallback 原观测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SHA2_CURRENT_ORIGIN_CENSUS.json)

实际历史 C 对照在一次性诊断中模拟 `_hashlib` 不可用，观测相对于原路径少 `_hashlib.pyd`、`libcrypto-3-x64.dll`、`crypt32.dll`，分别为 **70,448、8,003,376、1,583,032 字节**。这三项与 parser 相关的 6 模块／4 缓存不重叠。旧分支表的共同来源 B 只含 `_hashlib.pyd`，未把两个其它 PE 重复放入 B。E4／E7 的固定一次核验均含 `libcrypto-3-x64.dll`，均未计 `crypt32.dll`。故在这份旧表中，哪怕能消掉完整三对象，`crypt32.dll` 的 1,583,032 也无可再次扣除的费用。两份历史诊断分别核了所测文件的物理标识和大小。新布局的完整装载路径仍须以两项调整同时施加的实际证据核验。 [原对照的额外 PE 与模块关系](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_SHA2_DEPENDENCY_AND_R2_BOUNDS.json) · [实际 parser 子组](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_SOURCE_SAME_READ_REUSE_FRONTIER.md)

## 2. 具名的两项独立扣减

前缀沿用 W 在最后一项 `_ctypes.pyd` 拒绝，P/H/L 已完整读，H/L 已读 Claim。W 在 `_ctypes.pyd` 末项这笔正文已经扣除，`_hashlib.pyd` 为另一个此前已到达的对象，四角色正文仍可对比。冻结清单 `files` 三键的两组紧凑 JSON 下界分别为 `25,251` 和 `13,623`。删去 parser 组后再删唯一 `_hashlib.pyd` 条目，两个布局每角色均省 **207 字节**清单正文。在大小、绝对路径、阶段均相同的条件账下，只把已列任务费用作为扣减：

- SHA 缩减差额为 `4×(70,448+207)+8,003,376 = 8,285,996` 字节。
- parser 独立差额保持前轮 **1,801,440** 字节的有缓存形状，或 **1,381,372** 的无缓存形状。
- 上述抵扣必须由实际 C 运行、来源认证，及新清单里实际不存在相应条目共同支持。源码 SHA 改变时仍需正式派生版本及作用域批准。通过旧 `origin.files` 检查的失败边界仍须按真实结果核，不能以该诊断证明任一真实晚读已经成功。

同案保留 (S=128000)，给已列的 C 错误终端八帧取行预留 319,387，给既定原件存档调度预留 400,384。其它未定开销和 Claim 上下文 C 暂取零，计算最有利的具名规划。`E` 继续使用旧小型组时，去除 `libcrypto` 后为 **12,673,328** 与 **16,826,456** 字节。 [原分支输入和尾部公式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md) · [两份旧 C 样本的正文认证对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_R2_SAME_RUN_LOWER_BOUND.json)

| 同形态 R2 条件规划，32 MiB 约束 | 原缓存＋E4 | 无缓存对照＋E7 |
|---|---:|---:|
| 两项扣减后，小型 E 仍需完整一次 | 26,264,583 | 25,610,795 |
| 小型 E 之外的未列费用条件余量 | **7,289,849** | **7,943,637** |
| 含原已经列的 E 在内，可承担 E 的最乐观上限 | **19,963,177** | **24,770,093** |

表中余量尚须支付实际完整授权材料、外层来源、文件操作、控制读、实际错误和进程/管道终结。它不能作为正式已适配的总上界。当前用户目标还要求覆盖完整地址、真实读前和后置复核、故障输出及 R3–R8，这些前提并未因摘要等价而成立。 [R59 八维原授权要求](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json)

## 3. 选完整观察组时仍存在硬缺口

历史 `_sha2` 普通诊断有 30 个映像，去除已归入固定项的解释器及四个已计普通来源的 `.pyd`，剩 **25 个**独立外部文件，均有不同 `(dev,ino)`，共 **32,319,752 字节**。本轮重新按实物集合去重并核 25 项与还保留的 `origin.files` 不交叠。如果真实部署仍需要核同一个 25 项组，则替换上节的 E 取这份实际源量。若某些对象在两项调整同时施加时确实不再使用，须以新运行时的真实装载与来源证据重建 E。 [实际 fallback 全量尺寸和条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_SHA2_DEPENDENCY_AND_R2_BOUNDS.json)

| 25 项外部 PE 都需独立完整一次 | 原缓存布局 | 无缓存对照 |
|---|---:|---:|
| 用上述 E 替换旧缩小子集后的规划量 | 45,911,007 | 41,104,091 |
| 超 32 MiB | **12,356,575** | **7,549,659** |

在更乐观的真实下界中，可把全部共同文件和证书、H/L 的 Claim、已列 CRT 及存档请求都给零，保留冻结角色的固定实际读取 845,052 和四份 Policy/Approval 在最大 S 的 `4S=512000`。仅 **32,319,752+845,052+512,000=33,676,804**，仍超 **122,372** 字节。如果只覆盖原最小 S，且给尚需认证的共同物理清单都一次完整共享，保留冻结 H/L 的 Claim 读，尽量省去所有额外尾部，剩余普通源正文仍有 **2,760,672** 或 **1,569,655**。代入同一 E 和 `8S`，分别至少超 **2,397,108** 或 **1,206,091**。这些原文字节下界只适用于所列实物全量读；在同一角色或多角色改变已经明确的授权独立读，还得另审语义。 [原故障的阶段读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:182) · [原晚来源分支 R2 表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md)

若保持 E4／E7 经 SHA 去除后的固定三个或六个对象，只在剩余的外部集合做独立减费，则在最大 S、终端和归档都留足的上述规划至少需分别证明 **6** 或 **3** 个额外物理对象的完整读取义务确实消失。给原缓存的最大五项总计才 **11,428,696**，比 12,356,575 少。给无缓存的最大两项总计才 **5,896,048**，比 7,549,659 少。这是最有利的必要个数，未把 `combase.dll`、`user32.dll`、`ole32.dll` 等体积较大对象登记成已授权省读。那些对象仍需核实际装载来源、信任边界与故障阶段，或以可计费的相同效果替代。 [旧 C 盘物理 PE 对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SHA2_CURRENT_ORIGIN_CENSUS.json)

给可替代 Native 入口一个更具体的有利假设。即使 `ole32.dll`、`OLEAUT32.dll`、`combase.dll`、`libffi-8.dll` 的外部完整读义务均实际消失，按封存的 25 项实物也只省 **6,572,632 字节**，无缓存规划仍差 **977,027**，缓存规划仍差 **5,783,943**。该对照只减外部四项。若新入口还改变共同清单中实际的 `_ctypes.pyd` 或其它文件，尤其改变 W 末项的真实失败对象，须对已批准测试的语义重做对应。不能用后段 P/H/L 无须某模块代替 W 在原最后一项处应有的实际检查。 [此前 Native 的 OLE 依赖](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_DIRECT_D_PE_PATH_AND_CTYPES_READ_BOUND.json) · [四个对象的固定旧映射](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SHA2_CURRENT_ORIGIN_CENSUS.json)

## 4. 裁决和下一项

`PARSER_AND_SHA2_CREDITS_DISJOINT_FULL_OBSERVED_PE_SCOPE_STILL_EXCLUDED`。小型组场景仅形成容量候选。决定性条件是在保留原晚拒绝、授权阶段及全部四角色协议的前提下，证明实际独立完整 PE 收费落入所列允许量，或正式批准等价的来源调整。下一项核实际还有哪些大外部对象只能随现有 Native 依赖存在，是否已有同等功能、同故障验收而加载范围可独立验证的成熟实现，再回到完整 G4 来源闭合及 R1–R8 申请。V1 角色审签仍待真实答复，真实恢复、Job 和回归尚未运行。 [当前角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md) · [当前独立尾部与资源](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_HL_CONTROL_CLOSE_AND_EXTERNAL_TERMINAL_SCOPE.md)
