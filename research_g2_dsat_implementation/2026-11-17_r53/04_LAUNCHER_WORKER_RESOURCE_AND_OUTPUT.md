# G2-R53：launcher/worker、资源与输出

两个CLI入口共同经过validate_policy，全部八类approved_maximum须为明确APPROVED字典，核对单位、冻结字段和已知工作量最低需求。null或缺项直接RESOURCE_LIMIT_NOT_APPROVED；源码没有用proposed值补齐批准字段。

批准记录须绑定完整policy body SHA、动作RUN_ONE_R51_LOCAL_MAIN_14_20和一次启动；源码、runtime/stdlib/DLL闭包、容量/成本、宿主证明均独立绑定新文件。完整正常/失败负载、隐式I/O、父子RSS、bootstrap及超时清理证明缺一即拒绝。

## 两层受控执行

launcher核验宿主绑定的PID/creation/image与父Job后，独占声明新运行命名空间。子进程采用CreateProcessW suspended和CREATE_NO_WINDOW，继承表只含stdin/stdout/stderr三句柄，环境只显式提供Windows目录。持有的process/thread句柄立即登记，校验子身份、分配专用Job并确认成员关系后才resume。

专用Job采用active-process-limit1、kill-on-close、无breakaway、process/job commit限制。worker没有继承Job句柄，父句柄关闭仍保持kill-on-close责任。worker凭继承stdin中的有界nonce/完整policy hash、parent/child身份及已持久化LOCAL_SCOPE核对来源，用当前Job查询检查约束。Win32原型及AMD64结构尺寸只有源码审查，当前没有原生激活。

worker重新执行批准/来源/资源门，确认本地scope后仅分发冻结20变体。局部audit hook拒绝额外进程、网络、SQLite、删除和范围外写入。Runner只读取哈希，真实Authority与站点均未接线。实际认证、原28/54、旧Supervisor及旧G4不在该局部验收范围。

宿主须独立覆盖父进程导入前的监督、整棵树RSS/commit及硬截止。内部计时器、Job commit额度和RSS属于不同保证；当前外部宿主实现与资源证明仍是独立依赖。

## 计费与边界

源码含fault/callback/trace/milestone、显式I/O、Native API按名称/错误/阶段计数、目录和payload扣费。启动读取保留PRE_IO并在批准生效后计入owner；parent与worker的io/payload/Win32分配之和须落在批准的联合上限内。全量系统调用与隐式I/O仍未证。

冻结的37次故障、20变体、66个合成callback及22目录保持。逐文件cap与R52一致：最多169文件，cap和1294336字节。此数不承担完整诊断需求证明。若两个raw生产流各满足观察cap，额外pipe bytes131072和bootstrap4096给出条件合计1429504字节；OS缓冲已接受量、溢出/关闭和解释器异常输出还需独立证明，完整native payload上界保持UNKNOWN。

源码读取具有单文件/累计32MiB guard，和2MiB证据预算分别计量；完整DLL读取不会以证据cap截断。资源正式批准值当前全null。没有修改R52原提案、2MiB或原90/115/120合同。

局部20/25/30秒以宿主起点绑定，work/new directory、read和hard cleanup分别设门。阻塞native/file操作的硬终止仍由独立外部宿主承担，严格30秒完成尚未证明，严格120秒状态也保持。

## 所有权与失败

运行根仍冻结为 `D:\毕业设计\research_g2_dsat_implementation\2026-11-17_r52\verification_runs\main_fault_001`。该运行目录和父命名空间当前都未创建。变体8类原始输出加suite9类文件分别有owner，xb独占、完整write/flush/fsync/close，无临时文件或重写。

只关闭owned句柄；未确认CloseHandle的数字值隔离，避免句柄值复用后再次关闭。终止/等待/关闭不确定会阻止成功，prefix及空/部分文件保留。没有删除、自动重跑或新目录换号恢复。

失败变体先登记ERROR再格式化，独立保存已观察到的前缀，余项保持NOT_RUN。证据writer失败继续是不完整失败，不能以短文本/摘要代替必需全文取得PASS。

## Parser与命令

Parser真实实现--mode、--policy、--selector、--bootstrap-handle；后者只用于worker的owned继承stdin。AST已冻结候选形式，尚无批准policy文件。PARSER_IMPLEMENTED=true、CANDIDATE_COMMAND_DEFINED=true，COMMAND_EXECUTION_READY=false、command_executable=false、argv=null、approved_runs=0、AUTO_RERUNS=0。

R53_EXECUTION_POLICY_TEMPLATE.json仅为交付规格模板，八类值仍null；它不构成授权或可执行锁。
