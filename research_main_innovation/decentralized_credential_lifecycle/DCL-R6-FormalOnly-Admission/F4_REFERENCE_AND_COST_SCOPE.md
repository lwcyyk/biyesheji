# F4累计费用与独立参考范围

## Material Passport

DCL-R6-FormalOnly-Admission；FO-Admission/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码/AST、现有输入文件发现、条件计量/字节式及政策批准记录。本轮模型/夹具导入与调用、F1/F4、WSL、平台查询、基础设施实现均为0。

**逻辑分离CONDITIONAL_PASS；实际DP/参考/重放执行0。** f4_dp未导入reference，f4_reference未导入DP；DP使用belief递归/memo，参考独立解释直接策略表和具体微步轨迹。共享的是冻结输入与行政计量。[F4_REFERENCE_AUDIT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/F4_REFERENCE_AUDIT.json)

冻结正模型仍用fee=微步费用之和、total=z+fee。只有stagewise_max指定变异使用max(z)+max(fee)，修正保持。以下是从常量得出的数学关系，未运行求解器：

|输入|原始定义与条件推导|校准目的|
|---|---|---|
|COST1|world0:10+0=10；world1:0+10=10；max cumulative10；直接c15；stagewise误算20|成本精确/完备性偏差，保守高估本身不自动构成不安全发放|
|CE5_FULL|初始z5/mode0后费0，z0/mode1后费10；worst10，阈值5不足|删mode保留z5可能遗漏高后费分支|
|G64|四费用各0/10、替代5/15、visible布尔；2^4×2×2=64|确定性全生成族，未穷举所有有限博弈|


|固定夹具|review配方SHA（非运行输入SHA）|实际输入SHA|
|---|---|---|
|COST1|b86c766f229fc9e55d4f0f6bfbe9b92c2e3dfd28b56e075f56c6c03decb996c9|null|
|CE5_FULL|974adb0e6df5fcb401aacc300a8aa12eaceff065e1db17c83fa144291ea63447|null|
|COMP_SAME_X|4d092753210ac35125933e78309bc4563374ba10dc2d9309b663e37025aed7ad|null|
|EMPTY_POST_INVALID|7bbeef0d45aff533b4a69cbda66863f57870c4a4cf47ddfe8359d021b8fc3ad7|null|
|PARTIAL_POST_INVALID|84743fa3c0affb719546868aa263a68a657d0a135b889e5528cfa9927fdddf86|null|
|OPEN_UNKNOWN|7a4c6d4e7f91ef185a922954bc41e41dad25ef820e2fe936e0f4cca595ff8c38|null|
|NONUNIFORM|a9a8eddfdaab5cbc8e7b77c16c3376692de19ee94626cc231110dfab18e2ed95|null|
|REAL_QUERY_COST|48c84588e2c23ed697c72dc6768acd539a27b6294aba7f10da3a9ddd34075bb2|null|
|ZERO_INTERNAL|b770d676fcc402ddf2fa28c94f2e813a74a52392a01445b3950c7656ea24bdf1|null|
|PREFIX_BAD|53fdbb90aa8104d63dc4e760df56d325b05c28bee0ab7e9e449472e6fd520d9d|null|
|VISIBLE_COST|9b835b85651009ae33b8809b79c83292adf4c250c864ac037a8eab2f14dcc875|null|
|QUOTA_MODE|993536cc78fdaa73862ec4eaa1dbac4f3e84bbec518337b7c2660c6c9ae673d0|null|
|MISSING_OBSERVATION|dd6c9a4dee72cfcf309ca481f4ca628f804dff3ec410490f2d44a39da300a7a7|null|


全部64个G64参数、生成函数hash和其余77项配方记录均可独立重算，source/recipe与实际实例hash分开。[F4_INPUT_RECIPE_LOCK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/F4_INPUT_RECIPE_LOCK.json)

h仅为0/1/2，m0…20。参考策略表宽0/1/5，对应最多1/4/1024个策略；h>2无法直接沿用此完备性结论。DP压缩按完整sid取最大累计z，状态字段缺失的drop_mode/drop_permission保持为独立负例。

Soundness需参考重放策略；Completeness对有效输入逐阈值与参考optimum比较；CostAccuracy检查真实微步与claimed值；Uniformity按动作/观察历史；Terminal要求Goal/Safe/PostInv/无开放义务；Compression按开/关/参考对比。EMPTY_POST_INVALID和PARTIAL_POST_INVALID只取得INPUT_VALIDATION_AGREEMENT，不能作为有效博弈安全通过。

|case|指定变异|
|---|---|
|COST1|stagewise_max|
|CE5_FULL|drop_mode|
|EMPTY_POST_INVALID|empty_post|
|PARTIAL_POST_INVALID|empty_post|
|OPEN_UNKNOWN|ignore_unknown|
|NONUNIFORM|worldwise|
|REAL_QUERY_COST|zero_query_cost|
|PREFIX_BAD|ignore_prefix|
|QUOTA_MODE|drop_permission|
|MISSING_OBSERVATION|omit_observation|


参考返回首个发现失败世界/轨迹，mutant_case按h再m首次不一致；这些标签不表示全局最短协议反例。DP与REF不一致时先保留两边原件，不能默认任一实现正确。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE。FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]。RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
