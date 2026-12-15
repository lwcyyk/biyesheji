# G4 归档的角色启动、版本连续和证据容量

## 至少三个角色的预初始化选择

沿用全 Deflate 9 的 46 项归档、四次前置和四次晚时点全文读取。已经列明的费用后余额为 **843,156 字节**。每有一个角色走普通缓冲就加 **458,691 字节**，两个角色即差 **74,226 字节**。因此在这条具名路线中，至少三个角色必须实际以非缓冲方式完成成员读取。此条件独立于晚时点完整读，晚读仍由实际角色重新打开并取得真实返回。 [归档费用与角色数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ARCHIVE_MEMBER_PROVENANCE_AND_R2.md)

冻结 R62 使用显式的 Windows 应用程序路径和新建的角色进程。P 在原生 Job 观察中以 `QueryFullProcessImageNameW` 核实实际进程映像，程序路径和 SHA 也由准入单独检查。子进程承接的是三根已列的标准流句柄及明示的启动属性。父进程中注册的 CPython `open_code` 回调没有成为新的操作系统进程中的 CPython 状态。已证的普通嵌入探针能在自身 CPython 初始化前安装回调，既有标准解释器在原 `-I -S -B -X utf8` 路径下的普通实测仍走默认 BufferedReader。Python 层后设的观察装置也晚于第一次启动代码打开。引入独立原生启动入口可作为待审布局，须绑定该入口自己的真实映像、签发、参数和每一条子边。不能以 Python 配置中出现的名称代替 Windows 观察到的实际映像。 [普通预初始化证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_CPYTHON_PREINIT_VERIFIED_READ.json) · [标准路径实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_ZIPIMPORT_OPEN_AND_DEFLATE_COMPONENT.json) · [应用程序准入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:225) · [实际映像查询](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:609) · [子角色启动](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [CPython 文件接口](https://docs.python.org/3.12/c-api/file.html)

| 角色 | 实际启动来源 | 需要入证的非缓冲选择时点 |
|---|---|---|
| P | 经核定的外层观察及发起人 | 在所签发映像的第一笔 CPython 代码源打开之前，由其独立的原生入口选择。初始化失败须保留在原件门之前的证据。 |
| H_s | P 的第一条挂起出生边 | H_s 自身真实映像和最先执行的启动路径须入证。父观察器的成功结果不能归给 H_s。 |
| L_s | H_s 的第二条挂起出生边 | 同一保护期下另核 L_s 的实际映像、早读接口、成员读取和令牌。 |
| W_s | L_s 的第三条挂起出生边 | W_s 的首个打开先于业务入口。若具名路线将 W_s 留作唯一缓冲角色，必须付该角色的真实请求并保留相同版本和晚读责任。 |

## 文件对象保护和实际读取许可

一次普通本地 NTFS 合成验证观测到三件相互独立的事实。

1. 只保留可写视图后，已经关闭产生该映射的文件柄和区段柄。此时尝试以 `GENERIC_READ + FILE_SHARE_READ` 打开归档得到 Win32 32。撤销视图后可取得保护柄。保护柄持有期间，独立冲突写打开也得到 32。这是对该实际对象、分享方式和映射类别的观察。
2. 归档和父目录句柄持有期间，普通 D 解释器能以原路径加载合成成员，普通 `open_code` 样式重开与无缓冲全文重开也成功。另一个**只读**文件柄仍可在同一归档上锁一字节，另一普通解释器新鲜打开后真实全文读失败并返回 `PermissionError`。因此文件分享防护不能证明晚读成功。
3. 释放排他锁并对区间 `[0,A+1)` 持续保持普通共享范围锁时，同一范围的排他申请返回 Win32 33，接下来的普通解释器新鲜全文读成功。各次新鲜打开均对上同一卷及 File ID，前后两份成功正文同 SHA。共享范围锁只为该冲突类给出保护。原位实际打开、读、哨兵、EOF、关闭和其余 I/O 失败仍按真实结果处理。若在早期保护期间已存在冲突，拒绝的责任和时点须单列。

普通验证创建一份 200 字节合成归档，启动三次普通 D Python，句柄、映射及临时对象均清理。子进程记录的 Windows CRT 异常提供 `errno=13`，该路径未提供 `winerror`。原生 33 出现在另行记录的排他锁请求上。 [归档分享及读失败原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_OWNED_ARCHIVE_GUARD_AND_READ_ADMISSIBILITY.json) · [CreateFileW 分享方式](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) · [LockFileEx](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex)

在另一个自有 NTFS 小目录中，直接对被改名目录以 `FILE_READ_ATTRIBUTES=0x80` 打开，即使不分享删除，普通同卷改名仍成功。对同一被改名目录使用 `FILE_LIST_DIRECTORY=1` 且同样不分享删除，改名返回 Win32 32。持有后代目录属性柄、后代目录列表柄或后代文件读柄时，本次同一祖先的普通改名返回 Win32 5。对被改名对象本身和对某一后代的句柄观察具有不同边界。尤其不能把目录属性句柄上的 share 标志当作整个命名空间的保护证书。归档试验虽有属性柄，正式证明仍须单列目录和完整路径的有效权限或足够句柄、文件系统、相关主体与完整持有区间。旧硬链接事实也限制从文件分享模式直接推断所有名称固定。 [目录保护权原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_DIRECTORY_SHARE_ATTRIBUTES_VS_LIST.json) · [旧别名观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FILE_SHARE_GUARD.json)

### 可验的连续区间

存在合法内部观察者时，对归档进入运行树的充分条件可分解如下。

- 在任何供给 CPython 之前，独立可信持有者核准物理文件流、路径、映射前的可写能力、实际权限、固定版本与真实首次正文，按已批准阶段设定保护起点。
- 在目录表、两个成员代码取得点、各角色的真实晚读和所有后续源码消费跨越的完整区间内，受信持有者必须可证明一直持有。每个实际用到的打开绑定当前角色、路径、物理流和所读版本。中断、换名、失去绑定或实际短读均触发相应失败或未知回证。单个后代试验无法替代对契约里的其它主体和祖先的证明。
- 权限配置须使归档保护义务真的在主体间成立。当前冻结的子边只继承三根标准流，不能把文件保护柄作为已继承状态计入；可区别查证外部持有加独立打开的路线。所有新增权限和已打开的其它权源均独立登记。
- 真实最后一次代码使用和外部留存回证确定后，才结束保护。晚时点读成功与保护持续到关闭分别取证。安装新启动入口和为特定对象授予真实保护权限均缺正式准入，目前未实施。

这些条件从有效区间、同一物理流和实际读关系推出供给与晚读使用相同已授权版本。普通观察只核定局部分享行为。原件继续受独立的 Policy 和 Approval 顺序及 CC02 保管合同约束。 [较早物理来源复用条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_PE_BODY_REUSE_CONTRACT_AND_GUARD.json)

## 请求次数与证据字节的新增代价

上一轮 46 项非缓冲正常回放每角色有 **93 次**实际归档打开、**324 次**记录到的裸流读取，含零宽请求。原标准程序无注释目录的逻辑定位为 3 次，92 次成员读取各 2 次，合计 **187 次**。若新合同将每次打开、关闭、读取、定位及实际流身份查询均单独计一项，则四角色光该层已占 (4(2×93+324+187+93)=3160) 次，10,000 次总额度中最多剩 6,840 次。目录路径元数据、八次全文的完整开闭、其它源、签发、失败及收尾另外计。裸流回放只量正常读请求。这个已列次数是具名调度与计费方式下的必要费用，不是整体上界。 [非缓冲原始请求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ZIP_46_MEMBER_BODY_AND_UNBUFFERED_REPLAY.json) · [R62 原资源上限](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:269)

以当前四角色归档回放的成功事件结构作为平铺见证，单角色 93 条打开和 324 项偏移、请求、返回序列的紧凑 ASCII JSON 已是 **10,332 字节**，四份 **41,328 字节**，未含角色、签名或文件 ID。在旧十四帧的具名鉴权账中，将这些记录增量照原发与存储计算，单写即超已留的 R6 容量。即使只给每次打开存放一份未压缩的 Win32 24 字节磁盘卷及 File ID，四角色也要 **8,928 字节**，超过已有 G4 具名成功的 R6 余量 8,618 字节。若保留旧尾部失败留额，超其 7,970 字节余量 **958 字节**。因此平铺每次完整身份和诊断日志的两条具名格式淘汰。共享字段可另行研究其认证及重建条件，以上数字不限制全部标准编码。若改变旧轨迹分配须完整重算 R6/R7。 [归档读取原始轨迹](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ZIP_46_MEMBER_BODY_AND_UNBUFFERED_REPLAY.json) · [旧具名 R6/R7 预留](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_AUTHENTICATION_AND_FAILURE_RESERVATION.json)

### 标准压缩与提交粒度

用本机现成 zlib 对实际单角色正返回轨迹做无损尺寸测量，取同一条轨迹的四份作为四角色预算输入。每角色独立压缩为 **1,800 字节**。对已观察成功轨迹截取的 418 个正返回前缀，最大的单角色压缩体为 1,802 字节。三份完整体加该前缀共 7,202，只给认证、身份、故障和退出留下 **768 字节**。单次合并结束的已知输入体为 2,142 字节；这个结果依赖重复输入和只在结束取全，无需据此推断中途持久化。

已用标准 JSONL 回放并逐段解压验证同一数据。用同一 Deflate 流，仅在四个角色边界执行 `Z_SYNC_FLUSH` 的具名尺寸为 **2,114 字节**。每个打开事件均同步刷新时，具名尺寸为 **5,574 字节**，尚未计真实认证、关闭、故障前缀和同步 I/O。按 7,970 字节的 R6 余量，每打开刷新后只单次累计写入，名义剩 **2,396 字节**。若同时把同段传输和持久化都计为两次写，光这份正例已超 **3,178 字节**。刷新边界和可信落盘责任须同时计。单次流结束的压缩结果无法证明崩溃时存在可确认的已持久化前缀。 [压缩、解压和分段尺寸](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_ARCHIVE_RECEIPT_STOCK_COMPRESSION_SIZING.json)

下一项只查证现有可信宿主是否能承担每次打开完成后的单次权威写入，并为已知首个分歧、实际未确认区间、认证及终止给出 2,396 字节条件余量内的上界。若只能走双写或只能等角色结束才确认前缀，须按实际协议淘汰或重算。角色真实映像和连续保护仍须独立批准并证实。工程源码、真实输入、CC02、目标 Job 和回归均保持既有状态。
