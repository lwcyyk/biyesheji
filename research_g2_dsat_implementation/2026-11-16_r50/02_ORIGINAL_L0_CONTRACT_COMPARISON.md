# G2-R50：原L0语义与草案比较

最高优先级结论：R37要求指定证据值和原完整文本，未规定通用活异常对象序列化。R49中“所有required components”须理解为原投影P37的实际分量，不能自动扩成全部__dict__/locals/runtime身份/隐藏图。

## 原37组与九项待批

R37共37组：16组APPROVED、12组APPROVED_WITH_RESTRICTIONS、9组CONTRACT_CHANGE_REQUIRED。本轮逐字保留ID、原决定和源记录，见R50_ORIGINAL_L0_OBLIGATION_MATRIX.json。

九项待修改候选分别针对message、args、OS filename/strerror、frame路径、模块/函数、source摘录、整descriptor、case错误text和日志。它们的4096/2048/8帧/3链/0摘录/16384/8192等值描述候选或受限诊断，未豁免原完整内容。九组保留原义务与批准九组有损替代是不同决定。

原保护头还要求真实stage/category/safe code、可靠errno/winerror、结果/来源/费用/所有权。外层文字或descriptor不足不能清除这些事实，missing仍使完整验收false。

## 投影、文本和原始对象

本轮使用 `R(E(x))=P37(x)`。原name/分类、native args值、OS字段、所需frame/source数据以及适用原完整text均按其原语义保存；没有据此要求恢复Python堆、活class指针或任意参数对象的所有内部状态。

origin_identity中的module/object binding针对实际来源模块；不能直接移成异常对象指针或class对象身份义务。原简名和分类是明确保护事实；独立exception qualname/fulltypeobject的新强义务须另批。module信息若本来存在于必需原文/字段，则仍保留在那里。

args组明确来自BaseException原生参数。JSON基本值/已约定树可按原JSON语义恢复；遇到Path、bytes、自定义/native对象、别名或类型区别，须定义原值投影和可逆关系。str(exception)、repr或pickle没有通用逆变换批准。

## 原text参考与既有脱敏

历史failure生产式为State.redact(join(traceback.format_exception(type(e),e,e.__traceback__)))；原case text还通过unittest父方法和原redact。unittest会清理相关框架帧，compact=true，并按buffer配置追加输出。

所以原完整内容是原生产语义的完整产出。要求恢复已由原已批准脱敏移除的秘密，会扩张原投影；对其他字段引入新的脱敏/省略同样没有授权。受保护来源/费用/身份事实仍按原L0优先规则保持。

## chain、notes及Group

原完整text/args/descriptor中已要求的chain/notes/Group内容保持。R37没有单独命名普遍恢复raw notes列表、所有隐藏cause/context边、循环共享图或完整live Group的义务。

这项范围澄清不准许丢弃原text或args本已承载的内容；新增独立raw图字段应单独审批。若用结构化数据再生成原text，可能需要suppress flag等表示元数据，但须证明只是恢复同一P，而非新增原始义务。

source_excerpt候选来源none/0B没有豁免原摘录。精确excerpt跨度、newS/current28C适用profile与参考F_ref若未绑定，保留UNPROVEN，不能任选当前输出作为golden。

## 表示规则

已有EQ_CODEC恢复完整canonical原字节；EQ_REF要求真实可用且持久化的全文、准确source/event/locator、确定恢复与原值相等，SHA单独不构成恢复。所有断言在原约定语义域内成立；任意Python字符串或对象的注入性不能从J相等推得。

由此形成27项裁决：3项已有等价、13项明确前提、2项新义务需另批、3项有损解释拒绝、5项未证、1项窄域不适用。它们是语义建议，当前代码完整符合性与容量另行管理。
