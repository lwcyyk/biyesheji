# G2 当前主任务状态 V18

Goal服务active，上一轮和本轮均有实质进展。原目标继续INCOMPLETE。CC02正式两案156 PASS、Root10/S14实际来源239 PASS复用；正式Native、R56 14/20、原28/54仍0，正式额度消耗0。本轮工程源码、保护对象、ACL和历史合同原字节保持，Authority V10未发布/运行。

## 时钟额度后的真实源函数顺序

只执行原Meter、Native.call/good/request_stop/close/snapshot/recover_returned_slots、start_watchdog、cleanup和Bus.join_after_stop函数体的副本，接收者为内存合成对象。初始clock20000/20000、polls9999/10000，32个合成owned槽与3份child描述，ABI设为一旦触及即拒绝。

watchdog在Meter.now的clock计费门失败，先保留Refusal；从except内调用request_stop，Native.call又在admit计费门失败，形成真实context链。记录Stop错误2201字节。它没有产生Win32 OSError或触及ABI；不能把已经被时钟门阻断的终止操作当作实际发出。

随后原cleanup累计40项错误，exit_record59874字节，32个合成对象保持未知/未释放，CLEANUP_CONFIRMED=false。clock记账值升至20040，但这40次为失败的计费尝试，实际namespace time.monotonic调用0、ABI访问0、真实终止0。计费尝试与实际时钟读取已分别登记。

把该40错误对象放入既有上界前缀，并使用原Meter/io/Writer/main尾部顺序，首Witness容量门即拒绝，后续close也先遇clock门。已接受内存前缀551403、原stderr506157，设定Receipt故障未发出；小父盒条件余508423，普通宽父盒条件余220268。该行属于不完整证据/未知清理，不作为正常成功。主main的AVAILABLE_ROLE_CHANNEL_PREFIX原始大字段保留，未因核对脚本的最初谓词漏列而删减。

## 源码缓存的并发与分配失败

保持原linecache与精确FileIO原始对象类型，仅在辅助进程固定调度、读请求计数和cache插入分配失败输入。所有源码全文与固定SHA一致，所有辅助线程与raw文件终态已核实。

| 受控状态 | 源查行/打开 | 请求字节 | 返回字节 |
|---|---:|---:|---:|
| 1个同步冷读者 | 1 | 98304 | 89805 |
| 2个同步冷读者 | 2 | 196608 | 179610 |
| 4个同步冷读者 | 4 | 393216 | 359220 |
| 读完后cache条目分配失败4次 | 4 | 393216 | 359220 |
| 读完后cache条目分配失败40次 | 40 | 3932160 | 3592200 |

并发屏障固定“均已发现空缓存，尚无人完成读取”的调度；分配故障在四字段cache条目插入处抛MemoryError，原getlines捕获并清空缓存、返回空行列表。它们是受控故障/调度输入，未声称正式角色实际并发或系统真实内存耗尽。数字表明一次冷缓存样本不足以支付完整失败域。

## 直接改变下一步的R2缺口

对原diagnostic放置原G2 INPUT及Meter.read_bytes条件标记（使用33554432上限、剩余1），错误格式化仍实际请求源码98304字节，返回89805字节；INPUT.calls/bytes和Meter.read_bytes前后保持。该标记不是正式实验耗用，实际Native是否超限继续UNKNOWN。

因此当前显式计费门没有覆盖该隐式源码读取路径，不能靠把暖缓存当作永久缓存来宣布32MiB适配。原规范的owner、API请求单位、预留与失败后继续收费关系需要补齐。所选最强通用参考为不可变预付费源码视图或统一原始I/O准入；通用参考同样能避免重复，研究正分离没有成立，候选机制实现0。

## 已具体化的后续通用工程边界

G2_SOURCE_VIEW_GENERIC_REPAIR_BOUNDARY_V1.md给出拟派生单文件、runtime/pinned/admit和至多两个辅助函数边界，保留Native/controller/main/Evidence/Bus AST。来源应复用admit已完整SHA验证的SELF和stdlib.zip字节，在实验reader/watchdog启动前准备确定源码视图，明确准备失败、临时入口恢复、原异常呈现及新增R3/R5费用。新源码、保护对象长度/SHA/File ID尚待真实生成，均未填推测值。

本轮只冻结既有通用补齐边界，没有实现或虚构研究候选、改变Codec/原文/完整Hex义务、扩容2MiB/32MiB或批准八类null额度。后续按持续授权推进通用工程修复和正常/失败计费，再完成动态导入、其它R7族、CLR/PSRP/Loader和所有R1–R8；全体技术门通过后才进入原Native、R56及原回归。

主要入口：G2_CONTEXT_CACHE_RECONCILE_ACTUAL_V2.json（16项）、G2_CLOCK_CONTEXT_MEMORY_ACTUAL_V1.json、G2_CLOCK_CONTEXT_TAIL_ACTUAL_V1.json、G2_SOURCE_CACHE_RACE_MEMORY_ACTUAL_V1.json、G2_DIAGNOSTIC_METER_COVERAGE_ACTUAL_V1.json、G2_IMPLICIT_SOURCE_METER_COVERAGE_SCOPE_V1.md。
