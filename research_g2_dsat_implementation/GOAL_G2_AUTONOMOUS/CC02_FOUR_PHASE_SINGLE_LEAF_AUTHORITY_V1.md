# CC02 单叶证据的写权限与容量

## 待证边界

只把当前监督器输出改到 `verifier\after.json` 会先与 Runner 的 `RequireMissing` 冲突，再与其唯一 `CREATE_NEW` 冲突。只在 Runner 写完后打开旧文件也覆盖不了两条可达失败路径。一是 Runner 在读取凭据前退出，没有该文件。二是 Runner 的 I/O 或终态不明，原写引用仍可驻留，外层也需要记录 UNKNOWN。文件名合并必须同时解决首次创建、各写者所有权、失败隔离和独立耐久。B 的真实不存在核验继续占原清单一个名字。 [Runner 首次新建](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V14.ps1:248) · [原路径反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_CUSTODY_AND_SOURCE_REUSE_V1.md)

## 可证伪对照

输入族为一个受信原目录保管者与一个仍持正文写能力的角色，后者可能在留下半条正文时不终止。取正文域 65,536 字节和独立回执 192 字节的具体实例。度量为本案命名文件数、正文能力可达的最大地址以及同物回执可恢复性。最强常规正解是独立受保护文件，各文件上唯一写者和固定证据，产生两个可独立命名的对象。允许在一文件内共享通用写柄的办法虽只用一个文件名，给正文写者的通用写权限也可影响回执区域，弱于独立文件。候选原语是保管者独占持有命名原文件的写柄，仅传一个有固定最大长的匿名 Windows 文件映射。预测正文能力可写第一域，无法映射第二域，保管者可在正文域仍映射时同步保存和独立读回第二域，仍只占一个名。常规有界文件映射能达到这一效果，本轮只验证已存在的原语。若在已含回执区域的同一物件上创建较短 section 失败、越界可映射、独立回读不同或失去对其它写打开的拒绝，予以保留并撤销这条路线的前提。 [Windows 文件映射接口](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-createfilemappingw) · [旧同步别名位置反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_OBSERVER_CURSOR_AND_APPEND_BOUNDARY.md)

公开对照只新建一个自有临时对象。用 65,536 对齐边界区分正文与回执，先确保物理文件超过该边界。以正向正文映射、两种越界调用、并存回执写与双槽回读核验最小前提。没有正式对象、竞争账户、受保护目录、副本或四阶段启动。此对照不证明跨进程移交、掉电恢复、完整 R2/R3/R6、R5 或生产准入。

## 另一个可证伪的窄追加对照

