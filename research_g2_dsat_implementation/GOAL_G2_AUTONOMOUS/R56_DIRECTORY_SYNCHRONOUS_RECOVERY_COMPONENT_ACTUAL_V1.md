# R56 同线程目录返回槽恢复组件

候选为上一版目录桥接增加同线程、同步调用退出后的受限接管：仅当该次待处理记录仍处于 `CALL_DISPATCHING`、原调用已经展开、保留帧确认原生调用返回成功、原始目录柄有效且描述符释放完成时，才将原柄登记到实际 SDK `OwnedHandle` 与 ROOT 句柄账。接管开始先标记 `RECOVERY_ADOPTING`，中断时保持未决并禁止重复接管。此处使用既有返回槽、句柄登记和关闭方式，未提出新的研究机制。

[隔离回证](R56_DIRECTORY_RECOVERY_COMPONENT_V1/actual.json)使用冻结的实际 R56 `Bridge`、`Protection.close` 和 SDK `OwnedHandle` 类，以及合成父目录和模拟额度：

- 注入原生返回后的 `MemoryError`，原异常继续向上传递，原调用结果保持 UNKNOWN；原始目录柄被接管一次，重复接管被拒绝，实际 `Protection.close` 关闭了目录柄和父柄，跟踪句柄数回到 0。
- 无效 SDDL 保持 `NOT_ISSUED` 并通过关闭；组合调用前已保守预留的目录额度仍计 1。
- 注入句柄接管失败时，状态保持 `RECOVERY_ADOPTING`，重复接管被拒绝，实际 `Protection.close` 返回 `DIRECTORY_RETURN_SLOT_UNKNOWN`。随后仅对该合成夹具的已确认原柄进行独立关闭。

第一项夹具账记录 5 次调用、24 字节读取请求和 1 次目录额度；解释器、来源读取、父柄创建、外层监督和失败尾部的完整费用仍需联合计算。测试前提包括受信的同步后端、同一进程及原调用栈已展开；进程崩溃、重启、跨进程恢复和独立权源仍待证明。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [恢复候选](R56_DIRECTORY_RECOVERY_COMPONENT_V1/directory_recovery.py) | 6118 | `64fcae8cd67125187cb21752287ed7274d5167dbd8726e928aae5831eb318d6d` |
| [组件程序](R56_DIRECTORY_RECOVERY_COMPONENT_V1/component.py) | 6484 | `4163f10e664bab17826e97b53e60a6efb928a8933137fbeba54ab954fc89dc9e` |
| [组件回证](R56_DIRECTORY_RECOVERY_COMPONENT_V1/actual.json) | 1461 | `59226815235b9cf4ae04b6b769d619bb99b5f27bb05e8e85918bdaf907b4bb73` |

候选尚未接入正式 ROOT 或完成来源、权限及 R1–R8 全链资格。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
