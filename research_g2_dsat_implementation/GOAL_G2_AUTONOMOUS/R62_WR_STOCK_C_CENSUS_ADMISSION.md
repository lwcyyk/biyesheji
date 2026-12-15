# R62 写受限令牌对已封存 C 盘加载清单的只读检查

**144 个已封存的 C 盘运行时对象均通过本轮写受限令牌的读权限检查，其中 33 个历史映像均通过执行权限检查。** 文件大小、卷、File ID 与末次写入时间的校验也全部一致。这排除了这份清单内部的描述符读／执行拒绝；历史 `0xC0000142` 仍缺实际 loader 阶段或故障模块证据。上一轮核到的原输出根创建拒绝及消费槽父目录删除权分别继续成立。 [本轮完整 144 项与复现命令](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_WR_STOCK_C_CENSUS_ACCESS.json) · [原具体路径准入结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WRITE_RESTRICTED_PATH_ADMISSION.md)

## 真实输入、访问上下文和结果

名单取自以前固定解释器普通进程的源 census。它覆盖 boot、runtime、parser、native import boundary、child stdio 与后续自有映射观察。名单中 66 个是 Python 模块源、50 个为缓存、33 个标注为已映射 PE；有 5 项同时处于两个类别，最终独立路径为 144。全部在 C 盘固定解释器树或同机 `System32`。本轮不会读取数据文件正文、任何凭据或正式 Policy/Approval。装入普通诊断的脚本只调用纯文件元数据和访问检查。 [原实际 C 盘普通清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SAME_RUN_ORIGIN_CENSUS.json)

沿用上一轮真实当前普通令牌派生的同一形状 `DISABLE_MAX_PRIVILEGE|WRITE_RESTRICTED=0x9`、限制 SID `S-1-5-12`。不把派生令牌装到运行线程，不用它打开候选文件，不启动目标。逐路径读 `GetNamedSecurityInfoW` 的当前描述符，并对普通令牌和派生令牌分别调用 `AccessCheck`。每一项的请求为映射后的文件 Generic Read `0x00120089`。历史已映射映像还加一项 Generic Execute `0x001200a0` 检查。访问许可检查前后 `lstat` 均保持同样的对象元数据，并排除了本次照对的重解析文件。 [本轮精确能力检查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_WR_STOCK_C_CENSUS_ACCESS.json) · [标准访问权位](https://learn.microsoft.com/en-us/windows/win32/fileio/file-access-rights-constants)

| 具名操作 | 数量 | 普通令牌 | 写受限令牌 |
|---|---:|---:|---:|
| 同一描述符文件读取权限 | 144 | 全部允许 | 全部允许 |
| 已映射 PE 执行检查 | 33 | 全部允许 | 全部允许 |
| 描述符读取失败 | 0 | — | — |
| 当前 `size`、`st_dev`、`st_ino`、`mtime_ns` 与前案相同的路径 | 144 | 同一实际读取 | 同一实际读取 |

这里是对安全描述符与具体令牌进行的授权判断。实际 Windows loader 还要完成真实进程初始化、依赖发现、映像加载、初始化代码、资源访问及确切回值。父目录、进程初态、文件分享、Code Integrity、Start 属性及 Loader 实际消费的同一次物理文件需要分别核取。相同期望路径和相同 `lstat` 不代表本次实际执行的依赖集合，也不自动产生下次访问授权。以前 G4 中 4 角色共同复读和外部 PE 的 R2 费用尚按实际来源计。当前许可无助于去掉任何一笔真实必需读取。 [原分支的 R2 字节不相容边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_STOCK_C_R2_SAME_RUN_LOWER_BOUND.json)

## 原初始化失败的检索边界

旧 `full_restricted` 与 `write_restricted` 普通启动分别记录 PID 24840、14876，退出码均为 `0xc0000142`。历史材料没有给预计初始化阶段的确切 DLL。本轮还用证据文件最后写入时间为线索，在 `2026-11-18T03:37:08.7745462Z` 到 `03:49:08.7745462Z` 的已知范围只查询 `Application` 中 `Application Error`，ID 1000，并把可采信的事件限定为上述实际 PID 和 Python 映像。这段可读取查询报告该 provider/ID 在窗口中没有事件。使用文件时间是近似定位；结果不能用于推定原进程未发生故障、没有其他日志或初始化未到达某一步。原 `0xC0000142` 保持事实，具体 DLL 和条件仍待证。未启用 ETW、诊断服务或额外的 Windows 运行采样。 [历史两进程身份与退出](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_PRIMARY_TOKEN.json) · [本轮事件查询范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_WR_STOCK_C_CENSUS_ACCESS.json)

`R62_WR_STOCK_C_NAMED_144_DESCRIPTORS_GRANTED_LOADER_PHASE_OPEN`。后继优先核真正获准的运行环境和精确初始化观察，并同时闭合保护槽父目录和正式输出根。数据只排除这份已知清单中的描述符拒绝。正式源代码、ACL、Job、CC02 恢复及动态回归均未执行改变。 [原实际写受限输出与消费槽边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WRITE_RESTRICTED_PATH_ADMISSION.md) · [当前统一状态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json)
