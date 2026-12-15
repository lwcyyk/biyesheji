# 九个系统来源的保管与映射交接

标准 Win32 来源保管夹具在既有八个系统对象上加入 `kernel.appcore.dll`。外层持有原文件柄，逐件核对规范路径、卷号和 File ID、精确长度、完整 SHA-256 及 EOF。查询进程通过明确的继承柄清单取得九个窄权元数据柄和九个只读映射节，原文件柄一直持有到该进程的原柄终态。

| 实测项目 | 九对象结果 | 相对既有八对象夹具 |
| --- | ---: | ---: |
| 来源正文和 EOF 请求 | 11,946,657 字节 | +132,513 字节 |
| 来源读取调用 | 106 | +3 |
| 外层选定工作／收尾调用 | 258／50 | +19／+5 |
| 外层峰值／末态已知句柄 | 29／0 | +3／0 |
| 查询进程同物映射 | 9／9 | 新增 `kernel.appcore.dll` |
| 错配映射 | 拒绝 | 保留既有对照 |

`kernel.appcore.dll` 的实际 File ID 为 `5eecea8decea5eb1ca532200000001000000000000000000`，长度 132,512 字节，SHA-256 为 `5da68e8d50b02fb8c90cf3bcd3c511723fc433612d0a441071b6e31f9544cf8d`，与 V111 的 Entry6 加载事件同物。查询进程以零正文读取额度核验九个映射。它启动时自然加载了前三个对象，其余对象由夹具显式加载后核对；该过程未观察实际 Entry6 的接收端。

外层和查询进程均有原柄出生与退出时刻，外层退出 0，查询进程以编码的九对象通过状态退出。结果证明标准交接接口在这个合成作用窗内覆盖新增对象。正式入口的自然加载、可信持有人、Entry6／Root25／S29 的同次句柄传递和全失败资源账仍待接线与验收。132,513 字节已包含在 V117 的条件来源账中，本次夹具费用未用于正式抵扣。

正式 Native、原 R56 和原 28／54 启动均为 0，Native 剩余 1 次。G2 保持 active。

- [九对象夹具源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_SHARED_SOURCE_LEASE_COMPONENT_V6.c)
- [实际映射与句柄交接](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_SHARED_SOURCE_IMAGE_HANDOFF_V3.h)
- [原始输出与原进程终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_SHARED_SOURCE_LEASE_BUILD_V6/terminal.json)
