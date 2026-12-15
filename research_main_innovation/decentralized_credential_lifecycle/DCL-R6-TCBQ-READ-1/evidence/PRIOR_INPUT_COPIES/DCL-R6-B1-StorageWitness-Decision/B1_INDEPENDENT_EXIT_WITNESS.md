# 独立退出观察、精确状态与留存责任

## Material Passport

DCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。

**PARTIAL：现有观察主体存在，保证Receiver自身退出持久留存的provider仍为null。** [INDEPENDENT_EXIT_WITNESS_MATRIX.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/INDEPENDENT_EXIT_WITNESS_MATRIX.json)

|对象|实际观察者 / 源码|可取得事实|成立前提|保留域 / 限制|
|---|---|---|---|---|
|W01 Launcher / Root scheduler child|direct coordinator parent；guard1200/1225 and1252/1255|child PID/start_ticks/boot plus coordinator; raw_wait_status and derived exit_code|parent survives and reaps before loss; publish succeeds|same batch RootIPC ENOSPC domain；parent loss can permanently lose exact23; Receiver pidfd retains only exit fact|
|W02 Root coordinator / owner|Receiver plus Windows WSL client chain；MR251-263/291-313; windows_entry40-46|Receiver kernel identity/pidfd observation; host exact WSL client status only|Receiver alive; host wait bound to client; exact Root status needs proved forwarding/parent chain|Receiver uses same batch store; host D: independence null；WSL client return is not per-role raw waitpid; Root death cannot self-persist final fact|
|W03 Receiver external-stop|systemd manager; coordinator liveness; later admin；guard1059-1069; MR493-497; startup386-410|STOP_ARMED identity; systemd main exit fields if available; later role absence|bind STOP unit InvocationID/main identity before loss; retain outcome before GC/reboot|manager RAM not durable; current retention channel unqualified；current dedicated guaranteed durable self-exit receipt is null|
|W04 external Windows Controller and payload Controller|host parent/OS for host; systemd for payload service；windows_entry40-46; guard742-744|host only records its child WSL client; payload service main is separate from Launcher|explicit supervisor for host death if exact host outcome is required; service identity binding|host storage/parent contract null; payload same Linux manager domain；no infinite observer chain; loss of the outer trusted observer is explicit UNKNOWN|
|W05 systemd unit stopped|existing system manager；MR16-17/200-204; guard1006|unit/InvocationID/ExecMainPID/Code/Status/Result/timestamps and current state|query while retained; bind instance; durable export on protected channel|RAM state and logging retention have distinct unproved failure domains；inactive/failed alone lacks exact identity and retained raw exit record|
|W06 payload cgroup empty|Root/Receiver/manager; later admin；guard746-748 and startup410|populated0 or group absent for named payload subtree/generation|correct generation, migration controls, trusted kernel and live observation|snapshot receipt uses current storage；Root and Receiver are outside this slice; no individual status or waitpid follows|
|W07 parent waitpid|actual direct parent or explicitly qualified reaper；guard1198-1259; terminal122-141|child-specific raw status/exit_code and identities|correct waitable child relation; native parser requires original dedicated file|same RootIPC publication failure domain；arbitrary non-parent pidfd holder cannot recover original parent wait status|
|W08 pidfd exit readiness|surviving permitted pidfd holder；guard795-800; MR301-313|identity-bound process/thread-group exit indication|handle acquired before identity loss; kernel permission; observer survives and exports|kernel observation volatile until independently committed；readiness alone has no exact exit_code, raw wait status, native success or durable receipt|

本轮始终区分六个轴：进程已退出、具体退出状态、进程身份、单位最终状态、组空、观察已持久保存。coordinator真实waitpid只覆盖它fork的Launcher scheduler子进程。C09期望23来自该亲子原件；systemd的C09 payload服务是另一主进程，其ExecMainStatus无法直接代替Launcher的23。[src/guard.py:1171](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:1171) [src/guard.py:1225](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:1225)

