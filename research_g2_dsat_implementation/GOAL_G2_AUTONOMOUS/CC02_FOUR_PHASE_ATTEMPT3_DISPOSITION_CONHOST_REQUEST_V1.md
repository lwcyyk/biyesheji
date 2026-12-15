# 第三次原进程处置的控制台宿主补充决定

已有批准覆盖 V35 第四次一次尝试及 R2 1073 次、R4 15 文件、R7 752792 字节，本次不重开这些决定。V1 处置脚本的真实批准也已保留，但其规则要求直接后继只有原 Supervisor 一项。实际两原进程各带一个微软签名的 Windows 控制台辅助进程，V1 会拒绝发出停止调用。

| 可查询的伴随实例 | PID | 创建 FILETIME | 父 PID |
|---|---:|---:|---:|
| 外层控制台辅助 | 17532 | 134402135065776497 | 39780 |
| Supervisor 控制台辅助 | 24448 | 134402135067920825 | 31092 |

两实例均用进程句柄核对为 C:\Windows\System32\conhost.exe，同一所有者、实际提升主令牌，无直接后继。系统映像实际 Authenticode 签名为 Valid，签署者 Microsoft Windows。V2 只允许这一已核进程树进入已批准的处置步骤，继续拒绝未列后继、身份不符、签名失效或历史原件变化。对两辅助进程只读查询，不主动停止。Windows 可能随父进程终止自动回收它们。

停止对象仍仅为原 Supervisor 31092 和原 Outer 39780，各至多一次。原管理员窗口保留，第三次 UNKNOWN 和原始文件保留。处置动作不启动第四次。实际处置回证确认后才可准备正式派发。此次仅批准带上述两个辅助实例的 V2 处置脚本。

V2 脚本 CC02_FOUR_PHASE_ATTEMPT3_CUSTODY_DISPOSITION_V2.ps1，SHA-256 bf95afdb896e83bc5e89a251e095a8716988dede7b0dd4bafd6d5a0016e7441c。已批准基线事件 SHA-256 3610fb63ca1184284b143316941203a5911083552f806ac4964030ff537d3700。

决定项 CC02_ATTEMPT3_DISPOSITION_ALLOW_TWO_VERIFIED_CONHOST。可明确回复 APPROVE、REJECT、REQUEST_REVISION 或 UNDECIDED。
