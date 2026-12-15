# G2-R58：Win32 ABI与所有权

24个显式Native接口均属于R57冻结集合。标准库导入仅包含授权的15项，subprocess只用于固定argv的Windows转义。未增加PeekNamedPipe、TerminateProcess、取消I/O、提权或ETW接口。

## ABI声明

WindowsAMD64 LLP64：HANDLE/SIZE_T/ULONG_PTR为8字节，DWORD/BOOL为4字节，WORD为2字节，wchar为2字节。纸面结构布局为：SA24、FT8、IO48、BASIC64、EXT144、SI104、SIX112、PI24、ACCOUNT48，容量为3的PIDS结构32字节。

所有签名、源行及结构依据见R58_WIN32_ABI_AUDIT.json。ctypes与System32 kernel32惰性加载位于明确运行路径，构造时才检查结构sizeof及函数符号。本轮没有构造ctypes对象或调用任何目标API。

CreateProcessW使用固定application、可变Unicode命令/环境、SIX和挂起/扩展启动/Unicode/无窗口标志。HANDLE_LIST=0x20002；JOB_LIST=0x2000D，属性数组保持到Delete；计长查询要求false/122。Resume前值必须1；Wait0/258区分；退出259维持未知。

## P的独立只读查询

P为L_s/W_s请求PROCESS_QUERY_LIMITED_INFORMATION、SYNCHRONIZE和PROCESS_DUP_HANDLE，随后按PID/ticks/image重新匹配。DuplicateHandle仅复制JOB_OBJECT_QUERY=0x4，不继承、不关闭原始句柄，options=0。所有这些权限都须在实际普通用户环境可用，访问拒绝立即停止，没有自动提权或breakaway回退。

R/O/I的标签、创建者identity、局部handle及创建顺序形成这次程序的对象关联。P的受限副本查询和Child声明分别记录；全局不可变Job对象ID未取得。QueryInformation NULL/any-job的有限含义沿用R57，指定成员证明使用P持有的明确R/O/I句柄。

P先实际核验当前进程不在新R内，并在Barrier前再次核验。P处于其它祖先Job的可能性仍需平台条件；它没有成为完整ROOT资格证书。

## 所有权与清理

P拥有R、直接H_s进程/thread和管道端点、两份observer进程handle及临时O/I查询副本。H_s拥有O和L_s；L_s拥有I和W_s。继承stdio由子进程CRT持有，Native不直接关闭这些borrowed条目；GetCurrentProcess伪句柄也不关闭。

显式成功创建的注册handle条目合计31，另有9份Child继承stdio条目。P/H_s/L_s各自注册峰值纸面上界9，W_s为0；P还有8个预打开FileIO流。全域内核/CRT/线程/锁对象仍缺完整界，不能把9解释为全进程handle总量。

Native在任何可能失败的日志操作之前登记CreateProcess/CreatePipe/Job/Open/Duplicate返回的所有权。失败返回或ACK未知保持ownership_unknown/pending，失败数值句柄不会被猜测性重试关闭。cleanup还能发现spawn或import尚未返回给调用者的保留process handle，并将未取得的身份标UNKNOWN。

关闭reader/watchdog相关句柄前须线程已退出，且无pending read；否则隔离并阻断成功。部分Assign I失败时，W_s保持挂起且仍依赖已继承R/O的祖先保护；P的R终止责任持续。此路径不增加原申请外的直接终止API。

## 官方来源

复用R57的JOB_LIST、nested Jobs、Assign、IsProcessInJob、Wait/GetExit、Close及AMD64规范。本轮补取DuplicateHandle、OpenProcess、ReadFile、WriteFile官方正文并保存SHA/时间/版本于sources/OFFICIAL_ADDITIONAL_REFERENCES.json。

文档明确同步ReadFile/WriteFile可阻塞，管道提示容量与完整时限不同；源码通过reader和独立deadline线程分离进展，实际停止、线程退出和持久化时延仍需OS及故障模型证据。没有凭API存在升级实际归属资格。

初始P∉R查询未获确认时，源码拒绝创建Child，并隔离已取得的R句柄；cleanup跳过对该未知域的显式Terminate和Close，保留不完整状态及外部P退出责任。
