# FAST-EXEC-07 临时根只读与 T1 复验

2026-11-18，Asia/Shanghai。**`T1_ROOT_MOUNT_RO_PASS`，`T1_MOUNT_ISOLATION_PASS`。** 唯一一次无模型 T1 以 UID 999 实际运行，worker 的 `/` 为 `ro`。12 条挂载记录中，只有专用工作 tmpfs 为 `rw`，其余 11 条均为 `ro`。PID 1 记录退出码 0，所有临时对象已在同一启动代次内清理。 [worker 原始 mountinfo](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-07/evidence/T1_MOUNTINFO.raw) · [机器核验记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-07/evidence/T1_VERIFICATION.json)

## 原问题与本轮改动

上轮 worker 根挂载 ID 671，VFS 选项为 `rw,nosuid,nodev`，是当时唯一的工作区外违规。本轮保留原 `RootDirectory` 视图结构、私有挂载命名空间和非递归只读项目绑定。在新临时来源目录内预置 systemd 及项目的绑定目标，再将它绑定到专用根路径 `/run/dcl-fo-exploratory/fast07-t1-root`。仅对该独立绑定执行 `mount -o remount,bind,ro`。工作 tmpfs 仍单独以可写方式绑定。 [上轮 mountinfo](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/T1_MOUNTINFO.raw) · [本轮实际命令](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-07/evidence/T1_ACTUAL_COMMANDS.txt)

启动前，管理进程与 PID 1 位于相同挂载命名空间。直接从 `/proc/1/mountinfo` 读到目标 ID 438 在同一个 mount ID 上由 `rw,nosuid,nodev` 变为 `ro,nosuid,nodev`。随后才提交唯一一次 T1。宿主视图中 `/` 和临时来源所在 `/run` 的完整挂载行在改动前、改动后和清理后逐字一致。 [PID 1 启动前和清理后原始读回](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-07/evidence/T1_EXECUTION.json)

## Worker 实测与退出

| 条件 | 实测 |
| --- | --- |
| `ROOT_MOUNT_VFS_RO=true` | worker 的 `/` 为 ID 667，VFS 选项 `ro,nosuid,nodev`，`statvfs` 也返回 `ST_RDONLY`。PID 1 的 ID 438 与 worker 的 ID 667 处于各自命名空间，都指向设备 `0:63` 上的同一路径根。源 superblock 继续是 `rw,mode=755` |
| `DEDICATED_TMPFS_RW=true` | ID 687，`/run/dcl-fo-exploratory/fast07-t1-work`，容量 32 MiB，64 inode，UID 999，0700。实际独占创建、写入、fsync、读回及删除均通过 |
| `RW_OUTSIDE_DEDICATED_TMPFS=0` | 逐行检查全部 mountinfo，没有工作区外的 `rw` 或缺少 `ro` 的记录 |
| `FROZEN_MOUNT_PREDICATE_PASS=true` | 按冻结入口的 mountinfo 判据和工作区属性复现检查。两原始流 FD 及 `/dev/null` 绑定通过，四个受读的冻结原件摘要匹配且为只读 |
| 身份与资源 | `dcl-fast07-t1.service`，Invocation ID `3f2bff09311742c49c1df2de95769443`，UID 999、PID 830、PPID 1、start ticks 603。worker 命名空间 `mnt:[4026532229]`，管理器 `mnt:[4026532219]`。实际 cgroup 单进程单线程，内存上限 512 MiB、swap 0、CPU 一核且 burst 0。RLIMIT 读回通过 |
| 实际退出 | systemd 报 `Result=success`、`SubState=exited`、`ExecMainStatus=0`。服务时间戳差 112.313 ms，CPU 43.278 ms。systemd 内存峰值 4,161,536 字节，worker 读得 cgroup `memory.peak=6,520,832` 字节，分别保留来源 |
| 同启动代次清理 | boot ID `8afbd124-c0ff-4779-b228-481d3740193b`。终态 cgroup 已缺失。清理后 unit 为 `not-found`，cgroup、只读 bind、工作 tmpfs 和临时管理目录均缺失，`cleanup_result=0` |

worker 根挂载原行如下。 [冻结挂载判据](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:194) · [原始 stdout](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-07/evidence/T1_STDOUT.raw) · [原始 stderr](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-07/evidence/T1_STDERR.raw)

```text
667 448 0:63 /dcl-fo-exploratory/fast07-t1-backing / ro,nosuid,nodev - tmpfs none rw,mode=755
```

92 份原输入、冻结入口和相关源码逐字节核验通过。T2–T7、Provider 发布和 F1/F4 执行计数均为 0。本轮通过项仅为无模型 T1，`FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED`、`RESOURCE_GATE_PASS=NOT_OBTAINED`、`PASS_FORMAL_ONLY=[]`。`CURRENT_CANDIDATE_NOVELTY_NO_GO`、严格分离实例 0、实施门 `CLOSED` 及三项原则 `UNDECIDED` 沿用原记录。 [审计结果与冻结状态](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-07/evidence/T1_VERIFICATION.json)
