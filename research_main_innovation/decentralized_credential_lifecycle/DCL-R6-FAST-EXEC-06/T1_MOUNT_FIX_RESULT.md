# FAST-EXEC-06 挂载隔离与 T1 结果

2026-11-18，Asia/Shanghai。**`T1_MOUNT_ISOLATION_FAILED`**。本轮无模型 T1 实际运行 **一次**。原先的 21 条工作区外违规路径均未再以 `rw` 出现。新的临时根 `/` 留下 **一条** `rw` 挂载，触发冻结判据，worker 以 **21** 退出。专用 tmpfs 经实际写入、读回及删除验证。 [原始 mountinfo](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/T1_MOUNTINFO.raw) · [冻结检查](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py:194)

## 上轮 21 条记录逐项定位

FAST-EXEC-05 保存了 worker 自己的 21 条违规路径及工作 tmpfs 的完整挂载行。**这 21 条旧记录的 mount ID、文件系统类型、完整挂载旗标、superblock options 和命名空间 inode 均未保留。** 唯一可回溯的旧标志是工作区外且缺少 `ro`。下表的 ID 和类型来自新一轮只读探查中 **PID 1 的实际 mountinfo**，所属视图为 `mnt:[4026532219]`，boot ID 为 `419a7051-9488-431d-a797-551baac52c15`。这些值用于定位路径来源。两条重叠的 `/run/user` 由当前参考证据辨识为两层，旧记录的排序无法与层次逐条对号。逐项完整选项及空缺字段见审计数据。 [旧 T1 原件](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-05/evidence/T1_ACTUAL_EXECUTION.json) · [当前 PID 1 参考](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/HOST_MOUNT_REFERENCE.json) · [21 条对照记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/T1_MOUNT_AUDIT.json)

| 序号 | 旧 worker 路径 | 当前 PID 1 的参考 mount ID 与类型 | 来源及本轮隔离措施 |
| --- | --- | --- | --- |
| 1 | `/dev` | 112 · devtmpfs | `ProtectSystem=strict` 的 API 文件系统例外。仅只读绑定 `/dev/null` |
| 2 | `/dev/pts` | 115 · devpts | 伪终端子挂载，移出临时根视图 |
| 3 | `/dev/shm` | 119 · tmpfs | 共享内存子挂载，当前与 `/run/shm` 同设备号。移出视图 |
| 4 | `/dev/hugepages` | 136 · hugetlbfs | 大页子挂载，移出视图 |
| 5 | `/dev/mqueue` | 135 · mqueue | 消息队列子挂载，移出视图 |
| 6 | `/sys` | 113 · sysfs | API 文件系统例外。仅非递归只读绑定 `/sys/fs/cgroup` |
| 7 | `/sys/kernel/debug` | 137 · debugfs | 内核调试子挂载，移出视图 |
| 8 | `/sys/kernel/tracing` | 138 · tracefs | 内核跟踪子挂载，移出视图 |
| 9 | `/sys/fs/fuse/connections` | 139 · fusectl | FUSE 控制子挂载，移出视图 |
| 10 | `/sys/kernel/config` | 140 · configfs | 内核配置子挂载，移出视图 |
| 11 | `/run` | 116 · tmpfs | 有独立的宿主运行目录挂载来源。改用新根内目录，继承的整棵 `/run` 不映射 |
| 12 | `/run/lock` | 117 · tmpfs | 独立锁目录挂载，移出视图 |
| 13 | `/run/shm` | 118 · tmpfs | 共享内存目录的独立挂载记录，移出视图 |
| 14 | `/run/user` 第一条 | 120 和 134 · tmpfs，旧对应未知 | 当前可见基础用户 tmpfs 和 WSLg 叠挂载。两层均移出视图 |
| 15 | `/run/user` 第二条 | 120 和 134 · tmpfs，旧对应未知 | 同上，旧证据只确认另有一行。两层均移出视图 |
| 16 | `/run/user/0` | 452 · tmpfs | 用户运行目录叠挂载内的 UID 0 临时盘，移出视图 |
| 17 | `/home` | 无同路径独立挂载 | v255 将该路径列为 `ProtectSystem=strict` 隐式可写例外。临时根省去该视图 |
| 18 | `/proc` | 114 · proc | API 文件系统例外。非递归只读绑定 proc 本身 |
| 19 | `/proc/sys/fs/binfmt_misc` | 121 · binfmt_misc | proc 的子挂载，非递归绑定排除它 |
| 20 | `/root` | 无同路径独立挂载 | v255 隐式可写例外。临时根省去该视图 |
| 21 | `/sys/fs/cgroup/system.slice/dcl-fast05-t1.service/memory.pressure` | 无同路径挂载，原 unit 已回收 | systemd 在控制组只读且启用压力通知时会给该文件加可写绑定。本轮设 `MemoryPressureWatch=off`，显式只读绑定实际 cgroup2 |

