# CC02 描述符取证 V2 的条件授权执行范围

旧驻留 `403761a135bb4b50adae574d6d651c11` 已结束。该轮确认窗口没有收到与实际绑定相匹配的决定，协调者退出 2，原活体绑定失效。原终态为 UNKNOWN，`releaseAttempted=false`，`logonCount=0`，两边的真实原句柄终止、双路 EOF 已核对。旧绑定摘要 `e9aaee105599aaacca28d2ee86cc5a621a0e88e61da619699eea88cf20edfd51` 失效，原回证不动。 [旧会话终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_403761a135bb4b50adae574d6d651c11.final.json)

## 本次实际条件授权

本次使用新 ID `c3f6a778c3814b7690c8fa41c66776e3`，只允许一次全新驻留。研究者事前明确决定可以授权在**以下全部条件现场核验后**绑定并释放此次执行。这样实际绑定生成后，调度者可以把本票的已授权范围和实际绑定 SHA-256 在账本中合并登记。历史独立决定始终保留。仅在当前还可以本人输入本机合成账户口令时回复同意。

```text
SHA-256=<本票完整原文 SHA-256>
CC02_DESCRIPTOR_ADMISSION_V2_CONDITIONAL_RUN=APPROVE
```

1. 主体限定为原普通、未提升的本机控制台及正常 Windows UAC 启动的同一账户提升 worker。只指向本机合成账户 `G2CC02SlotV1`。原工件、源 SHA、时钟、R2 预算和证据上限沿用 [上一轮范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_LIVE_EXECUTION_SCOPE_V1.md)。本次代码、保护副本和系统权限保持原样。
2. Coordinator、Supervisor 和 worker 各最多启动一次。核定新 `binding.json` 的原字节，核对编号、源和操作参数、同一实际启动范围、两个存活原进程的 PID 与创建 FILETIME、映像、主令牌角色和允许的一次登录。
3. 持有同次 STDIO 和实际管道身份。两个宿主若仍活体、范围内绑定完整且协调者等待窗口未过，登记本票同意及本次实际绑定 SHA-256，再只向这个协调者送入公开的 `APPROVE <binding-sha256>` 一次。口令只由用户在本机提升窗口输入。聊天、命令、文件及调度标准流不得承载口令。
4. 任一条件不符、字节不一致、原句柄不能验真、到期或输出不明时，保存当次已有证据并停止。域上只允许一次实际 LogonUserW。如未释放，即使登录计数为 0 也不自动补作。实际已释放后按回证判定，不从缺失结果推定未消费。
5. 完整目标为合成账户的候选描述符和本轮真实观察。正式两案保留真实 Commit 后独立启动批准。正式 G4、保护副本发布、Native Job 与定向回归均按各自范围与资格推进。历史 LogonUserW UNKNOWN（0–1）和旧额度不变。

## 固定执行入口

```powershell
Set-Location -LiteralPath 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS'
& 'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\dependencies\native\powershell\pwsh.exe' -NoLogo -NoProfile -NonInteractive -File 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V2.ps1' -Coordinator -EvidenceId c3f6a778c3814b7690c8fa41c66776e3 -EntrySha256 bbdbd886d89534c04be89ce608e4b32b368bee619c6a2b1f0626851d2d463dc1 -LaunchScopeSha256 <本票SHA256>
```

将占位符替换成本文原字节的完整 SHA-256。RUN 范围保持源码原门 90 秒，worker 保持 120 秒启动门。实际释放后按冻结源码的副进程角色和截止条件工作。核清本次四份原始回证和哈希。 [入口与原守卫](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V2.ps1)
