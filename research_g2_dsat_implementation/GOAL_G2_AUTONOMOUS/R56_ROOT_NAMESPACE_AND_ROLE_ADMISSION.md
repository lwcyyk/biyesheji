# R56 ROOT 真实目录与角色准入

**现有空间里还没有可直接准入的 ROOT。** 研究目录和两个冻结输出父目录均继承普通已认证用户的修改权限。另一个现有受保护目录只获批用于 CC02 指定范围。冻结 H/L 会拒绝预先创建的回归输出父目录，因此准备 ROOT 私有目录之后，还要为 H/L 的实际输出创建和物理取证单独提供保护。已固定一个通过现有路径语法的 ROOT 候选位置。 [上一轮同对象文件候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_PRE_RESUME_DELIVERY_CHOICE.md) · [R57 独立 ROOT 资格](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_ROOT_TRUST_AND_QUALIFICATION.json)

## 现机只读证据和作用域

实查 D 盘为 NTFS，当前 Windows 进程身份 `小豆子\a1887`，用户 SID 尾段 `1001`，当前进程管理员角色检查为 `false`。下列结果来自 `Get-Item` 与 `Get-Acl`，只核路径属性、所有者、DACL 和继承。已存在的具名候选均未见目录重解析属性。没有为目标 W 运行实际权限探测，组 ACE 也不等于已经对另一个受限令牌取得有效访问结论。 [既有 CC02 的角色和实物保护根](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)

| 具名对象 | 本轮实际状态 | R56 适用性 |
|---|---|---|
| `research_g2_dsat_implementation` 与 `GOAL_G2_AUTONOMOUS` | DACL 未保护。`S-1-5-11` 当前对象有 `0x001301bf` 修改／同步，并有可继承的 `0xe0010000` ACE | 作为研究路径依据。当前默认继承不提供 ROOT 独立发布权限 |
| `2026-11-17_r54` 和 `2026-11-17_r52` | 同一普通组 ACE。`host_runs` 与 `verification_runs` 均尚未创建 | 出现正式输出前须处理按默认 ACL 创建的风险。历史父目录保留原字节及权限 |
| `CC02_EARLY_ARCHIVE_V1` 与其 `authority` | DACL 已保护，仅各自明示允许。`authority` 无 AppContainer ACE，根上该 AppContainer 只有目录遍历、属性等范围 | 原授权用于获准的 CC02 合成准备与单件验证，R56 无同用途许可 |
| `GOAL_G2_AUTONOMOUS\R56_ROOT_QUALIFICATION_V1` | 尚不存在。若按默认继承创建，不能据此声称取得新隔离 | 作为审议中的可定位命名空间。目录、DACL、源文件、ROOT 角色和实际启动权限均待各自确立 |

`fsutil file queryfileid` 与固定 CPython 的 `lstat` 尾部标识相符。研究根、Goal 根、R52 和 R54 父目录的 File ID 分别为 `0000000000000000000200000018fe5f`、`000000000000000000020000001b3ca7`、`000000000000000000020000001b265e`、`000000000000000000020000001b2a7d`。四处 `st_dev` 实际均为 `0xea66413a66410931`，无重解析位。以上为元数据观察，可为未来保护根提供可核祖先；本轮只读，未持续持有这些对象。 [已有同卷历史证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)

当前审批包中的 `CURRENT_SOURCE_CONTRACT`、`BOUNDED_RESOURCE_APPROVAL`、`ONE_SYNTHETIC_NATIVE_RUN` 和 `TARGETED_G2_REGRESSIONS` 仍为 `UNDECIDED/NOT_RUN`。现有 CC02 的准入来源和历史单次通过未登记 R56 的 ROOT 程序、SID 对应职责、保护对象或回归次数。 [统一审批包](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json) · [CC02 已核 V3 决定的实际范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGIN_RECHECK.md)

## ROOT provider 和实际进程的两项核验

H 对控制文档的词法条件是研究 `BASE` 下、`.json` 后缀。`ROOT_provider` 使用 `pinned` 的 source 路径规则，允许研究 `BASE` 等既有范围，项目根内则只允许原六个精确源。对冻结 `safe_path` 提取该原函数，首次元数据前置替身一经调用即结束。六组对照得到下表。所有行均未打开实物。词法通过仅表示可继续后面的正常物理元数据和摘要校验。 [H 的路径源规则](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:93) · [H 接收 ROOT_provider 文档](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:317)

| 位置和访问用途 | 原门结果 |
|---|---|
| `auth-lifecycle\scripts\run_r56_qualified_root.py`，source | `SOURCE_SCOPE` |
| 新候选根下 `root_provider.py`，source | 通过词法门 |
| 同一根下 `root-ticket.json`，control | 通过词法门 |
| 同一根下 `root-ticket.txt`，control | `CONTROL_SCOPE` |
| 现有 CC02 `authority` 下拟议 `root-ticket.json`，control | 通过词法门，既有许可未涵盖该用途 |
| 当前冻结 H 源，source | 通过词法门 |

