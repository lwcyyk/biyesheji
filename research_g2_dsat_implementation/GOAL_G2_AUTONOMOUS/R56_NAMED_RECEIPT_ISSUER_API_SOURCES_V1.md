# Win32 来源与本次观测范围

2026-12-01 查阅 Microsoft Learn 两项 API 的 Pipe 参数说明，均要求句柄由 CreateNamedPipe 创建：
“A handle to an instance of a named pipe. This handle must be created by the CreateNamedPipe function.”

- https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getnamedpipeclientprocessid
- https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getnamedpipeserverprocessid

本候选使用 CreateNamedPipe 的入站服务端对象，经缩减权限复制/继承交给接收方，
由接收方查询客户端 PID。实际写入在守卫进程自身的有界线程中完成，写端不进入接收角色的继承清单。
正常令牌局部对照已确认原创建者/客户端同一进程、关闭后 PID 和 EOF；它没有证明正式发行者权源。

另一个正常令牌对照观察到 GetKernelObjectSecurity 成功、描述符有效且实际长度 204，
LengthNeeded 为 0。该事实仅按本次管道对象观测登记。失败的提升守卫仅留下通用 ROLE_PIPES/535，
当次 Boolean/LengthNeeded 没有逐项封存；V3 修正已证会错误拒绝这一有效返回的判断，仍须取得新版本真实回证。
