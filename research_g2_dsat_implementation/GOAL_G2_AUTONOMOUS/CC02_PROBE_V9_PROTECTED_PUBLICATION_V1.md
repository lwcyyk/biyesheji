# CC02 Probe V9 的保护发布准备

## 可证伪的分离声明

固定输入为尚缺保护副本的 Probe V9，原件 53,713 字节，SHA-256 为 `2a3199a013e83f106144ce08a10ae91ac3a47dce24e91de5c2b729d0100c23de`。度量是原物件身份与原字节、目标路径占用、创建时访问边界、确认后原柄及普通角色回读。通用的复制再改 ACL 在这个输入上要增加一次改权且存在默认 ACL 窗口。采用已有实际验证的 V6 原子创建发布流程，预测创建调用一次、DACL 从第一刻即受保护、不覆盖旧物、字节相同。标准的带 DACL 的 `CREATE_NEW` 方法在同一输入能达到这一结果，保持同一技术。

这一步只处理合成 Probe V9 的保护副本与独立发布回执。使用正常 Windows UAC 及已验合格的本机账户。准备与四阶段分别计费，保持原唯一运行额度。保护叶、原件、父链、实际 Windows 准许或回收不明时停止，不重发。

## 实际结果

只读预检核对四级目录、原件身份与完整摘要，并确认两个目标名字均为空。以既有正常 UAC 路径发起 **一次**，保留实际发布者原进程句柄。真实退出码为 **2**。保护 Probe 已独占新建，53,713 字节写入并同步，同时独立失败回执已留存。 [发布者原句柄终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V9_PUBLICATION_TERMINAL_V1.json) · [原保护失败回证](C:/ProgramData/G2-CC02-SlotQualification-V1/tool/CC02_PROBE_V9_PROTECTED_PUBLICATION_ACTUAL_V1.json)

沿用 V6 的 131,072 字节读取上限时漏计了 V9 增大的正文。进入 `VERIFY_SAME_OBJECT` 后，已发 77,562 字节，再发 53,714 的回读会达 **131,276**，超 **204** 字节，被计量门在实际读取前拒绝。完整创建原柄核验还需后续 1,080 字节身份和 4,096 字节 DACL 请求，按当前调用至少为 136,452 字节。该上限未扩大，未重发或覆盖原件。发布时的同一创建原柄读回、文件 ID 与 DACL回证继续缺失。 [冻结执行范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V9_PROTECTED_PUBLICATION_EXECUTION_SCOPE_V1.json)

按范围只做一次独立普通账户只读复核。现存保护副本长度、冻结 SHA-256、四级目录、当前保护 DACL 和该普通账户实读通过。实测当前 File ID 为 `b15eeaec8deaec5e2e99230000000d000000000000000000`，DACL SHA-256 为 `1bb4931a8c75733b4ac5bf2c1de6a2c62710e494bbe250af7443aa05356ec571`。这次重新打开不能回填原创建柄所缺的事实。实际发布实验仍为 `UNKNOWN`，现存副本的独立复核登记 `ORDINARY_READBACK_PASS`。后续实际 Runner 仍须将运行范围绑定到当前 File ID，并从同一原柄核完整摘要。 [普通账户实际复核](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PROBE_V9_PROTECTED_PUBLICATION_ORDINARY_ACTUAL_V1.json)

实际产生两个受保护发布前置物件，内容写入为 53,713 字节的 Probe 加 808 字节失败回执。正式四阶段启动和凭据读取均为 0，单次运行额度完整。
