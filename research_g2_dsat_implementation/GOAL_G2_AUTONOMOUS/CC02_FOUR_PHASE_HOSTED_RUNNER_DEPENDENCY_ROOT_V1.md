# CC02 轻量 Runner 实际安装来源

当前 Windows 管理器中的真实包名包含 .v26-1116-1210-0。精确查询取得与实际 PSHOME 匹配的 WindowsApps 路径、版本 26.1116.1210.0、SignatureKind Developer、状态 NotAvailable。目录所有人为 SYSTEM，本机原 Manifest 及 BlockMap 摘要已登记。早先未带版本后缀的查询无唯一匹配；已纠正实际身份字段。实际 CLR 为 10.0.14，加载中 SMA 按原 MVID 匹配。 [原始状态与来源回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_DEPENDENCY_ROOT_ACTUAL_V1.json>)

现场 TPA 字符串和冻结来源名册逐字节相同，共 279 条。名称覆盖计入重复 CoreLib 条目并补入独立 coreclr.dll，得到 279 个不同对象。其每项都可在真实安装包 BlockMap 找到同一局部路径与长度。第一次查重逻辑把重复条目当作错误，产生 5,768,084 字节的独立准备读取；更正后相同输入读取 5,768,084 字节并返回完整覆盖。文件内容未逐条读回。该读量属于正式派发前的独立本地来源诊断。正式 R2 的 4 MiB 额度未使用。签名真实性、SMA 依赖的同次实际加载保全、正式运行时适用性仍待。不得把可读目录或路径覆盖提升为运行资格。

工作集方面已证的只是公开组合，当前正式旧宿主不可代替此候选的数据。还需冻结真正轻量执行物件、其独立权限来源和四阶段行为。Secondary Logon 原为 Stopped，本轮保持。
