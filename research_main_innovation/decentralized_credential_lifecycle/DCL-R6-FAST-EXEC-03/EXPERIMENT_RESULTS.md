# FAST-EXEC-03 探索性实验结果

2026-11-18，Asia/Shanghai。裁决 **`EXPLORATORY_RESOURCE_PREFLIGHT_BLOCKED`**，资格分类 **`NOT_FORMAL_ONLY_QUALIFIED`**。F1 SMOKE 和 F4 COST1 的实际启动次数均为 0。

Ubuntu-24.04 的 `/run/dcl-fo-exploratory/provider.json` 缺失，父目录也不存在。冻结入口在读取外部资格提供者记录时会拒绝进入模型。实查账号 `dcl-r6`（UID 999）对 `/run` 无写权限，目录由 UID 0 持有且模式为 0755。本轮授权未包含使用管理员权限。该缺口先于负向资格测试，按停止规则结束实验路径。〔[探查命令与实际输出](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-03/evidence/PLATFORM_PROBE.json)〕〔[入口读取位置](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:142)〕

## 实际平台与身份核验

只读探查使用 `wsl.exe --distribution Ubuntu-24.04 --user dcl-r6 --exec /bin/sh -s`。实见 Ubuntu 24.04.5 LTS、WSL2 内核 `6.18.33.2-microsoft-standard-WSL2`、PID 1 为 systemd 255，而且 cgroup v2 暴露 CPU、内存和 PID 控制器。已定位 `systemd-run` 和 `prlimit`。系统管理器报 `degraded`，当前探查在 `/init.scope`。探查退出码 1 来自 `stat` 的路径缺失，耗时约 8.94 秒。这个时间属于平台探查。解释器版本和动态链接依赖已读取，模型隔离环境中的依赖验证仍待完成。〔[探查记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-03/evidence/PLATFORM_PROBE.json)〕

| 冻结对象 | 实际 SHA-256 |
|---|---|
| 探索入口 `exploratory_entry.py` | `e22b933c878c4fae9a57dd8f0f96fdcfbd2c552ac583fece302cc5ab8b7c1675` |
| F1 `SMOKE_UNKNOWN.json` | `6a3e2477c1ef971c3a5be12f97c0a222dd2f9abf1527d19a6bade27bb4809181` |
| F4 `COST1.json` | `4937e61aefcd8522991fee5c2487d8011850795158b56b5078d392810b33488c` |
| Ubuntu `/usr/bin/python3.12`（CPython 3.12.3） | `e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f` |

上述四项一致。入口固定的七份源码摘要均一致，包括 F1 模型与检查器、F4 DP 与参考解释器、比较器、旧 driver 和 guard。〔[逐文件摘要与冻结 argv](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-03/evidence/SOURCE_LOCK_CHECK.json)〕

## 冻结命令及运行记录

两条准确 worker 命令已复核，本轮执行次数均为 0。〔[执行申请原件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/NEXT_TWO_SMOKE_AUTHORIZATION.md)〕

```bash
/usr/bin/python3.12 -I -S -B /mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py --mode f1-smoke --run-id fast02-f1-smoke-01
/usr/bin/python3.12 -I -S -B /mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py --mode f4-cost1 --run-id fast02-f4-cost1-01
```

| 证据项 | F1 SMOKE | F4 COST1 |
|---|---|---|
| 启动与退出 | 0 次，退出码及退出见证未产生 | 0 次，退出码及退出见证未产生 |
| 墙钟、CPU、内存、访问计量 | `UNKNOWN` | `UNKNOWN` |
| 原始 stdout、stderr 及模型结果 | 未产生 | 未产生 |
| 验证结果 | `UNKNOWN`，原 monitor 检查未运行 | `UNKNOWN`，状态数、DP、累计费用、独立参考与一致性均未测 |
| 模型失败或反例 | 未检验 | 未检验 |

墙钟停止、内存超额、进程树、原始双流、输出超额、退出回收与临时工作区的七项资格负向测试均未启动。本轮只记录此次只读平台探查，未签发 `EXPLORATORY_RESOURCE_PREFLIGHT_PASS`。

正式边界为 `PASS_FORMAL_ONLY=[]`、`RESOURCE_GATE_PASS=NOT_OBTAINED`、`FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED`、`FO-P2=BLOCKED_NOT_EFFECTIVE`、`FO-P3=PREPARED_NOT_SUBMITTABLE`。三项原则仍为 `UNDECIDED`。D1/D2 的条件结论及 B1/MR 沿用其原研究裁决。当前候选为 `CURRENT_CANDIDATE_NOVELTY_NO_GO`，严格分离实例 0，实施门 `CLOSED`。
