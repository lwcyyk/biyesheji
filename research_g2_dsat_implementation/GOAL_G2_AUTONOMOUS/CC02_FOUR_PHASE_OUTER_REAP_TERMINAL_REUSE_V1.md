# CC02 外围回收重用原柄终止证据

## 可证伪的分离声明

输入族为同一轮合成 Supervisor 的原进程句柄、两个输出接收端和共享 R2 预留。具体反例是进程已经真实退出，输出预留耗尽，两个任务均已完成但缺至少一路 EOF。封存对原柄已取得终止信号、正确出生与退出时刻、真实退出码。V4 仍对该原柄再次发出等待、时间和退出码查询，再关闭两个接收端。

度量是回收分支的真实操作次数、查询请求字节、退出码、双路证据及原所有权。常规方法中，逐个阶段独立重查的实现对该输入需发出 5 次回收调用。最强等价常规方法可以把已确认、不可逆的同原柄终止观测带入资源释放，省去三次重复查询。候选采用这一方法，预测从 5 次降至 2 次、少请求 36 字节，前提为同一封存对象、其任务确已结束、待关闭读取均已结束。未确认的终止仍按原柄执行必要观测。任何缺 EOF、迟到和封存失败的结果均不提升。重复回收仍拒绝。此减项只适用于已有终止观测的分支，不能从所有分支扣除三次。

若回收能引用不同进程、仍在途读取、过总截止、改变原结果，或旧未知终止分支失去实际查询，撤回此差额。

## 实测与可达路径

正式外围 V5 联编保持 V43、Runner V28、Receiver V22 以及受保护 Probe V12。V13 观测仅新增同一原进程的可空退出码，V6 回收只使用本实例已结束的封存任务。缺终态时沿原路径查询，截止、在途操作与单次守卫保持。只有公开夹具向当前普通 SID 开放其独占临时管道，正式 V5 的 DACL 保持原字节。

真实 .NET 对照的两个外层原柄均退出 0、双 EOF 完整。已知原子进程终止、但其输出未取得两路 EOF 的样本各发一笔原读取和 8 次封存，旧回收 5 次，新回收 2 次。未知终止的迟返对照先零次拒绝，读取真实结束后各用 5 次回收。重复回收零请求，原封存和 UNKNOWN 保持。差额 36 字节来自实际移除的两个查询幅度 32 和 4。夹具源码适配中的三次编译或参数绑定错误均发生于进程启动前。正式候选只联编，未调用 Main。 [公开回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_REAP_TERMINAL_REUSE_ACTUAL_V1.json>)

## 条件收尾账

实际 Pin 清单九件，Runner、Native、Bootstrap、Binder 及 Probe 读完即关，尾部应计四件 Pin，再加外层原 Supervisor 进程柄及原主件，共 6 次。此前五件 Pin 的拼接不适用。沿用 V43 深尾其他角色保守基数 109，仍未合入尾窗双路读取。

| 源码路径 | 封存，紧凑／扩展 | 端点回收含必要查询 | 原柄与 Pin | 条件合计，紧凑／扩展 |
|---|---:|---:|---:|---:|
| 已知终止、双 EOF、有效内层记录 | 9／10 | 2 | 6 | 126／127 |
| 已知终止、至少一路 EOF 缺失、任务均已结束 | ≤8／9 | 2 | 6 | 125／126 |
| 封存时终止未知，随后回收 | ≤7／8 | ≤5 | 6 | 127／128 |

原柄观测最多 4 次，若未确立终态则最多 3 次。有效内层记录另付一次外层峰值查询，基础封存付原槽读取、定址写、同步和读回共 4 次，扩展另付一次空位读取。本账没有证明角色局部峰值能否同次叠加，亦未为所有实际尾窗读取闭合，因此仅作为条件账。原工作 896、尾部 128、总读 4 MiB 保持。 [V43 分项](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_V43_R2_EMBEDDED_TPA_V1.md>) · [实际 Pin](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_PHYSICAL_GATE_IMPORT_V3.cs.txt:178>)

## 正式准入

- R8 仍有确定的源码反例。原主件创建后，如果读取或封存还在途，一次回收可返回未完成，入口随后将所有权留在本进程并无限睡眠。同样分支也接收创建后的一些异常。现候选没有独立保管交接或有限退出证明，仍须固定截止内的已核接管或安全回收。 [入口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_V4.cs.txt:274>)
- 正式 R5 仍是 UNKNOWN。公开四宿主峰值给出 4,177,920 字节余量。运行时内容核查通过，时间戳撤销状态仍未知，Appx 系统登记仍为 NotAvailable。 [公开峰值](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_V12_EMBEDDED_PROBE_OVERLAP_ACTUAL_V1.json>) · [信任状态](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_OFFLINE_TIMESTAMP_ACTUAL_V1.json>)
- 已落盘管理员预检与所贴回证一致，PID 10648 的当前创建时间仍匹配；子 PID 4604 由原柄确认退出 0、双 EOF。正式包和唯一主件仍缺，当前工具会话未提升。Secondary Logon 实读 Stopped、Manual，尚未启动。 [原预检](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_ACTUAL_V2.json>)

调度 active，正式四阶段 0 次，余 1 次。凭据读取及保护写入均为零。
