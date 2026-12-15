# CC02 后继候选：追加一次尝试及保留原件的文件额度申请

决定项：CC02_ATTEMPT2_RUN_AND_R4_FILES_11

状态：UNDECIDED。当前剩余正式额度 0；执行授权 false；文件上限仍为已批准的 10。研究者此前对源码、保护发布和运行的综合授权继续有效。本申请只请求两项当前确需研究者决定的合同变更。

一、独立追加 1 次完整 ObserverBefore → Writer → Recovery → ObserverAfter 尝试，将累计正式尝试上限从 1 改为 2。历史失败的一次仍为已消耗；新额度不回填旧尝试。新尝试失败、超时、部分完成或 UNKNOWN 均消耗这一次；自动重跑 0。

二、R4 具名共存实物文件峰值上限从 10 改为 11，以原位保留失败 Master 和父回证。四个业务角色并存上限仍为 4，预先打开的管理员控制台按既有规则单列基础设施，其新增 I/O 和数据缓冲计入统一账。

## 已完成且可复核的修复

原 C++ Worker 在冻结 PATH 下有未资格化的 libwinpthread-1.dll 导入，本次真实退出为 0xC0000135。后继 V18 主映像采用静态链接，非系统直接导入 0；14 个系统/API-set DLL 的 133 个实际导入符号已在当前 OS 使用 SYSTEM32/API-set 查找规则解析。此证据只证明当前 OS 导入接口，候选主入口及四阶段仍为 NOT_RUN。

接收器头采用版本 10，在既有保留偏移 156 登记已核 Worker PID，容量仍为 984 字节，新增 I/O 0。两个实际 witness 的内存验证均拒绝版本 9、零及负 PID，接纳版本 10 的合法 PID。

Native V33、已发布 Probe V17、账户和现有 DACL 原样复用。新的 Master、父回证和派发包使用独立名称，旧 V31 和原失败文件保持原字节原位。候选源码编译、输入 Pin 与纯校验通过，候选入口调用 0。

## 实际冻结候选

| 文件 | 字节 | SHA-256 |
|---|---:|---|
| CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_CANDIDATE_V32.dll | 180224 | 0141500967ef516002e0777910ed8c086b1f4ec3ab9f128f8f26d68a1e566ca5 |
| CC02_FOUR_PHASE_SUPERVISOR_STATIC_PTHREAD_A2_V1.dll | 124928 | e2eda3698e48f910334c3811f6a51a8a0a7e992810d4f3f0db0db65d97e4e05c |
| CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V18.exe | 730856 | b049c64e47344e5fc20c3d01dd48c71a8310ea4595cebdaefbddc56c3ad6cec2 |
| CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V18.dll | 38912 | d5534dba3558809d8dc961ae8694b03e0a11844f9c7e101c8552fb61adddbf62 |
| CC02_SYNTHETIC_SLOT_RUNNER_V40.ps1 | 24459 | a8a5374fdc5eb81491e9c1686299d5bc2006388cdb3100cd33034a5bdcfe24a8 |
| CC02_FOUR_PHASE_ADMIN_OBSERVER_V8.dll | 26624 | f5a86baff691667d5ff1f2104e8f2042dff40fd831157f512be03d14a41e2cf2 |
| CC02_FOUR_PHASE_ADMIN_OBSERVER_LOADER_V7.ps1 | 2127 | eded0794f38587019f7ca474f5fcdea32fb0452362f241776148dbf56d7973b2 |

主来源清单为 CC02_FOUR_PHASE_POST_FAILURE_HOST_CHAIN_BUILD_V2.json；静态验收为 CC02_FOUR_PHASE_POST_FAILURE_STATIC_ACCEPTANCE_V1.json。全部派生生产产物已有实际摘要。批准事件和正式 V2 派发包依赖真实决定，当前不生成，其摘要保持待定。

## 资源差额

| 项目 | 后继源码上界／候选值 | 已批准上限 | 余量或变化 |
|---|---:|---:|---:|
| R2 工作／收尾／合计调用 | 928／144／1072 | 928／144／1072 | 0 次增量 |
| R2 工作读取 | 2791552 | 3670016 | 878464 |
| R2 收尾读取 | 518138 | 524288 | 6150 |
| R3 具名数据容量 | 392913 | 393216 | 303 |
| R3 具名原生句柄／流 | 48 | 48 | 0 |
| R4 共存实物文件 | 11 | 10 | 本次申请增加 1 |
| R6 工作写入 | 174786 | 393216 | 218430 |
| R6 收尾写入 | 129687 | 131072 | 1385 |
| R7 共存内容 | 487944 | 524288 | 36344 |