Receiver由`dclr6batch14-stop.service`承载，Type=exec/Restart=no/User=root。systemd是实际存在的观察者；当前普通sealer只等inactive/failed，未把Receiver的InvocationID/main identity/精确结果提交成独立受保护收据。coordinator的guard_liveness检查STOP_ARMED身份对应进程是否仍存活；它提供丢失检测，持久结果另需通道。[src/guard.py:1059](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:1059) [src/guard.py:1006](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:1006) [src/manager_recovery.py:493](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/manager_recovery.py:493)

Root owner死亡时，存活Receiver在supervision/异常链中尝试停止payload及其他Root角色。Receiver退出时systemd可取得服务主进程结果，仍须在GC、重启、重置或故障前被实例绑定地保存。Root父级先死，未保存的原始child waitpid可能永久缺失。普通非父pidfd观察者只可证明退出事实，native reader当前仍要求原始waitpid文件及一致身份；允许外部替代须另作明确语义审批。[src/terminal_evidence.py:129](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/terminal_evidence.py:129)

Controller分别指Linux payload Controller和Windows host Controller。前者由相应systemd服务管理；后者当前只等待自己的WSL客户端并记录client PID/code。host本身死亡后的精确状态来源尚未绑定；Linux各角色和WSL客户端的退出状态保持各自身份，额外转发关系需要实际证据。

后层admin扫描/proc和已保存身份，读取payload组是否缺席；它可提供该观察时刻的范围化清场事实。它无法倒推出丢失的父级状态或保证此前每时刻的身份。历史TR-A2的admin角色/UID999为空、组缺席、native完成且internal UNKNOWN如实保留。这次健康记录没有覆盖B1耗尽、ENOSPC或Root死亡。[STARTUP_NATIVE_AUDIT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TR-A2/evidence/STARTUP_NATIVE_AUDIT.json)

有限TCB截断条件：至少一个指名且身份绑定的外层观察者及其保留provider存活、获调度并具有权限直到收据提交。该TCB自身失效时保留UNKNOWN。为每个观察者再无限增设观察者无法闭合协议；被授权模型应明确最终信任边界。

|观察主体|是否跨被观察者死亡存活 / 权限|身份 / 保存|TasksMax与新增责任|
|---|---|---|---|
|direct coordinator|child death yes; own death no；waitpid own child; Root pidfd signal|registry+boot+pid/start；RootIPC required|outside payload slice by frozen contract；existing role; extra retention duty unapproved|
|Receiver Root STOP service|coordinator/child death conditional; own death no；Root manager/pidfd|STOP_ARMED and registry；BC/RootIPC|separate STOP service; outside payload slice；existing role; own postmortem needs other observer|
|systemd manager|service death while manager alive；manager child/service status and stop|unit+InvocationID/main PID + boot；RAM until qualified export; journal retention unbound|system TCB outside payload slice; query/process costs nonzero；existing component; added retention/SLA responsibility needs contract|
|Windows host process|Linux role death while host/OS alive；wait WSL client; extra Linux query requires authorized root WSL channel|host PID and source/input bindings; Linux role proof separate；unreserved D: writes|outside Linux payload slice; host budget separate；existing actor; stream/flush/provider duty needs contract|
|post-exit Linux admin|spawned only after active client return and host still works；Root read-only /proc/cgroup originals|source/hash/boot/persisted roles；later raw export and host archive|outside payload slice; alarm30/AS1GiB not total host wall proof；existing later audit cannot be sole safety capture|
|new guardian or independent store|only under separately approved fault-domain contract；null|pre-bound kernel or manager identity；null|placement and total tasks/threads must be explicit；UNDEPLOYED; privileges/lifecycle/resource authority absent|

[OBSERVER_CAPABILITIES.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/OBSERVER_CAPABILITIES.json)

RESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。
