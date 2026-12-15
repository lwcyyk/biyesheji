# G2-R59：来源、八类资源与平台

最小实际来源闭包尚未取得。本轮从冻结代码推导了重复校验代价，并用现存PE文件给出了明确条件排除，保留实际加载与来源准入的责任。

## 七加K读取及四角色复读

P成功admit完整读取7+K份材料：Policy、Approval、实施授权、SELF、Python exe、runtime证书、capacity证书及K份files。三个Child各再读取同一claim一次，总计31+4K次完整文件读取。

固定SELF/Python/实施授权小计B0=198135字节。令p、a、o、c为两份原文及两份证书长度，S为catalogue每次完整读取总长，L_A=C+2(p+a)，则四角色显式读取总量为

`4B0 + 10(p+a) + 4(o+c+S) + 3C`。

重合文件和重复读各自收费，cache检查及implicit loader/formatting另加。该式揭示了原文不只发生hex膨胀，还通过claim反馈到三个Child读取。

## 四DLL的条件排除

| 当前磁盘对象 | 字节 |
|---|---:|
| python312.dll | 6,985,520 |
| kernel32.dll | 861,992 |
| KernelBase.dll | 4,254,784 |
| ntdll.dll | 2,558,392 |
| 合计 | 14,660,688 |

只读PE导入名证实：exe依赖python312.dll/KERNEL32，kernel32依赖KERNELBASE/ntdll，KernelBase再依赖ntdll。所有文件哈希/机器类型已取证，未加载这些文件。

若这些名称解析为上述当前对象，并且完整来源证书将四个完整文件列入每role的files，四次读取下界为 **58,642,752**，超过联合32MiB **25,088,320**字节。代码要求四份role read_bytes之和≤32MiB，故该完整文件复读编译子域无法同时完成四个admit。

这是CONDITIONAL_SOURCE_REPLAY_COMPILATION_EXCLUSION。实际KnownDLL/API-set/加载对象映射及“必须进入files逐字节校验”桥接仍待证；没有用磁盘路径代替已加载对象证明，也没有默许把OS二进制改成免费外部信任条目。

## 旧704项的当前费用

旧投影总长70,126,955字节，超额36,572,523不变。R58的path_metadata每祖先仅lstat一次，所以一次完整普通文件读取为d+5；704项合计 **11,748次**，超10,000 **1,748次**。旧19,976来自先前2d+5 reader，本轮原样保存历史，并按当前源单列。

704项全部必需的命题仍未成立。当前完整K、SOURCE_REQUIRED_BYTES/CALLS为UNKNOWN；旧25项nlink、1份pth、7变化/5缺失及G4状态均保留，白名单未更改。

## 八类费用

| 类别 | 本轮有据分量 | 全界/批准 |
|---|---|---|
| R1 | 基础14发送/14接收/28消息记账；3恢复、1ARM及显式时钟/监督公式 | 全部未齐/null |
| R2 | 来源d+5；正常P输出94+3E次包装，E为Witness行数；Native基础与祖先EOF额外包络沿用并明确范围 | implicit/physical/外部费用未齐/null |
| R3 | 3Job/3Child、31注册handle条目及9继承stdio、9reader+1watchdog、8个P FileIO流；来源打开31+4K | CRT/锁/全对象未齐/null |
| R4 | 固定namespace独占创建目录2个；失败保留前缀0..2 | 完整其他隐式责任未齐/null |
| R5 | 属性/图像buffer65536、frame65536、stderr chunk4096、pipe提示总36864；canonical先构造后拒绝 | 全进程Working Set/RSS及外部P约束未齐/null |
| R6 | 显式helper前缀守卫≤2MiB；完整公式加入所有pipe/stdio/外部写 | 需求未齐/null |
| R7 | 8文件/8Producer；A精确方程、30失败路径及副本下界 | 完整需求未齐/null |
| R8 | 20/25/30及90/115/120条件准入；启动/延迟/epoch缺口已定位 | 活性/时限未证/null |

P正常输出I/O固定94来自目录准备9、8文件预开56、7份一次写各4步28及Witness close1，另加每行write/flush/fsync三步。来源、cache和隐式调用分开。

已注册Native+显式FileIO的保守role峰值P≤16、H_s/L_s≤9、W_s≤1；全域松界35仅限该组件。成功完整轨迹的已知handle条目次数可写79+4K，额外CRT/loader/锁仍未知。文件长度未被用来替代RSS。

## 平台信息

核读R15/R18/R48/R57既有清单后，没有取得当前可信Windows Build、会话或父Job状态。PE0x8664及旧AMD64解释器记录仅支持静态二进制前提。WINDOWS_BUILD_UNVERIFIED和EXISTING_JOB_STATE_UNVERIFIED保持。

已形成后置、未激活的平台信息采集申请；当前唯一活动后续任务仍为容量合同修复。没有通过临时Native/注册表/进程查询补造本机结果。
