# M4：CAT222文件目录与条件容量

## Material Passport

DCL-R6-FO-M1M5-Decision；M1M5/review-1；2026-11-17，Asia/Shanghai。ANALYZED：只读源级/数学/合同审查；当前会话自检，无外部独立审稿或动态资格证据。92原输入、9相关源码、64冻结材料已作一次摘要核验；旧输入内容与业务源码保持。模型/REF/变异/重放/WSL/平台查询0，新增运行机制代码0。旧11,731历史摘要核验继承前序已完成审计，本阶段锁定上一交付154文件，保护基线共11,885文件；本阶段执行写范围仅为新研究目录及导航前缀。

**实际F_total_max与B_total_max均null。** core199继续为92输入＋104结果＋journal/counter/intent3；F1 trace及内嵌REF/replay/mutant字段按原carrier计数。[M4_PROPOSED_FILE_CATALOGUE.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/M4_PROPOSED_FILE_CATALOGUE.json)

|CAT222待批组|最大文件槽|
|---|---:|
|原稳定core|199|
|8个raw流carrier|8|
|stop/exit/resource/collector故障|4|
|identity/runtime/authority/verifier|4|
|manifest/SHA/ZIP|3|
|全局active tmp、failed tmp、archive.part|3|
|terminal receipt|1|
|条件合计|222|
|距256槽|34|

这是具有封闭writer、固定命名和保留规则的合同目录建议，当前实际实现的文件生成规则仍缺。新增oracle证书、复制源/输入、重复raw/base64、额外transport、并发atomic版本或失败后retry都会使目录前提失效。源/运行时原件引用必须真实可用，原始字节availability通过核验；hash独立存在仍不足以替代原件。

parent作为唯一application writer，一次仅有一个全局active stage；failed stage及archive.part峰值额外计数。失败后继续保留真实孤儿，由预分配的stop/exit/terminal路径记录状态；仅在原子提交及持久引用确认后删除临时名。稳定文件与tmp/旧版本同时存在时双计，rename的瞬时前后按实际占用计费。目录/inode/FS allocation与物理可用性仍须资格，212MiB仅为文件payload包络。

条件metadata profile：1802个resource sample×512＋2048个capture event×256＋4096头＋8个其他carrier×65536＋manifest(222×768＋4096)＋SHA列表222×323=2221594bytes，小于4MiB，余1972710bytes。八个其他carrier为stop/exit/collector/terminal4个，加identity/runtime/authority/verifier4个。合法counter/intent若分配metadata再加303；损坏raw及任意长异常继续缺界。字段/编码尚未实现，实际metadata max仍null。[M4_CONDITIONAL_METADATA_PROFILE.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/M4_CONDITIONAL_METADATA_PROFILE.json)

ZIP_STORED、222成员、文件名≤256且无extra/comment的条件开销≤222×(76＋2×256)＋22=130558bytes；64MiB ZIP仅能容纳≤66978306bytes此格式原件payload。压缩ZIP另需硬界，平均压缩率无法证明容量。旧完整声明工作journal下界即超过这个STORED payload空间；该矛盾依格式/全量入包前提，压缩模式及聚合实际超额仍待证。

journal的raw64/metadata4归属决定尚待用户裁决，receipt小profile无法补足journal差额。无论选哪种，archive、stream、metadata、staging与同存原件均纳入对应政策子池；借用子池容量必须形成明确新合同，当前16/64/4/64/64MiB原政策保持。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
