# 全策略查询下界与三个输入族

本轮只作纸面证明/源码可行性分析，SourceConformance和全部执行资格仍待证。

本轮最多研究F1–F3三族。下面均为纸面世界/策略证明，实际native请求、模型运行和实验为0；全部case参数见[THREE_CASES.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-Closure-Separation/evidence/THREE_CASES.json)。凭据取同一固定合法不透明常量；证明对其满足验签/权限/资源谓词的等价类成立，所有影响判定/费用的状态都明示，不声称取得部署真实凭据或生成新测试输入。

## 1. 正确算法与主费用

mu_new按新增native API尝试计费，查询/撤销/失败都算。Q_read只数其中只读查询。要求sound claim和共同required completion，不能用总UNKNOWN或永久轮询充当完成。

数值最优值分两层：已限定的及时有效回复比较区间，可给下列1/2值；完整故障/时间模型没有无条件有限worst-call保证。若目标允许可靠到期等待、已有闭关证书或不同缓存，双方同样复用，0调用可出现。正下界不会被宣称为全部原冻结部署的全局最优值。源码到部署、权限/时界/源绑定真实性仍是条件。

## 2. F1：隐藏在途创建，判定不可实现

共同参数：A/B同user/app但独立RTcohort，B有当前充分支持且所有观察相同；A root已撤回，所有新/旁路创建已截止；仅有一条先前受控refresh，S=1、U=1、L=0。父p在两世界均ExpiresIn=0，无A子行；B/user/app正常；先前Q Release/charge和客户端超时完全相同。

|相关状态|w0|w1|
|---|---|---|
|旧request实际到达|网络在Provider读取前丢失|已读有效父并校验，缓存旧父/user/app及子字段|
|ActiveHandlers|无A handler|一个停在AddToken之前的A handler|
|可见DB/普通审计|p无效，A child无，B正常|相同；未完成handler的AfterExec审计尚未写入|
|相同先前授权/撤回/尝试历史|是|是|
|B见证|同一当前支持见证|相同|
|Closed_native|真：旧包此后即使到达也读到父无效|假：允许延伸可再Insert新child|

实源：[object/token_oauth_util.go:586](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token_oauth_util.go:586)读取父，[object/token_oauth_util.go:599](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token_oauth_util.go:599)验证有效；[object/token_oauth_util.go:738](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token_oauth_util.go:738)稍后AddToken；[object/token.go:256](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token.go:256)Insert没有父仍有效的条件，[object/token_oauth_util.go:755](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token_oauth_util.go:755)父Delete在Insert之后。NC1的语句级正常并发/无额外whole-handler锁或DB触发器前提仍保留，属于SOURCE_FEASIBLE而非新观测。

**量化全部自适应策略。** 任取策略A，在w0可完成的有限交互前缀上，归纳耦合其缓存、B信息和每次所选请求。w1在A拟终止之前一直不调度那个cached Insert，所有可见DB/普通审计回复与w0相同；相同观察使下一动作也相同。如果A在w0返回CLOSED，则w1返回同样结论，随后允许的Insert反驳该声明。若A在w0永不返回CLOSED，则不满足required closure completion。

该证明覆盖全部自适应策略：对每个A，Provider可选择延迟超过其在w0的拟完成时点，再恢复handler，故仍可符合最终公平。这里需要的是任意有限判定前缀不可区分，不误称两个公平无限执行的全部未来回复必永远相同。模型若允许永久停顿，还可保持永久相同的观察。增加轮询次数不会产生缺少的完整在途观察或原生截止。

**全部控制也需排除共同获胜动作。** 对已知p/cohort再revoke/delete不会取消旧缓存Insert；不能依expiry/固定sleep证明创建截止。破坏共享user/app或全局logout会损害B唯一路径，且缓存旧结构仍单列。退役A的新发行、自动重放、successor或namespace预占没有原R善后批准。普通单语句读写不提供持有整个Provider的事务锁；rawSQL/host kill/handler drain/k终态/fence不在本冻结角色接口内。GetAccount创建分支不能当成只读探针。

因此在**已审核、已列入批准角色的接口**里，没有不改变目标/能力的闭关完成策略：`INTERFACE_INSUFFICIENT / MODEL_BLOCKED`。safe UNKNOWN可以立即返回，但不满足本目标成功条件。此结论没有穷尽Casdoor全部debug/宿主管理能力；若发现同role真实额外接口，应补给两边重审，不能把未审功能断言成不存在。

## 3. F2：独立B与一个已知cohort

共同背景Gamma：一条受控refresh S=U=L=1且child归属/ID已可靠确定；其他A材料已无效；未来新/旁路创建被阻止；源绑定、client/app/材料匹配和不重开成立。ID固定`paper-owner/00000000-0000-4000-8000-0000000000a1`，B使用独立hash并始终支持。前缀中对child的撤销响应丢失，所以合法世界可能是ExpiresIn=0或7200。所有其余JWT/user/app属性在所声明认证区间相同且有效，B信息相同。

