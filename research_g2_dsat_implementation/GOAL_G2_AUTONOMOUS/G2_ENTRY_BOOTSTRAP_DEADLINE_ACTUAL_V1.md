# Native 入口准入期限修正

V5 调用通用组件计量初始化后，计划、清单和证书读取阶段沿用了该组件的 30 秒截止时间。正式入口在上述读取完成后才设定从入口起算的 120 秒期限。因此，一个在第 31 秒仍处于正式期限内的准入操作会提前被拒绝。

V6 在取得入口单调时钟起点后立即设定 120 秒截止时间。时钟取值失败时直接进入原有失败收尾。原有消息轮询上限、90 秒工作截止、120 秒最终截止、保护准入条件和 UNKNOWN 处理继续生效。

| 控制夹具 | 结果 |
| --- | --- |
| 模拟起点距当前 31 秒，旧 30 秒门 | 拒绝且未发出主调用 |
| 同一起点，120 秒门 | 接受一次调用 |
| 模拟已超过 120 秒 | 拒绝且未发出主调用 |
| V6 诊断构建 | 计划和分配自检通过 |
| V6 发布构建 | 工作区映像在创建前被拒绝，原回证完整 |

夹具使用实际单调时钟及人为设置的起点和截止值，测试未等待 31 秒或 120 秒。V6 发布产物为 229,888 字节，与 V5 发布产物长度相同，SHA-256 为 `1ff9d382e97fc3cc1352a5f85e207d713c0e683fc956f6d3cda86fdbf9695862`。直接 PE 依赖及 ASLR、NX、CFG、CET 标记与 V5 一致。V5 保留原字节，V6 保护副本和实际宿主正向执行仍待资格核验。

V115 的 1,475 字节条件余量沿用相同产物长度；V6 的真实加载来源、传输、失败收尾和联合 R1–R8 费用尚未闭合。正式 Native、原 R56 和原 28／54 启动为 0，Native 剩余 1 次，G2 保持 active。

- [V6 入口源码](D:/毕业设计/auth-lifecycle/native/g2_native_entry_authority_v6.c)
- [计时对照与自检回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY_BOOTSTRAP_DEADLINE_BUILD_V1/acceptance.json)
- [V6 发布构建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V6_RELEASE_BUILD_V1/build.json)
