# R62 晚来源失败下的同读计费和复用门槛

**同一角色内合并加载和 `pinned` 的正文读取，仍无法补上上一轮已经证明的 R2 缺口。** 该下界本来只给每个角色、每份共同清单对象计一次正文。外部 PE 同样已按每个独立对象一次。要降低这个下界，须对已计的跨角色正文读取得合法的同读等价，或证明实际完整来源使用了不同的合格对象集。此轮核了实际源对象和已封存尺寸，并用冻结读取函数复核相同正文与不同源拒绝的情形。 [上一轮同一晚来源分支的下界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md)

## 1. 同一次真实读取能承担哪些费用

在冻结 R62，已通过合格 `pinned` 的四角色完整正文都进入上一轮下界。W 在 `_ctypes.pyd` 末项前拒绝的优惠已经把 W 的这一次正文删除。其余角色仍各有一次该文件验证。真实的编译、import 启动和底层物理缓存行为没有作为额外正文计入该下界。选择成熟 CPython verified-open，把同一角色编译所需的真实 bytes 和其 pin 检查合成同一次有效读，可以少付原实际部署中可能独立发生的第二笔。合并后，这个角色的正文仍至少付一次。所以同角色合并不能再对已计下界减去一次相同文件，不能用该抵扣消除无缓存具名的 6,024 字节缺口。外部选定 PE 各一次的费用也不能以四角色同加载又减一遍。 [冻结源的实际读循环](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:237) · [已实证的一份同读至编译](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_CPYTHON_VERIFIED_SOURCE_READ.json) · [独立 PE 生效资格](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PE_BODY_REUSE_CONTRACT_AND_GUARD.json)

本轮只读复核了两个真实 `argparse.py`。分别在各自同一句柄请求 101,156 字节，实收 101,155，SHA-256 均为 `7cc582dcb3b76e2c957f78a3f74e9809d6c311d6aab7bcaa2c9954d0cbff5f30`。冻结 C 盘源的卷为 `5eecea8decea5eb1`、File ID 为 `fcc42200000004000000000000000000`。准备版 D 盘源的卷为 `ea66413a66410931`、File ID 为 `19441b00000002000000000000000000`。此前准备版读回可核内容一致，但不能直接充当当前 C 盘实际角色对这个物理对象的晚来源读证。此处两次正文读取用于研究取证，未计入任何正式尝试。 [既有准备版本与读取原件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_PRE_WRITER_V1/runtime/Lib/argparse.py) · [旧 C 盘实际物理来源清点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SAME_RUN_ORIGIN_CENSUS.json)

跨角色若使用同一受信版本和一个持有者的实际读取，一次采集须同时满足原来各角色独立验证的适用范围。验证项目包括对象与实际加载路径、将来读前的连续防更改证据、实际等价的授权、读完整性及关闭结果、那个角色与实际时点。采集之前或之后缺少某个事实时，按真实需要继续出现并付费，或者在真实授权的源码层和测试合同中明确如何验证同样拒绝。给 W 的原末项尤其保留真实拒绝触发；该一次读在本分支本来就已保守扣去。不存在可供自动消费的正式共享授权。 [已核晚读失败同物条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_LATE_READ_COVERAGE_AND_SOURCE_LAYOUT.md) · [既有证书与实际来源门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:154)

## 2. 相同正文不固定读取生命周期

