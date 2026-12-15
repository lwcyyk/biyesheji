# G2-R47：Receipt覆盖起止与退出尾部

覆盖规格见R47_RECEIPT_COVERAGE_CONTRACT.json。原receipt字段全部保留，只增加accounting容器。主生命周期与原版的AST等价检查排除了新增的纯证据语句；没有重新设计创建、等待、终止和清理顺序。

## 身份与对象引用

run_id取批准policy原始字节摘要；receipt_id由该摘要、FINAL_RECEIPT和下一全局序号组成。本次fresh输出根的独占xb，以及原supervisor/child PID与creation time，构成当前合同的运行绑定。它没有扩展为跨主机或恶意宿主身份保证。

PRE_QPC_COST在ADMITTED一次性输出。最终receipt引用该已提交记录的sequence/hash/字段位置，避免再次输出所有来源记录。supervisor_identity、child_identity、last_api/io/memory和termination等字段引用原receipt字段，减少重复快照。

witness_file标明原根下相对文件名、独占创建责任和UNKNOWN native FileId。handle_close_attempted补充Job、Child、stdio和witness FileIO的尝试标记；确认状态引用原owned_handle_cleanup。witness FileIO关闭尚位于receipt之后。

## 快照的精确含义

coverage_start为PolicyValidator已创建的显式观察起点。Python初始化/模块导入、DLL加载和锚点前耗时仍未覆盖。ADMITTED新增的wrapped_calls_before_or_at_QPC_anchor在Deadline建立后立即复制api.counts，记录QPF/QPC锚点相关调用；该复制自身没有新增原生API。

coverage_end为构建最终receipt、序列化之前的内存快照；qpc_observed_before_build复用原cleanup tick。它是早于构建的已观察时刻，无法当成序列化结束时刻。

| 对象 | 实际覆盖 |
|---|---|
| last_api_snapshot | 原parent_overhead.api_calls复制之前的封装调用 |
| explicit_io | accounting容器构建时已记录的Python层显式调用与字节 |
| last_io_snapshot | 原process_io_after最后成功采样，按自身时间戳解释 |
| last_memory_snapshot | 原process_memory_peak每owner的最后有效QPC/值 |
| raw_prefixes | 已读、完整写接受、fsync确认及逻辑提交各自前缀 |
| witness_prefix_before_receipt | 完全位于本条receipt之前的确认链前缀 |
| last_source_read_ref | PRE_QPC_COST.source_reads的最后read_id，无新增文件读取 |

不同来源的快照时点分别保留，无法组成原子全系统切面。receipt自身写入、flush/fsync、提交和close结果均为序列化后的未来状态，记录PENDING/UNKNOWN或外部责任。

## 最后API快照之后

当前最终源码路径在该快照之后至多再发起5次封装QPC：final append入口1、write前1、flush前1、fsync前1、FileIO close前1。该位置之后CloseHandle=0、Wait=0，原自有句柄关闭与清理wait已经位于快照之前。

Python层后续成本仍包括accounting复制、JSON/摘要、FileIO write/flush/fileno/fsync/close、返回判定及解释器退出。新增ExplicitIO继续在内存登记部分尾部操作；本条已经写出的receipt无法携带自身之后的计数变化。没有新增外部观察器或额外终止进程。

因此保留RECEIPT_COVERS_CONFIRMED_PREFIX、RECEIPT_COVERS_OBSERVED_PHASES、POST_RECEIPT_COST_UNOBSERVED、FINAL_CLEANUP_UNCONFIRMED、FULL_LIFECYCLE_COVERAGE_UNPROVEN及EXTERNAL_TAIL_OBSERVER_REQUIRED。状态名表达边界，不能成为未执行操作的成功证据。

## 固定时限

90秒终止请求、115秒新取证/写入/flush/fsync准入、120秒新关闭准入均与原版相同，额外grace=0。receipt开始构建有原tick，最后来源读取在PRE_QPC记录中；序列化结束、实际写入、提交及退出时刻在自身内容中保持UNKNOWN。

最终receipt仍受115秒门，115–120没有新增写入预留。同步I/O、OS终止/关闭滞后和父进程退出未取得有限上界。`STRICT_120S_COMPLETION_PROVED=false`。Byte reserve与调用reserve不能替代时间完成证明。
