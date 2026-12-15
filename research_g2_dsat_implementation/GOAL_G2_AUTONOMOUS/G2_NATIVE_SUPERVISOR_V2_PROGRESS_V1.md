# G2 原生监督入口 V2 的实际组件结果

本轮为 progress。目标服务保持 active；G2 总体验收为 INCOMPLETE。CC02 两案156项结果继续复用。正式 Native、R56 14/20 与原28/54运行均为0。

## 已完成的工程及来源

| 文件 | 结果 |
|---|---|
| D:\毕业设计\auth-lifecycle\native\g2_native_supervisor.c | C1标准移植，SHA 64e8a537ec4c04d6f2f89686dc3ddff42d237ebb8a9d73553e5cf8a45b0cf4c8；源码、8次编译快照及首次退出2回证均保留 |
| D:\毕业设计\auth-lifecycle\native\g2_native_supervisor_v2.c | V2接口适配，SHA f5ca5a295c5d6dc1e0c656197bbf2e66069e409f67e6a532b6778f3b13044358 |
| D:\毕业设计\auth-lifecycle\scripts\build_g2_native_supervisor.ps1 | C1源绑定 /W4 /WX、静态CRT、UTF-8 BOM 构建 |
| D:\毕业设计\auth-lifecycle\scripts\build_g2_native_supervisor_v2.ps1 | V2同等构建及独立输出命名空间 |
| D:\G2-CC02-FormalHostCode-V1\g2_native_supervisor_v2.exe | 245248字节，SHA 27ee7a283c5e72ce6ed67c8f05dac170433c78fcd30127627417cc664ae6fa95；BA owner、受保护DACL、普通令牌RX，CREATE_NEW发布 |

独立 PE 解析仅得到 KERNEL32.dll、ADVAPI32.dll、bcrypt.dll 三个直接依赖。原始 P、原 R62、旧 Python S、旧ABI、C1及所有保护副本保留原字节。当前实现属于既有标准 Win32 工程移植，新增研究机制及创新分离主张为0。

## 原停点和真实修正

C1组件入口 PID49672 已由原句柄确认退出2，组件目录查询为 FileNotFoundError/Win32 2。该入口的独立早期回证缺失，具体原停点保留 UNKNOWN_PRE_ROOT；CLI固定为组件模式，正式 Native 创建为0。

复用精确 C1 前置函数的独立只读诊断实际触发 ACTUAL_PRIMARY_ELEVATION。真实管理员 token 为 primary1/elevation1；Windows linked token 为 impersonation2/elevation0、SecurityIdentification(1)。同一 linked token 复制为 primary 返回1346，拒绝回证保留，诊断未将所得令牌赋给任何进程或线程。

V2的识别级令牌用于 AccessCheck。MIC实际对照采用自有LUA primary的独立副本，将该新副本降为medium，再取得SecurityImpersonation(2)对照；当前S线程短时模拟该副本并执行RevertToSelf。P创建仍使用原有自有LUA primary的high-integrity/elevation0条件。现有用户和进程primary令牌保持。对照token的来源明确登记DERIVED_OWN_LUA_MEDIUM_COMPARISON_TOKEN，其证据范围与额外活体普通宿主分开。

## V2固定组件的实际回证

主回证为 G2_NATIVE_SUPERVISOR_COMPONENT_V2\supervisor_receipt.json；独立原句柄入口为 G2_NATIVE_SUPERVISOR_COMPONENT_ENTRY_ACTUAL_V2.json。S PID40916、创建FILETIME134402935982014642，原句柄确认退出0。固定子进程 PID43284、创建134402935984755218、退出134402935985265585，原句柄确认退出0。

