# R62 六路内部输出的原文恢复与协议兼容

冻结驱动有两项比完整字节串更严格的可观察行为。跨流入队顺序决定先处理哪条消息，stderr 第一次正量读的分块决定故障帧的正文。只核转发前后的完整 SHA 不足以证明这两项相同。另一方面，完整的 14 帧常规前缀中，三路 stdout 已通过原有多层转发得到可逐字节恢复的表示。后续只需为缺失证明的分支另付保全费用；故障域和实际终结仍待真实验收。 [前轮的外层及迟接管边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXTERNAL_CAPTURE_AND_R47_BASELINE.md)

## 1. 六路实体与原消费者

冻结 `spawn` 为每个子进程分别创建和绑定三根管道，stdin 控制流保持原方向。P 边读 H 的 `H_s`、`H_s.err`；H、L 分别为其后继建立 `down`、`down.err`。H/L 同时用 `up` 接收上层控制在同一队列出队。W 本身仍只收 `up`，其输出据 L 的真实读柄核。下面只覆盖内部六条输出，不替代 P 外层自身的两条标准流和各角色实际进程柄的终结核验。 [冻结出生的明确继承列表](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [原 P 两路读取](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1153) · [子角色的 up、down 和 down.err](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:884)

| 生产者 → 原读者 | stream | 需保留的运行观察 |
|---|---|---|
| H → P | stdout | 四字节头及帧体、真正顺序、`H_s` 来源和 Barrier 消息的实际到达。帧前后缺字节或早 EOF 仍触发原限制。 |
| H → P | stderr | `H_s.err` 上实际首块或 EOF 与 stdout 在同队列的相对位置。P 的主循环先收到该通道时在 `SYNTHETIC_CHANNEL_FAILED` 拒绝。 |
| L → H | stdout | 来自 `down` 的完整 frame、`RELAY` 中与其原 wire 的绑定，以及 `up` 控制与本流的队列顺序。Barrier 后 H 的等待协议独立判定。 |
| L → H | stderr | `down.err` 首块、切分和 EOF；在 H 转发循环中到达时走 `DESCENDANT_CHANNEL_FAILURE`，随后停止。 |
| W → L | stdout | `down` 帧及 `WORKER_READY` 的原始顺序与真实发送主体；L 的精确 `wire_hex` 和其后 H 再转发内容均须核。 |
| W → L | stderr | `down.err` 首块、切分和 EOF；L 会把实际首份观察发给 H。真实 EOF、完整原件和最终 W 退出各有自己的证据。 |

以上用于冻结来源的正负判定。每条流仍需具名的真实写端、稳定 File ID 或管道对象、确切已批准的产生者、是否有旁支写端，以及最终完成或未完的观察。文件出现零量不能作为管道 EOF。 [原分帧、原子队列及 EOF](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:735) · [H/L 分支及屏障](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:918) · [独立文件的已有零量反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_OWNED_STDERR_FILE_ZERO_WITH_LIVE_WRITER.json)

## 2. 冻结源码的两组等原文反例

仅在内存提取 R62 原 `Bus`、P 第一条 `receive` 和通道检查、`child_role` 原失败发送分支。线程读取使用顺序化替身，数据和顺序具名固定，未启动工作角色或 Win32。基线 SHA-256 `bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73`。 [P 判定的原顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1161) · [原失败消息的实参](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:951)

| 内存对照 | 原文相同 | 原源码实际区别 |
|---|---|---|
| 同一 H stdout 帧和 H stderr `4142`，仅改变两者先入队顺序 | 两组 stdout SHA 一致，stderr 都为 `4142`。 | stdout 先入队通过 P 的第一道通道及消息门。stderr 先入队则报 `SYNTHETIC_CHANNEL_FAILED`。本对照止于第一道门，随后 Job 和 Barrier 判断未运行。 |
| 同一 `down.err` 数据，分别用一块 `4142` 和两块 `41`,`42` 交付 | 两组已收 stderr `raw_err` 均为 `4142`。 | 原分支均发出一个 `DESCENDANT_CHANNEL_FAILURE`，第一组的 `original_wire_hex` 及 `observation.raw_stderr_hex` 都为 `4142`，第二组都为 `41`。 |

故在原协议的逐事件观察口径下，只保证三对流完整串相等的收集器不足以替代现有读者。对一条具名执行，充分的投影条件包括将同一流号、消息绑定、正量读取切分、EOF／错误、跨流出队序和相对期限逐项保持。对参与分支的 `up` 控制事件也要保持这项顺序。初态相同且这些输入、Job 观察及准入均相同，依次应用相同的源码状态转换，P/H/L 的所列协议判定和发送内容才可按原轨迹核对。这个充分条件只对应可观察轨迹。普通转发器保存每流 FIFO 字节，还没有给调度和时限的严格证明。 [原 Byte 读取、序号检查与控制分派](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:777)

## 3. 完整常规前缀的三路 stdout 可直接重建

旧 14 帧图中，真正向上游写 stdout 的共有七帧。H→P 四帧已按收到的原 wire 留存在 P 的 `stdout.raw`。其中两条 H `RELAY` 保存了 L→H 的两帧，内层 L `RELAY` 同时保留 W→L 的一帧。每条 `wire_hex` 包含被转发帧的实际四字节小端长度头与原始 JSON 字节。按已绑定的层级、过门验证和原顺序解 Hex，比对每层长度、role、sequence、run_id、policy/source 和 nonce 后，在每条原物理流上串接其子帧，得到已知前缀的原字节。该论证直接用传输字节，重编码或再排 JSON 键会改变要恢复的对象。 [冻结 14 帧及所有边](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json:6326) · [转发写入和绑定检查](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:871) · [P 原 `stdout.raw` 落点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1238)

独立按固定图模板建立 14 条合成帧，只给重建者四条 H→P wire。使用原 canonical 和 `unwrap` 核每条 `RELAY`，三路分别重建 **4、2、1 帧**，合成尺寸为 **11,125、3,563、730** 字节，逐帧等于各源合成 wire。上述数字仅是空前缀图模板序列化，不替换旧条件上界。没有导入驱动、执行 Windows 调用或写磁盘。对真实运行，必须分别证实固定出生、源、真实发送／退出与相关 EOF，且此份 P 原始产物完整持久、没有晚出的未转发或未纳入片段。出现中间角色失败、部分帧、输出未收或 P 自身写断时，按实际前缀和缺项裁定。三条 stderr 要独立证明原文量和 EOF。 [P 状态收尾及缺项](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1235) · [W 正常和失败物理原文](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_CAPTURE_AND_BUDGET.md)

对可真实核定的上述完整常规前缀，原 P 产物就能作为三路 stdout 的单份持久证据。验证者的同物回读、内存解码、身份及 EOF 取证仍保留在实际费用内。若合同要求在不同文件独立永久保留三个解出的原始流，即须把这些实物再计费。先按六份独立原件完成全部写入，再在成功时注销副本，也已消耗写入和同时占用空间。 [原逐文件和全局 R6/R7 账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_SINGLE_COPY_R6_R7_BUDGET.json)

## 4. 新的转发与保全费用

从已封存 14 帧宽度表按方向求和。H→P、L→H、W→L 的 stdout 分别为 **92,905、25,735、5,337** 字节上界，共 **123,977**；其余 **6,579** 字节是下行控制流。取该具名预留 `T=123,977`，stderr 与故障新增暂取零。单一观察者从出生接住原管道数据、原样重新送给原消费者并追加独立 raw 正本时，相对于既有生产者发一遍且消费者收一遍的费用，新增按 **新增转发 T + 新增原件 T** 计累计写入，另付分块、前缀确认及关闭。同一真实字节只直接写一个外部共同实体的方案，是否可保持原接收及失败语义须用第 2 节的条件验收。 [方向及已封存合计](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/STATIC_EVIDENCE.json:6841)

| 沿原其它预算项目与同一晚 Receipt 形状 | 六路按新增物理 raw 普遍复制的条件算式 |
|---|---:|
| R6 同时有重新转发和一次新留存 | `2,053,351+247,954=2,301,305`，超 **204,153** 字节。 |
| R7 同时保留新 raw | `2,050,795+123,977=2,174,772`，超 **77,620** 字节。 |
| R2 仍保留旧端实际读并须新读取和独立原件复核 | 额外正文至少按 `2T=247,954` 预留，同旧具名余量 39,084 相差 **208,870** 字节。另计各端 EOF、短读及调用。 |

上表是同一组上界的合并否决，未同时观察到所有宽度上界。保留其余 R6 预算时，若仍承诺两次新增正文字节，新增流合计仅能预留 **21,900** 字节，再扣额外验证。对 R8，若新协议要求每条上行原文先持久确认、随后原消费者才可继续，正常七条上行依赖形成顺序链。H 的 L 出生报告先于 L 发 W 出生，后者先于 H 转发 W 出生，再先于 W 就绪，L 和 H 逐层转发就绪后才触发最终 Barrier。下一条字节会在前一条的确认和实际消费以后产生。该选定协议至少七次顺序完成的持久确认，不能仅靠把足够的字节预留在同一个最终归档中来并行收尾。若使用独立可信接收者的异步保全，要明确终止模型确保其真实留存，仍计实际未持久前缀和超时。 [原规则的准入与转发顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1172) · [已验证的外层完成边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXTERNAL_CAPTURE_AND_R47_BASELINE.md)

## 5. 裁决和下一项

`SAME_PER_STREAM_BYTES_INSUFFICIENT_FOR_FROZEN_PROTOCOL`。常规可逐字节恢复的三路 stdout 先复用现有 P 持久 raw，分支独立验收。下一项集中核最后仍缺的故障保全，先用既有 **W stderr、stdout EOF 先到** 具名轨迹审定一条从 W 出生起的独占原文路径，并说明如何保留 L 的实际首块／EOF 故障判定或将差异明确单列审签，再按所有输出副本、角色和真实关闭计费。这一单支裁决不替代其它两名子角色的失败域、R8 和完整 B–H。正式工程、真实角色或作业均未启动，CC02 角色审签 V1 仍等待真实答复。 [旧 EOF 先到的具体预算](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_SOURCE_EOF_FIRST_CAPTURE_AND_BUDGET.md) · [当前角色审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md)
