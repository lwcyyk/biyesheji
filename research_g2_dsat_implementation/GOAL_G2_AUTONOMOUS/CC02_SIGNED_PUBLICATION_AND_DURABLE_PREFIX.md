# CC02 签名发布见证的容量与重启恢复条件

**签名可以证明授权见证来自哪个签发方，证据仍须在独立保护下留存。** 在此前列出的三份原生二进制决定格式中，若增加一条独立发布签名记录，具名元数据可做到 **4,087 字节**，余 **9 字节**。这一算式不适用于当前 212 字节的批准原件布局，也不认定本机已经有合格的签发身份或独立留存位置。 [既有三决定及二进制对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_APPROVAL_ORIGINALS_CAPACITY_AND_AUTHORITY.md) · [原共同合同和发布见证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_PUBLICATION_WITNESS_COMMIT_BINDING.md)

## 独立来源需要的证据

同账户软件存放的受保护签名密钥，仍须核实**谁能使用签名接口**、签发程序观察了什么、真实签发的范围如何绑定。微软 DPAPI 说明一般可由具有相同登录凭据的用户解密数据。仅凭该账户内的 DPAPI 存放，不能确认是哪一个同账户进程签发。Windows Hello for Business 的设备密钥与真实用户认证有明确的注册和部署前提；该用户认证单独不证明某次 NTFS 发布已由授权对象真正完成。 [DPAPI 的保护范围](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata) · [Windows Hello 注册及认证责任](https://learn.microsoft.com/en-us/windows/security/identity-protection/hello-for-business/how-it-works)

在本机只读查询了 Win32 服务注册的三个已知项目命名模式 `auth-lifecycle`、`h2-authority-synth`、`G2DSAT`，可见匹配为 **0**。这不覆盖其他命名、其他设备或外部签发方。未查询私钥或真实用户凭据，未与服务接口交互，没有创建密钥或发出签名。现有 `authority` 实测只证明普通和受限令牌差异，未提供额外真实签发者。 [实际普通／受限对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_COMMIT_WRITER_TOKEN_BOUNDARY.md)

## 可审的时序与具体字节账

采用标准 Ed25519 的 **64 字节**原始签名作宽度对照。见证者须已获资格且真正观察到无覆盖发布、原对象与最终物理身份相同、实际原文核验、宽权句柄结清及约定的存储确认。其签名内容至少绑定正式 D、G、同一 Attempt、原件角色、已确认的 Manifest 对象和实际结果、同一时钟域下的观察时点。原记录的固定字段可供无歧义重建；若角色、时钟域或目标有多种合法解释，必须在实际签发范围中消除歧义并按真实记录另计。见证可以先于持久 C，因而不能把 C 的确认结果作为同一先行见证的输入。L 仍在真实 C 之后独立批准，一次 Handoff 保持真实绑定。 [R63 原状态机](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:299) · [Ed25519 标准宽度](https://www.rfc-editor.org/rfc/rfc8032#section-7)

具名纸面布局为已列的三份决定各 `角色1+决定1+范围摘要32+收件时点8`，另有原 Commit 见证时点 8，合计 **134**。本次增加一个发布结果值 1、实际发布见证时点 8、原始签名 64，合计 **73**。在版本与算法、查看人、固定证据槽以及唯一合格验证公钥都已经由经核的 D 冻结，且无需每案重复保存这些元数据时，得到如下算式。

| 具名候选 | 每案 M | 对 4,096 的余量 |
|---|---:|---:|
| 保留旧 212 加 73 的发布记录 | 4,165 | 超 69 |
| 旧二进制对照 134 加 73 的发布记录 | 4,087 | 余 9 |

二进制路径要求真实批准源**直接**产生这些固定原始记录，仍有真实 U、O、L 三方独立决定。不能把已经发生的自由文本、桌面答复或其他格式另行压缩就将其登记为原始授权；实际签名／证书、事件原文、定位、时钟域、额外槽及回读须按原合同归集。若无法由可信独立发布观察者从受保护材料重建真实签名消息，73 字节只提供一种不可验证的表示。任何现有角色都尚未取得这些资格。 [旧 3,880 字节口径](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SCOPE_RECONSTRUCTION.md) · [CC01 原件和新增元数据费用](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r60/R60_MINIMAL_PATCH_OR_CONTRACT_REQUEST.json:62)

## 签名本身不能判定冷恢复的两个前缀

令两个抽象历史具有相同的 D、G 和旧批准。历史甲在 Commit 或启动消费之前停止。历史乙已经有真实签名 Commit，且在允许的后续阶段已经耐久消费某 Attempt。若提交和消费记录可以一起消失，冷恢复时两条历史均只能见到相同的初始材料和缺失槽。验签可以拒绝错误签名；当原记录和签名都不在时，验签没有材料可区分这两种状态。将缺失登记为未消费会在历史乙允许重用。原防重规则因此仍要依靠受信且持久的前缀事实，或在不确定时停止并登记 `UNKNOWN`。这个反例只比较可观察的恢复信息，没有改变任何实际文件。 [已实查的一次消费与回执边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md) · [原跨重启槽保护](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ONE_SHOT_SLOT_CUSTODY_AFTER_RESTART.md)

因此，正式范围即使采纳可验签的发布记录，也仍须独立证明存储持久化、原文可回读、最后使用范围、已消费事实不会因普通主体改动而消失。当前可优先沿原格式的排他提交槽推进，或者由实际目录授权者给出可审的独立签发与持久见证来源，二进制 207 字节只作为后者的条件计费。第一决定点仍是已冻结两案角色和真正的提交储存主体。本轮没有签发或挂载、修改 ACL、读取正式原文、运行两案或原生与回归。 [现有正式角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
