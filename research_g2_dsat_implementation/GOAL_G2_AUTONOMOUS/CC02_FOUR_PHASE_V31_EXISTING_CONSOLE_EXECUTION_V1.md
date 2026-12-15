# CC02 V31 唯一一次合成四阶段执行入口

已批准的资源 Profile 为 CC02-ONE-RUN-R2-1072-R3-393216-MONITORED-v1。源码、保护发布及单次实验授权沿用研究者现有明确决定。本文件提供已准备完成的现场操作，无新增审批决定。

实际包：CC02_FOUR_PHASE_FORMAL_PREDISPATCH_EVIDENCE_V1.json
长度：2220 字节
SHA-256：a50c5ba097067f77658be0b09260c220303df3013fe3300bce3a9933e66e206b

管理员窗口 PID 14132，出生 FILETIME 十进制字符串 134401493420937842。实际主令牌提升、映像、所有者和 Job 外状态见 V31_READONLY_BINDING_ACTUAL_V1。工具派生进程继承 Job，正式入口需要上述已核窗口来持有原创建进程和双路输出。此处只需要在该窗口执行下面的一条命令。

```powershell
& 'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_FOUR_PHASE_ADMIN_OBSERVER_LOADER_V6.ps1' -ExecuteFrozenRun -ExpectedHostPid 14132 -ExpectedHostCreated 134401493420937842 -ApprovedPackageSha256 'a50c5ba097067f77658be0b09260c220303df3013fe3300bce3a9933e66e206b'
```

执行一次后保留窗口，回到会话回复“已执行”。加载器以 CREATE_NEW 独立回证、现有静态单次门和保护 Master 约束重复发起。遇到报错或 UNKNOWN，保留窗口与原始结果，额度按实际启动消费，重跑次数为零。口令由获授权 WinCred 入口在正式门内读取，聊天和本操作均无需输入凭据。

正式外层的原创建句柄、退出时点、退出码、原始 stdout/stderr 和各自 EOF 由管理员观察器 V7 留存。固定回证路径为 CC02_FOUR_PHASE_ADMIN_OBSERVER_ACTUAL_V1.bin。保护 Master 为 C:\ProgramData\G2-CC02-SlotQualification-V1\verifier\after.json。当前两者都未创建。

R2 工作/收尾上界 928/144 次，读请求 2716403/518138 字节。R3 具名数据容量上界 392821/393216，具名句柄 48/48。R6 收尾写入上界 129687/131072；R7 共存 355520/524288。R5 是已批准的当前原件与原句柄监测准备资格，正式实际峰值和四阶段结果均为 NOT_RUN，须由唯一运行取得。

准备窗口、公开局部故障夹具及提升只读核验单列归档。正式四阶段启动 0，剩余 1，自动重跑 0。全部阶段真实通过且回证完整后才可完成 Goal。消费、终止、EOF 或资源不明时登记 UNKNOWN 并保管原拥有者。