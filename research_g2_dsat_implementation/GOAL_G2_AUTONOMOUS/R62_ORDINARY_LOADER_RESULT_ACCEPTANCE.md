# R62 两项普通加载诊断的结果验收和因果边界

**两份冻结请求的宿主在打印最终 JSON 后可以正常退出，即使 JSON 记录了创建拒绝、恢复失败或最终等待超时。** 验收须分别判断宿主是否提交结果、指定请求是否消耗、孩子是否真正终结、实际脚本是否已进入和拥有资源是否结清。两份请求仍各自为 `UNDECIDED/NOT_RUN`。本轮只读原脚本和 Windows API 合同。 [写受限请求源码及原接受条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_DIAGNOSTIC_REQUEST_V1.json) · [全限制请求源码及原接受条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_LOADER_DIAGNOSTIC_REQUEST_V1.json)

## 固定源码能给出的结论

两份父脚本的冷读 SHA-256 分别为 `6246143b88ba7dbea54a2c5644fbe7d6fd530077739ad6af48c0b0234f50b513` 与 `117d145392b3efe4f2938a464249c5c50257016412cc25bdc6238fa1e5d1a325`。二者均在预先检查当前路径及解释器摘要后发出实际挂起创建，按实际创建返回的进程柄核出生时间、映像路径、初始会话和主令牌。全限制请求还独立检查源、派生及实际子令牌的用户、限制列表和普通管理组属性。源位置固定，实际 `QueryFullProcessImageNameW` 取得映像路径。它没有提供实际加载节的文件句柄和完整文件版本链，因此可支撑这个具名普通加载诊断，完整 G4 来源继续独立。 [QueryFullProcessImageNameW 输出](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-queryfullprocessimagenamew)

两份父脚本按相同形状至多发出四次明确等待，顺序为出生后零等待、恢复后 8,000 ms、收尾零等待，以及需要终止后的 4,000 ms。合计最长 **12,000 ms 的请求量**，实际源码中的其他读取、观察、终止、关闭及文件输出不在这个相加值里。若收尾零等待显示仍运行，脚本可以发出一次针对已有自有孩子的 `TerminateProcess`。该 API 对外部进程异步，请求返回后可能仍在等待未完成 I/O 的结清。即使此次请求返回真，后续 4,000 ms 的等待仍可能得到超时。两脚本随后会写入 `final_wait`，只在该值为信号态时取退出码，然后关闭本轮已经登记的句柄并打印 JSON。关闭所持进程柄是释放外部引用，不能替代真实进程终结。 [TerminateProcess 的异步语义](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-terminateprocess) · [原 R8 真实终结条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_R8_TERMINAL_WITNESS.md)

| 实际记录 | 具名普通诊断可作的结论 |
|---|---|
| 创建调用已发，返回拒绝或部分创建输出不明 | 一次额度已消耗。保留真实拒绝和所有权状态，部分输出不从未确认值推断为已无对象。 |
| 绑定成功、实际令牌匹配、一次恢复且旧挂起计数为 1、同柄确认终结、退出查询成功及返回 37、要求的拥有资源关闭均有证据 | 在固定解释器与脚本准入成立时，当前具名普通诊断抵达脚本并终结。保留所有原始日志及实际收尾事实。 |
| 已绑定同一孩子并确认退出 `0xC0000142`，缺首次初始化故障见证 | 记真实退出值及绑定条件。缺具体 DLL、访问拒绝或运行时动作的首次失败证据时，保留原因未定。 |
| 最终等待超时或失败、退出查询未确认、关闭动作或所有权未知 | 分别记录真实已知前缀及 UNKNOWN。宿主可输出有效 JSON、进程柄也可已关闭，仍不能判本案孩子已退出。保留不自动补跑的原约定。 |

例如，冻结收尾允许「终止请求返回真、最后等待仍超时、关闭已登记引用成功、宿主打印后正常退出」的组成。输出和关闭仅给出了本地返回，不含已观测的真实子进程终态。这个是源码和 API 合同的纸面反例，未发出任何创建、恢复、终止或重跑。 [两个原脚本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V2.json)

## 两个请求的比较范围

写受限请求相当于 `0x9 / S-1-5-12`，全限制请求相当于 `0x1 / S-1-5-32-544`。二者同时改变了限制方式和限制 SID，还具有不同的实际令牌准入检查。即使未来独立实测前者失败、后者成功，也只能认定该两组完整配置的结果。令 (W) 表示设置全限制、(A) 表示使用 Administrators 限制 SID，则 (Y=W)、(Y=A)、(Y=W∧A)、(Y=W∨A) 在 ((0,0)) 与 ((1,1)) 两点的结果均为失败、成功，却对其他配置给出不同预测。因此两项冻结试验的组合不能定位单因或交互，也不能把历史 `0xC0000142` 的缺失环境证据补回。当前目的若仅为验证候选本身可抵达脚本，各请求可独立满足各自的观察任务。未提出额外试验范围。 [原限制组实测及边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LIMITING_GROUP_STOCK_C_AND_APPROVAL_BOUNDARY.md) · [历史初始化失败现场缺口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WR_WINDOW_CONTEXT_AND_LOADER_BOUNDARY.md)

**下一项实际执行仍从独立审签开始。** 研究者若批准某一具名请求，只对该确切原文运行一次并按上表保留真实结果。即使观察到脚本进入，正式 Native Job、G4 来源、CC02 恢复和 G2 回归仍需各自验收。当前原六项未发生决定，无新增测试、审批或正式目标运行。 [当前集中审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V2.json)
