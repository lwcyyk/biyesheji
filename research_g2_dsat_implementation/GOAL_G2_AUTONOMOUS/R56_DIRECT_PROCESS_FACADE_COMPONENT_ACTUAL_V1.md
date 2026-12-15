# R56 进程身份与令牌查询直接组件

候选通过直接 ABI 查询进程时间、映像、Job 状态和令牌字段；令牌 SID 指针须落在对应返回缓冲区内才可解析。令牌打开与关闭保留各自返回帧，关闭结果不明时不自动重试。该实现使用既有 Windows 接口和有界解析，未提出新的研究机制。

[同一进程柄对照](R56_DIRECT_PROCESS_FACADE_COMPONENT_V1/compare_actual.json)显示，候选的进程指纹和令牌字段与冻结 SDK 一致；当前样本为普通主令牌、非 AppContainer、无包 SID、能力数 0。两个越界或空 SID 指针对照被拒绝。该对照加载 ctypes 作为参照。

[独立合成进程对照](R56_DIRECT_PROCESS_FACADE_COMPONENT_V1/actual.json)在未加载 ctypes 的进程中完成同类查询。令牌打开返回后注入异常时，原始结果保持 UNKNOWN，保留帧中的已返回柄被显式关闭一次；关闭返回后注入异常时，保留帧证实该次关闭返回成功，未再次关闭。该进程退出码 0，外层 `communicate` 完成。

进程指纹加令牌查询的局部账为 13 次调用、2672 字节读取请求；其中令牌打开及 SID 转换沿用冻结 SDK 的保守三次调用收费。启动、来源读取、Python 对象和保留帧、监督与失败收尾仍须纳入全链账。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [直接查询候选](R56_DIRECT_PROCESS_FACADE_COMPONENT_V1/process_facade.py) | 6291 | `8accee5866dc9e06160e6ac22fa98e3ad2e98f38777caaae93ff00422d326c34` |
| [同柄 SDK 对照](R56_DIRECT_PROCESS_FACADE_COMPONENT_V1/compare_actual.json) | 2963 | `f8b866be0bf37553e97fc7780daf8cb100de898d77ce3100ad3117c2c105f388` |
| [无 ctypes 进程回证](R56_DIRECT_PROCESS_FACADE_COMPONENT_V1/actual.json) | 1632 | `15996b1e8a30a3f24e8d511b9a6e53377e58edebff9fb6ba5e3f26efc01ad883` |

提升令牌、AppContainer／能力非空、真实异常恢复权源、SDK 整体接入及来源连续性仍待验证。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
