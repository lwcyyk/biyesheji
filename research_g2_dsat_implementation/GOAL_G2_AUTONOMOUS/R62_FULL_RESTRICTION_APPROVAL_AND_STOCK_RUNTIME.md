# R62 全限制令牌对 Approval 读隔离与实际运行时的边界

同一用户的全限制令牌可以在一个具名内存描述符布局中，拒绝读取 Authority 侧 Approval，同时读取独立允许的 Policy。**同一形状的令牌对当前冻结 C 盘解释器路线没有这项兼容性。** 对既有清单的 144 个实际文件，正文读检查均拒绝；33 个历史映像的执行检查也均拒绝，包括固定 `python.exe`。所以当前这组全限制令牌不能直接替换到保持原 C 盘来源与访问要求的正式 R62 入口。未启动任何进程或读取实际 Policy/Approval。 [实际回证及复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_FULL_RESTRICTED_READ_AND_RUNTIME_ACCESS.json) · [先前写受限分界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_WRITE_RESTRICTED_ROLE_ACCESS.md)

## 权限门的具名对照

两个只在内存中建立的保护 DACL 使用上轮同用户和同样的 `OWNER RIGHTS` 结构。当前普通主令牌为非提升。本轮对同一用户 SID 采用 `DISABLE_MAX_PRIVILEGE=0x1`，指定唯一限制 SID `S-1-5-12`，并核实际限制 SID 的返回值。没有设置 `WRITE_RESTRICTED=0x8` ，也未将派生令牌安装到线程。与先前 `0x9` 写受限版本相比，这次限制组也参与读权限判断。两种实际令牌区别由固定的 Windows `AccessCheck` 直接取证。 [微软 CreateRestrictedToken](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-createrestrictedtoken) · [微软受限令牌访问检查](https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens)

| 内存描述符和实际操作 | 普通令牌 | 本轮全限制令牌 |
|---|---|---|
| 保护 Approval 形状，未向限制 SID 给正文权限，`FILE_READ_DATA` | 允许 | 拒绝 |
| 同一普通角色条件下，给拟选 Policy 的限制 SID 单独授予文件通用读，`FILE_READ_DATA` | 允许 | 允许 |
| 两组叶上的 `FILE_GENERIC_WRITE` | 允许 | 拒绝 |
| 两组叶上的 `WRITE_DAC` | 拒绝 | 拒绝 |

第一组 descriptor SHA 与上轮写受限实验里同名的 `OWNER RIGHTS` 读控制描述符相同。这提供同一模型上的衔接证据。写受限令牌能读该模板，当前全限制令牌被拒。若两份实际原件的作用域采纳此形状，Policy 与 Approval 还须分别绑定真实父链、进程和确切文件。阶段后权限只有实际获准的同原件读能力或已核安全路径才能承担。表中没有读取已封存种子，也不证明后来真的交付了任何句柄。

## 当前 C 盘来源的描述符检查

从封存的普通 stock-C census 上取相同 144 个实际文件，限于固定解释器树或同机 System32，其中 33 个为该普通对照已映射映像。重新取得每个目标实际 owner、group、DACL，核查文件是非重解析的普通文件，检查前后的 size、dev、ino、mtime 均一致，同时核对记录的旧值，全数相同。访问检查不以派生令牌打开这些目标，没有读目标正文、实际角色调试或 ETW。实际只对已知文件的现有描述符和未被激活的令牌做判断。 [旧实际 C 盘普通清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SAME_RUN_ORIGIN_CENSUS.json) · [旧 0x9 的同一清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WR_STOCK_C_CENSUS_ADMISSION.md)

| 实际检查位 | 具名样本数量 | 当前普通令牌允许 | 当前全限制令牌允许 |
|---|---:|---:|---:|
| `FILE_READ_DATA` | 144 | 144 | 0 |
| `FILE_GENERIC_READ` | 144 | 144 | 0 |
| `FILE_EXECUTE` | 33 | 33 | 0 |
| `FILE_GENERIC_EXECUTE` | 33 | 33 | 0 |

特意独立查了正文读和执行位。这些拒绝没有依赖将其他位合进通用读／执行掩码才出现。固定 C 盘 `python.exe` 本身的两种读取和两种执行请求均拒绝。原 R62 的 `admit` 还要求 `pinned` 真正从固定解释器读取正文并核 SHA，而不仅比较路径字符串。若实际使用了本轮这组主体、相同的安全描述符和原读取路径，描述符就无法批准这一必需的读取。目标现场的加载依赖、权限、文件内容和 OS 返回仍各须同次验证。旧两个受限普通启动的 `0xc0000142` 不能仅用这次当前描述符返回归因到某一具体 DLL 或历史步骤。 [冻结固定解释器读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:226) · [旧初始化失败及独立诊断的范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_DIAGNOSTIC_READINESS.md)

## 对正式范围的影响

- **Witness 写隔离。** 写受限对照下选择实际另授保护的 Witness 权限有正向内存证据，原 144/33 描述符读／执行也已通过。普通加载诊断仍须按已有请求取得真实执行决定。该路线只靠写受限标志时仍不能拒绝 Approval 的原有读能力。
- **阶段前的原件读隔离。** 全限制模型可以在两个已测试描述符之间分离读取权限。将此令牌直接套给保持当前运行时对象及当前权限的冻结 C 盘入口，已经遇到实际描述符的拒绝。若希望在正式系统利用这一类能力，独立审定具有确切来源和已核访问权的运行时与实际阶段交付。当前受控 D 盘 AppContainer 的历史准备仅覆盖已有窄诊断，不能直接满足完整 R62 的固定解释器、原生闭包和所有角色。 
- **正式验收。** Witness 写封闭、独立 Policy/Approval 读权限、真实初次启动、完整 R1–R8、预 Writer 回读、真实 Job 和定向回归继续按原目标。此轮得到的是一个具体定域排除，不能以两份内存模板替代任一正式执行证据。 [原阶段读取责任](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_INPUT_AND_STAGE_BOUNDARY.md) · [当前集中决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)

`R62_FULL_RESTRICTION_READ_GATE_MODELED_STOCK_C_DESCRIPTOR_ADMISSION_EXCLUDED`。下一项是沿现有精确申请取得可核的实际普通启动结果，同时把 Approval 读端继续作为独立权限与对象来源问题审定。本轮没有修改工程、ACL 或审批；未建立真实进程或端点。
