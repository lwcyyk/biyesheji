# systemd真实观察与当前单位

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**PROVED：PID1为systemd255.4-1ubuntu8.18。当前Receiver具体退出状态UNRESOLVED。**

|unit|Load/Active/Sub|InvocationID / PID / Code / Status|cgroup/limit|
|---|---|---|---|
|dclr6batch14-stop.service|not-found/inactive/dead| / 0 / 0 / 0|；TasksMax=18745；LimitAS=infinity；Timeout=1min 30s|
|dclr6batch14.slice|loaded/inactive/dead| / None / None / None|；TasksMax=4；LimitAS=None；Timeout=None|
|dclr6lc01.service|loaded/inactive/dead| / 0 / 0 / 0|；TasksMax=4；LimitAS=1073741824；Timeout=5s|


13个DCL unit files均为static，初始活动单位列表和/proc定向检查均未发现DCL业务。STOP服务本次LoadState=not-found、InvocationID空、MainPID0。其Result=success和ExecMainCode/Status0是缺失单位的默认属性，**无法证明Receiver退出0或取得任何本次Receiver退出事件**。[SYSTEMD_AND_WITNESS_ASSESSMENT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/SYSTEMD_AND_WITNESS_ASSESSMENT.json)

冻结启动argv为Type=exec、直接运行guard external-stop，因此在将来真实创建该单位且保持主进程绑定时，systemd主进程状态可覆盖Receiver。若改成wrapper/子进程结构，应重新证明MainPID对应关系；本轮没有运行此服务验证。

payload slice当前inactive且cgroup目录缺席，仅为当前观察。Root/coordinator/Receiver在该payload slice之外，组空无法提供这些角色的完整退出码或父级waitpid。

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
