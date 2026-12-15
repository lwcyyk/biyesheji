# 最小充分关闭证据模型

本轮为静态、来源绑定的纸面分析，当前P2三原则均UNDECIDED；实现、运行和资源资格保持未取得。

## 1. 固定真实世界与声明类型

世界w包括原授权/撤回历史、TokenRows、ActiveHandlers缓存、网络中已发未到/已丢请求、AuditPending、历史材料及允许的未来环境/控制。仅当前数据库行不足以表示w。g为退役root-generation，E为声明native入口/接受路径。

采用既有类型：`Closed_native(g,w) = IssuerCut(g,w) AND NativeCreationCut(g,E,w) AND MaterialsInactive(g,E,w)`。

IssuerCut约束Q/Gate新授权；NativeCreationCut对全部合法延伸量化，Token Insert是本例材料创建LP；MaterialsInactive要求全部旧/派生g材料在声明fresh DB-backed接受路径失效。post-invariant要排除重开/新增旁路。完整范围是前提，缺它保留UNKNOWN。依据[R3_NATIVE_ENTRY_CUT_AUDIT.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/R3_NATIVE_ENTRY_CUT_AUDIT.md) §2–4、[PROTOCOL_SPEC.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/D1/PROTOCOL_SPEC.md) T12–19。

`OutcomeResolved(a)`、`NoEffect(a)`、`EffectClosed(g)`、`BDone`、`AllExited`分别判定。关闭已产生材料不等于原调用没有效果；饱和L=1还明确证明产生过一个单位，原charge保留，不能借此释放额度/授予新successor。native关闭不自动证明全部RP业务效果、进程退出或秘密擦除。

另外要求动作前缀保持Support(B)，以及required worlds上的声明完成。只要求soundness时，总答UNKNOWN可以安全；它无法充当完成关闭的零成本解。

## 2. 充分性与知识集

令`K(Gamma,Evidence)`为所有合法且与背景事实、真实控制后果、来源/版本/范围/读边界一致的世界。证据先验真、验绑定，未通过的对象不能直接用于排除世界。

充分性为：`Valid(Evidence) AND K非空 AND K包含于Closed_native AND 必要B条件`。

空K表示证据/模型冲突，禁止以真空全称推出CLOSED。K横跨closed与notclosed时保留UNKNOWN；可核的开放载体或明确违反可给未关闭结论。多数签名、更多副本与hash不会凭空改变原生观察。

当前P0的一条充分规则是冻结SAT：全部旧创建者受控、已发行调用总界sum(S_i U_i)、可靠互异归属L等于该上界、无新/旁路创建；全部已产生单位失效且post-relation保持；root cut及B支持成立。[NATIVE_SEMANTICS_REFINEMENT.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/NATIVE_SEMANTICS_REFINEMENT.md) §5给出计数反证。L未饱和时，列表为空仍留正创建余量。

已知对象的正确客户端/材料绑定、conformant Provider的有效Revoke响应及ExpireToken后置条件，可在上述背景下支持该cohort失效。单独200还兼容unknown/其他client，不能证明全局无效果或排空。若Source/权限/稳定性等前提无法证明，两边同样额外取证或UNKNOWN。

## 3. 最小字段集合及替代证据

把a记为A关闭事实、b记为B当前独立支持。背景Gamma尚未给定a、b的乘积子模型中，证据原子对(e_a,e_b)充分且可包含最小：删除e_a后仍兼容A开放/B正常；删除e_b后仍兼容A关闭/B支持失效。它只证明这一证据语言里的不可删除性。

若b已在双方共同缓存里，本轮新增只需e_a。e_a可以由可信当前行读取加已有创建cut、正确撤销后置条件加同cut，或真实覆盖完整的替代证书承担。把两个原子封入一个对象会改变字段数；并未降低必需信息。Gamma内cut/覆盖/身份/源绑定本身也有获取/保留成本。

在本轮残余A状态对里，B支持证据是常量；它不读A的hidden handler或expiry。一般共享依赖可让B信息与A相关，届时真实更新双方K。另一个任务名字不构成独立支持，须有完整当前且不依赖退役A的授权/材料路径。原B任务与“可认证A全局无在途的额外oracle”没有被合并。

## 4. 四类最小性分别裁决

|指标|结论|边界|
|---|---|---|
|最小字段/证据原子集合|仅有相对Gamma及证据语言的包含最小，没有全局唯一字段列表|字段不可删不能证明某种具体编码字节最少；替代证明必须纳入|
|最少原生调用/读取|见三个输入族：opaque不可完成；已知小scope共享一次读取；主动闭关命令另计|batch/cache/control/等待若合法，全部对G开放|
|最小逻辑信息|初始存在两类且须分类，至少需要一个区分类别的可观察符号|消息存在/长度/类型也算信息；可信closure bit可概括结论，却不能凭空从P0接口取得|
|最小持久化bytes|当前没有证明唯一最优|原件、认证/身份格式、可用引用与decoder模型都影响；不能由hash替换raw|

T-INFO的259bit/33bytes针对从4个ID中选2个并恢复两份任意128bit payload的完整可逆表示，保持其原限定结论。它不等于一个真假关闭判定的证书下界。逻辑类别一位也不表示实际原件只要一位；selected API返回的原始证据仍受冻结保真范围约束。

某个独立见证若把A关闭概括成一位，应记录它实际读取/控制什么、所需信任以及构造费用。相同见证给G后，双方可能同为0新增查询；将候选查询外包或推迟阶段不会形成必要代价差。作者实测某个bundle的bytes同样不构成信息论最小值。
