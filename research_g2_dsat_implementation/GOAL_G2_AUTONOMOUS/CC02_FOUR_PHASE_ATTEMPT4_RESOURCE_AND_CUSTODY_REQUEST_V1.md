# V35 第四次尝试暨第三次原进程处置申请

决定项 CC02_ATTEMPT4_V35_CAPS_AND_THIRD_ORIGINAL_DISPOSITION。用户已要求解决问题并重跑。本件请求明确新的数值边界和第三次活体处置，范围以本件为准。

第三次正式尝试已用，四阶段均未启动，实际仍为 UNKNOWN。14 项有效非目录探测及 8 项修正后的目录探测均已通过。V1 的目录异常已复现为探测器变量遮蔽。V35 修复两个可复现缺陷。Runner 原解释器调用将 null 绑定为空字符串，触发 PINNED_FILE_ID_SCOPE。传入冻结 File ID 后同柄内容校验通过，错误 ID 继续拒绝。Receiver 只读查询原管道模式后通过整段、分段及 EOF 对照。第三次正式记录只保存了包装异常，缺少实际内部错误与 Worker 的退出码。

维护仅限下表两份原进程。先核保全回证和档案摘要、无额外活体后继、原句柄 PID／出生时间／映像。先处置 Supervisor，确实退出后观察 Outer，必要时对 Outer 请求停止一次。任一异常当即停止后续请求。原始证据原位保留。Worker PID 40064 当前缺席，退出仍是 UNKNOWN；不对它发操作。管理员窗口 PID 7764 保留。停止会失去被停止进程的活体状态，这是本次授权的具体影响。维护退出与业务正式终态分开，第三次仍为 UNKNOWN。

| 对象 | PID | 出生 FILETIME |
|---|---:|---|
| Supervisor | 31092 | 134402135067579084 |
| Outer | 39780 | 134402135065611953 |

处置脚本为 CC02_FOUR_PHASE_ATTEMPT3_CUSTODY_DISPOSITION_V1.ps1，SHA-256 为 0eeb5dc9134908eb91abc0c329263923c9b17ee38154dc7f1caf2b745be923c8。非原管理员入口被拒，错误出生时间在发起前退回。执行需真实授权记录摘要。现有停止次数为零，第四次正式派发包缺席。

| 项目 | 当前批准 | V35 所需 |
|---|---:|---:|
| R2 工作／收尾／总调用 | 928／144／1072 | 929／144／1073 |
| R4 共存实物文件 | 13 | 15 |
| R7 共存逻辑字节 | 620368 | 752792 |

新增工作调用为 Receiver 已验证的一次模式查询。R2 读取请求源码上界 2791556／298226。R3 名义保守模型 393109／393216，保持 48 个具名句柄和四个正式角色。R5 两项各 256 MiB，需实测。R6 写入 174786／129687。R7 按原位保留六份历史原件 397272 字节和单个活跃实验现有上界 355520 字节合计。维持六目录、零新目录、120 秒工作和 30 秒收尾。

已消费三次。获批准后追加一次独立 V35 四阶段。失败、超时、部分完成或 UNKNOWN 消耗该次额度。禁止自动重跑。先取得原进程处置回证，再复核身份、来源、运行时、原证据及新叶条件，形成独立派发包。

| 实际构建 | 字节 | SHA-256 |
|---|---:|---|
| CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_CANDIDATE_V35.dll | 181248 | 828715badc2b5f96c8125c78b05884245aa3dea112c4aa63f2695cbbe56a5cf8 |
| CC02_FOUR_PHASE_SUPERVISOR_FILE_ID_A4_V1.dll | 124928 | eeb8b4d99af39f8c7ac0cddb09d908d878b239186c4de464fb39c73f739d8b8f |
| CC02_FOUR_PHASE_ADMIN_OBSERVER_V11.dll | 26624 | abcf5b4396cf18cf07bce0bc01e14d18b92ccd7ee09230beb52fa10fbb55a6ea |
| CC02_FOUR_PHASE_ADMIN_OBSERVER_LOADER_V10.ps1 | 2129 | e8c12b374df1f7cfa28741afc363c8aa06fa984101bbdfca76fb86f37b541d0e |
| CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V20.exe | 730856 | e2a773be95ebcde40ac6e428ce18ee8b18d3f705bca568fe1e608ef38fa3ae4c |
| CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V20.dll | 38912 | 58fa65467e35045874037d7b36ff9ce81008d26ef9ed1c631157e76e9c430942 |
| CC02_SYNTHETIC_SLOT_RUNNER_V42.ps1 | 24239 | 2953374e26f19c93c4595cefed53f083bd012f268e4f00c0ff9ceb63da696830 |
| CC02_FOUR_PHASE_STARTUP_PACK_V12.bin | 46139 | fc93e1de5bee1b7b8ceb275ea11cb5fdaeea964fb28f9440449941aac94bd34d |
| CC02_RUNNER_V33_NATIVE.dll | 54784 | 29961c76618429ec78f5edc89b6cfca06e3d5a6292def3db8cc8e4d9991e1563 |
| CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V17.ps1 | 51005 | 729f2ad7768fb6be744bd634abc97ed9cac71b924bfc0f5e373c196aa189ad42 |

可回复 APPROVE、REJECT、REQUEST_REVISION 或 UNDECIDED。APPROVE 同时批准上述精确的两进程处置、新数值和至多一次第四次尝试。
