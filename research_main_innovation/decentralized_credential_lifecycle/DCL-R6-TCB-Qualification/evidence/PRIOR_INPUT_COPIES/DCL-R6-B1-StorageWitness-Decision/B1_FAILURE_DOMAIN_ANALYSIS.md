# 七类故障与最小保证边界

## Material Passport

DCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。

本报告用FM-1…FM-7标注任务书的七个场景，避免与尚未执行的形式化性质F1/F4混淆。矩阵讨论拟B1耗尽异常与现有关闭接口的组合；当前quota实现尚未生效。[FAILURE_DOMAIN_MATRIX.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/FAILURE_DOMAIN_MATRIX.json)

|场景|新工作 / 预算|共享STOP / 角色 / 组空|必要证据 / native / admin|内部状态|
|---|---|---|---|---|
|FM-1 main quota exhausted; close storage available|local proposed quota rejects; global denial conditional on valid shared terminal marker；preserve original debits; incomplete ledger => UNKNOWN|persists if RootIPC and barriers succeed；conditional on surviving actors/kernel/manager/window；must observe separately|conditional on complete scope and observer/wire/provider contract；requires original waitpid/readiness and separate capacity；requires later quiescence and independent admin capacity|CONFIRMED only with all actual source evidence; otherwise UNKNOWN|
|FM-2 main quota exhausted; shared FS ENOSPC|local exception stops this loop; other actors rely on surviving stop source/checkpoints/deadline；no refund/reset; readable retained prefix only|fresh .publish may fail before shared marker exists；kernel/manager cleanup can still be attempted; guarantee absent；separate live observation, persistence unproved|COUNTEREXAMPLE for current guarantee；UNRESOLVED/FAILED；UNRESOLVED or later partial|UNKNOWN for missing axes|
|FM-3 Root child or coordinator dies during close|surviving Receiver supervision/parent liveness path may cancel; no arbitrary global halt promise；retained prefix; ambiguous journal UNKNOWN|surviving Root actor plus available store required；Receiver+manager may stop; direct parent loss may lose exact child status；payload group separate from Root roles|requires surviving independent observer and protected store；missing required parent waitpid blocks current reader；later audit may show quiescence, not lost exact status|UNKNOWN unless all source facts survive|
|FM-4 close write or fsync EIO|local halted; global state follows actual readable markers；no refund/reset; torn writes remain UNKNOWN|may be visible without confirmed durability；attempt stopping independently of persistence；kernel fact separate from durable receipt|no universal persistence promise under EIO；UNRESOLVED/FAILED；UNRESOLVED/FAILED or conditional independent export|UNKNOWN for affected axes|
|FM-5 Receiver itself exits|coordinator guard_liveness can reject when no terminal marker; manager state alone grants no work；original ledger unchanged by observation|existing marker may persist; missing marker needs other live Root；systemd may observe Receiver; protected durable receipt currently absent；empty payload says nothing about Receiver exact status|own-exit receipt requires another actor after actual exit；external self-tail cannot certify own later exit; existing native predicates remain separate；later admin may establish scoped absence|caller_exit_pending persists until independently evidenced|
|FM-6 storage provider fails|fail admission/stop when observed; global behavior depends on surviving paths；retain old prefix where readable; failure => UNKNOWN|affected provider may lose shared cancellation；surviving kernel/manager actions conditional；observation may exist without persistence|only separately surviving fault domain can preserve; current independent provider null；UNRESOLVED/FAILED；UNRESOLVED/FAILED|UNKNOWN|
|FM-7 stop action and sealing both fail|local refusal; global refusal requires actual shared state or surviving enforcer；never regrant/refund; unreadable state UNKNOWN|may be absent/unconfirmed；may still run; no CLEANUP_CONFIRMED；UNKNOWN without new real observation|preserve only already committed raw/partial bytes；FAILED/UNRESOLVED；FAILED/UNRESOLVED|UNKNOWN; no resource pass|

执行停止、内核回收、共享取消、原始证据持久化、native seal与行政封存是独立结果。M.abort设置本地HALTED并捕获若干持久失败后继续尝试cleanup；另一进程仍需可见marker、存活监督者或原有期限。因此共享存储失效后，本地拒绝不能直接升级为所有角色已停止。预算保持指保留真实已扣前缀且不退款/重置；不可读或撕裂的ledger继续UNKNOWN。

对健康介质上的普通共享空间压力，受保护物理底线合同可以给出有条件保存承诺。当provider发生EIO或observer和provider同时失效，证据完整性承诺降为“仅承认已成功提交且可独立验证的事实”。实际停止也失败时，角色可能继续存活，cleanup与RESOURCE_GATE_PASS均无授予依据。

故障域分为payload slice、Root父子、Receiver服务、kernel/systemd、batch文件系统、Windows host/control及WSL后端/宿主电源。不同进程或路径可共同依赖一台VM、磁盘或电源；当前故障独立性证书=null。独立存储能覆盖哪些故障必须逐项声明，任意EIO下全量保存的承诺超出本轮可证明范围。

RESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。
