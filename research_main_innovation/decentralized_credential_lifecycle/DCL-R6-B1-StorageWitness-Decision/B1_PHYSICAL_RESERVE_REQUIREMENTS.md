# 18项事实与最小物理保留需求

## Material Passport

DCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。

**PARTIAL，B_reserve=null。** 保留上一轮18项事实，按真实carrier去重；其中包含正常handoff、后层输入引用和可选补充项。B1关闭池优先保障必要安全事实，完整4450原件集合继续由后层容量合同负责。[EVIDENCE_REQUIREMENTS_18.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/EVIDENCE_REQUIREMENTS_18.json)

|项 / 必要性|原件与新增写入|次数 / 最大编码|staging / metadata|外部来源 / 丢失结果|
|---|---|---|---|---|
|RE01 batch/boot/handoff/source/input/authorization identity|existing identity originals；retain|one current binding, no fresh generation on recovery；existing binding schema|none；retain metadata|bound observer identity；reject/UNKNOWN|
|RE02 quota exhaustion and last raw observation|existing main and proposed cursor；already committed in instance|one reserved token per actual observation；main345148; cursor profile inherited|cursor staging outside post-exhaustion core；pin originals|quota producer is not an own-exit observer；UNKNOWN if partial/unproven|
|RE03 first failure cause/actor/window/budget_before|first_failure one stable path；up to6 exclusive attempts; one stable original|first successfully published file; errors may prevent success；25092+T+B|none；new inode/dir and file+dir fsync|actor cause only；UNKNOWN|
|RE04 shared cancellation|STOP_REQUEST one stable path；up to6 publishes|path can be overwritten by racing calls；194|RootIPC；private/out rename|shared stop rather than exit；no shared cancellation proof|
|RE05 ABORTING transition|alias mr_close_state RE12；up to6 intermediate replacements|same pathname as final state；237|BC；old/new overlap|no separate retained history；intermediate history unknown if overwritten|
|RE06 CLOSED and repeat close events|CLOSED1 plus stop_event up to8；within8 primary and6 fallback attempts|CLOSED one path, additional events finite by call graph；194 per marker|RootIPC；new/staged inodes and directory entries|terminal intent only；UNKNOWN|
|RE07 payload stop and group-empty confirmation|stop_result up to8；new per arrived stop result|one per actual stop call, unique-path upper；1151+E+sumV|RootIPC；file+two directory barriers|resource/group facts；resource cleanup UNKNOWN|
|RE08 other controlled Root role exits|embedded MR state and attempts；no extra dedicated physical copy|at most protected child/owner set for each call；included997+11T+B and998+11T+B|via RE12；via RE12|pidfd facts for child/owner; own exit excluded；other-role cleanup UNKNOWN|
|RE09 closing Receiver own exit|new independent receipt provider；new; count/profile null|one identity-bound final outcome, bounded provider attempts；null|provider-dependent；provider-dependent|Receiver own exit requires survivor；caller-exit UNKNOWN|
|RE10 direct waitpid or equivalent exit outcome|waitpid one stable path；up to1 in E|one per phase, exhaustion phase<=1；1223 normal or565 fallback|RootIPC；new inode/dir/file barriers|direct parent exact raw status; pidfd only exit fact；exact code/native readiness UNKNOWN|
|RE11 final budget conservation|three retained original ledgers; embedded hash/size；no close ledger debit|three originals once, maps embedded in actual records；embedded B; original sizes separately pinned|none for reference itself；pin original integrity|ambiguous ledger remains UNKNOWN；budget UNKNOWN if torn/missing|
|RE12 all actual close attempts and final internal status|mr_close_attempts1 plus mr_close_state1；up to6 appended rows and6 final replacements|two Receiver calls locally, scoped parent calls separately bounded；6*(998+11T+B)+(997+11T+B)|append plus BC；append first-create dir durability; temp replacement overlap|caller_exit_pending stays true；internal completeness UNKNOWN|
|RE13 lock and publication objects|locks and directories；existing or create-on-demand|empty lock file still needs inode/metadata; temp names counted by call；0 lock data bytes|not applicable；nonzero inode/dir/journal cost null|not an exit source；admission/retention UNKNOWN|
|RE14 normal VERIFIED cleanup continuation|four actual normal-path carriers；six publications in normal domain|cleanup appears in three real carriers, each path charged once；7098+3sumV stable;11189+4sumV generated|RootIPC/state methods；separate normal-path footprint|retain commit/ACK/real parent witness；normal handoff incomplete/UNKNOWN|
|RE15 native prerequisite originals|existing native prerequisite originals；retain references|one raw pathname per original layer；profile/retained footprint null|none newly forced；pin originals; no forced archive copies|missing waitpid not reconstructible；native readiness false/UNKNOWN|
|RE16 native output/defer information|later native outputs；later separately budgeted|at most scoped sealer calls; one x-created archive；later capacity null|later profile；later profile|conditional on actual readiness；native UNKNOWN/FAILED|
|RE17 minimal administrative reference index|minimal reference index；new profile/count null|one bounded index profile currently null；null|provider-dependent；provider-dependent|references already captured facts；admin UNKNOWN, core facts cannot be deferred to index generation|
|RE18 v2 fixed quota failure summary|optional quota summary；0 unless adopted, then<=1|one global summary only if its role is adopted；334 conditional|selected writer-dependent；count actual inode/staging if selected|supplemental duplicate only；summary missing => profile-dependent UNKNOWN|

每项原有persistence、producer、when、main_log、独立来源和必要性字段均保存在机器清单。RE01/02/11/15保留可信原件并固定引用；既有main、cursor、budget及native输入占用需持续保护，它们进入provider的既有保护占用P_existing，本轮无需再次复制到关闭池。

RE05的ABORTING与RE12最终状态共用mr_close_state路径；RE08角色事实与RE11预算摘要嵌在RE12中。mr_close_attempts多行仍为一个文件；原journal的512行也只有其原文件。RE09外部postmortem见证与RE17最小索引当前profile=null，分别分配一次归属；可共用承载者时需要明确字段/原件映射。RE18只有被后续选定才计入334字节及实际staging。

零字节锁文件仍需要inode/目录资源。attempt文件首次O_CREAT后只有文件fsync；其后BC.put成功的同目录barrier可完成相应目录同步，若在此之前失败，首次目录项的耐久仍需单独审查。first exclusive写入失败可遗留部分原件；后续读取失败继续UNKNOWN，不能将路径存在自动算作完整首错。[src/manager_recovery.py:394](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/manager_recovery.py:394) [src/boot_continuity.py:93](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/boot_continuity.py:93)

RESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。
