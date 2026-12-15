# CC02 单次正式尝试：失败回证验收

裁决为 **FAIL_FORMAL_ATTEMPT_BEFORE_FIRST_PHASE**。正式尝试已经发出 1 次，剩余 0 次，自动重跑 0 次。完整四阶段尚未完成，Goal 保持未完成。

## 四阶段真实状态

| 阶段 | 实际状态 | 原始回证情况 |
|---|---|---|
| ObserverBefore | NOT_RUN | Receiver 的 phasesObserved=0；没有该阶段的原创建身份、输出或 EOF |
| Writer | NOT_RUN | 同上；没有写入 SYN_A.raw 或 claim 的阶段回证 |
| Recovery | NOT_RUN | 同上；没有进程重建后的消费状态实测 |
| ObserverAfter | NOT_RUN | 同上；没有最终普通角色验收 |

Controller 的正式尝试已经创建，Worker 在项目入口之前失败。阶段数为零不恢复本轮唯一额度。

## 原始执行与封存证据

独立管理员观察器持有的外层原进程为 PID 16380，创建 FILETIME 为 134401737783163231，退出 FILETIME 为 134401738985067084，退出码 2。stdout 和 stderr 均为 0 字节，两个 EOF 分别确认为 true。父回证记录 OriginalsReleased=true。ARM 摘要、最终记录摘要与物理 Commit 标记均独立复核通过。

Supervisor 原进程为 PID 10136，创建 FILETIME 为 134401737784926520，退出码 2。其原 stdout 为 262 字节，原 stderr 为 0 字节，两个 EOF 与收流 settled 均为 true。原 stdout 报告 status=2、SUPERVISOR_ISSUE_UNKNOWN、unresolvedCustody=false。

Receiver 记录原 Worker 的真实终态和退出码 **0xC0000135（STATUS_DLL_NOT_FOUND）**，创建 FILETIME 为 134401737786663425，退出 FILETIME 为 134401737787289306。该失败头没有持久登记 Worker PID；该值继续 UNKNOWN。Worker 尚未完成认证通道握手，其两条协议通道 EOF 缺证。该缺口与四阶段零启动分别登记。

| 原件／归档 | 字节 | SHA-256 |
|---|---:|---|
| CC02_FOUR_PHASE_ADMIN_OBSERVER_ACTUAL_V1.bin；只读归档 ONE_RUN_PARENT_RAW_ARCHIVE_V1.bin | 1352 | c5a0b1b7d376d2e8cdaa5d8103a32690d989ea078f6aca373b350c8b5feacaef |
| 保护目录 verifier\after.json；只读归档 ONE_RUN_MASTER_RAW_ARCHIVE_V1.bin | 131072 | 50112e57bb020d7e1a2ba9bf90c2b56fe264d49c092518db60011226d94d65f9 |

原件的卷号和 File ID 由同一读取句柄在读前、读后核验，原字节、名称和保护 ACL 保留。父回证 File ID 为 310941663a4166ea567d1b00000002000000000000000000；Master File ID 为 b15eeaec8deaec5eecca0300000007000000000000000000。

Master 的 Arm、源目录、三个源成员及外层紧凑原始记录摘要均通过复核。实际 scope 和两个 Controller 的各自原始 stdout/stderr 已单独提取，原二进制仍是权威证据。接受审计为 CC02_FOUR_PHASE_ONE_RUN_ACCEPTANCE_ACTUAL_V1.json；归档清单为 CC02_FOUR_PHASE_ONE_RUN_RAW_ARCHIVE_MANIFEST_V1.json。

## 已证缺口与归因范围

直接 PE 导入表含 libwinpthread-1.dll。五个实际搜索位置均按只读原生接口确认该叶缺席：应用目录、System32、System、Windows 及合成工作目录。编译器目录拥有该 DLL，但冻结 PATH 为 C:\Windows\System32;C:\Windows，两个创建接口均保持该环境。正式入口在 wmain 以前处理静态导入。

这是确定的来源准入遗漏，和实际 STATUS_DLL_NOT_FOUND 一致。当前捕获和既有 Windows 事件没有提供加载器认定的具体缺失 DLL 名称，所以精确 DLL 归因保持 supported/unknown 边界。此前公开负载的环境覆盖不足，原 R5 公开样本不能证明这一冻结启动条件。

## 实际资源与清理的证明范围

当前直接可恢复的父计数为封存前工作 22 次、尾部 9 次；加载器另有 3 次。封存后的最终 CounterSummary 和 Close 返回确认继续等待同一控制台 LastResult。Receiver 实记工作 14 次、收尾 9 次，Supervisor 原报告中的 Authority 为 7 次、Entry 为 23 次。不同 Meter 的归属有包含关系，完整全局实耗继续 UNKNOWN，保留全部局部计数，避免直接相加。

三个 Controller 的原峰值有记录；四阶段及四角色工作负载尚未出现。完整实际 R3/R5 峰值、全路径读写总额和四阶段恢复结果均缺证。失败既不能证明这些预算实际超限，也不能支持目标验收。

父记录宣告原子创建对象和两路流已释放；Supervisor 报告没有未决保管。审计时相应 .NET／Worker 进程列表为空，管理员窗口保留。保护 Master 和所有证据文件保留原位。当前源代码、ACL、正式原件均未改动。项目凭据读取为零的结论依据 pre-entry Loader 失败和零认证握手，区别于对系统内部行为的测量。审计与归档 I/O 在正式运行之后单列。

## 已完成的最小静态补救比较

使用原 C++ 冻结源码，只增加通用链接选项 -static，生成独立的链接比较产物。其非系统直接动态依赖为零；长度 730856，比原件增加 75124。现有 150681 字节块下的源读取仍为 5 笔正文加 1 笔打开。比较产物调用次数为零，没有替换 V17，也没有接入正式链。其当前文件名不符合原托管 VerifyHost.Image，正式资格为 false。

比较产物 SHA-256 为 d6207317cb2cc615151c05a2733b51054b09db7f24aeb306301f0a042a66000b。证据为 CC02_FOUR_PHASE_NATIVE_STATIC_LINK_COMPARISON_ACTUAL_V1.json。此比较只支持后续修复选择，不等价于运行通过。

下一项最小工程任务为统一接入静态依赖修复、冻结新的尝试证据叶和来源链，并完成增量资源账。已使用的 Master、独立回证及额度保留。新的正式运行需要独立追加额度；当前执行额度为零。
