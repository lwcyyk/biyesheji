# COMMON_NATIVE_PROFILE/1：接口、目标与公平费用

本轮为同一会话中的源级重新推导和反向G*审查，外部独立同行/新实验/机器证明0。原运行代码、F1/F4、92输入、资源/权限合同、三原则表决及历史文件保持。只新增六份核心研究文件及必要来源/完整性元数据；全文缓存供本机研究，证据包排除全文。

本合同用于纸面比较，不使资源、运行或角色权限生效。native固定Casdoor commit `528a0213f01caf70b9f41009cbf7b2f67bdd67ec`，源码—部署符合性保持条件性。源能力与角色来自[PROBLEM_AND_THREAT_MODEL.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/D1/PROBLEM_AND_THREAT_MODEL.md)、[NATIVE_SEMANTICS_REFINEMENT.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/NATIVE_SEMANTICS_REFINEMENT.md)、[NATIVE_CAPABILITIES.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/NATIVE_CAPABILITIES.json)。本profile精确限定于冻结已审且列入相应批准角色的接口，不宣称整个Casdoor管理/debug接口面已穷尽。任何后来确认的同role观察/控制都须同时补入双方，当前未审能力不被写成确定不存在。26份缓存源码摘要已核验，见[CONTEXT_AND_PROOF_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Closure-Separation/evidence/CONTEXT_AND_PROOF_LOCK.json)。

## 1. 主体与共同目标

A为被撤回任务/root-generation，B按冻结D1/D2为另一合法任务及其独立充分支持。任务B与独立证据采集者W分别建模，B不被提升为可读Provider隐藏handler的oracle。Q同等使用BFT权威、相同成员/f、持久恢复及配置链；R持有限善后批准；V/Gate与W拥有相同受限材料、完整中介和可信采集/验证能力。

比较声明为**指定范围的native创建/材料关闭**：A的issuer cut已提交，不再发行A授权；全部声明旧调用/能力在未来不能新提交A材料；全部A材料在声明fresh DB-backed接受路径失效。目标不含未建模RP、业务异步效果、进程退出、历史秘密擦除或B已经完成。更强C_effect/fullGoal另有证明，双方同等承担。若输入只要求C_local隔离，双方可同用本地cut而付0个native调用，这一较窄结果不能替代本轮native材料声明。

每个动作前缀还需原Support(B)。B的批准、origin/intent/quota、当前Gate/使用路径、有效材料及Provider依赖保持；本例A/B native scope、user/app/cert相同而RTcohort不同，B保护区间内不更换其唯一材料。删除共享user/app造成B中断不符合目标。原S2保护期/B期限照其合同保留；R5的B保护窗口600秒没有被改写成A已有600秒关闭保证。

## 2. 实际接口、输入/返回与能力

路由锚：[routers/router.go:255](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/routers/router.go:255)、[routers/router.go:383](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/routers/router.go:383)。API首先满足原认证、组织/应用及R批准scope；下表不向当前研究会话授予调用权。

|接口/函数|输入与返回|准确能力边界|
|---|---|---|
|POST /api/login/oauth/access_token；GetOAuthToken|client_id、grant及code/password/RT；TokenWrapper/错误|创建；refresh grant进入同一RefreshToken。退役A的新发行/未知创建重放需当前批准|
|POST /api/login/oauth/refresh_token；RefreshToken|RT/client_id/scope/resource、所需secret/DPoP；新token/错误|先读/校验父再AddToken、删父/回复；无本地k终态化|
|POST /api/login/oauth/revoke；RevokeToken→ExpireToken|token/hint/client认证；错误或空HTTP200|匹配行/当前同RT哈希cohort期限化；200也兼容unknown/别的client/已失效，不能单独证明排空|
|POST /api/login/oauth/introspect；IntrospectToken|token/hint、ValidateOAuth(false)；active/元数据/错误|当前活性观察，不能读取ActiveHandlers或证明未来创建截止|
|GET /api/get-token；GetToken|id=owner/name、organization及权限；行/不存在/错误|精确PK观察，真实错误与不存在分别处理|
|GET /api/get-tokens；GetTokens|owner/organization及可选pageSize/p/field/value/sort；行集/页数|省略pageSize或p走unpaged object.GetTokens的一次Find；分页count/Find分开，缺共同snapshot保证|
|fresh UserInfo|cookie-free AT及原路由认证；用户数据/拒绝|当前接受/B路径观察，旧在途认证与RP另计|
|get-records/filter|相应管理权限/范围；审计记录|AfterExec异步写可滞后、失败、清理，无Token Insert共同终态日志|
|logout/session处置|cookie/id_token_hint/管理参数；退出/通知结果|按session/user/app footprint，不提供普遍跨RP效果排空|
|user/app/org管理|原管理权限和对象；更新/删除结果|保留所有真实控制；若破坏B唯一路径则不可用，旧缓存handler仍需单列|
|POST update/add/delete-token|原管理参数/Token结构；更新结果|单PK/发行按源。新建或重开退役A、namespace预占不在原R善后批准内；双方同限|
|GetAccount空session-token分支|已签入/权限与session状态；账户数据及可能新token|[controllers/account.go:752](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/controllers/account.go:752)调用GetAccessTokenByUser；归创建，不能按GET算只读|

