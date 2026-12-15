# R56：管道创建进程身份的 ABI 对照

候选 ABI 在原 53 项接口后追加 `GetNamedPipeServerProcessId`、`GetNamedPipeClientProcessId`，两者只接受精确 4 字节输出缓冲；原编号和返回帧逻辑逐字节还原检查通过。严格 MSVC 编译通过，候选二进制 34304 字节，SHA-256 `b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f`。

在一次独立本机对照中，父方分别创建匿名管道及显式命名管道，将读端句柄继承到受保护 Python 3.12；父方写端在释放子进程前确认关闭。子进程经候选 ABI 查询四次均返回父方创建进程 PID，并以实际进程查询句柄确认其出生时间。两项无效柄控制保留 Win32 6，四项错误缓冲长度在本机调用前拒绝；测试柄和原进程柄关闭、子进程退出 0、双路 EOF 均记录。[原始回证](R56_ABI_PIPE_PEER_ID_CONTROLS_V1/actual.json) · [独立审计](R56_PIPE_PEER_ID_ABI_AUDIT_V1.json)

API 文档针对 `CreateNamedPipe` 创建的句柄，匿名管道虽在本机返回了结果，正式路线仍须满足已定义的平台前置。返回值绑定管道创建进程，不代表每个实际写入者；授权、发送端独占、进程活期、来源及保管者死亡处置仍待建立。[Server API](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getnamedpipeserverprocessid) · [Client API](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getnamedpipeclientprocessid)

固定 16 项回证在最长 PID／FILETIME 下原为 4046 字节。只增加发行者出生时间时为 **4086／4096 字节**；同时增加发行者 PID 为 **4110 字节**，超出 14。若从已核实际管道取得创建 PID，可讨论省去报文中的重复 PID，但该设计尚未接入正式角色。候选 ABI 当前仅用于独立对照，正式预算抵扣 0；Native 启动 0 次、剩余 1 次。
