# Entry6、Root25 与 S29 保护副本

复用先前已核验的 Windows 文件和访问检查接口，提升令牌的发布进程按 `CREATE_NEW` 建立三个代码对象。发布前核对代码目录的物理身份、管理员组所有者、受保护 DACL 和普通账户的有效权限。每个目标写入后同步，再按同一 File ID 全文读回并核对 SHA-256 和 DACL。

| 角色 | 长度 | 保护副本 SHA-256 | File ID |
| --- | ---: | --- | --- |
| Entry6 | 229,888 | `1ff9d382e97fc3cc1352a5f85e207d713c0e683fc956f6d3cda86fdbf9695862` | `ea66413a664109319cc01b00000001000000000000000000` |
| Root25 | 251,392 | `33b0abbf1c861b2df45a5e162587e97e497184d1fe5a49e0e3e5ac647ff506ae` | `ea66413a664109319dc01b00000001000000000000000000` |
| S29 | 292,864 | `f6438e662a007fb13dc0c14913e4b9f53c42fa25b4d76f1ef35fd0d261f79077` | `ea66413a664109319ec01b00000001000000000000000000` |

三份对象的所有者均为 `BUILTIN\Administrators`，DACL 受保护，安全描述符摘要均为 `226a6add4c98313094c94a82945235a9c4a03bf7ba46659b746d5d199ef812b2`。独立普通账户进程再次全文读回三个同物，摘要和安全描述符一致。三次写打开均返回 Win32 5，独立读回进程末态已知句柄为 0。

发布进程 PID 40720、出生 FILETIME `134404450744660912`，提升主令牌，发布器记录其位于 Job 内。该进程仅承担副本准备，记录的子进程启动和新 Job 均为 0。启动器观察到发布进程退出 0；其托管 `Process` 等待未提供独立的原生句柄关闭回证。发布器对三个目标共请求写入 774,144 字节，准备阶段读请求为 1,593,022 字节。普通账户独立读回另请求 797,767 字节。这些是正式 Native 之前的准备费用，正式运行源读取仍须在其预算中单独核算。

首次调用发布启动器停在脚本哈希检查前，原因是 Windows PowerShell 5.1 将无 BOM 脚本中的中文路径按本地编码解释。该次尚未创建发布日志和目标对象。入口增加 UTF-8 BOM 后的下一次启动产生上述三个实际对象，未对已创建目标重试。

正式计划、实际宿主的连续来源保管和联合容量证明仍待完成。正式 Native、原 R56 和原 28／54 启动均为 0，Native 剩余 1 次，G2 保持 active。

- [提升发布完整回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY6_ROOT25_S29_PROTECTED_PUBLICATION_ACTUAL_V1.json)
- [普通账户独立读回](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY6_ROOT25_S29_ORDINARY_READBACK_ACTUAL_V1.json)
- [启动与退出记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ENTRY6_ROOT25_S29_PUBLICATION_LAUNCH_V1.jsonl)
