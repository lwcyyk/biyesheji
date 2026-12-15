# CC02 暂存改名与已提交原件的删除权边界

**当前 Archive 目录权限与 R64 的普通保管留存约束尚未接合。** 四个原目录的卷号及 File ID 均与冻结审签一致。对当前普通令牌做只读描述符判断，四处均允许 `DELETE`、`FILE_DELETE_CHILD` 和 `WRITE_DAC`。V3 的样本发布和清理许可只覆盖当次合成对象。 [四目录实物回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ARCHIVE_DELETE_AUTHORITY_READBACK.json) · [R64 清理权](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19)

## 两个时点的正式权限

R63 规定原件独占写入、同步并关闭后，进行同卷无覆盖发布。Windows 改名要求源对象的 `DELETE` 或源父目录的 `FILE_DELETE_CHILD`。该条件与目标目录接受新名字、无覆盖方式及实际共享行为独立。R64 要求普通保管、发起、P 和 Worker 无删除权，留存期满后才由独立核定主体按票据处置。 [R63 真实提交次序](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:289) · [Windows 改名权限](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-movefileexw)

- 若禁止删除的范围**包含未提交暂存对象**，普通保管者无法在同一常规令牌下自行发出原要求的改名。需要有不同有效控制权的已授权发布者。无覆盖选项和字节摘要都不能提供源端改名权限。
- 若正式合同容许特定主体只对**未提交的独占暂存槽**完成一次改名，可按源端目录权把暂存改名与已发布叶的删除分开。提交后须同时排除叶的 `DELETE`、父目录的 `FILE_DELETE_CHILD`、能重新授予二者的改 DACL 或改所有者能力，并核对写映射和先前取得的宽句柄。具体条款范围仍沿原合同审签。

## 实测描述符和内存对照

对 Archive 根、staging、published、authority 做 **48 项** `AccessCheck`。四个对象均为当前普通账户所有，DACL 受保护，十二个被核位在四处均获允许。文件属性和标识在描述符查询前后一致。这里证得的是指定描述符对当前令牌的判断。实际打开或改名仍受分享、文件系统和源、目标状态约束。原 Archive 根的 `FILE_DELETE_CHILD` 也覆盖其子目录，因此仅修改原件文件权限不足以保护真实留存路径。 [既有父目录权限实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_NTFS_RETENTION_ACCESS_BOUNDARY.json)

三个仅内存存在的候选描述符均含 `OWNER RIGHTS` 读控制，做了 **35 项**检查。

| 候选对象 | 新增名字或写文件正文 | `DELETE` | `FILE_DELETE_CHILD` | `WRITE_DAC` |
|---|---|---|---|---|
| 留存只读叶 | 写正文拒绝 | 拒绝 | 不适用 | 拒绝 |
| 暂存父目录 | 新增文件允许 | 拒绝 | **允许** | 拒绝 |
| 发布父目录 | 新增文件允许 | 拒绝 | **拒绝** | 拒绝 |

暂存父目录可提供源端所需的改名权限，发布父目录可只保留新名字的添加权限。内存对照没有验证真实原件的创建、移动和持久化，也不能确认被移入的物理对象已经失去全部前置写能力。当前实际 ACL 不符合该对照。 [逐位判断与复现命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_ARCHIVE_DELETE_AUTHORITY_READBACK.json)

## 后续验收

先依据现有两项角色审签核定实际目录职责。正式方案还须绑定原件写入后的关闭、执行暂存改名的真实权源、无覆盖发布、同一物理对象回读和 Commit；留存期满的独立处置另按真实票据核定。普通 S 若与同账号的其他进程使用相同有效令牌，ACL 本身会对相同访问请求给出相同结果。是否把这些进程纳入受信范围，以及是否允许普通 S 对暂存槽有一次改名权，都需要明确的合同依据。原回证、原文、真实读取及资格条件仍按 R63/R64 逐案核验。本轮无实际删除、改名、ACL 修改、正式原件读取或任务启动。 [角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
