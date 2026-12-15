# 独立退出见证能力与留存资格

## Material Passport

DCL-R6-TCB-Qualification；TCBQ/review-1；2026-11-16，Asia/Shanghai。ANALYZED＋READ_ONLY_HOST_OBSERVED。新增证据来自8条完整只读采集命令、注册KEY_READ和宿主卷API，另保存1次引导查询观察。本轮Linux exec/发行版启动/DCL业务/故障注入/F1/F4执行均为0。

**观察能力可条件复用，持久见证provider尚未资格化。** 当前Linux未启动，系统单位和Receiver的实际运行属性本轮未读取。[WITNESS_QUALIFICATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCB-Qualification/evidence/WITNESS_QUALIFICATION.json)

|必需事实|观察提供者 / 原始接口|输入与绑定|保存与缺失边界|
|---|---|---|---|
|Receiver身份|existing Root/manager；STOP_ARMED tuple and prebound unit generation|original identity+boot/PID/start/InvocationID|persistent_provider=null；possible until protected commit；缺失=UNKNOWN|
|Receiver实际退出|surviving coordinator/manager；pidfd readiness or systemd main-exit event|kernel/manager fact, not self-tail prediction|persistent_provider=null；possible until protected commit；缺失=UNKNOWN|
|Receiver退出状态|systemd/reaper only where actually sourced；unit ExecMainCode/Status or legitimate parent wait status|exact instance-bound raw result|persistent_provider=null；possible until protected commit；缺失=UNKNOWN|
|受控子树组空|existing Root/kernel/manager；cgroup.events populated and group generation|payload scope only; not all Root roles|persistent_provider=null；possible until protected commit；缺失=UNKNOWN|
|systemd单位最终状态|existing manager；Id/InvocationID/ExecMainPID/Code/Status/Result/time|read before GC/reset/reboot and persist|persistent_provider=null；possible until protected commit；缺失=UNKNOWN|
|Root失效后的停止结果|surviving Receiver/manager；manager stop + pidfd/cgroup observations|actual actions and outcomes retained|persistent_provider=null；possible until protected commit；缺失=UNKNOWN|


Receiver身份在故障前应绑定boot/PID/starttime以及STOP unit的InvocationID/main identity。其实际退出由存活pidfd持有者或manager观察；精确Code/Status只能由有权取得该状态的真实来源提供。观察者与被观察进程失效分离，另需保证观察结果在GC、reset、重启或外层故障前提交到受保护存储。

当前coordinator的真实waitpid只覆盖其Launcher子进程；Receiver属于STOP服务。payload cgroup清空只覆盖相应子树，Root/coordinator与Receiver在该slice之外。原terminal reader仍要求其原waitpid文件和身份一致，外部pidfd或单位终态无法自动替代这一原件。[guard.py:1225](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:1225) [terminal_evidence.py:129](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/terminal_evidence.py:129)

Windows host可等待WSL客户端；当前host_control与VHD同D:分区，既无精确Receiver waitpid来源，也无独立容量保证。发行版Stopped是当前宿主管理状态，保持与历史Receiver具体退出状态的区别。host端后层归档可以引用已保留事实；丢失的亲子状态无法在事后补造。

最终TCB需指名一个可存活、获调度且有权限的观察/保留路径直到提交完成。若这个信任前提失效，进程退出、精确状态、组空、记录持久化、native和admin分别保留UNKNOWN。当前不增加观察者链、daemon或权限。

RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
