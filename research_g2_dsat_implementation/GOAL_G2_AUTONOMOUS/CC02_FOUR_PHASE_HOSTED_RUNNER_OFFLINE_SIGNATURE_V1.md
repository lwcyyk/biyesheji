# CC02 本机轻量引擎依赖的离线签名绑定

## 核验对象与可证伪边界

具体输入为已取得路径和长度一致的 279 项本机依赖、状态为 NotAvailable 的实际已登记 WindowsApps 包，以及其原 AppxSignature.p7x 和 BlockMap 摘要。仅比较路径和长度无法发现等长内容替换。最强常规方案用安装包自身的签名原字节核 CMS，再验证签名内绑定的 BlockMap SHA 和各文件块。同样的现成系统接口可以达到该结果。本次第一步仅离线读取现存签名，验证结构、签名数学关系、离线链状态和 BlockMap 字段。链、实时撤销、文件内容或不同运行上下文依赖缺项时保留各自结论，不能用读到 Developer 注册名判断正式来源。无安装、签名存储或配置更改。 [实际注册与 BlockMap 回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_DEPENDENCY_ROOT_ACTUAL_V1.json>)

## 时间戳与文件块的下一项核验

实际签名经 CMS 数学验证后绑定之前记录的 AppxBlockMap SHA。RFC 3161 时间戳签名印记匹配，时间为 2026-11-17T05:05:51.761Z。代码签名者在该时间通过只读离线链校验；时间戳链返回 RevocationStatusUnknown／OfflineRevocation。保持严格离线，正式依赖信任不闭合。

文件块的具体负例为与包清单等长的单字节变化，原目录和长度对照会接纳。最强常规验证用签名已绑定的 AppxBlockMap，以 64 KiB 逻辑块核实际打开的普通文件，并验证精确 EOF。候选只执行这一标准只读核验，限定原 TPA、coreclr 和实际 WindowsApps 包根，不对其他文件扫描。预测 279 个原句柄的实际字节均匹配，文件 ID 与规范路径可随结果记录。独立准备阶段的读量照实登记，正式额度不计入。若有不符，记录首个真实不一致并停止，不从路径长度或可载入推断完整性。

## 实际依赖内容与保留的审批边界

签名数学关系、签名内实际 AXBM 摘要和 RFC 3161 印记均通过。代码签名者链在有效签署时点通过，时间戳链的离线撤销缓存仍不足。实际 Windows 登记状态仍为 NotAvailable。没有以非撤销链简化替代。 [签名](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_OFFLINE_SIGNATURE_ACTUAL_V1.json>) · [时间戳与离线状态](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_OFFLINE_TIMESTAMP_ACTUAL_V1.json>)

已限定 279 项实际 TPA／coreclr，逐文件同柄身份、规范名、精确 EOF 和所有 3,473 块 SHA 均匹配。每项原句柄 File ID 和完整 SHA 均附入回证。内容请求 217,259,359 字节，准备清单读取 5,767,067 字节。首次诊断字段名与原清单不匹配时已消耗一份清单读取，未打开依赖内容；更正为实际已核 PSHOME 后完成。该来源诊断分账，未使用正式 4 MiB 或唯一运行额度。完整 Appx 安装资格、实际加载时的连续持有和正式 R1–R8 按原门保留。 [全部实际块](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_OFFLINE_BLOCKS_ACTUAL_V1.json>)
