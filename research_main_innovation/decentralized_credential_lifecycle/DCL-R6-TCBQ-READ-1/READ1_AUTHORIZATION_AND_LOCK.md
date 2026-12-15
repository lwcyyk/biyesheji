# 专项授权、启动门与单会话锁

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**PROVED：已按专项授权启动正确Ubuntu-24.04一次，查询完整结束。** 启动前身份注册GUID/版本/路径与上轮一致，当前镜像的启动配置通过定向只读预检。[AUTHORIZATION_SCOPE.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/AUTHORIZATION_SCOPE.json) [STARTUP_GATE.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/STARTUP_GATE.json)

最初PATH工具探测不足，后续完整清单发现现有7-Zip25.01。该工具直接只读解析VHDX/Ext，不附加、不挂载、不安装。首轮大目录输出触及2MiB上限，原始前缀及exit1保留；后续完整定向查询用于配置结论。

当前wsl.conf为systemd=true/default=root，无boot.command。vendor默认target链接为graphical.target；190项启动范围目录记录中没有DCL wants/requires链接；当前单位定义的Wants/Requires/BindsTo/OnFailure/OnSuccess未指向DCL。遗留dclr6lc01.service为static、无Install、Restart=no；所读cron/SysV/cloud hooks未引用DCL入口。这一结论限定为当前镜像及受信标准OS启动机制，未声称对任意恶意OS的完整性证明。

10项动态加载器/libc/libm/Python与loader配置原件离线及客体摘要一致；42份客体DCL源码与冻结manifest一致。单次启动claim在调用前独占写入，禁止重试。真实命令为WSL指定Ubuntu-24.04/root并从stdin运行-B只读查询，未使用DCL启动入口。[SINGLE_START_CLAIM.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/SINGLE_START_CLAIM.json) [OFFLINE_RUNTIME_HASH_CHECK.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/OFFLINE_RUNTIME_HASH_CHECK.json)

同一boot内共21条Linux命令，无早停、无DCL自动服务/进程。收尾后宿主列表显示Stopped；本轮未执行shutdown、terminate distro或重启。该状态仅为查询后观察，具体自动终止机制未测量。[GUEST_SESSION_EXIT.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/GUEST_SESSION_EXIT.json) [POST_HOST_OBSERVATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/POST_HOST_OBSERVATION.json)

完整命令argv、身份、UTC/纳秒时间、boot_id、原始流/长度/退出码/SHA均在清单及raw载体中；宿主记录boot_id为不可适用，客体均为同一UUID。[READONLY_COMMAND_MANIFEST.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/READONLY_COMMAND_MANIFEST.json)

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