旧违规路径没有 `/tmp`、`/var/tmp`、`/mnt/c` 或 `/mnt/d`。当前宿主的 `/tmp/.X11-unix` 参考记录为只读挂载，Windows 磁盘是 9p/DrvFS。新 worker 未继承它们的挂载树。仅四个固定项目原件作为单文件只读绑定进入视图，worker 已实际读取并校验摘要。旧专用工作 tmpfs 的独立原件为 mount ID 692，属于允许的工作区。 [worker 读回与四个摘要](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/T1_STDOUT.raw) · [systemd v255 机制原文摘录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/SYSTEMD_V255_SOURCE_EXCERPTS.txt)

## 新 T1 的配置与实测

使用独立的临时 `dcl-fast06-t1.service`。以 `RootDirectory` 提供最小目录树，设置 `PrivateMounts=yes`、`MountFlags=private`、`MountAPIVFS=no`、`MemoryPressureWatch=off` 和 `ReadOnlyPaths=/`。运行时、`/proc`、cgroup2、`/dev/null`、动态加载器缓存和四个冻结原件使用非递归只读绑定。专用工作 tmpfs 单独绑定为可写，由外层创建并保全双流。CPU、内存、PID 和 RLIMIT 沿用原限额。本轮仅挂载本项目指定临时 tmpfs，未执行全局或递归 remount。 [实际提交参数、systemd 属性和双流](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/T1_EXECUTION.json)

| 证据项 | 实测 |
| --- | --- |
| `RW_OUTSIDE_DEDICATED_TMPFS` | **1**。ID 671，路径 `/`，`tmpfs`，挂载选项 `rw,nosuid,nodev`，superblock `rw,mode=755` |
| `DEDICATED_TMPFS_WRITABLE` | **true**。ID 679，单一工作挂载，32 MiB、64 inode、UID 999、0700。独占创建、写入、fsync、读回及删除均通过 |
| `FROZEN_MOUNT_CHECK_PASSED` | **false**。完整 12 条 mountinfo 中，10 条为 `ro`，工作 tmpfs 及临时根为 `rw` |
| 剩余来源 | mountinfo 的 root 字段为 `/dcl-fo-exploratory/fast06-t1-root`，设备 `0:63`，属于临时根自己的 backing tmpfs。其只读标志未生效，工作区父目录的只读检查也随之为 false |
| PID、命名空间与调用身份 | UID 999、PID 798、PPID 1、start ticks 588。worker `mnt:[4026532229]`、管理器 `mnt:[4026532219]`，Invocation ID `5fc6ff89d16c4528822edb640da26b9f` |
| 资源读回 | cgroup device 25、inode 2912。512 MiB 内存、swap 0、OOM group 1、PID/线程各 1、CPU 一核且 burst 0。RLIMIT AS 512 MiB、CPU 60 秒、FD 32、文件 8 MiB、NPROC 1、CORE 0 |
| 输出与退出 | stdout/stderr FD 绑定及 `/dev/null` 检查均通过。PID 1 记录 `Result=exit-code`、`ExecMainCode=1`（正常退出）、`ExecMainStatus=21`。systemd 时间戳差约 92.274 ms，CPU 36.010 ms，`MemoryPeak=4161536` 字节，worker 较早读得 cgroup `memory.peak=6258688` 字节。分别保留两个来源的读数 |
| 清理 | 同一 boot `041eebad-a27b-4d5a-b607-3eea02ac69fe` 中，退出后 cgroup 已消失，清理后 unit 为 `not-found`，cgroup、临时目录和挂载均缺失，`cleanup_result=0` |

唯一剩余违规是临时根本身。本次成熟配置组合未达到冻结判据，证据范围限于这一组合。原 mountinfo SHA-256 为 `aac18f2d22b6e77495d5faba7a1b46003d21a6f488c91961357e1f73c441a0f7`。 [mountinfo](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/T1_MOUNTINFO.raw) · [原始 stderr](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/T1_STDERR.raw) · [机器审计](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/evidence/T1_MOUNT_AUDIT.json)

92 份输入、冻结入口和相关源码 SHA-256 核验一致。T2–T7、F1/F4 运行次数及 Provider 发布数均为 0。FO-P2、FO-P3、正式资源门和实施门沿用既有状态，`PASS_FORMAL_ONLY=[]`。三项原则保持 `UNDECIDED`，`CURRENT_CANDIDATE_NOVELTY_NO_GO` 与严格分离实例数 0 保持。 [唯一下一项行动](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-06/NEXT_ACTION.md)
