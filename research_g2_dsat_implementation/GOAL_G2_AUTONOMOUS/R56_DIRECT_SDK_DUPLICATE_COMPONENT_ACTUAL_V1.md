# R56 直接 SDK 本地与远程句柄复制组件

直接 SDK 后继增加当前进程内的只读句柄复制、远程目录句柄复制及链接普通令牌的前置核验。普通角色调用令牌链在派发前拒绝；合成的错误提升声明也因返回链接令牌的实际属性不符而拒绝。[本地对照](R56_DIRECT_SDK_COMPONENT_V7/actual.json)中，复制后的文件柄与原柄 File ID 一致、继承标志符合请求，相关柄均已关闭。提升角色的成功链仍待验证。

[远程合成对照](R56_DIRECT_SDK_COMPONENT_V7/transfer_actual.json)中，监督者持有原接收进程柄，并与按 PID 打开的进程柄核对创建时刻及映像后，派发一次非继承目录柄复制。接收端报告同一 File ID 并关闭其柄，随后退出 0，stdout 和 stderr 分别 EOF；监督者的原进程柄及已跟踪本地柄关闭。重复派发被入口拒绝。该测试的接收端和回证通道属于合成夹具，远程记录仍为 `REMOTE_ISSUED_UNCONFIRMED`，正式 ROOT 的独立接收权源及确认未获证明。

V7 按 `Bridge` 锁、SDK 锁的顺序串行化 SDK 管理的复制与关闭。[本地竞争对照](R56_DIRECT_SDK_COMPONENT_V7/race_actual.json)在一次本地复制暂停期间观察到关闭线程等待锁；复制完成后，副本仍指向同一文件且两个柄均关闭。该结果覆盖 SDK 管理的本地复制／关闭，外部原始柄关闭、远程竞争及其他调用仍待证。

远程对照的局部 SDK 账为 16 次调用、3200 字节读取请求、峰值 2 个 SDK 管理柄；接收进程启动、管道、外层监督、返回帧持有及其余来源费用另计。此前 88 项封存失败仍保持 UNKNOWN，未自动重跑。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [直接 SDK 候选 V7](R56_DIRECT_SDK_COMPONENT_V7/direct_sdk.py) | 13426 | `e83bc17e94b2877bce73872be1bce4c8702ba7966c4452c8119f2efa195a0fe9` |
| [本地对照回证](R56_DIRECT_SDK_COMPONENT_V7/actual.json) | 2177 | `6a64caa0962f14408d74e7914b97c29713a5fc1b3f41c9396bda1f0fe0df566f` |
| [远程对照回证](R56_DIRECT_SDK_COMPONENT_V7/transfer_actual.json) | 1751 | `8a5ee33cb7e10e654db2c4afd35889ad8905353470b3f907a515e551ba1bd487` |
| [竞争对照回证](R56_DIRECT_SDK_COMPONENT_V7/race_actual.json) | 1013 | `09019b9f09b3ce65b20e5d9b643832661e43b881de341f67fb0d07dbd9e6cf29` |

工作采用标准 Windows 句柄接口与锁，未提出新的研究机制。正式 SDK/ROOT 接线、可信加载、提升角色、跨进程回证资格和 R1–R8 全链仍待证明。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
