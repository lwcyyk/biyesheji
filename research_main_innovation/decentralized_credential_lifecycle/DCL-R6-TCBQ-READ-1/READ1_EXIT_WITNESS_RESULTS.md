# 退出事实、精确状态与持久留存

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**WITNESS_OBSERVATION_ONLY；独立持久退出provider=PROVIDER_NOT_QUALIFIED。** [SYSTEMD_AND_WITNESS_ASSESSMENT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/SYSTEMD_AND_WITNESS_ASSESSMENT.json)

|主体|可取得的事实|持久化/身份限制|
|---|---|---|
|真实父coordinator|Launcher子进程raw waitpid和derived code|真实亲子和文件发布成功；它并非Receiver的自动父级|
|Receiver|目标pidfd退出、root角色/组的范围事实|自身退出后的事实需其他存活主体保存，self-tail不能预先证明|
|systemd|真实service主PID/InvocationID/Code/Status/Result|本次STOP缺席；GC/reset/reboot前需受保护提交|
|Windows host|发行版/WSL客户端及可访问VM管理观察|无法直接推导Receiver原始waitpid；本次日志匹配缺失或权限被拒|
|后层admin|已有原件、/proc范围缺席与当前组空|无法恢复丢失亲子状态；当前存储仍同D:|


host EventLog服务已运行；查询三个WSL/Hyper-V通道模式，前两者未匹配日志，Hyper-V-Compute元数据权限不足。未启用日志、未启动服务、未提权。WSL客户端exit0只说明只读查询进程返回；后续发行版Stopped也无法替代Receiver精确状态。

身份、进程已退出、精确退出状态、单位结果、组空、记录已持久化六轴独立。父waitpid未保存即丢失时，raw status、具体code及预期23/native就绪仍UNKNOWN。新的pidfd/组空可证明其各自的现时事实，不能补造原始状态。

需新增独立Receiver留存责任，指定存活observer、boot/PID/start/InvocationID、提交期限、受保障通道及故障结果。观察通道与主日志同VHDX或同D:时，各层共同风险须明确；本轮没有取得独立故障域的合格收据provider。

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
