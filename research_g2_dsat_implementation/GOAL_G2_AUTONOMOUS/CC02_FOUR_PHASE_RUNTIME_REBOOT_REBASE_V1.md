# CC02 重启后的实际运行时来源重验

## 可证伪的分离声明

输入族为冻结 V14、2026-11-26 重启后的当前运行时注册、已独立签名绑定的 282 项旧物件，以及实际新桌面。具体反例是把昨日精确旧根的启动器交给今天的同机。本轮实际原生负例退出 4，旧包根和核心库路径现已缺席。仅使用相同软件版本或 MVID 的通用做法无法判断新目录中是否仍为原字节。最强常规复用必须先在实际新规范路径核精确长度、File ID 和 SHA，再检查已知文件签名以及 TPA 相对序列。候选使用这些实际核查。若只是同物硬链接到新版本路径，预测 SHA 和 File ID 保持，可将旧签名字节与新对象的实际当前验签联合登记。若文件替换、顺序或内容不同，则单独记真实差异，保留历史并拒绝自动提升。

度量为实际重启时间、可用注册和根、固定 282 个原数据对象、平台缓存和当前进程令牌。仅在独立来源诊断读取，原正式运行未启动。正式准入还必须保持新包路径、当前桌面、具有资格的原管理员入口以及当前日志窗口与同次预算。


## 当前启动期的新增事实

- **运行时物理来源 PASS。** Windows 本次启动为 2026-11-26 09:32:31.5（UTC+08:00）。旧包根已消失。新包 26.1123.915.0 的 282 个原件按 File ID、精确长度和 SHA-256 与旧锁匹配，并通过本机缓存限定验签。279 项 TPA 相对顺序一致，实际为 46,125 字节，SHA-256 为 a4cfc9bde1901b824d1e2b0a3a5ccf943c4063b3e01ba695f6629bfd9dcd7da4。新启动期的实际加载窗仍待结合连续性回证。旧 V14 物理通过已有回证。此前旧路径负例退出 4 源于工具输出，未形成成功格式 JSON。[重启后重验](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RUNTIME_REBOOT_REBASE_ACTUAL_V1.json>) · [旧 V14 物理回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_HASH_HOST_CHAIN_PHYSICAL_ACTUAL_V1.json>)
- **外围 V15 局部验收 PASS。** 173,568 字节，SHA-256 为 8dca2091a353e58fad21af9aef01504841bef46c4afa0ed4e6a48030622e7856。实际接线为宿主 V6、Supervisor V47、已发布 Probe V13、Runner V30、Native V25、启动包 V3。六项来源实发 35 次、475,393 请求字节。普通进程 PID 5428 在 Job／映像门原柄退出 2，双路 EOF 齐。Runner 主流程为 0 次。公开形状正例及五项拒绝仅覆盖准入结构。[当前构建](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_REBASED_HOST_CHAIN_BUILD_V1.json>) · [六源实账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_REBASED_HOST_CHAIN_PHYSICAL_ACTUAL_V1.json>) · [普通宿主负例](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_REBASED_HOST_CHAIN_DENIAL_ACTUAL_V1.json>)
- **管理员当前入口 FAIL。** PID 10648 的旧预检真实退出 0 且两路 EOF，重启后旧宿主已退出。本轮标准 RunAs 请求一次产生 PID 30024，创建 FILETIME 134401310683978711，Windows PowerShell 实际主令牌类型和提升值均为 1。Job 为 true，原柄确认诊断退出 3。当前普通桌面 PID 16116 无 Job。Secondary Logon 为 Stopped、Manual。[历史预检](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_ACTUAL_V2.json>) · [当前提升令牌](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_CURRENT_BOOT_ELEVATION_ACTUAL_V1.json>) · [原柄终态](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_CURRENT_BOOT_ELEVATION_TERMINAL_V1.json>) · [普通桌面](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_REBOOT_DESKTOP_BINDING_ACTUAL_V1.json>)

## 正式准入差额

| 项目 | 状态 | 当前证据及具体缺项 |
|---|---|---|
| R1 | PASS（额度） | 只读 RunAs 诊断启动一次。正式四阶段启动 0 次，余 1 次。 |
| R2 | INCOMPLETE | 从 889 次工作条件小计补计五项明示宿主 API 为 894。工作窗内双路首读计入后为 896。同一窗口若继续发出第三笔读，条件拼接为 897。现有收集器允许每路至多 16 次。外层入口验源、其余宿主调用、当前 USN 责任及失败尾部仍须合账。条件和不用于声称实际超额。 |
| R3 | 部分已证 | 用户批准的并存上限 4 保持。实际提升路径仍有 Job，具名缓冲和句柄同窗尚未验收。 |
| R4、R7 | 沿用原证据 | 本轮无正式持久创建，实际保护主件及独立持久回报仍须同次绑定。 |
| R5 | UNKNOWN | 旧公开四进程峰值和为 268,316,672 字节，余 118,784。新候选真实引导、角色正文及失败同时驻留仍待实证。 |
| R6 | INCOMPLETE | 已核局部写入账保持，最终写入上界和独立收尾待合并。 |
| R8 | INCOMPLETE | 早失败的同柄封存已核。V15 持续未决时保留原拥有权并无限等待。当前仍缺 150 秒内可封存 UNKNOWN 并由独立保管方承接原对象的实证。 |

当前无正式派发包。正式主件 verifier\after.json 的普通只读探查返回路径缺席，未取得正向回证。本轮凭据读取 0 次、保护写入 0 次。[V15 外围入口及失败分支](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_V12.cs.txt>) · [双路读门](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_RAW_CAPTURE_V4.cs.txt>) · [原 890 次工作账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RUNNER_STDOUT_MESSAGE_V1.md>) · [历史公开 R5 回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_V10_SOURCE_PIN_OVERLAP_ACTUAL_V1.json>)
