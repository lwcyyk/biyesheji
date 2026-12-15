**总体 WARN，审查为同模型家族的暂定结论。** 九目录共 59 个文件，JSON 中 93 处范围内引用的长度和 SHA-256 全部匹配。只读检查，未运行项目或实验。下文 V20 指 V1299 的 `G2_NATIVE_WAIT_AND_CUSTODY_V20.md`。

| 项目 | 结论 | 证据与主张调整 |
|---|---|---|
| A 真值与参考 | PASS | V1291 `measure.py:93–143` 控制一字节并记录管道读数。V1297 `owner.py:196–201,235–249,272–280` 记录真实普通进程、句柄和输出。V1295 `control/test.c:25–30` 与 V1296 `complete_readback.py:233–244` 各自检查同一阈值。结论限于固定输入上的判定一致，外部驱动和 SDK 原件超出本次范围。 |
| B 单位与归一化 | PASS | V1292 `verify.py:156–158`、V1298 `verify.py:218–235` 直接取纳秒差，无自归一化。V20:28 的 1 毫秒应注明为 Python 整数模型余量。C 端存在保守浮点舍入，见 V1295 `control/g2_issuer_clock_bound_v1.h:24–34`。 |
| C 文件与数值 | WARN | V1292 `timing_gaps.json:99–130,230–249`、V1294 `conditional.json:79–173`、V1298 `independent.json:133–180` 支持 V20:9、17–18、24–26。V20:28 的首版退出码 1 在 V1296 `complete_readback.py:263` 直接填入，`stage_and_check.py:219` 可证缺 `shape`，缺独立退出记录。V20:30 的 12,937 依据 `complete_readback.py:259` 指向范围外的 `prior`，需列明基线合计 108,068 字节及来源。相较 V1293 实增 2,149，相较 V1287 实增 9,579，见 V1293 `pair.json:29–40,58–69` 与 V1296 `preflight_pair.json:132–147`。 |
| D 测量调用 | WARN | 主测量确有调用，见 V1291 `measure.py:123,163`、V1294 `verify.py:177–212,226–243`、V1295 `header_test.py:206–214`、V1296 `complete_readback.py:231–244`、V1297 `owner.py:239,247`。V1293、V1295–1298 脚本 `:123–137` 复制的 `project_deadlines`、`old_wait` 未调用。V1298 `verify.py:228` 接受时钟恰等截止，候选 V1296 `management_host.positive_candidate_v1296.py:985` 要求严格早于，建议统一。实测样本远离该边界。 |
| E 范围 | WARN | V20:7、13–20、26–30 已限定单次、有限进程和条件推导。V1297 `SCOPE.md:3,5` 的“一条标记”“启动前 63 秒”“仅用于数值夹具”与 `owner.py:196–201,207–217,255–261` 以及 `actual/default.stdout.raw:1–2` 有出入。应写为两行输出、共同原点后 63 秒为打印目标，90 秒上限用于一次普通进程对照。正式额度属于记录状态，见 V1297 `owner.py:222–224`，未独立盘点。 |
| F 评估类型 | PASS | V1291、V1297 为普通系统实测，对应无数据集真值的 `self_supervised_proxy`。V1292、V1298 为记录回读，V1292 另有条件推导。V1293 为候选构建，V1294–1296 为 `simulation_only` 数值与替身测试，其中 V1295 实际编译运行。V1299 为报告。见 V1291 `SCOPE.md:3–7`、V1293 `pair.json:91–104`、V1294 `conditional.json:18,198–209`、V1298 `independent.json:183–197`。 |

**可保留**最后查询边界、默认超时后仍存活、两例原进程最终关闭，以及固定输入下 1,499 通过、1,500 拒绝的结论。正式资格、永久阻塞收尾能力和生产超时率仍待验证。