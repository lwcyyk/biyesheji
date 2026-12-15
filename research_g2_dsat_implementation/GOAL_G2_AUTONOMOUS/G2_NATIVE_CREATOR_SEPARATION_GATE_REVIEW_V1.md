# 通用Win32迁移的分离前置审定

研究者在紧接二选一范围问题后答复“覆盖”，现登记为分离前置也覆盖通用Win32工程迁移。旧待答记录保留其历史原字节，当前决定由G2_NATIVE_CREATOR_INSTRUCTION_SCOPE_DECISION_V1.json承接。Goal已由用户恢复为active，当前阶段为分离实例研究，候选源码、二进制和实际SHA继续待定。

## 本次具体审查对象

输入族取当前冻结数据草稿中的单点实例F={x0}。x0包含policy_template.json（5879字节，SHA-256 6dd8cda56ea7db96d82b870beaaa366018deb1f8d4c0e15fd359d51d5337712c）和approval_shape.json（181字节，SHA-256 03677511c1aecffe7d6be449a923ce1a66fc261bbe1fdf7d69269d478dc0c799），并绑定当前manifest、来源及完整原字段责任。两份数据仍是未执行草稿，正式Grant、最终输入File ID和资格继续待证。本轮只读取已有草稿和证明材料，正式原件读取为0。

度量为原有READFILE_INPUT_REQUESTED_BYTES_V1：完整作用域内、从引导到退出的源文件读取请求字节累计。2MiB证据、32MiB来源、完整原字节及Hex、原始创建输出、挂起出生、Job归属、恢复前硬WS、终止能力和UNKNOWN保管等义务均保持。比较两方时须使用同一输入、能力、故障模型、信任边界及计费口径。

比较基线须包含现有成熟的原生Win32创建／监督方法：受保护文件、同物原柄及来源租约，CreateProcess挂起出生、Job限制和原柄观测、无覆盖消费记录、原始流留存及未知保管。既有S22／Root19已覆盖Authority7的38个不同原生入口；GetCurrentProcessId也有现有等价表达式。这组能力在通用基线中可用。通用基线集合的最优值尚无完整下界。

## 四要素与实例判定

| 要素 | 当前材料 | 审定 |
|---|---|---|
| 具体输入族 | 上述冻结单点x0及其原义务 | 输入可准确指认；正式执行资格仍开放 |
| 度量指标 | READFILE_INPUT_REQUESTED_BYTES_V1，全作用域计费 | 定义明确，双方应同口径 |
| 当前最强通用方法 | 比较集应包含成熟原生Win32路线及获准的来源复用方法 | 仅比较Desktop CLR无法覆盖此集合 |
| 预测严格差距 | 需要通用基线必付下界L_G(x0)与迁移候选完整上界U_M(x0)，且L_G(x0)>U_M(x0) | L_G、U_M及正差距均未建立 |
| 至少一个有效分离实例 | 当前未给出使上述不等式成立的实例 | 未通过实现前置 |

现有34,720,768字节是指定Automation NGen文件的实际长度。在每次尝试完整复读该文件的路线下，它比33,554,432字节多1,166,336字节。这一必要费用约束可继续引用，其适用对象是该全文复读路线。它没有给出成熟原生Win32方法也必须读取同一CLR文件的理由。

Root19九个原生映像的长度合计12,038,904字节，仅是既有角色的参考盘点。该角色与未来创建器的完整职责、实际提供体、引导来源和失败费用尚未等价，故这组数不能充当未来创建器完整费用上界。当前迁移没有实际源码或运行，整体费用也未测得。

纯语言迁移所依赖的同一组Win32能力在通用基线中可用。现有材料尚未证明通用方法为完成相同任务必须承担额外代价。故本次结论为SEPARATION_NOT_ESTABLISHED，候选实现准入false；整个研究目标不可能的结论仍未成立。

## 下一步研究边界

先确定相对成熟通用基线的确切能力差异或必要费用，给出同一实例上的可审下界与候选完整上界，再检验正差距。任何借助放宽信任边界、少留原文、漏计引导／失败／外侧主体或缩小原验收范围得到的差值，均无法完成当前前置。

输出保管修复还须保留R57的独立终止能力，并补上强制停止期间每路字节锁持续到其写者及在途I/O终结的证据。本轮没有选定或实施该候选修复。既有R59/R60容量证明直接复用。

正式Native、原R56 14/20/12和原28/54执行均0；正式额度消耗0、剩余1。八类原默认null、完整G4／B–H／R1–R8的false状态及历史UNKNOWN保持。

## 来源

- [范围决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_CREATOR_INSTRUCTION_SCOPE_DECISION_V1.json)
- [冻结数据草稿及哈希](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_CURRENT_INPUT_DRAFT_REBIND_ACTUAL_V13.json)
- [CLR费用的条件性边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_OUTER_PROVIDER_ROUTE_COST_ACTUAL_V1.json)
- [现有通用原生能力与字段覆盖](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_NATIVE_CREATOR_REUSE_COVERAGE_ACTUAL_V2.json)
- [停止能力与保管责任](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_STOP_CAPABILITY_RECONCILE_ACTUAL_V1.json)