- 原生P主入口、admit/controller、R/O/I创建均为0；一个Guardian、一个固定组件子进程。
- Guardian total=1、active=0；创建时成员关系和角色令牌检查完成。
- 原stdout为 {"z":0}，stderr为 {"z":1}，各7原字节。完整SHA、File ID、同物结束核验和两个regular-file EOF均确认。单物锁在真实写者终止之后释放，原文分别保存在outer_stdout.raw、outer_stderr.raw。
- 进程和原主线程的真实label原字节均保留，RID12288、mask3（含no-write-up）；原线程ID46944。medium对照分别请求process VM_WRITE、VM_OPERATION、CREATE_THREAD、WRITE_DAC及thread SET_CONTEXT、SET_INFORMATION、WRITE_DAC，七项均返回5。
- 组件子进程 lifetime working set11788288，private commit6782976。S自身完整生命周期峰值继续待证。
- 218字节一次性消费记录经过CREATE_NEW、同物回读和实际目录Flush，发生在组件创建之前。Windows重启后的恢复与回滚资格仍属于完整后续证明。

组件协议判定为 PASS_FIXED_COMPONENT。完整正式Host/G4/R1–R8资格保持UNKNOWN。

## 同一组件的计费及来源

以下后缀是审定源码的成功路径推导，由独立原S句柄退出0佐证；前413条操作实际保存在原回证。该推导与原始运行时计数分列。

| 项 | 原回证前缀 | 最终回报及最后关闭后缀 | 同次结果 |
|---|---:|---:|---:|
| 已计选定工作操作 | 297 | 0 | 297 |
| 已计选定收尾操作 | 116 | 34 | 150 |
| 已计选定操作总数 | 413 | 34 | 447 |
| 工作读取请求字节 | 438435 | 0 | 438435 |
| 收尾读取请求字节 | 28560 | 33243 | 61803 |
| 读取请求总字节 | 466995 | 33243 | 500238 |
| S接受的正文写字节 | 218 | 31018 | 31236 |
| 加入两份子进程原文 | 14 | 0 | 总接受31250 |
| QPC显式查询 | 1241 | 102 | 1343 |
| 已知句柄 | 12 | 成功路径全部关闭 | 0，依赖原S退出0 |

当前所选操作计量中，工作剩903、收尾剩186，工作读剩610141、收尾读剩462485。原自回报长度31018，与固定点及逐块写／流式回读／关闭的后缀公式相同。

辅助入口另列：QueryPerformanceFrequency为1，SetLastError/GetLastError合计894。把源码中具名的Win32入口按调用数合计得到2685，包含447选定操作、1343 QPC、1 QPF、894状态捕获。该数涉及R1及R2不同维度，不能直接冒充447或与其重复计价。当前计量准入尚需明确辅助入口的完整native分量，并纳入CRT、loader、shutdown及外侧入口；完整R1–R8证书继续为false。

实际V2操作之后加载11个映像。相对已有四角色外部映像集合，新增本EXE245248及apphelp.dll678520，共923768字节。在先前有利四角色前缀29830903上，得到条件前缀30754671，距32MiB余2799761。这一余量尚需支付准确输入、证书、元数据、原P隐式导入与显式复读、IPC、失败及最终收尾。完整G4/source-read判定保持待证。C1首次冷清单使用FILE_ID_INFO原生字节hex；后继统一成既有卷号数值hex加File ID的格式，原清单原字节保留。

## 直接下一门

1. 补齐S的完整持久字段：实际S身份、原退出FILETIME、S lifecycle peak、QPC频率与epoch、Guardian原提交／读回结构以及外围原句柄和最后计数。当前源断言、实际字段和待补字段分别保留。
2. 完成所有辅助native、R1时钟、R2 I/O／native分量及失败收尾的同单位计费和硬准入；保持2MiB、32MiB和原10000明示I/O guard。
3. 按当前P及精确输入闭合B–H正常／首次失败／完整原文／全部外层记录的同次R6/R7，并核清隐式来源读取。原CC01数学结论继续复用。
4. 全部门有真实证据后冻结一次正式Native场景，随后推进R56和原28/54。原八类默认额度仍为null；正式运行次数仍为0。现有授权覆盖后续工程，研究者当前无需重复审批。
