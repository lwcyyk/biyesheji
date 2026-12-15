# CC02 无覆盖发布的对象身份、删除权及授权费用

**按句柄改名可以保留 R63 的同卷无覆盖要求，仍需要实际发布者持有源对象的 `DELETE` 权限。** 普通保管角色若在暂存阶段也无删除权，应由另行核定的有效权限主体执行发布。原件正文仍按冻结顺序完整写入、同步、关闭后再发布。此结论来自 Windows 合同和已核 R63/R64 的阶段约束，尚无该接口的本案执行证据。 [R63 原发布阶段](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:299) · [R64 留存权限](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r64/R64_CC02_BOOTSTRAP_GRANT_DRAFT.md:19) · [FileRenameInformation 权限](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fscc/1d2673a8-8fb9-4868-920a-775ccaa30cf8)

## Windows 现有方式的合同对照

| 方式 | 能保留的义务 | 当前缺口 |
|---|---|---|
| 既有路径同卷改名 | 原已测试的无覆盖、同对象发布形状；源侧依赖 `DELETE` 或暂存父目录的 `FILE_DELETE_CHILD`。 | 路径、祖先、发起主体及实际源对象仍须同案绑定。上一轮实查的当前普通账户在 Archive 四目录均具广泛删除侧权限。 |
| `SetFileInformationByHandle(FileRenameInfo)` | 使用实际核准的源句柄，`ReplaceIfExists=false` 遇到目标已存在即失败。真实改名动作可绑定到事前验过的源对象。 | 源句柄需要已授的 `DELETE`。目标仍需受保护的目录、名字和真实访问。操作成功不等同于目录同步或崩溃恢复确认。 |
| 新建硬链接 | 可为同一 NTFS 文件增加最终名字。 | 成功后的暂存名字仍在，原 V3 单链接、旧暂存路径消失的验收不能直接复用。若两步之间中断，两个名字会共存。删除旧名字仍需单独处理；两条链接共用文件安全描述符。 |
| 在最终位置直接排他创建并写入 | 可以排除覆盖既有最终文件。 | 最终名字会先于完整正文和同步出现。仅在原合同改变或明确按可信 Commit 定义可见性的情况下，才可另行审定其等价性。当前保留同卷无覆盖的原命名空间发布及已有验收。 |

硬链接与直接创建的排除均来自其可观察前缀。取已有暂存文件、最终名为空的起点。硬链接成功当下两个名字同时存在；直接最终创建成功当下，正文还可能为空。二者都无法直接提供「完整暂存对象一次改名，在最终位置出现且原暂存名消失」的状态转换。没有为此创建或修改实际文件。 [原 V3 同卷发布和回读](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RETAINED_PROFILE_SCOPED_WRITER_V3_EXECUTION_SOURCE.py.txt:639) · [Windows 目标碰撞语义](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_rename_info) · [硬链接语义](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createhardlinkw) · [实测四目录权限](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_STAGING_AND_RETENTION_DELETE_BOUNDARY.md)

## 发布、回读与句柄关闭

合格的按柄候选必须区分三个事实。第一，实际写端、写映射、继承和复制端已结清。第二，获准发布者用和已验暂存对象一致的原生删除侧句柄完成唯一一次改名，回核源消失、目标同卷同 File ID、DACL 及实际原文。第三，删除侧句柄及可达副本均已关闭，完成已核存储同步和正式留存防护后才允许产生 Manifest/Commit。需要分别保全“动作已下发”“真实效果”“持久确认”与权限关停。任何一项不足都沿原路径保留已核前缀、拒绝补跑或记为 UNKNOWN。 [R63 的真实提交前置](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:295)

文件分享还有一个明确的先后限制。若改名柄仍以 `DELETE` 打开，独立打开同文件、同时拒绝分享删除的新读柄，会因分享冲突失败。故不能用这两个独立打开同时持有来证明无缝从改名权切换到无删除的新保护。需要另一条真正连续、已获授权的命名空间和版本保护来覆盖关闭与重开；已有同对象只读别名路线也须核到本案的真实权限、完整别名归属和角色所需的实际加载兼容性。旧实证发生在普通合成 stderr 对象，未认证该改名场景。 [CreateFileW 分享冲突](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) · [旧别名验证的对象与条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

## 发布职责怎样绑定且付费

从 R63 正式 `bootstrap_grant_v1` 的最大宽度实例重算，原紧凑排序 ASCII JSON 加 LF 正好 **1,066 字节**。若保持同一表示和 32 个十六进制字符的人员标识，附加字段 `publisher` 净增 **47 字节**，`retention_manager` 净增 **55**，合计 **102**。这两项是对具名字段表示的精确费用，未要求通过变更旧 schema 取得资格。 [R63 现有角色字段及宽度](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:482)

| 定量口径 | 净结果 |
|---|---:|
| R63 具名 M=3,969，加入两字段 | 剩 25 字节 |
| 两早拒绝案具名 M=3,880+212，增加发布者字段 | 超 43 字节 |
| 同一早拒绝口径增加两字段 | 超 98 字节 |

在保留上述前置开支下，后两行排除简单附加字段。已有共同合同 `D` 可作为另一条候选绑定途径，前提是先在 `D` 固定实际发布者及独立留存管理者、根和权限范围，由真实 U/O 原件认证该同一版本和实际 Grant。正式 L 仍在真实 Commit 后独立产生，绑定实际 `D`、Grant 与 Commit。验收方必须能从受信入口取回实际 `D` 与全部真实决定，重建每项范围，并核对**谁实际执行了发布**。共用合同只能避免重复存放同一角色声明。凡是新的当案权限原件、定位、持久回证及读写，都须按实际 CC01/CC02 口径计费。仅有旧 `Grant` 的摘要无法认证后加的角色映射。 [原 U/O/L 范围及 212 字节布局](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md) · [原共同合同认证及计费](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_RECOVERY_SOURCE_TABLE_SCOPE_BINDING.md)

下一项应依据现有角色审签冻结真发布者，选择实际可核的暂存到只读留存保护方式，并对该范围重算证据费用。原已批准合成验证用途不扩展。此次只有源码、标准和序列化计费，没有发放 Grant、修改 ACL 或执行任何实际改名、删除、正式恢复、Native 或回归。 [确认角色的现有审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