同一文件可把独立回执放在固定前缀，Runner 只拿窄追加权限，使未知活体继续追加时也不能改前缀。具体输入是普通自有 C 盘文件、192 字节预留区和两次 23 字节公开写请求。度量为同名物件数、原前缀不变量、额外视图和每次真实写调用。最强常规独立文件法可分离两个写者但要两个名字。最强同文件常规法使用真实的仅追加 FILE_OBJECT，仍须保护其它广写打开。这里拟验证更窄的 `DuplicateHandle` 前提。若由已有广写创建柄复制精确 `0x00100084` 可以同时保持文件尾写、禁止任意偏移覆盖及禁止截断，则可作为无映射的单物件候选。若实际复制品任意覆盖、截断或不能写，否决当前复制法。移交、真实同步和跨实例所有权仍单列。 [Win32 文件数据权限](https://learn.microsoft.com/en-us/windows/win32/fileio/file-access-rights-constants) · [历史追加与同步边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_APPEND_ONLY_AND_SYNC_CONTRACT.md)

## 实测结果

| 对照 | 实际边界 | 实际结果 |
|---|---|---|
| D 盘匿名有界 section | 单一 73,728 字节文件，正文能力最多 65,536 字节 | 基址正文 4,096 字节窗口成功。从偏移 65,536 开始映射和跨越该边界均返回 Win32 5。原文件新冲突写打开返回 32。同一原柄定位保存并核回 192 字节回执，映射仍处于存活；23 字节正文前缀同样读回。 |
| C 盘原柄的窄追加复制品 | 单文件已有 192 字节，实授精确 0x00100084 | 把共享游标强制置零后，顺序写及明确偏移零写仍各在当时结尾追加 23 字节，文件长 192→238。窄柄截断返回 Win32 5。另开的冲突写者返回 32。窄柄存活时，原广写柄更新前缀并读回时两段追加都保留。窄 `FlushFileBuffers` 本机返回成功。 |

两件公开夹具均由自己新建及关闭清理。C 盘试验选择与正式根同一个卷标的日常临时目录，这只是固定机器的局部权限和写入语义观测。跨进程交付未测，`FlushFileBuffers` 的文档写权限条件及真实保护对象的同步均继续独立验收。 [映射原回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_SECTION_ACTUAL_V1.json) · [追加原回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_APPEND_ACTUAL_V1.json) · [FlushFileBuffers 合同](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers)

## 优先采用前缀回执和正文追加

映射整段 99,168 字节的大失败报告时，和已知 Runner 123,749 字节帧、46,104 字节可能留存源及 12,849 字节 Supervisor 显式数组合计 **281,870 字节**，已经超过 R3 上限 19,726 字节。这个条件窗口不支持整段映射。切窗又增加未合账的映射、同步和卸载。对照优先使用在 C 盘已观察到不可覆盖前缀的窄追加，不引入映射区。 [帧与封存](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RUN_SOURCE_SEPARATION_V1.md) · [Supervisor 固定区](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_RECEIVER_INTEGRATION_V1.md)

| `after.json` 位置 | 计划持有者及上界 |
|---|---|
| `[0, 15360)` | Supervisor 只写自己的独立原回执。二进制前缀、R5 串及完整内联≤12,768 字节。 |
| `[15360, 16384)` | 外层受信保管者只写自己的终态见证，容量 1,024 字节。即使 Runner 未起笔或活体未知，预留位置仍能从原柄单次写、同步、定位读回。 |
| `[16384, EOF)` | Runner 只持有效追加能力，每条原记录及已保存前缀保持原字节。使用明确物理偏移和已认证的跨度摘要，禁止定位到预留区。 |

首次创建设在合格的外层持有人，`CREATE_NEW` 和已同步预留为同一次实际尝试的唯一证据。原柄连续持有且拒第三方写打开。Runner 收到经认证只可追加的同物引用并核掩码、卷和 File ID 后，才允许读取凭据和后续侧效。两个可信证据写角色各自固定偏移和独立原进程身份。现有 48 字节认证回包的 32 字节可容纳 8 字节窄句柄与 24 字节 File ID，不需在传输中加新文件名。仍需证明真宿主对两份主柄的授权、真实交付和失败释放，不能从同进程复制样本推出。旧 `RequireMissing(after)` 改为对该次唯一外层预约的积极绑定，旧 `CREATE_NEW` 不可重复调用。 [已有路径深度和协议](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_SUPERVISOR_V6.ps1:327) · [现有 Runner 初始化](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V14.ps1:248)

按原互斥分支，最多三条成功短正文与一条大失败正文并存。正文条件上界 `8192+3×11784+99168=142712`。四条已发短正文另加短末态最多 `8192+4×11784+8192=63520`。含预留区后单一 `after.json` 至多 **159,096 字节**。将保守的 16,384 字节预留计入工作，不把逻辑零填当作免费。大失败的尾写分项为 `4×5479+99168+128+984+1024=123220`，相对 131,072 余 **7,852 字节**给其他晚段动作。此处只封现有正文加两份回执的部分界，实际文件同步权、R2 工作／尾部调用、R7 共存和 R8 超时保管仍须按新来源合账。 [旧大小互斥证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FAILURE_JOURNAL_AND_BOOT_SOURCE_V1.md)

该单叶候选可以减少原合成清单之外的监督及外层证据名字。整条启动还会按当前代码显式读至少三份其他 `tool` 名字，包括范围 JSON、Runner 稿和预编译库，须按原具名口径解决准备来源与单案范围的绑定。因此 `R6` 仍不能登记通过。未改正式候选脚本、目录、ACL 或受保护文件。现有提升无 Job 与三进程保管缺口继续适用。 [当前外层和预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_CUSTODY_AND_SOURCE_REUSE_V1.md)
