# CC02 V41 外围实际来源与宿主的派发前核验

## 可证伪的分离声明

输入族为同一账户的两个真实 Windows 主进程，已提升且从同一项目和固定 .NET 9.0.10 映像加载。具体取已经核验的现有管理员控制台和工具会话经标准 RunAs 派发的提升进程。旧记录中前者无 Job，后者可处在 Windows Job 内，仅核账户、管理员角色或映像名无法区分这两个输入。最强通用方法须在实际执行进程原引用上核真实主令牌、Job 和出生，并在另一个进程上将其身份结果独立保留。候选把这些现有方法和真实 verifier 打开、DACL 回读、同柄文件摘要放进同一个可执行预检。预期即使同机已授权管理员控制台仍合格，实际候选进程若处于 Job 就不产生派发资格。正确目录实打开只请求窄新增文件权和元数据并使用 OPEN_EXISTING，核定真实 File ID、路径和 DACL 后仍零创建。对当前冻结的 V41、解释器、运行时配置、Runner V27、Native、Bootstrap、Binder、保护 Probe V11 使用拒写共享的实际读取柄。仅读名称、计划或旧摘要无法区别同路径被替换的情况。具有同样原始输入和真实主机信息的最强通用校验可达到相同结果。

度量为实际原对象读回、宿主状态、已发调用和读取字节、源码身份、前置中止点及是否占用正式额度。实际 verifier 的已知原 File ID、DACL 和同名预留边界都必须吻合。错误原路径、未知 DACL、不同摘要、错误进程令牌、Join Job 或无独立同次证据时，保持未准入。候选当前只提供可复用的主机与物理来源预检，准备权限不提升为正式运行资格。夹具只读。正式 after.json、管道、角色与凭据均无副作用。 [现有管理员与预检根](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_NEW_CONSOLE_ADMISSION_ACTUAL_V1.json>) · [V41 保护源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTECTED_WORK_CLOSE_CANDIDATE_ACTUAL_V1.json>)

## 实际只读核验

标准 RunAs 发起一次。原进程 PID 40000 的主令牌已提升，仍处在 Job 内，原句柄确认退出 0。独立观察确认现有管理员控制台 PID 10648 保持原 FILETIME、提升主令牌且无 Job，原普通桌面身份也通过。实际候选不具备正式派发资格。computer-use 技能的 Windows 指南禁止自动操作 PowerShell，本次使用只读进程接口。 [实际原始回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_PHYSICAL_PREDISPATCH_ACTUAL_V1.json>) · [原句柄退出](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_PHYSICAL_PREDISPATCH_TERMINAL_V1.json>)

实际 verifier 以 0x00120082 和 OPEN_EXISTING 打开，取得同柄类型、卷相对路径、完整 File ID 和冻结 DACL。三项目录查询实计 3 次、744 字节，开柄、缺席探测及关闭另计。after.json 当时缺席，创建为 0。八份加载文件的精确长度、File ID 与完整摘要均取得。保护 Probe V11 的同柄 DACL 匹配。只读组件合计 99 次、435,919 读取请求字节，含 18 次原持有资源释放。CLI 起始 Pin 与最终工作区出证分账。正式四阶段计数仍为 0。
