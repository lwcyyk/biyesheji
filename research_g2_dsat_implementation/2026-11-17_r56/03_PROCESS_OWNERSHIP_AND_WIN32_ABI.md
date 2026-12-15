# G2-R56：进程、所有权与Win32 ABI

Native代码以冻结R55 Win32声明为惰性文本参考，另复核R47出生Job list接口。没有import旧模块或修改它们。H将O active上限改为2，并增加Job basic accounting48B与2项PID列表24B声明。

## 出生归属

H在所有审批门之后创建O，配置kill-on-close、active2、无breakaway及获批commit额度。CreateProcessW同时设置HANDLE_LIST 0x20002和JOB_LIST 0x2000D，CREATE_SUSPENDED/NO_WINDOW/UNICODE，显式继承3个stdio句柄。O Job句柄不继承，H故障退出时不被子持有者阻断最后句柄关闭语义。

L process/thread原生成功返回后立刻保留，核对PID、创建ticks、固定Python映像和O成员。等待不可变派生文件完整写入、重新核对成员、resume count=1后才恢复。现有L创建W不使用breakaway，W出生继承O，随后在L内部绑定I并验证再resume。

此源码顺序在ROOT已合格、SDK及nested Job语义成立时排除L/W用户代码先于监督的窗口。当前ROOT、实际OS/loader和H自身preinit保障未验证，因此全局R56_UNSUPERVISED_EXECUTION_WINDOW_EXCLUDED仍为false，不能登记实际宿主资格。

## ABI声明

采用Windows AMD64：HANDLE/ULONG_PTR8，DWORD4，WORD2，int648，native alignment。SA24、FILETIME8、IO48、BASIC64、EXT144、SI104、SIX112、PI24；新增ACCOUNT48、PIDS24。函数argtypes/restype延迟绑定System32 kernel32，sizes与错误分支写入源码但没有实际构造或调用。

BOOL、HANDLE、Resume1、Wait0/258、GetExit非259、attribute查询122及pipe EOF109分别处理。不能把R45/R47静态模型当成本轮ABI运行结果。

## 所有权与部分失败

H拥有O/L/pipe端点和自身writer；不关闭pseudo handle、ROOT权限或L拥有的I/W句柄。失败时仅Terminate O并wait/query，进程未确认退出、原生ack未返回、ownership记录不确定或close失败均保留UNKNOWN/BLOCKED。

Native.pending_api、ownership_unknown及close_attempted记录部分初始化和未确认动作，失败数值句柄不自动重试。Native清理与证据stream关闭分别核对；物理close/退出效果和OOM全域均无实测保证。

HostBudget使用外层ROOT单调起点的90/115/120；内层从L出生前起20/25/30。L开始还须有完整30秒可用窗口，适用截止取更严格者，不追加grace。阻塞native/file调用和ROOT自身失效由外部保障承担，严格120秒完成继续UNPROVEN。
