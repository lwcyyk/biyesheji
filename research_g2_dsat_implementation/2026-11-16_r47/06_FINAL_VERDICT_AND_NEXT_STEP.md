# G2-R47：最终裁决与唯一下一步

本轮已在唯一批准Supervisor文件中完成三项计量/前缀/覆盖修复，完成实际修改后调用图和静态成本证明。裁决为：**局部补丁STATIC_VERIFIED；整体R47_STATIC_PREFLIGHT_BLOCKED。**

Runner、Driver和其他工程文件保持原字节；没有新增Python文件。原11个ABI结构、28个Win32签名和管理生命周期保持。所有Job、目标Child、采样、ETW、测试执行次数为0；实际资源数据NOT_MEASURED，原28项NOT_RUN。

## 核心结论

- 23个显式I/O site分别登记请求、返回、接受、未知量及操作结果。20个控制读取、K次完整来源哈希和70B PE片段分开；PRE_QPC与未观察bootstrap/DLL开销明确。
- Raw已读、完整帧write接受、fsync确认与Witness提交的字节/SHA/帧数分别保存，满足C≤P≤A≤R。权威提交采用单次引用发布，短写和失败前缀保持保守。
- 原Pipe帧增加0B；receipt只描述自身之前的确认前缀和已观察阶段。自身write/fsync/close与退出尾部继续要求外部观察。
- 新成员静态上界为41518+650K字节。K≥2620时，仅当前完整来源记录的下界就超过父可用容量；实际目录尚未冻结，完整witness及原L0容量继续未证。

## Q1—Q16

| 问题 | 实际答复 |
|---|---|
| Q1 严格单文件？ | 是，仅scripts/run_dsat_poison28_supervisor.py；完整diff与前后快照已保存。 |
| Q2 Runner/Driver保持？ | 是，SHA分别为245a35d4…96646f、28e9ccf9…c67fd，完整值见01稿和来源锁。 |
| Q3 实际显式调用点？ | 23个site：路径/属性、来源open/read/close/stat、PE open/read/seek/close、输出预检、mkdir/open、Pipe read和witness write/flush/fileno/fsync/close；逐行定位在矩阵。 |
| Q4 QPC前如何计费？ | PRE_QPC_COST的调用/字节账及来源记录在ADMITTED一次性输出，锚点QPF/QPC快照另列；bootstrap/DLL隐式成本及前置耗时排除。 |
| Q5 大小/实际读取/哈希次数分离？ | 是，file_size_before、read_requested/read_returned、hashed_bytes/EOF/hash_complete和每读实例分开；PE70B保持片段语义。 |
| Q6 三类Raw前缀？ | read_bytes表示可靠已读；accepted只认完整帧write全长返回；persisted需flush/fsync返回。短写serialized接受量单列。 |
| Q7 Witness如何对应？ | guard绑定run/stream/全局及流内序号/start/end/SHA，先确认Raw持久化，再一次引用发布全局与两流提交游标。 |
| Q8 失败保守性？ | 19类纸面路径覆盖短写、flush/fsync、元数据/预算、提交前后失败；保留原确认前缀和未知尾部，poison停止追加。未做动态故障验证。 |
| Q9 Pipe分片公式？ | 保持264+d(seq)+d(n)+4ceil(n/3)，每帧上界87672B，新增0B；分片各计头及填充。 |
| Q10 receipt覆盖什么？ | 此记录序列化前的来源引用、计数、前缀、终止/句柄观察；确认游标明确为before_receipt。 |
| Q11 哪些尾部未知？ | 自身写/flush/fsync/close、至多5次封装QPC、返回及解释器退出、父最终峰值、物理I/O；CloseHandle/Wait在最后API快照后均为0。 |
| Q12 截止规则？ | 90/115/120与grace0保持；严格120秒完成证明仍false。 |
| Q13 新字段成本？ | 两成员上界41518+650K B；当前表示的runtime行下界444B，K≥2620触发父容量排除。完整2MiB适配尚未证明。 |
| Q14 null资源仍拒绝？ | 是，原RESOURCE_LIMIT_NOT_APPROVED与来源/授权门保留，新增source读取额度与目录长度门，无自动批准。 |
| Q15 动态与资源操作保持0？ | 是，目标Win32资源API、Job、Child、sampling、ETW、28/68测试均0；只使用读取/AST/整数推导/文档与SHA工具。 |
| Q16 下一项？ | 固定拟用来源目录与逐文件长度，完成R47新增记录及原必需产物的完整容量静态证明。 |

## 状态分层

`R47_SINGLE_FILE_PATCH_IMPLEMENTED`、显式I/O/来源读取/Raw绑定/Witness提交/Receipt覆盖的各项STATIC_VERIFIED、`R47_ADDED_FIELD_COST_STATICALLY_BOUNDED`及`R47_HISTORY_INTEGRITY_VERIFIED`按实际静态证据登记true。

`R47_STATIC_PREFLIGHT_PASSED=false`、`R47_STATIC_PREFLIGHT_BLOCKED=true`。局部20项纸面检查不具备运行批准含义。8个批准额度全部null；完整来源目录、原+新增正常/失败L0容量、T20持久桥接、实际G4来源、父内存/尾部和硬截止证明继续独立。

`FULL_WITNESS_CAPACITY_UNPROVEN`、`T20_FULL_IO_BOUNDARY_UNPROVEN`、`STRICT_120S_COMPLETION_UNPROVEN`、G2完整L0未证、G3证据合同部分批准、G4运行时来源待核及D1B1部分实现继续。D1-B2、P1a/P1b、P2、S3-B2、S5均未获本轮授权。

## 唯一下一步及可改变的裁决

提交R47_NEXT_AUTHORIZATION_REQUEST.json中的**完整容量静态证明**申请：冻结拟用目录K与逐文件长度/身份，按R47最终Schema计算全部正常/失败记录、样本、Pipe和原Child必需产物，检验每行≤L、普通累计≤W−F、最终receipt≤F、Child预留+W≤2MiB。

成功可取得绑定当前源码及固定输入的容量证书；资源批准、真实加载来源、内存、T20、退出监督和动态运行仍各自独立。失败需给出明确producer/输入计数或完整错误对象的容量阻塞，提交最小表示/合同修订申请；保留所有必需证据，继续关闭执行门。本轮没有自动执行下一项。

本轮属于当前对话内的知情模型辅助工程实现与静态审查，外部及Windows动态核验继续待取得；原创算法贡献登记为0。
