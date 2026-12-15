# R56 合成交接的证据封存与驻留处置

对 V234 的自有合成夹具执行一次处置。先从外层观察者复制指向保管父进程的同一进程对象，从父进程复制指向已终止子进程的同一进程对象，并核对 PID 与完整创建 FILETIME。父进程 PID 9504 当时仍活体；子进程 PID 8756 已退出 1。另对合成摘要文件建立同物只读守卫，核对 File ID 和内容与合成 manifest 的摘要相符，守卫保持到父进程终态。

在任何处置前，已把原先非消耗式复制的 374 字节前缀和摘要封存。随后从两个候选管道对象各作一次有界读取：句柄 580 返回 Win32 109、正文 0；句柄 592 返回 374 字节，逐字节与预存前缀一致，下一次 1 字节读取返回 Win32 109。读取得到的原字节另以独占文件同步保存。两路候选句柄的 stdout／stderr 归属缺少独立句柄绑定，因此仍标为候选，不能把它们提升为正式两路归属证明。

在上述证据保存、子进程终态和父进程身份再次确认后，使用外层持有的同一父进程对象的副本，**仅对该驻留合成夹具父进程**发出一次 `TerminateProcess`，处置码 1380929364；父进程随后真实终态。子进程同一对象副本一直持有到父进程终态后，仍确认退出 1；本次取得的进程、管道及文件守卫句柄均记录关闭返回。父进程因被处置而退出，内部原子进程句柄没有独立 `CloseHandle` 返回回证，该项继续 UNKNOWN。

原外层会话 `1560` 随后结束：以原进程柄确认父进程退出码 1380929364，stdout、stderr 各自 EOF，外层原柄关闭返回。外层结果 `FAIL_OR_UNKNOWN`，原 Win32 32 所在具体 API 仍未证；该合成交接的历史结果继续 **UNKNOWN**。没有重新启动这组交接。

## 追加日志的历史字节

V234 锁定时，仍在运行的 `postbirth.outer.journal.jsonl` 为 233 字节，SHA-256 `56a4d35d6ab84365e8ce0c93b6ae64e39a2c9e7b4eb89a0102a3ecf8624716fc`。本次外层终态使它追加至 536 字节；前 233 字节 SHA 与 V234 完全相符，已独立保存原始前缀快照。旧 SOURCE_LOCK 没有重写，本事件同时引用前缀与最终日志，明确该文件属于运行中追加日志。

处置对象仅为本轮普通账户合成夹具。未运行 V2 草稿、R56 14／20、原 28／54 或正式 Native；正式 Native 已记录 0 次、剩余 1 次。另一独立的 V228 UNKNOWN 未改变。

- [逐步处置记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_POSTBIRTH_CUSTODY_DISPOSITION_V1/disposition.journal.jsonl)
- [候选管道 374 字节原始数据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_POSTBIRTH_CUSTODY_DISPOSITION_V1/pipe_592.raw)
- [外层原进程终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BOOTSTRAP_COMPONENT_V1/postbirth.outer.terminal.json)
- [V234 时日志原始前缀](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_POSTBIRTH_CUSTODY_DISPOSITION_V1/postbirth.outer.as_of_v234.snapshot)
