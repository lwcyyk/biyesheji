# V6 加载同物与输出宽度

固定 V6 发布产物的工作区加载观察已完成。观察器持有原进程句柄至退出，并对每个加载事件提供的文件原柄核对物理身份。V6 装载的 8 个系统 DLL 与 V5 的路径、卷号、File ID、长度和 SHA-256 全部一致。V6 在保护映像检查处退出 2，Root 创建与恢复均未发出。stdout、stderr 均由同物回读并确认 EOF，观察器末态已知句柄为 0。正文及 EOF 请求合计 11,498,707 字节，与 V5 对应观察一致。

V6 的回报渲染器复用了 V5 极宽字段夹具。空状态、极宽状态和未封存状态三份 stdout 与 V5 逐字节一致。极宽样本以最大数字宽度、159 字节错误字段、最长固定状态值和 6 路完整摘要渲染，连同最宽启动前缀共 2,551 字节。样本中有 11 个 `true`，逐个按 `false` 可能多出的 1 字节保守计入，可得 stdout 的字段宽度上界 2,562 字节。未封存和空对象字段更短。

| 条件 R2 账 | 字节 |
| --- | ---: |
| V113 已列项目余量 | 5,691 |
| stdout 字段宽度上界及两路各一次 EOF 请求 | 2,564 |
| 上述读取此前均未分配时的剩余量 | 3,127 |

该计算依赖 V6 当前渲染字段、两条记录和 V114 的按可用字节读入路径。若 stderr 有正文、CRT 输出诊断、读取需要额外请求或出现失败收尾，须另行计费。受保护宿主自然加载、最早来源连续保管、完整 B–H 和联合 R1–R8 仍待证。条件额度尚未应用。

正式 Native、原 R56 和原 28／54 回归启动均为 0，Native 剩余 1 次。G2 保持 active。

- [V6 原进程加载回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V6_LOAD_CENSUS_BUILD_V1/acceptance.json)
- [V6 渲染结果与条件上界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V6_OUTPUT_BOUND_BUILD_V1/acceptance.json)
- [极宽字段原始输出](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_ENTRY_V6_OUTPUT_BOUND_BUILD_V1/width.stdout.raw)
