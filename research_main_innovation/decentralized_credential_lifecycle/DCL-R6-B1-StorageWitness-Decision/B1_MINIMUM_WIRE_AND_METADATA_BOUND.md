# 最小wire、暂存与物理metadata边界

## Material Passport

DCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。

**PARTIAL。** 当前字节推导为条件上界，物理总量继续null。[MINIMUM_WIRE_AND_METADATA_ALGEBRA.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/MINIMUM_WIRE_AND_METADATA_ALGEBRA.json)

\[B_{reserve}=B_{mandatory}+B_{staging}+B_{metadata}+B_{witness}.\]

四项均采用所选provider实际分配字节。对每个域d，数据项先按真实分配单位a_d计算`Σ ceil(encoded_size/a_d)×a_d`；inode、目录/rename、FS journal、COW、barrier及backend临时成本归metadata。独立witness的自身暂存和metadata统一归B_witness，主关闭区不重复记账。

在前缀t，U(t)为当前必需稳定inode/generation，F(t)为尚未发布或失败遗留的暂存inode/generation。两个集合互斥，rename时对象由F移入U；每个真实物理对象一次计量。下面稳定/暂存类极值的相加是保守包络，各极大值可以互斥；它没有声称全部路径会同时存在。临时创建尝试上界同时覆盖未完成暂存，不能只按最终文件数留空间。

\[D_{stable,E}\le44708+78T+8B+8E+8\Sigma V_j.\]
\[D_{staging,E}\le23275+66T+6B+8E+8\Sigma V_j.\]
\[D_{union,E}\le67983+144T+14B+16E+16\Sigma V_j.\]

以上是编码数据；stable核心最多23路径、暂存创建最多47尝试，路径类并集粗界70。累计生成量另为179815+138T+18B+8E+8ΣV，至多59生产尝试；它对应写入工作量。E域前提为新鲜初始C09、Sender已退出、无VERIFIED/恢复、有限actor无重启、拟异常吸收及H=0。完整冻结域212尝试/54稳定路径及H52/A16/S23/Q7/W2继续保留原域；其他B1失败不能仅用E域准入。

健康串行Receiver示例可进一步给出9稳定路径：STOP/CLOSED/stop_event各≤183，first≤941，delegate≤260，final state≤1119，attempt两行各≤1120，两个stop_result各≤1155+ΣV。求和为**7419+2ΣV编码字节**。其前提是first归Receiver、attempt原来为空、两次primary cleanup成功、父进程未插写。14次数据发布的累计量为9272+2ΣV，31次helper fsync。该健康例未覆盖ENOSPC/EIO。

正常VERIFIED/RESUMED分支另有4载体，稳定7098+3ΣV、6发布累计11189+4ΣV。同一声明初始事件中normal与E互斥；采用共享池max方式还须证明生命周期、保留和回收顺序，后续恢复或其他故障也可能扩大保护集合。

T为异常类名JSON token；B为三份原预算hash/size或UNKNOWN/type映射；E来自close-marker/锁发布try的repr；ΣV为12个kernel文本token。R是带引号reason token，R_budget归更宽冻结域。当前B≤69+3max(106,29+T)，健康B≤387；ABORTING237、delegate260、waitpid1223/565及marker144+R沿用其原codec/ABI条件。

main345148是待批主流，既有身份/cursor/budget/native原件是P_existing保护占用。266752=122112 journal增长+142592 intent累计替换+2048 counter覆盖写；512行及122112已包含其中。intent最终≤279、counter原件24字节，累计写量无法充当额外可用磁盘容量；Root健康2304 fsync仅覆盖256次预付事务。

B_mandatory、B_staging、B_metadata、B_witness和B_reserve均保持null。最小缺口是T/E/V完整wire profile、witness/index有界schema与次数、真实allocation/inode/目录/journal/COW参数及不可侵占凭据。延迟分配、文件长度、物理分配和持久化分别核验；预分配一个旧文件的范围无法自动覆盖新发布inode。[PRIMARY_REFERENCE_NOTES.md](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-B1-StorageWitness-Decision/evidence/PRIMARY_REFERENCE_NOTES.md)

RESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。
