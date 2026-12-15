# R56 合成交接驻留核对与 V2 静态草稿

V234 的外层工具会话 `1560` 仍在运行，保管父进程 PID 9504、创建 FILETIME `134404910021064765` 的独立句柄等待返回 258，退出码为 259。子进程 PID 8756、创建 FILETIME `134404910022469733` 的独立查询返回终态、退出码 1。以上查询句柄各自关闭返回确认；父进程继续持有子进程原柄。

对该父进程内两个候选管道句柄做非消耗式 `NtQueryInformationFile`／`PeekNamedPipe`：句柄 580 返回原始管道状态 4、可读 0，Peek 返回 Win32 109；句柄 592 返回状态 4、可读 374，Peek 仍可见 374 字节。此前已在不消费管道的情况下复制全部 374 字节，内容包含该合成子脚本的等待断言。微软对 `FILE_PIPE_CLOSING_STATE` 的定义是管道正在关闭；状态 4 不独自证明两路已由原读者读取并封存。stdout／stderr 句柄归属仍是候选，原流没有被本次查询消费。[Microsoft FILE_PIPE_LOCAL_INFORMATION](https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/ntifs/ns-ntifs-_file_pipe_local_information)

首次管道查询打开进程时未请求 `SYNCHRONIZE`，进程等待返回 `WAIT_FAILED`；后继以所需权限独立核到上述 0／258 结果。两条记录均保留，不能把前一次失败记为终态证据。V234 的 Win32 32 仍只定位在子进程创建后、发布确认之前；共享冲突是已由独立夹具支持的候选原因，原日志不足以定位具体 API。原合成交接保持 **UNKNOWN**，无自动重跑或停止。

## V2 未运行草稿

根据 V234 已完成的共享语义对照，V2 在写柄存在期间另行打开同一文件的只读文件对象，再从该只读对象复制继承句柄。待摘要写入、flush 和写柄关闭返回后，建立无写共享守卫，再释放接收者；独立只读原柄和守卫继续保管到子进程终态。草稿增加逐步骤日志，防止同类异常只能定位到大段代码。读端初始偏移和整个出生后交接仍需真实对照；该草稿不代表已通过正式 ACL、可信发行者或 Python 初始化前来源连续性。

相对 V1 具名成功路径，草稿多一个独立 `CreateFileW`、两次 File ID 查询和一个读柄关闭，移除原写文件对象的 `SetFilePointerEx`；另增六次日志追加，每次涉及打开、写入、fsync 和关闭。这里是源码调用差额，实际字节、失败分支、临时缓冲与时钟仍须计入各资源账。V2 源码 **6,796 字节**，SHA-256 `a1dc3c3dd586a6ab5b0df31d07549ef73a43053968ae927d96734a95527319f2`，仅做语法及静态范围检查，**未运行**。

R56、原 28／54 和正式 Native 本轮均未启动；正式 Native 启动记录 0 次、剩余 1 次。G2 保持未完成，V228 的独立 UNKNOWN 同样保留。

- [原管道非消耗式前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BOOTSTRAP_COMPONENT_V1/postbirth.peek_inspection.json)
- [管道状态原始查询](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BOOTSTRAP_COMPONENT_V1/postbirth.pipe_local_inspection.json)
- [进程等待权限更正](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BOOTSTRAP_COMPONENT_V1/postbirth.liveness_v2.json)
- [V2 静态草稿](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_POSTBIRTH_DRAFT_V2/postbirth_parent.py)
