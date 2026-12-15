审阅来源：/root/g2_current_root_receipt_bound_audit 最终反馈。
审查为 same-family / provisional；实际模型与 effort 无独立证明。已核对三份源码 SHA 与记录一致；未执行 checker 或候选程序，未修改文件。

结论：V579 的普通 98 次、deferred 108 次上界可保留，适用于当前源码的有限发布／清理计数。推导需要补充失败后继续执行、关闭准入重试和临时句柄槽三个细节。全部正式 R1–R8、历史 UNKNOWN 和 Goal 状态保持原值。

成功路径：Fo=16+ceil(n/8192)+ceil(n/131072)+L+S；Fd=27+ceil(n/8192)+L+S。在 n≤128513, L≤64, S≤1 下分别为 98、108。130 组枚举属于算术组合。

core:231 的末次 QPC 失败会设置 C.uncertain，同时保留主 API 的成功返回值。尾部模式允许已有 issue 时继续调用。有限路径证明需要覆盖正文与 sidecar 固定顺序、W 次写循环、R 次哈希读取、临时文件关闭失败后停止发布，以及临时柄清理替代发布路线原有关闭。

core:239 的 close_held 在 start_call 成功后设置 issued。关闭准入可先消耗 1–2 次 QPC/native entry，失败后 release_all 再试该槽。最后读回关闭需要额外 native≤2、clock≤2、trace≤1，正文／metadata I/O 增量为0。issued 已设置的关闭由清理跳过，结果保持 UNKNOWN。

open_file 要求 L+pending_untracked+1≤handle_cap≤64。成功路线 L≤63，成功公式最高97／107；加包装余量后 trace≤98／108、native≤584／644、clock≤293／323。保守6×98／108和3×98／108足够。L=64 的算术行属于外包络，开文件前拒绝。

file_identity metadata=24+24+8+(512+4)×2=1088；same_file_end=48。普通 Source ReadFile≤128514、metadata≤2224、write≤128513；deferred生产者 Source ReadFile≤287、metadata≤3360、write≤128799。deferred独立keeper正文读取128514另计。成功新文件1／2，失败新增范围0–1／0–2。文件请求长度无法给出文件系统分配量、内核缓存或全部resident峰值。

ROOT:891子树UNKNOWN在普通发布后调用一次Sleep(INFINITE)，替代release_all，增加1 selected/native、0 clock/read/write/new-handle，普通发布加Sleep≤34 selected。deferred选择要求root_safe，沿源码排除该次Sleep。保管持续时间及ROOT最终原柄退出仍UNKNOWN。

最终可接受范围：当前源码发布后缀调用／显式请求上界及有限失败清理证明。完整准入仍需同构建快照前消费量、临时句柄空间、剩余tail/native/clock/read/write额度、独立keeper验证和所有保留对象联合账。完整R7/R8继续开放。

本文件保留最终反馈的技术内容，格式与链接作了整理；原始消息仍在 native agent 会话中。本文件属于转存记录。
