# 原生监督器的令牌接口适配

真实回证：管理员 token type1/elevation1；GetTokenLinkedToken 返回 type2/elevation0、SecurityIdentification(1)。C1 的 primary 断言在该接口形状上失败。同一 linked token 复制为 primary 的只读组件返回 Win32 1346；保留该拒绝，不重复转换。

V2 属于既有 Windows 标准接口的工程接线，新增研究候选机制与创新分离主张为0。通用方法为同一 AccessCheck、CreateRestrictedToken、DuplicateTokenEx、SetTokenInformation 与 MIC 接口，创新差距0。原研究机制的分离声明保持旧范围。

V2 的 linked token 仅用于识别级 AccessCheck，并核真实 type2、elevation0、level1、medium integrity。P 的创建沿用已验自有 LUA primary：type1/elevation0、high integrity、Administrators deny-only、仅 ChangeNotify。P 实际 primary 门保持。

MIC 的实际操作对照使用自有 LUA primary 的独立副本：复制为新的 primary、把该副本的完整性降到 medium，核 owner/type/elevation/integrity，再复制为 SecurityImpersonation(2) 对照 token。所有更改只作用于这些新副本；现有用户或进程令牌保留。回证须明确标为 DERIVED_OWN_LUA_MEDIUM_COMPARISON_TOKEN，普通 Windows linked identification 来源单列；两者均不宣称额外活体宿主资格。

P 与原主线程由原创建句柄绑定；在首次 Resume 前读真实高完整性/no-write-up label，并逐项核普通 medium 对照的 process VM_WRITE、VM_OPERATION、CREATE_THREAD、WRITE_DAC 以及 thread SET_CONTEXT、SET_INFORMATION、WRITE_DAC。所有失败停止；同账户 high-integrity/管理员信任边界及后续线程的资格仍须独立证明。

后继源码和 EXE 使用新版本名，保留 C1、保护副本、原 manifest、所有编译失败、退出2和诊断1346回证。新增早期有界回证用于 manifest 路径旁的 CREATE_NEW startup.json；此回证与正式资格分开。固定组件仍只使用两个七字节输出、一个 Guardian、一个普通组件子进程；原 Native main、R/O/I、CC02 原件与凭据为0。完整正式证书及全部预算门保持待证。
