# CC02 已验运行时来源的实际 NTFS 写权限

## 可证伪的分离声明

输入族为已分别验签的 282 项运行时物件和当前实际祖先目录。具体实例取已签名 coreclr.dll。通用单独验签可以证明读取时的可信字节，却不约束验完后其他主体能否通过目录替换同名文件。最强常规复核应核同物 File ID、规范路径、原生 DACL、持有者、授权写入与连续保管。候选只读实现该检查。预测明确的只读主体在当前实际普通令牌的 AccessCheck 中没有写入、删除、改属性、改权限或取得所有权；显式可变更权与所有者逐项保留真实 SID。原生 ACL 中未理解的可写 ACE、过宽描述符、父目录不可读取和任何错物候选继续未证。等价只读 NTFS 权源检查可取得相同结果。

度量为 282 项的同一 File ID 与实际描述符、同时原祖先柄和一次一个叶柄、当前普通令牌有效权限及可信服务能够变更的现实边界。只读属性、文件 ID、目录安全描述符和内存 AccessCheck。不重读 282 件正文，不写系统 ACL 或使用真实凭据。旧文件签名证据与此次权限快照之间的连续性仍须实际绑定。

## 当前文件与父链

282/282 项成功以只读原柄核规范路径、原生 DACL、属性、链接和 File ID。File ID 全部匹配原验签清单。叶所有者均为 SYSTEM，原生描述符均为 712 字节。实际普通查询令牌的有效授予掩码均为 0x001200a9，未发现写数据、追加、改属性、删除、改 DACL、改所有者或删除子项权限。有效变更 Allow ACE 只出现 SYSTEM、TrustedInstaller，未归类 ACE 为零。所有原件未处于删除挂起。发现 228 项各有两条硬链接，54 项各有四条。不能把另外使用的单链接守卫应用到这批实际包文件。目录名连续性仍需与完整 File ID 和对象 DACL 合用。 [282 项原生结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RUNTIME_SOURCE_RIGHTS_ACTUAL_V1.json>)

普通身份成功读取十个祖先中的九个。卷根存在已认证用户的新增子目录许可 0x4。Program Files 的变更 Allow 含系统管理员和服务权源，普通有效变更为否。包自身、引擎目录、Modules 和两个实际模块子目录均只列 SYSTEM 和 TrustedInstaller 的变更许可。普通读取 WindowsApps 原描述符遇 Win32 5，单次正常提升诊断随后成功。诊断原进程退出 0。WindowsApps File ID 为 b15eeaec8deaec5ebd000000000001000000000000000000，所有者为 TrustedInstaller，原描述符 356 字节，SHA-256 bfcab74170a8f88b8192c43edeb7c7a20b585ca5c89e6b0e4a84e7eb9f854020。该目录仅列 SYSTEM 与 TrustedInstaller 变更许可，提升令牌仍取有效读执行 0x001200a9。此次未切换目录权限或主动启用越权特权。 [原生提升回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_WINDOWS_APPS_PARENT_RIGHTS_ACTUAL_V1.json>) · [原进程退出](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_WINDOWS_APPS_PARENT_RIGHTS_TERMINAL_V1.json>)

## 连续性的剩余证明

本轮证明的是当前文件权限快照。SYSTEM 与 TrustedInstaller 仍能合法维护原件，其他提升管理行为与上级命名空间也有独立能力。正式同次加载须明确可变更信任主体并在作用窗口约束替换，或取得可复核的原对象变化证据。逐件顺序保有只用于本轮读权限，不能据此声称 282 个文件已同时冻结。直接长期持有全清单会越原正式 48 句柄限。还须按真实加载闭包绑定先前逐件验签的字节并计费。未写保护目录、未读取凭据或运行候选入口，正式四阶段 0 次、余 1 次，调度 active。 [既有独立离线验签](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OFFLINE_INDIVIDUAL_RUNTIME_TRUST_V1.md>)
