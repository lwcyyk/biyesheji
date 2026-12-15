# CC02 四阶段预恢复失败及超时保管审计

源码审批仍未决定。本次复核原字节 Runner V9（87,273 字节，SHA-256 `5c0594d00ca0459b6089fe0477f456939710101715b6c0118a47050a9c55c83b`）和 Supervisor V3（21,847 字节，SHA-256 `335f3ea203b591069a9c7c94a6fe0f78e25c81dd148477be6a04cbc7114926a6`）。工作从已确认原进程柄、独立失败前缀、两路独立 EOF 和 R8 时限切入。所有轨迹均为冻结源码推演，未调用实际四阶段、停止进程或取消任何 I/O。 [原四阶段验收条款](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_PREPARE_AND_LAUNCH_READINESS_V1.md:50) · [原源码修订范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_SOURCE_REVISION_REQUEST_V1.md)

## 已知出生后的最小反例

取 `ObserverBefore` 的一次固定 `CREATE_SUSPENDED` 调用。Win32 返回成功及有效原进程、原线程柄，实际令牌与出生信息均通过。对已认证普通监督者的实际句柄复制成功，但 `Note(kind=30)` 的 ACK 超时或帧无效。此时原 `Launch` 转入 catch，未到两个读任务和 `ResumeThread`。原线程在 finally 关闭，原进程通过 `PhaseReceipt.OriginalProcess` 交给 `Invoke-Phase`，最终在外层 finally 关闭。Supervisor 可有已登记的窄 `0x101000` 引用，也可能尚未接收有效帧。该窄引用只支持查询、等待，原 finally 同样关闭已登记引用。Windows 的关闭进程或线程句柄语义不包含停止对象。挂起子进程在这条轨迹上可以仍活着，两路写端也不能因父方关读端推定终止。现有报告不将该轨迹标作 PASS，但代码没有证成原子进程回收。 [Runner 复制和 ACK](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:797) · [真实 Resume 与 finally](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:1056) · [Supervisor 最后释放](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:338) · [Windows CloseHandle](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-closehandle)

