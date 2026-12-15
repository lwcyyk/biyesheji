# R56 ROOT 目录接管顺序与中断保管

V7 的实际 Python 控制流在核验 L 的交付目录柄之前，先读取了 `CONTROL_FLOW_WITNESS.json`、`LOCAL_RESULTS.json`、`CLEANUP_STATUS.json` 和 W `stdout.raw`。另一组合成故障在 `OwnedHandle` 登记前抛出 `MemoryError`，已预留的远端槽被减为 0，随后模拟的 `Protection.close` 返回成功。[两项反例](R56_ROOT_ADOPTION_ORDER_V1/counterexample_actual.json)使用内存替身，未声称正式文件或真实远端柄发生该故障。

隔离 V8 将 L 的最终回报从已接管的 H 输出目录读出，验证并接管 L 的两个目录柄，再读取 L/W 文件。接管前登记 `ADOPTION_DISPATCHING`；只有句柄登记及同物检查完成才标记 `ADOPTED`。未完成的接管使 `Protection.close` 保持 UNKNOWN；ROOT 回证增加接管状态列表。合成对照覆盖正常接管、登记前中断、柄列表登记中断、身份不符和范围不符；四类失败均阻止完整关闭。[V8 对照](R56_ROOT_ADOPTION_ORDER_V2/audit_actual.json)

V8 的合成 SDK 又接受了一个 81 位的虚构句柄值。[范围反例](R56_ROOT_ADOPTION_ORDER_V2/handle_range_counterexample_actual.json)只涉及替身。V9 将输入限定为严格整数 `0 < handle < 2^64−1`；十项边界和类型对照通过，越界值在改变远端槽之前拒绝。[V9 范围对照](R56_ROOT_ADOPTION_ORDER_V3/range_actual.json) · [顺序及关闭对照](R56_ROOT_ADOPTION_ORDER_V3/audit_v2_actual.json)

使用 V9 实际 `Protection.adopt_exports` 和直接 SDK，普通账户发送进程向独立接收进程复制一次真实合成目录柄。发送方持原进程柄并核对 PID、创建时间和映像；接收方核对同一目录 File ID `ea66413a66410931abef1b00000001000000000000000000`，登记 `ADOPTED`、关闭原柄并退出 0。发送方确认 stdout/stderr 各自 EOF，原进程柄和本地跟踪柄关闭。发送方原记录继续标为 `REMOTE_ISSUED_UNCONFIRMED`，接收方回证单独保留。[真实合成回证](R56_ROOT_ADOPTION_REAL_COMPONENT_V1/actual.json)

真实对照中，接收方的 `protected` ACL 检查及部分构造条件使用身份检查替身；实际对象是普通目录。发送方 SDK 账为 15 次、3200 请求字节，接收方为 8 次、2140 请求字节；进程启动、解释器、回证通道、外层监督及失败收尾另计。V9 的四角色加载夹具和既有九项严格类型对照通过，均未进入正式准入。[加载回证](R56_ROOT_ADOPTION_ORDER_V3/actual.json) · [严格类型对照](R56_ROOT_ADOPTION_ORDER_V3/strict_actual.json)

在 ROOT 远端预留最多四槽、每个柄满足 64 位范围且原 JSON 对象非空的条件下，新增 `remote_adoption_states` 字段的最坏序列化增量为 279 字节；完整 ROOT 回证及 2 MiB、32 MiB 联合适配仍待证明。正式提升角色、真实保护目录 ACL、接收方身份权源、异常终态及加载前来源保管仍未闭合。该修正复用标准句柄接管和保守状态记录，未提出新的研究机制。正式 Native 启动 0 次、剩余 1 次；历史 88 项封存 UNKNOWN 保留，G2 继续 active。
