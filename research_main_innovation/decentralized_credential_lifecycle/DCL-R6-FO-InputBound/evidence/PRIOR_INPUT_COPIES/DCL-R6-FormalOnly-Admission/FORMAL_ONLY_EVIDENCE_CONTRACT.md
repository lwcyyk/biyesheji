# 有限证据保留、输出硬界与容量缺口

## Material Passport

DCL-R6-FormalOnly-Admission；FO-Admission/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码/AST、现有输入文件发现、条件计量/字节式及政策批准记录。本轮模型/夹具导入与调用、F1/F4、WSL、平台查询、基础设施实现均为0。

**FORMAL_ONLY_OUTPUT_BOUND_UNRESOLVED；FO-5为BLOCKED。** [EVIDENCE_CAPACITY_REVIEW.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FormalOnly-Admission/evidence/EVIDENCE_CAPACITY_REVIEW.json)

|必须保留的证据|完整性/计量义务|
|---|---|
|执行许可、政策/资源批准|三对象独立决定，精确版本和user scope|
|源/输入/运行时/argv|实际文件hash、参数域、Python及必要ABI身份、真实启动命令|
|性质/访问/状态/时间/峰值|区分visited/generated/distinct，所有工作同账，峰值口径及缺测明确|
|变异/oracle/raw反例|预期校准与协议反例分案，完整输入/trace/重放及范围|
|输出hash、退出、最终复核|大小/数量/set/CRC和原件SHA；父/完整树退出独立，失败UNKNOWN|


冻结driver已知唯一原件为92输入＋104结果（F1 15、KEY1、F4 77、F4 mutant10、summary1）=196路径。256政策只余60路径给源、runtime、新基础设施、授权/账/双流、失败tmp、manifest/ZIP等；完整准确manifest尚未建立。summary稳定路径只有1，但完整正常调度最多发布206次；加输入92和其他结果103，语义数据发布尝试上界401，未计账、双流和归档。

旧标量Budget.visit每次走一次_reserve，产生PREPARED和COMMITTED两行journal。在UUID36、固定schema及非负numeric token下，两行最小编码含LF分别为183/184，journal增长下界为**367N bytes**。100000次至少36700000，1000000次至少367000000字节；后者已大于212MiB（222298112）总文件政策包络。这说明旧标量账无法直接获得“完整满额度前缀适配该包络”的证明；未断言冻结模型实际达到N，也没有执行访问。

标量健康payload路径约7次fsync/visit，Root路径9次；不能把Root预付的既有266752累计写量或其122112 journal再次当作新空间。独立meter须重新定义可审议的持久计费/保留方案并证明不重发，成熟预付方法属于G覆盖，当前未实现。

F1反例状态行数条件界：baseline≤12000，mutant≤8000；总字节还依S_state、event token、params/error等profile。F4每输入参考策略记录最多1029、threshold最多63，77输入共4851阈值行；单record及raw错误/traceback的最大编码字节尚未实例化。正常固定进度最多102行、在128ASCII/行profile下≤13056 bytes，这一局部上界未覆盖错误、反例和异常探针。

输入16MiB、raw64MiB、meta4MiB、ZIP64MiB、stage64MiB共212MiB仅为待批文件负载政策。per-file RLIMIT_FSIZE不能代替aggregate字节；写完再检查ZIP大小无法提供落盘前界。stdout/stderr、record、collector资源/读取/暂存峰值仍缺明确执行方案。

所有收集须在write前预留并涵盖所有sink；截断/遗漏必要反例后只能INCONCLUSIVE/UNKNOWN，不能PASS。原行政256/native257守卫不变，新证据类别也不能通过少保存必需事实绕开完整性要求。

FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE。FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]。RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
