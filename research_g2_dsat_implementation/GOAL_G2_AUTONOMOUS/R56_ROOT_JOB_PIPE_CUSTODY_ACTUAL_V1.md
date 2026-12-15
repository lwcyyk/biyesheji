# R56 ROOT 的 Job 与管道返回槽

在 V238 后继中，ROOT 创建 Job 时直接把返回值交给 `native.own`；管道则由 H 的 `Native.pipe` 在 `CreatePipe` 返回后依次登记两个句柄。若 Python 在系统调用生效后、登记完成前中断，原 ROOT 路径缺少对应创建阶段和所有权 UNKNOWN 的专门记录。

隔离候选将这两条路径分别接入创建 helper：保留既有联合槽位预检和管道提示费；记录 `NOT_ISSUED`、`DISPATCHING`、`RETURNED_FALSE`、`RETURNED_SUCCESS` 和 `OWNED`。只有 Win32 返回成功时才记录原始返回柄，登记中断或返回不明设置 `native.ownership_unknown`，沿用 V238 的远端槽保留与回执。管道两柄登记成功后再设置继承属性；该调用返回不明时，管道拥有状态保持已登记，属性阶段保留 `DISPATCHING`。

## 真实对象和注入边界

独立组件以真实 `CreatePipe` 和不含进程的真实空 `CreateJobObjectW` 对照成功及故障路径；故障由 Python 包装器注入，并非 Windows 自发故障。

| 场景 | 候选结果 | 实际夹具句柄 |
| --- | --- | --- |
| 两槽额度预检拒绝 | `NOT_ISSUED`，创建调用 0 | 无新柄 |
| 管道成功 | 两柄 `OWNED`，读端不继承、写端可继承 | 两柄关闭返回 |
| 管道第一／第二次登记注入异常 | `RETURNED_SUCCESS`，两返回柄记录，所有权 UNKNOWN | 两柄各自关闭返回 |
| 管道创建成功后注入返回丢失 | `DISPATCHING`，所有权 UNKNOWN | 仅夹具外层持有真实返回槽，随后关闭两柄 |
| 注入管道失败返回 | `RETURNED_FALSE`，未读取未定义返回槽 | 该行没有系统创建调用 |
| 空 Job 成功后注入登记异常／返回丢失 | 分别记录 `RETURNED_SUCCESS`／`DISPATCHING`，所有权 UNKNOWN | 每行的真实 Job 原柄关闭返回 |
| 管道继承属性调用成功后注入返回丢失 | 两柄已登记，属性阶段 `DISPATCHING` | 两柄关闭返回 |

两个独立组件原进程均确认退出 0、stdout／stderr EOF，原进程柄关闭返回。返回丢失行的真实句柄由夹具额外持有并清理；正式 ROOT 外层尚没有这项资格，不能把夹具清理推广为真实故障保管。

## 范围与费用

候选 **54,473 字节**，SHA-256 `cd7eeb87b1cdb5162928c047575cccffdcea35e5422707ea2cf83263149e9bb3`，较 V238 增长 2,216 字节。除 `main` 与两个新增 helper 外，顶层 AST 一致；V238 的 H 创建状态、V237 联合预留及 V234 摘要接收仍保留。具名成功路径仍分别发出一次 CreateJobObjectW、一次 CreatePipe 和一次 SetHandleInformation；没有把其他解释器、锁和系统隐式开销视为零。

按紧凑 JSON，对已有非空 `state` 加入最大整数宽度的 Job 与两路管道字段，具名合成增量为 **555 字节**；其中部分最大阶段组合互斥，仅是该形状的保守计算，完整失败消息、待确认 API 表和外层账仍须另计。其他 SDK、H/L 本身的 Native 调用、真实返回丢失下未知句柄保管与 R1–R8／2 MiB／32 MiB 联合证书继续待证。

正式 ROOT/H、R56 14／20、原 28／54 与正式 Native 未启动；正式 Native 已记录 0 次、剩余 1 次。V228 与 V234 UNKNOWN 保留，未自动重跑。

- [ROOT 候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_JOB_PIPE_CUSTODY_CANDIDATE_V1/root_provider.py)
- [真实 Job／管道及注入对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_JOB_PIPE_CUSTODY_COMPONENT_V1/outer.terminal.json)
- [继承属性返回丢失对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_JOB_PIPE_CUSTODY_COMPONENT_V1/flags.terminal.json)
