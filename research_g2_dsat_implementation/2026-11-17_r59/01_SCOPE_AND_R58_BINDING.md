# G2-R59：范围与R58冻结构建

本轮完成静态准入审定，裁决为 **R59_PRODUCER_DOMAIN_GAPS_LOCAL_LEMMAS_PROVED_EXECUTION_BLOCKED**。新增了可逐步核对的字节排除、RELAY深度、重复编码及来源复读费用结论；完整容量与执行资格继续待证。

## 冻结源码与历史

R58实际41份交付完整按字节读取，JSON逐份解析。目标文件仍为：

`D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py`

完整SHA：`36be4f25a0879149d2cffd56b9e313e5d98ecaba66d911469ca914fca3aa4b12`，66,268字节。R58最终SOURCE_LOCK为0b490863814c1423fd477452f3858d9ba27a678f933462e0c750680899744253。H、R55、Driver、Runner、Supervisor与Python完整pin全部核对，未出现PROOF_INPUT_MISMATCH。

保护域由R58继承3016项，加R58交付41项和新增驱动1项，扩为3058项；其中59份既有最终来源锁（含R55历史命名例外），R58_SOURCE_LOCK及其它来源证据也逐项保护。5项原缺失状态保持。历史前后结果见sources/HISTORY_BEFORE/AFTER。

## 允许动作及真实次数

只使用源码/AST/JSON、哈希、标准JSON字节算式、PE导入表只读解析、已有平台记录和纸面路径。R58驱动未导入、未执行，未调用其canonical、admit或任何角色函数，也未用模拟Native驱动目标控制流。

SOURCE_MODIFICATIONS、NEW_EXECUTABLE_FILES、NATIVE_PROBE_RUNS、JOB_CREATED、CHILD_CREATED、HOST_RUNS、DYNAMIC_TEST_RUNS、SAMPLING_RUNS、ETW_STARTED、APPROVED_RUNS均0，EXECUTION_AUTHORIZED=false，actual_argv=null。八类批准全null，2MiB、32MiB、10000次及90/115/120和内部20/25/30保持。

本轮新增的JSON/字节样例仅是静态取证数据，位于R59/sources；所有示例Policy/Approval保持未批准状态，运行输出目录没有创建。静态研究归档与未来执行证据预算分别计量。

## 本轮证明范围

所有字节算式基于R58真实JSON序列化规则和字段重数。完整批准轨迹的容量溢出反例尚未成立；已取得的991字节排除清楚标为CONDITIONAL_CAPACITY_EXCLUSION。7字节拒绝输入的缺口限定于P自身输出接口，外部输入文件和独立档案渠道另外登记。

PE文件哈希、AMD64标记和导入名属于磁盘静态事实，实际Windows Build、加载映射、会话与父Job均未探测。成熟工程静态审查的原创算法贡献0；既有G2/G3/G4/T20/D1-B1及所有业务部署权限保持。
