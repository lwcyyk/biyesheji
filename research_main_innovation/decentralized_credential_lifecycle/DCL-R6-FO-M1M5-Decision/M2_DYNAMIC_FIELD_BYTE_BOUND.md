# M2：动态字段与逐字节上界

## Material Passport

DCL-R6-FO-M1M5-Decision；M1M5/review-1；2026-11-17，Asia/Shanghai。ANALYZED：只读源级/数学/合同审查；当前会话自检，无外部独立审稿或动态资格证据。92原输入、9相关源码、64冻结材料已作一次摘要核验；旧输入内容与业务源码保持。模型/REF/变异/重放/WSL/平台查询0，新增运行机制代码0。旧11,731历史摘要核验继承前序已完成审计，本阶段锁定上一交付154文件，保护基线共11,885文件；本阶段执行写范围仅为新研究目录及导航前缀。

**固定字段得到有限界；新身份/异常profile仍需审批。** 每项生产位置、类型/值域、编码、次数、失败分支、raw责任和恢复条件见[M2_FIELD_BOUNDS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/M2_FIELD_BOUNDS.json)。正文数值按字节计。

|字段|已证/条件raw或UTF8界|建议阈值|分类|
|---|---|---|---|
|session|None|64|CONTRACT_REVISION_REQUIRED|
|relative path|None|256|CONTRACT_REVISION_REQUIRED|
|absolute path/traceback path|None|1024|CONTRACT_REVISION_REQUIRED|
|status|21|None|CONDITIONAL_PROVED|
|monitor labels|35|None|PROVED|
|hash|64|None|PROVED|
|counter valid|24|None|CONDITIONAL_PROVED|
|intent valid|279|None|CONDITIONAL_PROVED|
|journal|None|None|UNRESOLVED_EXACT|
|F1 normal state|8388608|None|CONDITIONAL_PROVED|
|F1 normal trace/result|None|None|UNRESOLVED_EXACT|
|F4 result/mutation|None|None|UNRESOLVED_EXACT|
|exception/error/oracle error|None|65536|CONTRACT_REVISION_REQUIRED|


status界21对应原有结果状态词汇；monitor共有19个源级输出label，最长35。源枚举、scope/type/version等其他字段独立保留，21不会被当成任意未来错误文本上限。SHA固定64 ASCII，合法counter24和intent279继承固定ABI条件；任意损坏原件长度继续null。

正常state8MiB是前轮源级保守JSON profile；134个最短反例state组件包络为1,124,073,472 bytes。这仍属于宽上界，实际超额尚待见证；外层完整result/wrapper/error max继续null。旧cut下B≤365加3个network动作，generated≤12000×368=4416000，distinct≤4416001，均为条件整数范围。F4固定63 threshold行、1029 policy记录/正常实例及10个mutant结果身份保留，完整编码/异常输出max仍null。

待批命名profile：session采用1…64个安全ASCII；相对路径≤256 ASCII、深度≤4；guest绝对prefix≤1024 UTF8。安全ASCII JSON token分别≤66/258，通用有效UTF8的ensure_ascii字符串按≤6b+2给6146。包装、缩进和重复出现另计，字符数与UTF8字节数分别核验。

原92路径长度直接由已锁元数据计算，最大132 UTF8 bytes；该数只约束既有引用。旧64锁可确定42个src/*.py原件及名称/字节集合，见[M2_NAMESPACE_PROFILE_PROPOSAL.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-M1M5-Decision/evidence/M2_NAMESPACE_PROFILE_PROPOSAL.json)。未来6个新模块、绝对源根和实际argv/运行时锁仍待确定；run_batch.finally的glob集合须精确绑定。

增长族均保持原92业务输入：改变session身份长度、source命名/路径前缀、系统/加载错误的异常payload或重复次数。平台argv/FS可能有自身上限，但当前资格尚缺；既有业务JSON不会提供这些外部界。异常的64KiB仅为建议留存/溢出阈值，全量产生界仍null。原字段中任意控制字符可放大JSON转义；raw64KiB不保证JSON carrier也≤64KiB。

预检拒绝超长身份改变的是允许启动的环境范围，模型转换与冻结输入保持。对已经产生的超长原始异常，保留真实前缀并标明缺失只能得到INCOMPLETE/UNKNOWN；若原合同要求全故障全量raw，需显式变更或先证明外部产生界。摘要或截短字段无法充当原件恢复证明。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
