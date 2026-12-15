# Keeper 发行编译缺口及隔离修复

当前可复用 Keeper 诊断源码是 `G2_KEEPER_LINEAGE_ISSUER_HANDOFF_COMPONENT_V1/keeper_component.c`，原构建以 `G2_KEEPER_RELEASE=0` 编译。沿用相同 `/O1 /W4 /WX /MD`、头文件和链接参数，将宏改为 1 并将产物输出到新隔离目录：编译退出 2；`entry_lanes` 在发行条件下未声明，却被共同回报的 stdout／stderr 字段引用。原编译输出完整保留。

隔离候选将 `entry_lanes` 的存储声明移出诊断条件编译，诊断版保持相同存储；发行版共同回报可引用该零初始化存储。严格构建结果：

| 构建 | 大小 | SHA-256 |
| --- | ---: | --- |
| release | 35,840 字节 | `36246e6adb88b9bcd568d94d7b42ac956580f048a9d307d0f9c8147f63847719` |
| diagnostic | 50,688 字节 | `badad4e4eea37f24ca31c11975ce5dad5230b8be4a2680a578ce41b1875c45b4` |

发行候选缺参数及诊断专用 `--source-keeper-component` 各自退出 2；两个原进程句柄确认终态，stdout 与 stderr 分别 EOF。源码差异只有存储声明及说明。该修复未触及原 Keeper、受保护位置或发行权限。

发行构建当前仅接受预检形式，`formal_issuer_qualified` 仍固定为 false；发行条件下组件启动代码被排除，现有返回条件无法把预检标为正式合格。发行版编译通过并不证明真实发行者。完整身份权源、来源原柄持续保管、实际 Entry 挂起出生、受保护动态计划、六路输出保管和未知终态处理仍须作为同一发行链实现并验证。所有失败路径和 R1–R8、2 MiB／32 MiB 联合账继续待证；新增存储的内存账尚未纳入正式预算。此次未发布和启动正式链，Native 正式启动 0 次、剩余 1 次。

- [旧发行编译错误及命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_RELEASE_COMPILATION_AUDIT_V1/baseline.build.json)
- [隔离候选源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_RELEASE_COMPILATION_AUDIT_V1/keeper_release_candidate.c)
- [两种构建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_RELEASE_COMPILATION_AUDIT_V1/builds.json)
- [发行版拒绝回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_KEEPER_RELEASE_COMPILATION_AUDIT_V1/verify.terminal.json)
