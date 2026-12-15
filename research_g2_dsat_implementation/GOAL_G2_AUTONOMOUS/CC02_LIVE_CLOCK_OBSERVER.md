# CC02 同一实时观察者的时钟域及证据精度

在一份普通、只读的 Windows 环境检查中，实测两个不同的进程句柄指向同一个仍在运行的进程对象，并在该对象保持在场的窗口内读取同一单调时钟。这个证据支持同一受信外层连续经过保管、Commit 后等待和 P 阶段的时钟域方案。它只验证了组件及必要条件，正式两案的观察者、Grant 和实际时限仍须绑定。 [阶段时钟和原 Commit 的有效期约束](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_CLOCK_AND_COMMIT_RECOVERY.md)

## 1. 实际的连续进程对象检查

在执行只读检查的进程中，用 `OpenProcess` 两次打开自己的 PID，实际申请 `PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE`。两个句柄数值不同。先用 `CompareObjectHandles` 证实第一个句柄指向自身，再在保留第一句柄期间核定第二个句柄确实指向同一内核对象。没有打开项目源或目标进程的可写句柄。两次 `WaitForSingleObject(...,0)` 都返回 `WAIT_TIMEOUT=258`，且同柄检查的 PID 都是 **52324**，创建 FILETIME 都是 **134395348457852369**。`GetTickCount64` 从 **95,959,828 ms** 前进至 **95,959,859 ms**。两柄均已关闭。 [Windows 同对象比较](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-compareobjecthandles) · [进程句柄和身份](https://learn.microsoft.com/en-us/windows/win32/procthread/process-handles-and-identifiers) · [GetProcessTimes](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesstimes)

此组件对打开、关闭、比较、进程 ID、进程时间、零等待和读单调计数各调用两次，再调用一次 `GetCurrentProcess` 取得伪句柄，共 **15 次**具名 Win32 调用。观测对象同时持有真实柄峰值为 **2**，显式文件正文读取为零。生产接线若长期保有活柄，需另列其 R3 同时持有量、实际等待和清理；这里的 31 ms 仅为一次实际采样间隔，不能上推外层时限。现机调用 `KernelBase.dll` 的已公开 `CompareObjectHandles`，没有选用缺少已核跨启动语义的内部系统结构或日志时间戳。 [Windows ABI 与库](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-compareobjecthandles)

## 2. 可作为现有方案的时钟域条件

1. 在签发与首次计费之前，由明确获准的外侧观察者识别实际可信主体，验证该主体的源和启动信息。用实际已打开的进程对象及同域时钟建立本案绑定，保留独立批准的主体、Grant 原字节及起止值。
2. 使用同一时钟域记录保管、Commit、等待批准与 P 启动前的时点。在正常的 Windows 进程生命周期模型中，早晚检查若由全程持有的同一个实际活进程对象连续关联，则不会把新启动中不同的计数起点接到旧 Grant。任何中途替换、关闭或退出使这条连续证据断开。进程仍在场只支持时钟域的一项前提；当前实时时效、撤销、真实批准、资源和一用消费仍须独立核验。
3. 本案外层如继续在场，可采用上一轮的分段计时点。如果外层退出且没有另一个已获准的独立保持者或其他已审定时钟域证明，则停止继续执行。历史 PID、创建时间和句柄数值仍可作为日志，不提供重新打开后就是原受信对象的证明。即使保留有效的终止后句柄，也必须用零等待等证据区分对象仍在与进程仍存活。需要跨接管时，须证明真实连续持有和期望关联，赋予当前持有者相应授权，并保留旧额度。 [Windows 句柄的终止后寿命](https://learn.microsoft.com/en-us/windows/win32/procthread/process-handles-and-identifiers) · [R64 独立权源、有效期与失效](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19)

这条条件在普通 Win32 事件模型内用实际对象连续性联系时钟域。它没有验证跨操作系统重启、虚拟机回滚或另一个监督者自行恢复的能力。按当前材料，优先准备同一获准外层仍在场、有效时点及时核定的两段接线。若实际人工作决迟到或外层丢失，旧 Commit 保全，下一步按原超期、撤销和防重用合同审计。延长 Grant 的到期字段或给 P 重新开表均不能给旧 Commit 续权。 [窗口和重启边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_CLOCK_AND_COMMIT_RECOVERY.md)

## 3. 元数据计费与 FILETIME 的精确记录

若给每案额外增加一个 `clock_process` 字段，值为 PID 和 FILETIME 两项，在紧凑 canonical JSON 下，按两个精确整数时增加的最大字段宽度为 **50 字节**。若 FILETIME 用十进制字符串以兼容不能无损保存 uint64 的 JSON 桥，最大为 **52**，本次实际值示例为 **45**。在上一轮具名的 216 字节余量中，最大字符串宽度例只余 **164** 给实际批准和其他未计权源元数据。字段本身不替代同一对象的真实连续性证明。若正式批准已核定共享时钟域且能从原证据无损验证，重复字段可以避免，实际引用、读取和 R3 开销仍须计入。 [每案 M 的原算式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md:29)

本次原工具输出的 FILETIME `134395348457852369` 在 binary64 数字解析后重新输出为 `134395348457852370`。为保留完整证据，本轮将原始 64 位值按十进制字符串登记，不把浮点回写值视作原文。上一轮五个原始 FILETIME 的精确值分别为 `134395344399623512`、`134395344399623721`、`134395344399623790`、`134395344399623839`、`134395344399623886`，本轮保存为补充原值。上一轮已核 UTC 文本和 1.603600 秒差额没有变化。现有真实进程证明仍以实际对象和受信取得证据为主。 [Windows FILETIME 单位](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getprocesstimes) · [上一轮实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_CLOCK_AND_COMMIT_RECOVERY.md)

下一项是核定正式监督者源码和授权原件能否真实绑定到上述持续对象，以及在独立决定到达前后各占多少额度。若只能依赖断开后的新进程与历史标量，当前证据仍不足以恢复旧时钟域。未签发 Grant，没有运行正式原件、Job、回归或改动工程源码。
