# V25 来源 Pin 回收与派发差额

正式四阶段启动 0 次，余 1 次。V25 已联编并通过当前启动期的局部物理验源和引导。正式联合预算和独立派发包仍待验证。

## R2 收尾条件账

Runner 到达 ObserverAfter 后，Credential 释放预留为 1 次，普通最终拥有列表原为 12 项，本阶段原进程柄至多 1 项。恢复后的 Native 失败清理含 Token、原线程和两条普通管道，至多 4 项。Raw 失效证据可写三个分段并同步，共 4 项。journal 关闭 1 项，最终回报最多 3 项，两条读写证据管道关闭 2 项。这个可达阶段的保守 Runner 上界为 28 次。恢复前停止分支保留 34 次原硬门，当前 Probe 正文未运行。

对到达第四阶段的路径，V37 的七份只读 Pin 均已取得。Native V31 将它们保留到真实进程退出，Runner 的该路径显式尾部条件上界为 21 次。五个目录实测授予访问均为 0x00120080，两个文件均为 0x00120081，全部非继承。第八次请求在任何新增文件操作前拒绝。实际取得句柄较少的失败路径不预扣七次。 [Native 真实访问和上限回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_EXIT_PIN_NATIVE_ACTUAL_V2.json>)

| 条件分支 | Probe | Runner | Receiver | 入口释放及回报 | 外层封存和回收 | 外层尾读前 | 计两次尾读 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 已到达第四阶段恢复后的分支 | 57 | 21 | 19 | 5 | 23 | 125 | 127 |
| 未进入第四 Probe 正文且存在预恢复停止 | 42 | 34 | 19 | 7 | 23 | 125 | 127 |

外层 23 已计入前轮四次封存节省和终态前缀复用。两次尾读来自先前同次局部轨迹。后续在独立范围明确限到三次前，不能将上述条件值认定为完整联合门通过。V25 仍有 `Budget(1,16688,8216)`，待实际变更为获得独立计费支持的流式封存预留。R2 正常段仍沿 892 次条件账，另有外围费用待核。 [历史尾读和封存回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_V20_JOINT_TAIL_ACTUAL_V1.json>)

退出清理的本地对照记录分别为退出 0 和退出 23。两路 EOF 和原柄终态确认后，八个文件都能取得原先被共享拒绝的写入打开。生产 Runner 仍依赖独立接收者的原柄终态及双路 EOF，成功输出提前到达时不会证明资源已释放。若进程仍活或终态缺失，退出清理继续记 UNKNOWN。验收只计明确发出的 API，Windows 随进程回收的同时句柄与实际终态仍进入联合 R3、R5、R8。 [退出实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_PROCESS_EXIT_PIN_ACTUAL_V1.json>)

## 当前构建与现场

V25 的六项实际物理来源核验为 35 次、429270 请求字节。窄柄引导八次、41325 请求字节，恢复 Runner 和 Native 的字节与摘要一致。原外层终态复用、R8 无主件截止门和 R3 一次性模板释放均进入 V25。普通宿主实际在 `HOSTED_RUNNER_JOB_OR_IMAGE` 退出 2，原柄与双 EOF 齐全，Runner 主流程调用为 0。 [物理来源](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_EXIT_PIN_HOST_CHAIN_PHYSICAL_ACTUAL_V1.json>) · [引导](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_EXIT_PIN_HOST_CHAIN_BOOT_ACTUAL_V1.json>) · [普通宿主负例](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R2_EXIT_PIN_HOST_CHAIN_DENIAL_ACTUAL_V1.json>)

Windows 于 2026-11-26 14:30:44.5 重新启动。首次联编按 `CURRENT_BOOT` 停在生成任何后继文件之前。新版来源复核的 282 项文件 ID、字节和本机缓存验签全部通过，279 项相对 TPA 顺序保持。重启前 PID 37716 失效。本次 PID 14132 已核主令牌、账户、提升、无 Job，出生时间为 134401493420937842。现场实际派发入口尚未绑定，Secondary Logon 仍为 `Stopped`。 [重新启动后来源](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RUNTIME_REBOOT_REBASE_ACTUAL_V2.json>) · [管理员原身份](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_V25_ADMIN_14132_READONLY_V1.json>)

初版 Native 局部探针因临时目录继承的描述符过大，触发生产原上限。修正版只给自有目录设置最小保护 DACL，之后七项均通过。正式源码仍执行原上限。R3 的已列条件对象暂为 261633 字节，新增 316 字节源文本及 56 字节引用数组元素，距上限余 511 字节，R3 完整同窗继续待证。R5 合计峰值、R8 主件存在时的持续在途保管、当前装载连续性与独立派发包仍是正式前置。
