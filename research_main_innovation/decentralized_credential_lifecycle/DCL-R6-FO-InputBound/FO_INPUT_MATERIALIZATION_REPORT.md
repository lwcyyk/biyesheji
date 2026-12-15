# 92份输入物化与独立静态检查

## Material Passport

DCL-R6-FO-InputBound；FO-InputBound/review-1；2026-11-17，Asia/Shanghai。STATIC_DATA＋SOURCE_BOUND_ANALYSIS。92份实际JSON已物化；模型、夹具、参考、变异函数调用0，新生成器/adapter/meter/collector/supervisor/journal机制代码0，WSL0。

**FO_INPUT_92_COMPLETE_STATIC。** 实际生成92份、缺失0、重复配方0、重复内容hash0，总241025 bytes。[FO_INPUT_92_MANIFEST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/FO_INPUT_92_MANIFEST.json)

|集合|数量|编码/检查|
|---|---|---|
|F1|15|原params＋mutant结构|
|F4|77|13固定夹具＋64G64完整game对象|
|JSON|92|UTF-8、键排序、indent2、末尾LF；无BOM|
|独立检查|92|现有jq-1.8.1＋CPython标准json；严格类型与冻结内容对应|


F1使用现有标准jq从已冻结descriptor直接投影原始值。F4以人工核对的完整字面量JSON、静态路径和值表，通过通用jq setpath逐值编辑。所有替换值均为静态数据；未编写新的参数生成器文件或模型constructor，未调用fixtures/generated/initial/successors/DP/REF。[STANDARD_JSON_OPERATIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/evidence/STANDARD_JSON_OPERATIONS.json)

每份payload保持原模型输入结构；recipe_id、源路径/函数、原descriptor、实际类型、有限域、初始配置、monitor及内容SHA/字节数记在独立清单，避免新增业务字段或自哈希循环。全部逐文件摘要是实际bytes摘要。

冻结数值均为整数；布尔使用严格类型核对，未把false当0。数组次序、共享SID初始项、UNKNOWN义务、禁止动作及空后继负例原值均保留。两份“INVALID”夹具是合法JSON，用于模型输入拒绝校准，其名称不代表物化失败。[INPUT_INDEPENDENT_CHECK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/evidence/INPUT_INDEPENDENT_CHECK.json)

jq的--slurpfile对中文绝对路径打开失败后，改为在现有目录使用ASCII相对文件名；先完成的27份原字节保留，剩余65份补齐。未安装工具、未修改模型。[MATERIALIZATION_ADMIN_NOTES.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FO-InputBound/evidence/MATERIALIZATION_ADMIN_NOTES.json)

静态输入完成只关闭原92输入缺失项；FO-P2/P3、资源资格和模型运行许可均未被授予。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve/B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
