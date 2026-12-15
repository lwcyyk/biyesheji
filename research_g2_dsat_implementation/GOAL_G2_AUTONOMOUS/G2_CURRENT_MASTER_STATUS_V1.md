# G2 主线当前状态：直接 ABI 首个实测里程碑

CC02 正式两案已通过 156 项验收。完整 G2 主目标继续开放；当前推进标准 Win64 ABI、G4 与 B–H、真实 Job，以及原 14/20/28/54 回归。

三份工程源已新建，原 R62 原字节保留，admit/validate_limits/controller/entered_main/main 的 AST 保留。C 通过 /Zs /W4 /WX 和原 67 项 SDK 断言；派生缓冲及原回值的 14 项纯内存对照通过。

实际一次构建得到 23040 字节 pyd，SHA-256 a6ec7723d0c756221e05a3d152b4c4a859a69ef6538a5e187771704a8b7b2953。独立 PE 解析与 dumpbin 一致；真实 4 DLL 依赖已列明，旧两导入的静态夹具费用未冒用。

首次物理保护副本普通读取允许、缺执行权限，module_from_spec 返回 Win32 拒绝访问；原 UNKNOWN 回证保留。新叶名以相同原字节发布只读可执行权限，实际映射、同物句柄、File ID 和完整 SHA 通过；当前进程的 PID、FILETIME、映像及 NULL 句柄真实 LastError6 共 5 次组件查询通过。

独立有界外层监督的自有管道对照通过 7 次真实组件调用。CreatePipe 的两输出先存 C 槽，再在 Python adoption 边主动抛 MemoryError，两个原 HANDLE 仍可恢复。阻塞 ReadFile 时主线程 WriteFile 得到执行，完整 7 字节匹配；写端关闭后读取确认 109/EOF，两端均关闭，读线程终结，外层退出0、stdout/stderr 各 EOF。该实验只涉及自有固定数据，原 Policy/Approval 读取0、Job对象0、子进程0。

当前实际覆盖 24 个接口中的 9 个不同接口。其余 15 项、真实并发 Stop/Wait、首次失效的已保存槽接入收尾，以及完整四角色 G4、B–H、R1–R8 仍需完成。原 Native 全部额度继续 null，两个固定执行授权标志保持 false。真实资格 Job 场景及业务回归仍为0次。

当前没有新的例行源码/构建/组件核验审批等待；继续复用研究者的全权实施授权。所有运行均以实际主体、确切对象与资源边界推进，不把组件对照当作完整 G2 验收。