批量分支依据[controllers/token.go:37](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/controllers/token.go:37)、[object/token.go:61](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token.go:61)。固定小专用组织、完整授权范围、可信来源及单Find读一致性都是条件；普通返回值没有“未来创建已截止”字段。普通DB成功返回还须按原commit/不回滚/持久语义和post-invariant解释；突然掉电/回滚能力没有因此被证明。

P0所审接口缺按本地k的权威终态、与创建竞争原子化的FINAL_NO_EFFECT、native task epoch验证、普遍父子世系查询或effect fence；内部handler/drain查询也未暴露。理想P1/P2中列出的能力需求不能填成P0真实API。来源：[CASDOOR_NATIVE_CONTRACT_AUDIT.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/CASDOOR_NATIVE_CONTRACT_AUDIT.md) §2–7。

## 3. 可见/隐藏、故障与B证据

可见TokenRows、授权范围内user/app和审计；隐藏包含缓存父/user/app的ActiveHandlers、已丢请求的到达状态、尚未Insert的子材料和未落地审计。root cut约束Q/Gate新放行，远端已通过检查的调用仍有责任。网络可丢失/延迟/重放、过程可崩溃；错误或无响应保留UNKNOWN。

C和G*共同拥有全部合法native API、原生证据/观察权限、有效缓存、B支持证据、Gate/受保护材料、可信采集、时间/截止依据、故障/恢复/持久化及资源约束。没有单方即时检测、native fence或隐藏状态读取。源码hash不构成实际部署符合性。

B见证给当前gB、独立充分路径及相关接受/版本/范围信息；本轮剩余A状态对中它不编码A closure bit。若证据确含A相关信息，则同样更新两边K。获取/构造B证据及预处理、原件、签名/持久化成本都计入；不能把候选的额外查询外包成免费输入。

## 4. 唯一主费用与时间限定

主指标沿原C_N：mu_new统计从共同已绑定前态起，为完成声明关闭目标新增的**全部native API尝试**，读、撤销、失败、超时、控制都算1。之前获得B/child归属/旧尝试的费用和后续清理同账；未知公共费用K不填0。BFT/CPU/字节/可信域另报，不能用native等值推断其优化。

Q_read只数其中只读查询，作为辅助。只读状态判定与主动使之关闭分别给值；后者可从有效撤销后置条件得事实，额外Q_read可0，但命令仍付费。禁止将其中一项的下界移作另一项。

正整数最优值限定于**及时主动关闭/有效回复**子合同：共同要求在自然到期/清理前的有限区间内完成，权限/来源/事实稳定，调用返回可核结果。这是Contract(workload,h,post_relation)的条件实例，不修改旧测试、S2或额度。若原目标允许完整可信的到期等待，G也可等待，0调用可能充分；没有等待依据时不擅自把费用填0。任意丢包/不可用且无失败次数界时，两边都没有统一有限worst-call/墙钟保证。单个有限成功区间仅支持相应区间费用，全故障时延证据仍待取得。

若B已经完成且合同明确解除其保护，先完成B再作共享处置也属于G的合法优化，原1/2子界不覆盖该不同完成条件；没有从B任务完成自动推断其管理/清理权限已获批准。批量返回能否落入共同实际资源界仍须证据，单一query次数不构成容量资格。