R2 的旧四次封存节省不再重复扣减。原生映像从 655732 增到 730856，增加 75124 字节，150681 字节块下仍为 5 笔正文和 1 笔打开。新 Source Pack 增加 5 字节，源码读取及四份改变成员宽度预留均已计入。

R2 沿用项目明示请求口径，编译器 C++ 运行时与 OS 内部成本继续按原规则分列 R5；此表不声称 Windows syscall 总量上界。R3 沿用具名数据有效容量口径，CLR 对象布局、执行页及 OS 内部取整属于 R5。

R5 四正式角色的工作集与私有提交各保持 268435456 字节。执行前核验当前来源及原句柄监测准备；候选正式实际峰值仍为 NOT_RUN，须在新尝试中实测。R8 保持工作 120 秒、收尾 30 秒、总计 150 秒。所有到期和未知保管规则保持。

## 十一个共存实物的完整清单

| 对象 | 最大逻辑字节 | 实物数 |
|---|---:|---:|
| new Master | 262144 | 1 |
| new parent receipt | 9544 | 1 |
| initial/before/writer/restart | 32768 | 4 |
| SYN_A staging-to-published same File ID | 7 | 1 |
| SYN_A claim | 52 | 1 |
| existing protected Probe V17 | 51005 | 1 |
| failed original Master retained | 131072 | 1 |
| failed original parent receipt retained | 1352 | 1 |

运行根为 C:\ProgramData\G2-CC02-SlotQualification-V1，沿现有六个目录，运行中零新目录。staging\SYN_A.raw → published\SYN_A.raw 的移动保持同一 File ID，按一个共存实物计。authority\SYN_B.claim 保持缺席，bCreateCalls 必须为零。准备及事后审计归档沿既有分账，不计入本表实验内容域。

新 Master：C:\ProgramData\G2-CC02-SlotQualification-V1\verifier\after.attempt2.json。
新独立回证：D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_FOUR_PHASE_ADMIN_OBSERVER_ACTUAL_V2.bin。
新派发包：D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_FOUR_PHASE_FORMAL_PREDISPATCH_EVIDENCE_V2.json；当前缺席。

旧 after.json 的 131072 字节和旧父回证的 1352 字节逐字节摘要仍匹配归档，原位保留。合成输入仍为固定 7 字节 SYN-A! 加 LF。账户仍为 G2CC02SlotV1，受信管理员角色仍为小豆子\a1887，不新增账户、ACL 或服务设置动作。

## 获批准后的固定推进顺序

登记真实批准事件，绑定本文件实际 SHA-256；R1/R4 新证书引用真实批准。其余资源数值沿既有 f9da6bbf113e081b8e58d87821c0c710cf318f7ad8dd94537e6df9619a89faf0 批准，完成增量资格后形成真实八类证书和 V2 派发包。

执行前只复核会影响派发的实时条件：现有管理员原进程的实际 PID、创建时间、主令牌、映像和 Job 外状态；普通桌面身份；当前来源和保护 Probe 同物；服务状态；新叶和未用业务叶缺席；原失败证据保留。任一项不明则停在相应动作之前。

使用已核的独立管理员入口保有原创建进程句柄、双路原始输出及各自 EOF。按原顺序执行新额度的一套四阶段，跟踪到真实终态。旧 Loader V6 不再作为后继入口。只有四阶段真实通过、身份／退出／原始流／EOF／资源与回收证据全部齐备才能完成 Goal。

本申请范围仅为本机合成验证。正式 Policy/Approval 原件、正式 CC02 Grant、Native Job 资格、后续业务回归和真实部署继续保留各自原授权边界。历史 LogonUserW UNKNOWN（0–1）和旧额度保持。

## 研究者决定

可明确回复 APPROVE、REJECT、REQUEST_REVISION 或 UNDECIDED。APPROVE 同意上述独立追加 1 次尝试及 R4 共存文件 10→11；其余合同数值保持。REQUEST_REVISION 请给出具体改动。真实决定到达前，新增运行额度 0、文件上限 10、执行 false。

可回复：

    SHA-256=本申请附带的实际摘要
    CC02_ATTEMPT2_RUN_AND_R4_FILES_11=APPROVE