**只读状态判定**：零查询无法区分上述两种当前状态；任意正确的只读verifier都需至少一次新A观察。一条GetToken或合格完整列表足够，故在该稳定/可信小scope内Q_read*=1，C/G相同。

**主动取得关闭**：同一正确绑定的RevokeToken在有效回复后使这个已知cohort失效；依据[ExpireToken](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token_oauth_util.go:351)、[RevokeToken](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token_oauth_util.go:370)及[controller ACK](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/controllers/token.go:542)。结合已饱和的创建上界/无重开，可取得typed CLOSED。额外只读查询为0，新增native命令为1。对共同要求及时主动关闭、区间内不会自然到期的活跃输入，0个native动作不能改变Provider，故mu_new*=1，G达到。若实际合同规定额外独立读回，按允许的合并/缓存真实计费，两边同加；这不替代原固定验收流程。

在B是否支持也未知的证据审查背景中，(Aclose,Bsupport)可分别必要；在本case B已作为共同事实给定，不能再次假装删除B后仍使用同一Gamma来制造必要性。两者都不产生候选独占A信息。若有效到期证据/合法等待已足够，0调用分支亦同时给G，不把1推广为无条件最优值。

## 4. F3：同Gate/lineage，两个已知独立cohort

取A1、A2 ID尾为`a1/a2`，B ID尾`b1`；owner=`paper-owner`、organization=`paper-org`，同user/app，三个RT hash两两不同，SessionId均空，native scope同为openid/profile，所有影响fresh接受的user/app/cert和非expiry条件相同且有效。每条旧A调用S=U=L=1，已知材料全集为两child，无新创建/重开。A expiry世界为(0,0)、(0,7200)、(7200,0)、(7200,7200)；B在每个世界有效。

**实际batch反驳。** C和G均可选择：

`GET /api/get-tokens?owner=paper-owner&organization=paper-org`

省略pageSize/p，[controllers/token.go:46](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/controllers/token.go:46)调用[object/token.go:61](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token.go:61)的一次Find。它可同时返回两A状态，Q_read-only最优为1：0查询在(0,0)/(7200,0)上同信息，1次完整小scope读取达到。没有把普通接口冒称原生不可变snapshot：单Find读一致、权限完整、source符合性和“之后不重开/无新创建”都是独立条件。任意分页、空查询或不完整权限不满足该结论。

**主动关闭费用另算。** 在共同及时关闭子目标中，直接Revoke(A1)、Revoke(A2)为2次native命令、0个额外读取。全活跃世界必须处置两个独立cohort：查询不改变活性，单PK/RT-cohort控制至多影响一个；共有user/app或空session集合的批量处置同时损害B。原A/B批准scope也不允许通过新发B材料、同名app重建、扩大权限或等待超过共同完成区间偷换目标。空session和user/app批量footprint可核[ExpireTokensBySessionIds](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token.go:291)及[ExpireTokenByUserAndApplication](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/evidence/r2/native/source/object/token.go:325)；不能把触及B的操作当成A专属一次cut。因此该子合同mu_new*为2，G达到。没有时界或持有可靠等待/已关闭证书时，这一正下界不适用，G同样降低费用。

此前共同获取历史费用不能删：n次旧refresh、一次发现枚举、n次丢回复的处置尝试和一次B检查是一个可取的已支付前缀2n+2；建置/清理K仍同账未知，不填0。它只是明确实例的历史费用，未宣称任何实际部署都必须采用这段历史。

## 5. T-OBS的正确全策略证明及适用限制

n是双方全部合法缓存后仍未知的独立事实。仅当每个可用观察暴露至多b个事实、没有aggregate proof或更广控制绕过任务时，在all-closed分支执行不足ceil(n/b)次读取的任意自适应A，观察并集至多kb<n；选未覆盖j(A)，把j改为live，所有已观察回复相同。故A若宣称closed即错误。量词为forall A exists j(A)，覆盖全部自适应策略；sure-correct随机策略同样逐固定随机选择审查。

达到ceil(n/b)还需要接口实际允许覆盖这些未知事实的b-block partition；只有“最大宽度b”不足以证明上界。若mutating control可安全关闭整个集合，也必须纳入，查询下界不能移作总native下界。当前真实GetTokens已有batch，所以n=2/b=1只能是点读子模型，不能用作完整CP/1的下界。

## 6. 旧I*算术与接口资格复核

原表双方10次native尝试、恢复片段5次；其中只读查询是3次（A结果、A后状态、B结果），另含cut和B执行。setup/清理及原refresh也计入10。这些数仅为该表调用计数，未构成最少查询次数证明。

I*按理想P1/P2定义query_A_original_key和覆盖全A的cut_A_scope；所审Casdoor P0不提供这些能力。因此10/5只保留为理想profile等费示例，不能直接当本CP/1的可执行策略或最优下界。原计算本来就差0；本轮真实batch及control分析进一步归零任何来自朴素顺序/遗漏优化的所谓差距。