独立提取冻结 R62 的 `io`、`read_input` 和 `pinned` 等原函数。基线 SHA-256 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73`。四组均用同一个内存流返回 **19 字节**，SHA-256 均为 `31cd252835873bbbb48d7daa5af02131349e4b150ffcd2db4c0874d3e8f951e9`，初始元数据和 ReadFile 等价请求均一致，为 **20 字节**。只令读取后 `close`、后一 `stat` 或元数据比较发生条件变化。未导入项目驱动、运行实际政策读取、调用 Win32 或写真实文件。 [原读取、关闭、累计字节和后一 stat](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130)

| 内存条件 | 原函数结果 | 冻结 `INPUT["bytes"]` 结果 |
|---|---|---:|
| 关闭和复核均成功且元数据相同 | `pinned` 通过。 | 19 |
| 后一 stat 表示修改时间变化，其余不变 | `SOURCE_IDENTITY_UNKNOWN`。 | 19 |
| 后一 stat 抛出替身 `OSError` | 原 stat 错误传出。 | 19 |
| close 抛出替身 `OSError` | 原 close 错误传出，后一 stat 未下发。 | 0 |

这一组对照不依赖晚读的某一具体 Windows 错误实际发生。它指出同正文、同 SHA、同初始身份无法模拟末端三个检查。关闭失败时 `INPUT` 仍为零，即使实际读已经发出并交回内容。新的统一 R2 账须保留全额请求及实际返回，失败状态按原审核，不用当前内部计数替代外部读事实。若实际对象与保护期排除了某类事件，须有该案的真实权源和证据。只采用早读或由编译钩子确认全部正文，无法独立替代现有晚阶段权限、关闭及后置身份检查。 [已有原缓冲请求与返回差异](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_R2_REQUEST_AND_RETURN_ACCOUNTING.json) · [实际字节范围保护与失败边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SHARED_SOURCE_BYTE_RANGE.json)

默认 C 诊断取行的条件子项仍独立。旧具名 W 的八条栈帧，若 CPython 终端实际各从零点普通 `io.open` 读取到已锁 LF 源码行，共至少 **319,387 字节**正文。普通编译钩子没有给这个时间上的真实终端取行提供同一次读和相同错误语义。以下把这部分按其原有条件计，已有内存源码不能充当已发生的终端读取。 [W 八帧前缀的复核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md) · [C 终端的实际普通回读对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DEFAULT_C_LATE_RECEIPT_TERMINAL_AND_R2.json)

## 3. 可假设跨角色共享时，需动多少个物理源

读取封存 C 源 census。实际具名模型共 66 个源码／模块对象 **1,984,226** 字节，另 50 个缓存对象 **1,295,118** 字节。合并后 116 份按记录 `(dev,ino)` 皆不同。对每个独立物理对象 `i`，正文 `b_i`，原账里四份实际读取均到达时，最有利的跨角色只读一次最多省 `3b_i`。选定的 W 末项 `_ctypes.pyd` 在本故障前三角色读三次，因此最多省 `2b_i`。若允许选任意 t 个对象，最大节省就是前 t 个下降排列的节省额之和；任一较小额替换成遗漏较大额只会增大上界。达到所需差额的最小 t 是必要条件。该计算先给域内全部对象都能合法共享，实际同时持有和晚读错误仍未核。 [C 盘 116 实物统计](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SAME_RUN_ORIGIN_CENSUS.json) · [旧 E4/E7 的独立开销](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_R2_SAME_RUN_LOWER_BOUND.json)

下表沿用完全相同的 W 末项前缀、已计原件和一次 PE 组。后两项均为最大 CC01 对 `S=128,000`。尾部 319,387 采用上节前提。`+存档` 表示还要为指定合规保管调度全额规划 `3S+4M=400,384` 字节，这部分是要求保留的预留。四角色晚读、未列批准、启动、错误和继续多读的实际费用另计。 [前一统一账与留额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md)

| 具名布局 | 最低 S、先不计额外尾部 | 最低 S 加 C 尾部 | 最大 S 加 C 尾部 | 最大 S、尾部和存档预留 |
|---|---:|---:|---:|---:|
| 116 项原缓存 C | 至少 3 项 | 至少 5 项 | **至少 8 项** | **至少 10 项** |
| 66 项无缓存对照 | 至少 1 项 | 至少 1 项 | **至少 4 项** | **至少 6 项** |

最大 S 加尾部的两个最小值具体为：原缓存 C 最多允许前七项省 **2,189,764**，还差 **207,439** 字节，前八项的乐观上界为 **2,434,384**，仅余 **37,181**。无缓存对照中前三项最多省 **1,074,825**，还差 **248,522**，前四项上界 **1,341,066**，仅余 **17,719**。这些余额仍未支付外层和新的证明。如果只允许影响 `.py`、`.pyc` 的候选，不给 `.pyd` 的任何跨角色节省，最大 S 加尾部的最低个数升至原缓存 **10**、无缓存 **6**。加完整存档预留时分别为 **12** 与 **8**。文件扩展名筛选仅用于上界，没有认定这些源码在每个合法角色的同样阶段由同读接口实际取得。若每个物理源都由一个独立的持续守护句柄维持且区间重叠，该最低个数还进入相应 R3 切面；其它守护方式须出自己的确切证据。 [旧按实际时段守护及持有结构](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_SOURCE_GUARD_AND_REREAD_BUDGET.json)

## 4. 明确的依赖缩减对照

对两个额度较高的候选 `_lzma.pyd`、`_bz2.pyd`，原 C census 记录它们在 parser 首次出现，此前 runtime 阶段未见。原 `verify_module_origins` 对实际模块的绝对 `__file__` 仍要求路径位于 `origin.files`，因此仅把它们移动到一次外侧 PE 认证项，仍保留原模块加载时会在原 gate 拒绝。必须证明正式运行确实不再需要这些独立 `.pyd`，或实际接线支持经过批准的等效来源表示。 [原绝对路径验证](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:163) · [C 盘分阶段观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SAME_RUN_ORIGIN_CENSUS.json)

现有标准固定宽度 formatter 只在已冻结的 D 盘早拒绝申请中给过静态推导。当前两个实际 `argparse.py` 的内容一致。C 盘观测在 parser 阶段首次出现的这组依赖含 `shutil.py`、`_compression.py`、`bz2.py`、`lzma.py`、`_bz2.pyd`、`_lzma.pyd`，共 **344,123** 字节。已有缓存的四个 `.pyc` 再加 **104,101**，总 **448,224**。若真实 C 运行证书能证明这些对象全部不再作为实际来源，并保留既有批准门、适用的所有错误及固定输出契约，可按 6/10 项实际缩减分别重编译相应证书。此条件不是来源已经消失的运行证据。固定版本与使用位置变化仍须真实审批。 [早拒绝的宽度分析](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md) · [旧实现实际 parser 依赖](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_REDUCED_PACKAGE_PARSER_AND_SOURCE_BUDGET.json)

按原冻结 JSON `files` 三键及绝对 C 路径复算，其完整小计为 25,251／13,623，与旧下界一致。给 10 项或 6 项全部删除，单角色另扣 `files` 正文 2,136 或 1,220 字节。由于这些均不是本具名 W 已扣的末项，四角色的最大具体扣减为有缓存 **1,801,440**、无缓存 **1,381,372**。采用满 S 和 C 终端尾部，原缓存布局仍差 **595,763**；无缓存对照在其它费用取零时仅有 **58,025** 的下界差额空间。将 400,384 存档预留加入后，仍分别差 **996,147** 和 **342,359**。这给出单凭 formatter 依赖组变化在具名模型下的精确范围。没有运行新的解释器导入前缀或改写真实来源证书。 [原统一 R2 下界及存档留额](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md)

## 5. 裁决

`SAME_ROLE_OPEN_CODE_REUSE_CANNOT_REDUCE_PINNED_BODY_FLOOR`。已通过实际物理对象取证、冻结源码内存投影和封存 116/66 项尺寸复算。当前还没有能合法减少旧下界且保留原晚拒绝的闭合来源证书。已选定 parser 六来源对象为可核的缩减候选，并量出其不能独自覆盖的分项。下一项以实际 C 候选的同物、已验运行时表和晚拒绝形状为准，核另一项可独立保留授权语义的来源节省，再与这组去重差额合账。角色审签仍待答复，工程源码未改，正式恢复、Job 和回归均未运行。 [V1 角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
