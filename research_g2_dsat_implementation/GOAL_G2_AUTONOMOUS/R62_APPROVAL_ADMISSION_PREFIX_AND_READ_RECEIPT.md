# R62 四角色准入前缀和单条 Approval 失败读取记录

冻结 R62 的实际出生链为 P → H_s → L_s → W_s。每一条边都在父角色完整 `admit` 返回之后。**若真实出生边得到独立确认，最多只有一个已出生但未完成准入的边界角色。** 可针对该角色保存所见结果，避免按四个角色各预留一条相同的局部失败记录。对旧外层十对象 CBOR 回执复算，增加一个已明确绑定的三元素 `read` 成员最多加 **13 字节**。该尺寸不证明已有监督者能取得实际结果，也不把晚回执的 14 字节余量借给前置失败。 [冻结阶段入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [旧回执形状和计价](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_TERMINAL_RECORD_WIDTHS.json)

## 出生前缀能证明的事实

令 b 为真实出生的角色数，c 为已通过完整 `admit` 的角色数，依原固定顺序计入 P。假定实际已核的四份来源均保留冻结出生关系，外部没有另起角色，无自动重试。每个已完成准入的角色须先出生，因此 `c≤b`。除 P 外，每一次出生须由前一已完成准入的父角色发起，故 `b≤min(4,c+1)`。对四角色的三态纸面检查得到九种可允许的 `(c,b)` 值，依次为 `(0,0),(0,1),(1,1),(1,2),(2,2),(2,3),(3,3),(3,4),(4,4)`。这是偏序允许的模型状态，未声称九条正式 Windows 轨迹均已执行。 [P 的创建点](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1153) · [H/L 创建与各自发帧](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:884)

- 经授权的同物出生证据能回证其父角色完成准入，前提是确切父身份和已核加载源码均成立。报告中的子角色仍需自己的阶段和读回证明。W_s 已出生可作为 L_s 的后置证据，W_s 的 `WORKER_READY` 才可作为 W_s 自己的后置证据。每个成功推论仍依赖已证的 Approval 句柄或唯一受保护实际读对象，范围不能扩到文件身份未知的轨迹。 [既有成功产物的证明范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXISTING_APPROVAL_READ_WITNESS_REUSE.md)
- `b=c+1` 时，最后角色可能尚未请求读取，也可能已收到 Approval 正文后才在摘要、解析或更靠后的来源检查处失败。一次 `admit` 失败仍可对应多个真实读取结果。若没有独立真实出生记录，缺少业务帧不能确定 b 或 c。原 L 可以在 W 挂起出生后、发布报告前终止。由「缺 W 报告」填写「W 未出生」或「W 未读取」 都超出证据。应保留已核下界和 UNKNOWN。 [真实出生与丢引用的原反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_CREATOR_TO_P_OBSERVATION_CONTRACT.md) · [冻结前置读失败对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXISTING_APPROVAL_READ_WITNESS_REUSE.md)

在获准只允许每角色一次显式偏移零读取的布局中，若已证后续未出生，b 个已出生角色的正文字节请求至多 `b(a+1)`，其中 a 是实际原件长度。能证明最后角色没有下发读时，可少计这一次。已发未知及取消不退还请求量。申请阶段仍须为所有允许前缀留空间，旧晚回执、早拒绝或丢失记录不能互换额度。 [显式位置与请求量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPROVAL_SAME_FILE_EXPLICIT_OFFSET.md)

## 单条读取结果的恢复条件

对边界角色的成功返回，如果可信观察者独立证实实际读柄与获准 Commit 指向同一个一直受保护的不可变原件、当次从零读取、实际返回 k 个字节且 `0≤k≤a`，则从原件恢复的前缀 `raw[0:k]` 就是返回的原字节。仍须有权读取、核同柄身份和完整已提交字节，再取前缀。这里不新增第二份全文或 Hex。偏移、文件身份或稳定性未知时，计数本身不能恢复实际读取。已有完整原文字节且原合同要求留存的，继续保留真实原始数据。 [同物读取和不确定性条件](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:320) · [微软 ReadFile](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile)

具名尺寸比较使用标准 CBOR 的有限宽度数组。现有批准的共同上下文必须已包含同一 Attempt、当次物理对象及角色索引绑定、允许的读取范围和签发源。候选的 `read` 成员值为 `[role, outcome, value]`。其中 `role` 为 0 至 3，`outcome` 是小于 24 的有穷角色结果枚举。结果域应分别表达「已证未发出」「已见成功返回」「已知原生错误」「已发或结果不明」。成功时 `value` 保存可信观察的实际返回计数；只见原生失败时它保存 DWORD 错误；没有可查值时用 null。发起量由已经批准的 `a+1` 或另存的真实请求推出。若一次失败同时已知实际返回量与错误，则下表的双值形式另计；不能把已知计数降格为未知来适配容量。没有待报告边界且整条前缀已证时，才可由外层将整个成员值写为 null。 [原逻辑字节与失败语义](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json:191) · [RFC 8949 §3.1](https://www.rfc-editor.org/rfc/rfc8949.html#section-3.1)

## 在现有外层回执上直接复算

复用已锁十对象记录和旧 CBOR 宽度函数。原文主体为 **1,003 字节**，15 个键。新增一个成员后仍是一字节 map 首部。三元素数组正文最宽 8 字节，短键名 `read` 的 CBOR 为 5 字节。因此新正文最多 **1,016**。保持真实同一批准的一个 64 字节签名且只发生一次持久写时，审查模型里的总价为 **1,080** 字节，另有一次正文和签名的哨兵回读合计 **1,082** 字节。算法仅算规格宽度，未生成真实签名或审批事项。 [旧 1,003／1,067 的源码级尺寸](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_OUTER_TERMINAL_RECEIPT_HEADROOM.md)

| 增加的字段和条件 | 相对原外层回执的追加 R6 | 仅作旧 14 字节晚回执口径对照 |
|---|---:|---:|
| `read:null`，已验全准入且无需局部失效值 | 6 | 余 8 |
| `read:[role,outcome,value]`，只需单一已知量值 | 13 | 余 1 |
| `read:[role,outcome,returned,error]`，两项原值并存 | 18 | 超 4 |
| 改用 `read_prefix` 长成员名，单一量值 | 20 | 超 6 |
| 单值 13 字节先经一次完整传输，再纳入现有持久记录 | 26 | 超 12 |

旧 **14 字节**来自四角色已完成业务前缀、经过终结后才发生的晚 Receipt 失败。这条支路已见全准入时，读取失败字段应为空。前置失败可能连 P 的八件原始产物及末态回执都没有生成，不能将预先为晚阶段留出的字节视为在该阶段已经付费的权源。前置支路须另核实际作用域、角色和物理读回、必要的传输、授权签名、失败输出、时钟及落盘。一字节的具名余量也未覆盖这些正式条件。若读回新引用属于该案的归档元数据，仍须逐项计入 M；已有 R63 双回执模板、全局共存及 R6 各以其原单位验收。 [R63 已有模板](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:618) · [14 字节原分支](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_RECEIPT_INPUT_ARCHIVE_JOINT_BUDGET.md)

`R62_APPROVAL_ADMISSION_PREFIX_SINGLE_BOUNDARY_RECORD_CONDITIONAL`。本轮证明了当前固定出生结构下的记录范围，并核实一次追加的编码价格。下一项应先冻结受信观察者如何确认尚未发帧的真实出生和读入，再分支核前置失败实际需要支付的剩余额度。当前未改工程源码、读实际原件、实施记录格式或运行目标。 [当前独立审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
