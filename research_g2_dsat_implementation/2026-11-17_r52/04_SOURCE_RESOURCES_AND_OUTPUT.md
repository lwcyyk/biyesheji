# G2-R52：来源、资源、输出与命令

现有Driver、Runner、Supervisor及Python主文件哈希已核验。拟新增唯一工程文件为 `D:\毕业设计\auth-lifecycle\tests\test_r51_driver_main_fault_contract.py`，当前不存在，SHA=null。新文件及其实际stdlib/DLL来源闭包待实施与静态审查；完整来源绑定状态为false。既有3个源文件匹配不替代新入口的来源准入。

## 八类局部预算提案

下表为未来专用局部执行的候选guard值。原28项八类approved_maximum仍全null，局部八类也全null。数值提案没有资源批准效力。导入、父子进程、失败文本、核验、收尾与退出全部列入责任范围。

| 类别 | 原类别 | 局部proposed_maximum | approved_maximum |
|---|---|---|---|
| R1 | fault injection/clock-transition arms total | `{"deterministic_fault_raises":37,"execution_variants":20,"synthetic_callback_invocations":66,"trace_callbacks":20480,"persisted_milestones":1280}` | null |
| R2 | metadata/read/write/flush/fsync/open/close call ceilings | `{"explicit_python_io_operations":10000,"parent_win32_calls":4096,"parent_polls":320}` | null |
| R3 | lock objects and in-memory fixture/stream counts | `{"owned_worker_job_count":1,"root_worker_count":1,"peak_owned_handles_or_streams":16,"peak_subject_instances":1,"subject_module_instances_total":20,"original_identifier_rows_total":560,"instrumented_result_rows_total":6}` | null |
| R4 | maximum newly created directories | `{"new_directories":22}` | null |
| R5 | whole interpreter RSS/working-set budget and enforcement | `{"parent_working_set_bytes":134217728,"worker_working_set_bytes":268435456,"worker_process_commit_bytes":268435456,"combined_commit_bytes":402653184,"pipe_buffer_bytes":131072}` | null |
| R6 | actual total cumulative payload write-byte ceiling | `{"joint_payload_bytes":2097152}` | null |
| R7 | complete normal/failure evidence demand within each artifact cap | `{"aggregate_artifact_caps_bytes":1294336,"global_budget_bytes":2097152}` | null |
| R8 | 120s external supervision/abort/cleanup contract | `{"work_seconds":20,"read_seconds":25,"hard_seconds":30,"automatic_reruns":0,"future_suite_runs":1}` | null |

故障37次、合成callback66次按冻结计划计算。每个variant的8个文件cap合计36864字节，20份为737280字节；suite的9个文件cap合计557056字节，合计1294336字节，小于既有2097152字节上限，差额802816字节。最多169份文件、22个新目录。该整数证书只涉及拟定文件目录与cap相加，完整异常/源码摘录/Receipt需求和可达峰值仍为null。

explicit I/O、trace数量及句柄guard需要在实际代码后按正常和异常路径重新证明。隐式导入/DLL/OS I/O、父进程bootstrap、实际RSS、外部终止成本保持未证。Working set与commit分开登记；提案中的字节数仅属待批配额。

局部拟定20/25/30秒分别作为工作/读取/硬截止，较原90/115/120更严格，原合同不变。宿主计时应覆盖launcher启动和导入，launcher监督worker；超时后只处理owned Job及进程并确认wait/exit/close。未确认终止保持BLOCKED。未来拟申请最多一次suite，AUTO_RERUNS=0；本轮APPROVED_RUNS=0。

## 文件与清理

唯一拟运行目录为 `D:\毕业设计\research_g2_dsat_implementation\2026-11-17_r52\verification_runs\main_fault_001`。其父命名空间当前未创建。每个variant独立子目录，文件白名单与精确cap见R52_OUTPUT_AND_CLEANUP_CONTRACT.json；suite单列结果、控制流证据、资源账本、清理状态、范围声明、失败Receipt、进程退出及stdout/stderr原始流。

独占创建、一次写入、无重跑或覆盖。部分写入、空文件、错误记录均保留。实际累计写入量与驻留文件大小分别计费；失败不退还已消费费用。新增临时文件、文件删除和递归清理均为0。只关闭和终止能够确认所有权的资源；源码、fixture及历史材料只读。

小cap可用于拒绝超额写入，不能把被拒绝的必需原文记为完整。溢出应保留先前证据并登记不完整/BLOCKED，原R37全文义务继续。尚无完整payload demand证明，因此R52没有形成正常/失败全容量准入证书。

## 命令冻结状态

真实Driver parser只有--execution-lock；Supervisor parser只有--policy。新增验证文件尚无实际Parser，故R52_TEST_COMMAND_LOCK.json严格保留：

- command_executable=false；argv=null。
- execution_authorized=false；APPROVED_RUNS=0；AUTO_RERUNS=0。
- 已绑定Python绝对路径、cwd、既有源码SHA、14项/20变体规格及拟输出目录。

后续应从实际新增Parser提取命令，完成新文件SHA、来源、资源、输出、外部终止与单次执行批准后形成可执行申请。当前没有可运行命令或新CLI参数。

Supervisor方案B的pin更新另有版本责任，本轮选择局部A，维持B全部原拒绝条件。R52没有生成或实施B的活跃更新申请。
