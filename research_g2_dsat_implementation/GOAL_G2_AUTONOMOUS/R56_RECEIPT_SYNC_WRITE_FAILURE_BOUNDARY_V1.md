# R56：接收前同步写入的时限边界

V383 夹具在 W 等子进程挂起时，先对匿名管道同步写入回证，再恢复角色并启动其 30 秒轮询计时。所用 `CreatePipe` 参数 8192 字节是缓冲建议值；文档说明，缓冲满时匿名管道同步 `WriteFile` 会等待读取。因读者此时尚未恢复，现有源码和四次成功样本不足以证明该写调用具有 R8 时限。这个结论是 API 允许的条件路径，未观测到实际卡死。[CreatePipe 文档](https://learn.microsoft.com/en-us/windows/win32/api/namedpipeapi/nf-namedpipeapi-createpipe) · [源码顺序及摘要](R56_RECEIPT_SYNC_WRITE_FAILURE_BOUNDARY_V1.json)

另外，`CreatePipe` 失败时输出槽内容未定义；现有合成夹具的公共收尾会尝试处理这两个槽。尚未观察到真实创建失败或错误关闭。后继应在创建返回不明确时保留 UNKNOWN，避免把未确认槽当作已获得的句柄。

拟采用的标准工程对照是在独立写线程上执行同步写，超时后发出 `CancelSynchronousIo`，再独立等待线程实际终态并保留缓冲；取消请求本身不代表操作已结束。该对照会新增线程、句柄及等待费用，未知终态继续保管，不抵扣正式预算。[CancelSynchronousIo 文档](https://learn.microsoft.com/en-us/windows/win32/api/ioapiset/nf-ioapiset-cancelsynchronousio) 正式 Native 启动 0 次、剩余 1 次。
