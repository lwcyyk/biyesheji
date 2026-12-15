# CC02 同一内核主件的准入复用

## 可证伪的分离声明

取同一公开 NTFS 文件的创建句柄及由 DuplicateHandle 取得的精确只读副本，再取该路径重新打开的文件引用。已有入口对累加的两个角色分别取 File ID、启封记录、路径与描述符。这个具体输入中，强常规做法对真实副本用 Windows CompareObjectHandles 证明两个引用仍为同一内核对象，并仅复用已核记录。重新打开的引用或字节相同的另一文件缺该证明。实际 Supervisor 的同进程出生 FILETIME 也只需一次。

度量为三项物理事实是否再查、正常调用和请求字节、正确拒绝及原持有引用。候选保持实际授予掩码、物理同一性、实际重复消费关卡、受保护文件格式和 B 侧作用域验证。预测同一内核副本省 5 次和 5,440 字节，条件正常由 904 到 899。不同内核对象罚停，兼容模式仍照原路径检查。若任一成功路径能从裸声明取得权源、相同字节异物可复用或对象已关闭可承接，则撤回减额。

本轮公开夹具只使用自己的文件和引用。受保护目录的正向接纳、外围和联合账待真实验证。 [原可执行入口 8 次](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTECTED_EXECUTABLE_ENTRY_V1.md>) · [原主件转交](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_MASTER_TRANSFER_V5.cs.txt>)

## 实施和实际计数

Supervisor 保留继承的只读主件引用。写入引用仍须具有原准确访问位，并以 Windows CompareObjectHandles 证明和只读方为同一内核对象。新路径以一次真实对象比较替代对写入副本重复查询 File ID 与读启封记录。只有已接纳的 FileStream 和同一权源对象能复用路径、属性与保护描述符。当前进程实际出生 FILETIME 从先前原生查询继承，仍与准入证明匹配，实时 Job 检查照常。后继仍核写入副本的实际 98,304 字节预留长度。 [写入引用接纳](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_MASTER_TRANSFER_V6.cs.txt>) · [前置权源](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTECTED_SUPERVISOR_PROGRAM_V2.cs>)

五项公开文件测试通过。原接纳在四次和 344 请求字节完成，内核同物接纳在三次和 64 请求字节完成，接收器后续证据复用为零次。重新打开同路径、另一件同字节文件、关闭权源和错误权源实例均按各自条件拒绝。测试权源为公开对象夹具，未签发保护正例。联编 Main 的两个实际 Windows 进程负例均确认退出 2 和双路 EOF，未触及业务或保护位置。 [公开文件实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SAME_OBJECT_AUTHORITY_REUSE_ACTUAL_V1.json>) · [可执行拒绝实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SAME_OBJECT_AUTHORITY_CLI_V1.json>)

| 重复动作 | 减少调用 | 减少请求字节 |
|---|---:|---:|
| 写入副本的身份、启封记录改一次内核对象比较 | 1 | 280 |
| 再验同一内核对象的路径、属性与 DACL | 3 | 5,128 |
| 同进程重复出生时刻查询 | 1 | 32 |
| 合计 | 5 | 5,440 |

R2 正常条件账由 904 降到 **899／896**，相对原基线净增 56 个请求字节。实际三柄启动、证据传输和外围尾部仍要按同次账核。当前仍需至少再证明减去三次，且未入账的实际动作须继续全纳。候选可执行构建 **92,672 字节**，SHA-256 为 ef75d5250f187a2eed7481bc61a2e65207c9ce9da2fdaf9cb0cc2d163873ae7b，MVID 0864e633-e5d2-4ad0-a3e0-6aa1fe026c8e。正式保护正例、同次四角色峰值及失败收尾仍待验证。正式启动 0 次，单次额度保留。 [候选程序](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTECTED_SUPERVISOR_PROGRAM_V2.dll>)
