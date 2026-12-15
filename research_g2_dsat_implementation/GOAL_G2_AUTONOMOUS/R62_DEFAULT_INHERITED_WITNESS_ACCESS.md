# R62 默认继承下的 Witness 写权限核查

在 Windows 内存描述符推演中，以现行研究根为父目录，按原 Writer 的“两级新目录加一个新 Witness”依次套用默认安全继承。当前非提升普通账户在推演出的 Witness 上通过 `FILE_WRITE_DATA`、`FILE_GENERIC_WRITE` 和 `WRITE_DAC` 检查。换用已准备的 CC02 保护根作同样推演，这三项仍通过。**这两种默认继承布局都不能给同有效令牌的 P 和子角色提供写权限分离的证书。** 目标目录和文件均未创建，尚无正式文件打开或正式角色实测。 [实际观测与复现文本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_MODELED_OUTPUT_DACL_ACCESS.json) · [冻结的目录和 xb 创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:394)

## 模型和实际取证范围

用 Win32 `GetNamedSecurityInfoW` 只读取两个现存父目录的 owner、group、DACL。以当前非提升进程的真实普通主令牌作为默认创建者，只在内存中调用 `CreatePrivateObjectSecurityEx`。对父目录和运行目录以容器模式推演，针对 Witness 以非容器模式推演。三个步骤使用 `SEF_DACL_AUTO_INHERIT`，`CreatorDescriptor=NULL`，并传入文件通用权限映射。通过同一令牌复制的模拟令牌执行 `AccessCheck`，它未安装到线程或交给其他进程。所有复制令牌、描述符及 API 返回内存均释放。没有读 SACL、打开实际候选文件、改变现有权限或生成两级目录。 [微软 CreatePrivateObjectSecurityEx 的继承规则](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-createprivateobjectsecurityex)

第二个父目录仅是只读比较，不复用 CC02 的输入保护空间作为 R62 输出。实际读回 `CC02_EARLY_ARCHIVE_V1` 的 DACL 有四条 ACE、保护位为真、可继承 ACE 为 **0**。在本次不指定子对象安全描述符的模拟里，后继对象会使用可用的继承成分、默认 owner 和令牌的默认描述符。现有父目录上的直接保护条款不能凭名称自动延续给全新子文件。两种模型的叶描述符宽度和摘要都有记录，结果取决于本次实际父描述符和当前普通令牌。 [现有保护根权限与适用范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md) · [原实际路径状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_INCEPTION_AND_POSTEXIT_READ_FENCE.md)

## 两条布局的实际内存结果

| 具名项目 | 现行研究根的默认继承 | 已有 CC02 保护根作默认继承的对照 |
|---|---|---|
| 实际父描述符 | 260 字节 | 208 字节 |
| 两级内存推演目录 owner | 均为该令牌用户 | 均为该令牌用户 |
| 推演运行目录的 `FILE_ADD_FILE / FILE_ADD_SUBDIRECTORY / WRITE_DAC` | 均允许 | 均允许 |
| 推演运行目录的 `FILE_DELETE_CHILD` | 拒绝 | 允许 |
| 推演 Witness 描述符 | 172 字节 | 168 字节 |
| 推演 Witness 的 `FILE_READ_DATA / FILE_WRITE_DATA / FILE_APPEND_DATA / FILE_GENERIC_WRITE` | 均允许 | 均允许 |
| 推演 Witness 的 `DELETE / WRITE_DAC` | 均允许 | 均允许 |

目录层的 `FILE_DELETE_CHILD` 拒绝仍需与叶的 `DELETE`、实际共享和对象生命期分开判断。这里未执行删除或实际正文访问。DACL 内存模型也不能代替强制完整性、真实 NTFS 创建选项、实际打开的分享、重解析、保护范围、令牌在实际进程中的角色和已存在句柄的完整合同。 [微软文件访问位](https://learn.microsoft.com/en-us/windows/win32/fileio/file-access-rights-constants) · [冻源 UCRT 分享核验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_XB_AND_UCRT_SHARING.md)

## 对正式权限选择的直接影响

冻结 `spawn` 使用 `CreateProcessW`，该路径没有给每个子角色另外传入限制主令牌。原 Job 安装的进程数、提交内存、退出等限制也不等于文件 DACL。若正式 P 和子角色确实使用与上述同等的普通有效令牌、文件采用所列默认继承、没有独立完整性与写保护，两个角色对同一叶文件的等效请求仍得到同一允许判断。当前 `xb` 的静态共享允许读写共享，因此 `CREATE_NEW` 和冻结的 Job 归属无法补出这条权限分离。只有已核独立文件保护、经批准的差异令牌或经过真实授权的独占写能力，才可承担 R62 原 Witness 从落盘到取回的防旁支改写。 [冻结实际创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [冻结 Job 约束](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:625) · [微软 CreateProcessW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessw)

已有具名写受限令牌则曾在**现行研究根**的 `FILE_ADD_SUBDIRECTORY` 检查被拒。这条已测阻碍与本轮普通令牌的允许模型共同收敛正式选择。当前既不能用默认普通身份宣布 Witness 已隔离，也不能用现有写受限样本宣布原入口会成功创建。实际修改时要在两级目录及叶文件同时证明有效权限、所有者改权、名称空间保护、写句柄和关闭。当前审批的直接 ABI 和两案早拒绝工程范围均独立。 [已有写受限实查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WRITE_RESTRICTED_PATH_ADMISSION.md) · [当前独立审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)

`R62_DEFAULT_INHERITED_DACL_MODELS_DO_NOT_ESTABLISH_WRITER_ISOLATION`。两种“只沿用默认继承”的具名布局不能作为验收证书。下一项是审定真实 P 与子角色的有效令牌、写端授权和新运行根的创建规则，再对正式创建的原物逐级核权限与退出保全。本轮仅对既有描述符作内存计算，没有修改 ACL、代码、输入或运行正式目标。
