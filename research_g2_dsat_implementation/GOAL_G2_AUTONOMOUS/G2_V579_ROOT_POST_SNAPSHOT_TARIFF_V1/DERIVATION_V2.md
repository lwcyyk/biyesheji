# 当前 ROOT 快照后发布及有限清理计费

本记录修正 DERIVATION.md 的首次失败前缀表述，原稿、候选源码、保护副本和正式 cap 全部保留。范围是当前源码的有限发布与已知句柄清理；本次执行静态算术核对，角色启动为 0。

沿用 V578 正文上界 n≤128513。令 W=ceil(n/8192)≤16，R=ceil(n/131072)≤1，L 为发布前仍存活的已登记句柄，S 为 create_sd 存在时的 1，否则为 0。

| 路线 | 成功后缀公式 | L≤64 的算术外包络 |
|---|---|---:|
| 普通 publish 加 release_all | 16+W+R+L+S | 98 |
| deferred 正文、sidecar 加 release_all | 27+W+L+S | 108 |

普通固定项来自 CREATE_NEW 1、两次 file_identity 各 4、flush 1、两次关闭各 1、重开 1、EOF 1、same_file_end 2，共 16。deferred 正文固定项为 open 1、identity 4、flush 1、same_file_end 2、close 1，共 9；小于 384 字节的 sidecar 使用普通 publish，write/read 各 1，合计 18。

成功打开第一个临时文件要求 L+pending_untracked+1≤handle_cap≤64。因此能完成发布的路线满足 L≤63，成功 selected-call 上界分别为 97 和 107。L=64 的枚举行仅作算术外包络，实际开文件前会拒绝。

首次失败的证明采用有限操作序列。core:231 的 end_call 可在末次 QPC 失败后保留主调用成功值，tail 也允许已有 issue 时继续；后续操作仍可能发生。正文写循环最多 W，正文散列循环最多 R。临时关闭失败导致当前发布停止；临时句柄清理由成功路线原有的对应关闭覆盖。已设置 issued 的关闭结果保留 UNKNOWN，release_all 跳过该槽。

core:239 先调用 start_call，再设置 issued。关闭准入可能已经产生 1–2 次 QPC/native entry，随后失败；release_all 会再次尝试尚未 issued 的槽。最后一次读回关闭尤其需要补计，因为后续发布操作已结束。相对于逐 L 成功公式，允许额外 native entries≤2、clock reads≤2、trace row≤1，I/O 请求增量为 0。此前关闭的同类失败由其省略的后续发布操作覆盖。

| 成功及有限首次失败的全局界 | 普通 | deferred |
|---|---:|---:|
| selected calls | ≤97 | ≤107 |
| trace rows，含关闭准入重试 | ≤98 | ≤108 |
| native entries，6×成功公式+2 | ≤584 | ≤644 |
| clock reads，3×成功公式+2 | ≤293 | ≤323 |
| 可保守保留的 6×算术外包络 | 588 | 648 |
| 可保守保留的 3×算术外包络 | 294 | 324 |

上表区分计数器已接受的调用、trace 行与准入包装尝试。单项 API 返回失败后仍以 UNKNOWN 记账；本表提供显式请求次数上界，完整终态由原进程句柄及真实退出独立证明。

每次 file_identity 的 metadata 请求为 24+24+8+2×(512+4)=1088；same_file_end 为 48。最大正文时 claim 长度为 286 字节。

| 请求指标 | 普通 | deferred 生产者 |
|---|---:|---:|
| Source ReadFile 字节 | ≤128514 | ≤287 |
| Metadata 字节 | ≤2224 | ≤3360 |
| WriteFile 字节 | ≤128513 | ≤128799 |
| 成功输出文件数 | 1 | 2 |
| 失败路径新增文件数 | 0–1 | 0–2 |

deferred 的独立 keeper 还须读取正文≤128514 字节，其 metadata、权限取证与完整生命周期另计。零读取折扣。文件请求长度用于显式 I/O 账；文件系统分配、内核缓存和全部 resident 峰值仍需各自证据。

ROOT:884 要求 root_safe 才选择 deferred。ROOT:891–898 的子树 UNKNOWN 路线沿普通发布，并以一次直接 Sleep(INFINITE) 替代 release_all；增加 1 selected/native、0 clock/read/write/new-handle，普通发布加 Sleep≤34 selected calls。该分支保留对象的持续时间及最终 ROOT 原柄退出继续 UNKNOWN。

独立源码审阅：/root/g2_current_root_receipt_bound_audit，same-family / provisional；实际模型和 effort 无独立证明。其最终反馈保存在 review.final.md。算术 checker 为执行者编写，审核范围分别标明。

剩余派发证据：同构建快照前消费量；临时句柄空位；剩余 tail/native/clock/read/write 配额；独立 keeper 正文核验；所有原始双流、失败追加与保留对象的联合账；实际原柄终态和 UNKNOWN 保管责任。完整 R7/R8、全角色 R1–R8 仍 OPEN，正式批准值仍 null；Native 启动 0，余 1。