两个相邻故障进展也必须分别入账。创建成功后若令牌核验先失败，监督者未收到子进程柄。若复制实际成功而控制帧未发送、未接收或在接纳检查前被拒，接收进程可能已有一个未纳入 `phases` 数组的实际窄引用。把数字留在发送方变量中或仅确认其超时，均不能证明接收方已经取得可交还的所有权。控制帧返回、采用引用、ACK 确认和真实终结是四项事实。未知时不重复 Offer，也不按 PID 重开。若依靠真正的接收器结束来证明其句柄表已回收，仍须核该进程实际终态。Windows 的父进程终止合同不会自动终止它创建的子进程，子进程本身的终态另证。 [接纳规则](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:158) · [实际登记点](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:275) · [Windows 父子进程终止关系](https://learn.microsoft.com/en-us/windows/win32/procthread/terminating-a-process)

## 不能合并的失败观测

| 冻结控制流上的事实 | 应保全的对象或证据 |
|---|---|
| `Starts++` 发生在调用前。创建失败也可能是 `starts=1, offered=0` | 原请求已发的计数独立保留。把成功出生、有效原柄、成功交接及 Resume 发起分别记账。在原 `starts==offered` 门下，未交接的失败正文会被拒，不能据此说独立主体已获完整前缀。 |
| `ResumeThread` 尚未发出、发出但返回未确认、实际返回计数为 1 | 前一种才能按已知挂起故障处理。返回非 1 不能反推调用未发。任何结果均不可直接重复恢复。 |
| 进程已确认终止，某一路同步 `ReadFile` 仍借用缓冲 | `Task.WaitAll` 的超时只结束等待。原 `Frame.Freeze` 固定确认前缀，读线程的 SafeHandle 和 GC pin 仍归该读操作。直到实际返回或另有明确保管人前，R3 继续计入，不能用关闭端点代替 EOF。 |
| 两条独立控制／原文管道中某一路无 EOF，或接收时报错 | 原 Supervisor 可能跳过 Worker 的原柄等待及最终元数据便关闭。可独立记的原句柄终态应与管道 EOF 分开留存，既不把缺失的 EOF 判作成功，也不带进“进程已退出”的无证结论。 |
| 创建或本地同步调用仍未返回，截止门已到 | 记录已发、未返和仍持有者。日期点或 Stopwatch 到期只约束后续发起，未确认旧调用已经停止。不能重试、认定无新子进程或将工作区从资源账扣除。 |

接收的原文前缀继续按已确认读取及先前封存记录裁决。对大正文仍可采用受保护 journal 单次写入的前提，但前置失败发生在初次交接之前时，须允许小型独立故障记录表达真实失败，无须假称所有子进程已交接和停止。真实两路 EOF、实际退出码、待定读完成和最终是否能恢复证据都分别登记。 [启动计数和成功布尔](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:1023) · [同步读取、冻结和借用](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:897) · [原完成门](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V3.ps1:292) · [Windows ReadFile 同步合同](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile)

## 可以核价的最小下一边界

在有正当受权和已核原柄的前提下，只对**本轮确已成功创建、仍持原柄、尚未发起 Resume** 的单个合成子进程，可以审议「一次停止请求、一次有界等待、同柄实际时间、同柄退出码」。这是四个待付的具名调用，停止请求按 Windows 合同异步，只有真实等待及后续证据能登记终态。早期 AppContainer 诊断的停止路径有另行冻结的范围，当前四阶段仍需精确申请。不转授多余结束权限给普通 Supervisor。不重复停止，不追索不明 PID，不用 Job 替代原零 Job 边界。归属或发起状态不明时不发停止，让明确的独立角色保管已见前缀、原柄与仍待返事实。 [Windows TerminateProcess](https://learn.microsoft.com/windows/win32/api/processthreadsapi/nf-processthreadsapi-terminateprocess) · [原 R3 零 Job 合同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_WINDOWS_HOST_QUALIFICATION_DECISION_BUNDLE_V2.md:41)

原早失败尾部估算为 `60+29+20=109`。上述四项及明确 WinCred 清理一项在同一分支的条件算例为 **114／128**，余 **14** 给实际交接、早失败报告及其他收尾。现有 Runner 的局部 Run 尾守卫仍是 29，因此不能据总余量直接实际派发。必须隔离并证明本分支的守卫及所有进入条件。晚分支旧上界 `82+26+20=128` 已满，且在恢复后发生待定读取不能用早分支的费用抵扣。需要新的实际保管者和明确的截止后收据边界。若后续审定允许同步读取消，还须付每个实际读线程归属、取消请求、确认返回及最后关闭。Windows 明确说明取消请求不等待完成。 [既有 109 与 128 分支上界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:983) · [Runner 局部守卫](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V9.ps1:161) · [Windows CancelSynchronousIo](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-cancelsynchronousio)

可证伪输入为成功挂起创建、未发出 Resume，第一次失败仅发生在认证好的独立 ACK。度量是关门时仍未有真正终态的子进程数。冻结「只关句柄」分支允许保留一个挂起的活体。标准同物的受权停止加实际等待在完整成功条件下使该数为零。对原零 Job 约束下支持上述停止权的成熟方法未提出更强优势。本轮只登记现有轨迹和条件计费，未写候选实现。 [Windows 过程终止与进程对象信号](https://learn.microsoft.com/en-us/windows/desktop/ProcThread/terminating-a-process)

先行 R2 两稿审批仍是独立决定，限只读元数据源码变化。真实单次运行必须进一步满足本页已见的失败保管、已核父链、独立授权和原受保护输出全域。实际四阶段、监督者启动、停止、取消、源码修改、槽写入及凭据操作均为零。
