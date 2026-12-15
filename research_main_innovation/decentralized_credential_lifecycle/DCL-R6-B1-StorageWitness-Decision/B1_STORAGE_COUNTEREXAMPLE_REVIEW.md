# 最小存储反例复核与物理义务

## Material Passport

DCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。

**COUNTEREXAMPLE。** 现有ENOSPC反例仍成立于明确的条件存储输入。本轮原生执行0，该轨迹针对“配额耗尽后必要停止信息必可保存”的候选承诺。[B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION.json)

选取E域初始C09：第256条PENDING及cursor完成状态已同步，STOP/CLOSED均缺席，H已退出，Receiver仍能运行。假设此时backend尚有1个可供该Root发布者分配的inode；另一个允许的共享卷写入者创建文件后，可用inode变为0。该模型输入无需介质损坏，尚未被认定为实际WSL挂载的观测事实。

首条额外分配链为guard808→M.abort328→request_stop546→atomic140–143→RootIPC105–106。目标是`/var/lib/dcl-r6/batch14/out/STOP_REQUEST.json`；发布前先创建`/var/lib/dcl-r6/batch14/inputs/root_private/.publish.<ReceiverPID>.<32hex>`。新inode及private目录项在open(O_CREAT|O_EXCL)时首先需要容量，因此这个输入可在数据write之前返回ENOSPC。[src/root_ipc.py:105](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/root_ipc.py:105) [src/manager_recovery.py:326](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/manager_recovery.py:326)

本轨迹已有目录；这次首次发布无需创建目录。若inode尚可创建，后续数据块、文件metadata、rename目的目录项、journal/COW及两个目录同步仍各需backend保障。BC.Store后续还可能创建boot目录、mr_close.lock、exclusive first文件和新的.bc暂存对象。首错文件有独立创建方式，不能把所有关闭文件都称为staging。

当前发布器对既有目标也先创建新临时inode，未执行原文件的就地覆盖。visits.bin、intent、身份/锁文件和sealed memfd各有原职责：预算证据保持原字节；memfd只承担活进程能力绑定。它们未提供可挪用的物理关闭池。Root目录权限保护路径访问；同卷其他日志、普通写者和宿主存储压力仍可影响未保护容量。

**B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION：** 在首个普通观察前，受信provider应为所有必需载体与实际发布操作绑定可用data/inode/目录/journal/COW/临时峰值底线，排除已批准普通写入和其他共享消费者对底线的侵占，并绑定存活观察者把真实退出事实提交到受保障通道。逻辑额度只约束使用次数，其数值增加无法排除本物理轨迹。

失败后M.abort的进程内HALTED可保持，停止/kill与角色回收仍可尝试。共享STOP、实际各角色退出、精确退出状态、持久原件和native/admin完成分别依证据裁决；后层归档无法补造丢失的父级状态。[INDEPENDENT_EXIT_WITNESS_MATRIX.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/INDEPENDENT_EXIT_WITNESS_MATRIX.json)

RESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。