因此能保留原路径白名单的候选组合，是使用研究根内的独立 `R56_ROOT_QUALIFICATION_V1` 及其已批准源和 `.json` 控制文件。H 比较的是票据与 master 的 `ROOT_provider` 记录、该指定文件的读取摘要和实际 `getppid()` 等原条件。这几个检查没有观察该父进程实际执行过哪一份代码，也不能用文件 pin 推出它仍持有同一 R 句柄。正式准入要把真实 ROOT 进程 PID、出生时间、执行的源、登记角色、R 和保护目录绑定成同一次观察。冻结 R47 和 R62 的已有入口仍各自限定旧 Driver 与合成角色，归档中 `actual_subject` 与 `actual_ROOT_source` 也仍为空。 [H 票据内容与 provider 核对](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:283) · [H 父 PID 与 Job 检查](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:888) · [R57 实际 ROOT 字段](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/R57_ROOT_TRUST_AND_QUALIFICATION.json:28)

## 不能靠预建目录修补冻结 H/L 的保护

H 同时要求 `host_runs` 及自己的 run 根不存在，也要求 `verification_runs` 不存在，然后由 H 自行建立两个输出目录。L 在运行时单独要求 `verification_runs` 及其 run 根均不存在，再自行创建。在前后所有门中只切换「父目录预先存在」的内存变量，提取三个原判定依次得到 `HOST_RUN_ALREADY_CLAIMED`、`INNER_RUN_ALREADY_CLAIMED`、`RUN_NAMESPACE_ALREADY_CLAIMED`。父目录不存在时对应三门均通过。源码的普通 `mkdir(exist_ok=False)` 没有传入保护 DACL。结合当前历史父目录继承的组 ACE，保留原版且仅预先建立私有输出目录的方案失败。 [H 输出独占创建](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:899) · [L 输出独占创建](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1328)

保留原输出路径且获得系统级隔离，需要在首次创建时明确实际保护和各角色的必要权限，再读取真实卷、File ID、DACL 与生存期间的共享语义。该做法仍保留原「预先存在即拒绝」的执行限制。任何 H/L、W 按同一个普通主令牌执行时，单纯目录 DACL 无法区分两条只在进程角色标签上不同、实际访问上下文相同的请求。冻结 H→L、L→W 使用普通 `CreateProcessW`。Microsoft 文档说明此入口使用创建进程的主安全上下文，线程模拟本身不会切换新进程令牌。R55 Python 审计钩子在 W 完成引导后开始，另有受控 Python 路径约束；它的语义与 Windows 层主体隔离分别核定。对按验收合同应彼此隔离的位置，应审定实际不同的访问上下文、等价的实物保护，或明确哪些角色在原威胁模型中属于同一可信边界。仅切换程序名或 Job 标签无助于这一证明。 [Microsoft CreateProcessW 安全上下文](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r57/sources/official/W06.txt:20) · [H→L 启动](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:722) · [L→W 启动](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1268) · [W 原审计作用域](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:1098)

现成 CC02 AppContainer 的准备解释器路径，与 R56/R55 固定的 `sys.executable` 字符串不同。本轮重核两边解释器的现有相同 SHA-256，并把固定源的两个准入谓词抽出对照。在相同给定 Win32 和隔离标志下，原路径通过；代入保留的副本路径，H 和 L/W 分别报 `ISOLATED_WINDOWS_REQUIRED` 与 `ISOLATED_WINDOWS_PYTHON_REQUIRED`。以前 107 项已授权普通角色的实物证据继续有效，适用已准备 CC02 根和它的实际解释器。采用副本解释器进入 R56 仍需源码、运行证书、实际授权和权限的一致重基线。当前从解释器内容相同不能推出 R56 的载入和安全域相同。 [CC02 107 项现有对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_RUNTIME_TOKEN_ACCESS_RETEST_RESULT.json) · [H 固定解释器门](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:240) · [R55 固定解释器门](D:/毕业设计/auth-lifecycle/tests/test_r51_driver_main_fault_contract.py:296)

## 准入决定

`R56_ROOT_CANDIDATE_PATH_SCREENED_OUTPUT_PROTECTION_REQUIRES_CREATION_TIME_BINDING`。最小可审范围使用新研究子目录的具名 ROOT 候选，H/L 源在正式许可后分别提供创建时保护、后绑定读取及已核收尾，使原路径和单次创建语义继续有效。运行前仍须锁定实际 provider 的代码和真实启动身份、核对权限并固定当次物理对象、G4 来源与八类资源。目标源、原有 DACL、正式文件和目标进程本轮均未进入执行改变。下一项把此范围合入现有 `TARGETED_G2_REGRESSIONS` 的独立实施／运行准备。真实 ROOT 角色与目录职责仍待授权，不将 CC02 的目录权限直接转给回归。 [正式回归待决项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE.json) · [R56 现有后继执行边界](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r56/R56_NEXT_AUTHORIZATION_REQUEST.json)
