**V5 指定增量的静态复核通过。总体保持 WARN／provisional，正式资格继续开放。**

已核对冻结清单及全部 **23 个文件**，长度与 SHA-256 全部匹配：

- 清单：`b96480042f4e0d6b48b09667bf6372498e6b885eb2f085cab987d6c861cd4132`
- 镜像：236,544 字节，`9f63a723f44cf37c59b8c628e6dcafc954b264b11761cc4f3bdde1ec5756636a`

本轮重点结论：

- **首次失败保持。** `normal_tail_pending` 仅在既有 issue 为空且状态确定时设置；尾段转成功再次要求 issue 为空、原退出码 0、ROOT/S 原柄终态、raw 封存及来源末检全部成立。已记录失败无法通过该新增分支转成成功：[设置门:455](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/ISSUER/live_issuer.c:455)、[成功门:485](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/ISSUER/live_issuer.c:485)。
- **EOF／sticky 顺序已修正。** EOF readiness 检查先于 `raw_finalize_issued`；真正开始封存后，失败置不确定且保持单次语义。尾窗覆盖原进程终态和任一路 EOF 缺失：[封存:84](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/ISSUER/live_issuer.c:84)、[尾窗:466](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/ISSUER/live_issuer.c:466)。
- **原柄保管门保持。** 尾段只刷新已持有且有实例身份的 ROOT/S 引用；缺柄、终态或 EOF 未确认、创建返回不确定等情况继续保管：[刷新与保管:479](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/ISSUER/live_issuer.c:479)。此前 V2 对未确认 PI 归属和处置失败的修正保持。
- **Python 父链限定成立。** TrustedInstaller 被加入 Windows 父目录 owner 范围，同时仍要求精确路径、File ID、描述符摘要、实际有效权限及连续保管；Python 叶使用精确继承描述符对照，控制源码叶仍要求 protected：[父链:121](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/independent_observer.py:121)。提供的[系统来源读回:21](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V574_LIVE_ISSUER_CONTROLLER_V1/system_python_source.v2.actual.json:21)明确仅授予文件来源范围。
- **trace 内容绑定已接入。** 生产者在导出前计算前缀软件 SHA；观察者于原进程终态后核对 File ID、长度、完整正文 SHA 和 EOF：[生产者:512](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/ISSUER/live_issuer.c:512)、[观察者:326](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_V574_LIVE_ISSUER_CONTROLLER_V1/FROZEN_V5/independent_observer.py:326)。

本轮指定增量中未发现新的直接 START 放行或活进程原柄释放错误。剩余义务为实际受保护发布、完整 COMMIT／START 与 S 分支运行、全 actor 正常／首失败／UNKNOWN 资源证明，以及 trace 和最终后缀的离线语义验收。普通夹具的 V1 实测、正常外层 UNKNOWN 和明确模拟结果应各自保留原范围。

全程只读；保证等级为 **same-family／provisional**，精确独立模型运行身份仍缺少证明。
