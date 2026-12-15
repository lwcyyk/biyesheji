# CC02 相对排他新建与启封的原柄复用

## 可证伪的分离声明

输入族为原目录句柄下固定叶 `after.json` 的排他新建及一次启封。已实测的具体输入是公开夹具中一次 `NtCreateFile(FILE_CREATE)` 返回 `FILE_CREATED` 与原柄，另有既存同名空文件返回 `STATUS_OBJECT_NAME_COLLISION`。两个空对象的长度均为零。度量为首次启封的显式本机请求数、是否误接纳旧空文件和写前是否出现可写别名。 [相对新建实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROTECTED_MASTER_PROVIDER_ACTUAL_V1.json>)

能承接任意可写流的最强常规入口需另取能够证明新建的来源，或保留原有的同柄长度核验。通用 V4 以该核验检测内容已有的重入，使用查询长度、查询 File ID、写入及同步四次。对于已持同一内核排他新建确认的输入，长度核验已由更强的来源事实覆盖。标准的同柄新建所有权传递可把启封降至三次。候选复用相对新建入口，仅将真实成功返回的、尚未公开的原流交付给单用启封，并继续实查物理 File ID。预计在同一公开输入少一次显式查询和八个请求字节，保留同步、一次性、碰撞拒绝和通用入口的原长度门。

夹具将分别检验正常同柄读回、既存空文件的排他拒绝、凭据对象重复领取和通用入口对非空原物件的拒绝。若正向少于三项独立动作、任意裸流可走减项、碰撞可产生票据、失败不移交原件或出现复用，即撤回减项。实际受保护目录、管理员预检、真实外围时限和联合 R1–R8 继续按原准入核证。


## 实测结果与增量账

| 公开对照 | 实测结果 |
|---|---|
| 通用入口 | 启封 4 次，读请求 32 字节，写请求 82,944 字节。已非空的同一对象再次启封在 1 次查询、0 次写处拒绝。 |
| 相对排他新建 | 新建 1 次，两路相同。启封 3 次，读请求 24 字节，写请求 82,944 字节。原 File ID 和启封记录同柄读回通过，按时见证可绑定原物件。 |
| 既有同名空文件 | 新建请求返回 `STATUS_OBJECT_NAME_COLLISION`，载荷仍为空，File ID 未变，未取得单用凭据。 |
| 输入摘要错配 | 0 次启封操作，原 0 字节文件由尝试保管。两个重复入口均拒绝。 |
| 已启封但观察迟到 | 物理记录同柄读回通过，返回 `OUTER_ARM_OBSERVED_LATE`，无能力可供交接。 |

一个公开子进程退出 0、两路 EOF。五个公开输入的自有文件均按实际 File ID 核对后回收。新建路径使用既有相对创建原语，通用路径保留原长度检查。W32 目录核对和受保护创建的原验收义务保持，实际保护目录未写。当前 V29 联编候选 76,800 字节，SHA-256 为 `44971dfa59e729d54e01e2e39af6ff288f4834343207518581189ea19394143b`，MVID 为 `bf3dde0a-f00d-4d7d-8ff4-3280f4464b07`。构件已联编，实际外围仍须接通受保护创建、持有和交付。 [公开对照原证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_FRESH_MASTER_ARM_ACTUAL_V1.json>) · [启封源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ARMED_SOURCE_ENVELOPE_V5.cs.txt>) · [有界保管源码](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_ARM_CUSTODY_V3.cs.txt>)

| R2 分段 | 前一条件账 | 今次减额 | 当前条件账 | 上限 |
|---|---:|---:|---:|---:|
| 正常 | 897 | 1 | 896 | 896 |
| 收尾 | 129 | 0 | 129 | 128 |

正常段仍以实际外围首次 PID 和创建时刻已经计费为条件。未计费时为 898。保守启封预留由 5 降至 4，含一次截止观察。额外输入、真实运输、完整收尾与接入方待联合复核。 [前一条件账](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_SEAL_CUSTODY_V1.md>)

已对照收尾账中的三项入口关闭。原 3 次包括 Worker 原进程、映像 pin 和旧入口的回执。Receiver 在工作段关闭 Worker 主线程，原 3 次从未包含该主线程。V29 把 adopted master 返回给未来宿主，真接入仍承担副本收尾及计费。故不能把第三项改认工作段主线程并扣减，也不能仅因 V29 当前没有关闭该副本就视为费用消失。收尾缺口仍为 1，真实外围的双流、关闭与保管费用继续待核。 [原三项定义](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_ENTRY_R2_R3_SOURCE_AUDIT_V1.md:19>) · [V29 入口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SUPERVISOR_ENTRY_V29.cs>)

管理员控制台预检仍等待同一活体窗口的真实派发与回证。三个并存进程的实际外围资格和联合 R1–R8 继续待证。四阶段正式启动、凭据读取与保护区写入均为 0，正式额度仍为 1。 [单次只读预检](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_EXISTING_CONSOLE_PREFLIGHT_V1.md:22>)
