# 当前父来源接收门与旧读取账的版本复核

本次为源码只读核对，未运行候选或修改源码、ACL、保护对象。正式 Native 启动 0 次、剩余 1 次；G2 继续 active。所述结论只适用于本记录列出的文件版本。

## 当前接线

Root 当前候选 `root_cap_candidate.c` 的 `root_sources_and_proofs` 在正式分支调用 `root_bind_native_parent_source`。后者先要求发行者资格、内存资格和非零映像范围，然后将继承的元数据柄和节柄交给 `g2_parent_source_accept`。该助手对元数据与保护文件进行身份、长度和 ACL 检查，创建并查询映像视图，调用 `NtAreMappedFilesTheSame`，复核原柄并清理视图。助手验证摘要字符串格式并将传入值记入状态；它没有调用正文散列函数来独立证明该摘要。该摘要的正确性、对应同一物理原件及其贯穿生命期的权源，必须由合格发行者及连续保管证据提供。

当前候选源中，`root_parent_issuer_qualified`、`root_parent_memory_qualified` 和 `root_parent_image_extent` 为静态零初始化，所检索的候选源及头文件没有对它们的赋值或取址；`entry_issuer_actual_verified` 和 `entry_root_parent_binding_qualified` 同样处于零初始化且无赋值或取址状态。分别对应 `ROOT_PARENT_SOURCE_QUALIFICATION_PENDING`、`ENTRY_PROVIDER_ISSUER_PENDING` 和 `ENTRY_PARENT_ROOT_SUCCESSOR_BINDING_PENDING` 停止门。检查范围为本次候选目录中的 C 文件与头文件及其局部接线；正式构建仍须依据完整预处理产物、真实输入和实际身份重新核验。不得以进程 PID 或聊天授权把这些字段设为通过。

## 与旧预算的关系

V171 的第二次完整 Entry 映像读取是 Root29 旧正式路径与诊断 Keeper 同时各自散列的条件风险。当前 Root 候选所接父来源助手本身不发出这笔第二次显式正文散列；已有 V176 合成组件也观测到接收侧正文读取请求为 0。该组件使用夹具资格，尚未证明真实发行者、受保护发布或跨进程连续保管；映射、页面加载等隐式 I/O 仍须另计。

因此，不能把 V171 的旧构建公式直接当作当前候选必然多付一份正文，也不能据此从完整正式账中扣除一份读取。真正的正式发送方尚未形成合格同次账，其一次完整散列、原柄／节转交、接收端元数据和映射、失败收尾及系统隐式费用须依实际实现归属。V199 的 32,893 字节条件余量只在其列明的旧账已包含项目和一次报告读回等假设下成立，不能覆盖尚未量化的项目。

## 对 Keeper 正向合入的影响

现有 V200 的两份合成报告和 V201 的历史受保护报告分别证明局部解析及旧合同拒绝。当前目录下未检索到带 `trace_guard` 的 `ROOT_RECEIPT.json`；这项文件名范围的检索不能排除其他名称或目录中的对象。完整合入仍需含新合同字段的 Root 报告、S 报告与各自受保护读回声明，核对它们与同一 Attempt、实际源摘要、终态及六路封存对象的绑定。

要关闭这道门，须先形成受信发行者和可验证的句柄连续保管，建立真实映像范围及完整资源账，再通过受保护对象的实际正向合入。候选门保持关闭；完整 G4、B–H、R1–R8 以及 2 MiB／32 MiB 联合资格继续待证。

## 文件摘要

- Root 候选源码 SHA-256：`bdedd5805b8a4c19dab0df25a5046a3706129b67307b08a98a557308ad1eaa20`。
- 父来源转交助手 SHA-256：`24898d2555c26d932d3502c7fd1effccda5394b1eb3a859b2fd873f637c83c82`。
- Entry 候选源码 SHA-256：`68d9f6c3eb656be5ed49424627b8ef0e025af86a878661f48cc492c0efcaf40d`。
- 依据还包括 `G2_ROOT_ENTRY_MANIFEST_REALLOCATION_ACTUAL_V1.md`、`G2_PARENT_SOURCE_TRANSFER_HELPER_ACTUAL_V1.md`、`G2_ENTRY_PARENT_SOURCE_BIRTH_AND_WIRING_ACTUAL_V1.md`、`G2_ROOT_KEEPER_RECEIPT_CAP_AND_CONTRACT_ACTUAL_V1.md` 和 `G2_KEEPER_TRACE_JOIN_COMPONENT_ACTUAL_V1.md`。
