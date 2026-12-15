# 物理保留能力与首次inode安全条件

## Material Passport

DCL-R6-TCB-Qualification；TCBQ/review-1；2026-11-16，Asia/Shanghai。ANALYZED＋READ_ONLY_HOST_OBSERVED。新增证据来自8条完整只读采集命令、注册KEY_READ和宿主卷API，另保存1次引导查询观察。本轮Linux exec/发行版启动/DCL业务/故障注入/F1/F4执行均为0。

**当前首次STOP_REQUEST新inode的可用性仍为BLOCKED。** 本轮沿用既有反例，只审查提供者必须满足的条件。RootIPC在105–106行仍为`.publish.<pid>.<32hex>`创建新inode；现有旧文件长度或空锁无法直接供它使用。[root_ipc.py:105](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/root_ipc.py:105) [STOP_FIRST_INODE_CONDITIONS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/STOP_FIRST_INODE_CONDITIONS.json)

|候选|消除首次inode反例的精确条件|原子/持久语义与失效条件|
|---|---|---|
|S1 precreated protected durable slots / bounded WAL|precreate and sync all actual objects/directories before main; close uses already-qualified objects|fixed-slot crash protocol or original-name projection must be separately proved; present RootIPC106 still creates a fresh temp；torn overwrite, generation replay, hole-punch/truncate, COW/thin host allocation and provider loss|
|S2 provider floor preserving original RootIPC publication|provider certifies each new temp inode/dir operation despite ordinary resource pressure; zero usable inode for this publisher must be excluded by a protected pool|retain full write/file fsync/rename/both directory fsync and same-st_dev；quota maximum without minimum, ordinary writer intrusion, metadata/journal depletion, shared host capacity|
|S3 independent protected evidence domain plus surviving observer|capture required minimum on qualified alternate provider if batch publication fails; durable shared STOP enforcement is a separate duty|alternate receipt has its own commit protocol; current native waitpid/original paths remain mandatory until approved refinement；same host partition is a common cause; loss of observer/store gives UNKNOWN|


S1必须在故障前准备、同步且保护真实对象；若改用固定槽，需要证明崩溃提交、旧/新generation、覆盖与重放安全。当前随机tmp发布器与native原件格式的兼容仍需独立审议。S2在允许普通消费者耗尽空间时，仍应给该发布者保有可分配inode、目录/journal及数据底线；对于它真正已无可分配inode的状态，新建操作继续可能失败。S3的备用存储可保存其承担的真实事实，但共享STOP的执行语义与原native输入要求仍需分别满足。

|候选 / 输入|允许的有条件保证|当前关闭与封存裁决|
|---|---|---|
|S1 / NORMAL|qualified provider and observer survive; normal原件及顺序完整后可逐轴确认|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S1 / MAIN_EXHAUSTED|fixed exception and H unwind assumed; ordinary writes excluded from protected floor|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S1 / ZERO_USABLE_INODES|precreate and sync all actual objects/directories before main; close uses already-qualified objects|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S1 / DATA_OR_METADATA_ENOSPC|only certified protected range/metadata pool or genuinely independent channel may promise retention; other axes UNKNOWN|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S1 / EIO|no universal persistence success; local refusal/stop attempts separate from durable facts|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S1 / ROOT_DEATH|named surviving observer+manager act and commit; missing parent raw wait status remains UNKNOWN|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S2 / NORMAL|qualified provider and observer survive; normal原件及顺序完整后可逐轴确认|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S2 / MAIN_EXHAUSTED|fixed exception and H unwind assumed; ordinary writes excluded from protected floor|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S2 / ZERO_USABLE_INODES|provider certifies each new temp inode/dir operation despite ordinary resource pressure; zero usable inode for this publisher must be excluded by a protected pool|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S2 / DATA_OR_METADATA_ENOSPC|only certified protected range/metadata pool or genuinely independent channel may promise retention; other axes UNKNOWN|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S2 / EIO|no universal persistence success; local refusal/stop attempts separate from durable facts|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S2 / ROOT_DEATH|named surviving observer+manager act and commit; missing parent raw wait status remains UNKNOWN|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S3 / NORMAL|qualified provider and observer survive; normal原件及顺序完整后可逐轴确认|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S3 / MAIN_EXHAUSTED|fixed exception and H unwind assumed; ordinary writes excluded from protected floor|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S3 / ZERO_USABLE_INODES|capture required minimum on qualified alternate provider if batch publication fails; durable shared STOP enforcement is a separate duty|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S3 / DATA_OR_METADATA_ENOSPC|only certified protected range/metadata pool or genuinely independent channel may promise retention; other axes UNKNOWN|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S3 / EIO|no universal persistence success; local refusal/stop attempts separate from durable facts|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|
|S3 / ROOT_DEATH|named surviving observer+manager act and commit; missing parent raw wait status remains UNKNOWN|conditional on selected provider certificate; absent certificate UNKNOWN；original readiness/waitpid and separate capacity required；later separately audited|


每个输入的机器行还分别记录新工作拒绝、实际停止与退出确认。Root失效时依赖存活的被授权观察/停止主体；EIO、provider失效或缺失原始退出状态时，受影响事实保留UNKNOWN。实际回收成功也需独立原件。

沿用18项最小事实及E域59生产尝试/23稳定路径/47暂存创建条件粗界。编码core并集≤67983+144T+14B+16E+16ΣV，健康串行9路径≤7419+2ΣV；两者适用域分别保持。B_reserve=B_mandatory+B_staging+B_metadata+B_witness，物理单位与原件/索引/witness按互斥归属计量。锁inode、目录项、rename、journal/COW、旧新重叠和provider内部成本仍需证明。[B1_MINIMUM_WIRE_AND_METADATA_BOUND.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/B1_MINIMUM_WIRE_AND_METADATA_BOUND.md)

host4096分配单位只描述D: NTFS；guest allocation unit与inode/metadata仍为null。266752是累计预付写量，其中122112 journal与512行已经包含；它未变成可用关闭保留。完整冻结域212尝试与正常handoff载体继续按原作用域处理，未据E域缩减其他失败责任。

RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
