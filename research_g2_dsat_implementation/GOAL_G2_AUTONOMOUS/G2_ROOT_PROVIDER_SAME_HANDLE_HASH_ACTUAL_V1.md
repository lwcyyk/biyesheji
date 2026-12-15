# 来源原柄散列与 Root 接管同次对照

父组件对固定清单的 11 份来源各打开一个只读原柄，在该柄上核对 File ID／长度、完整 SHA-256 和 EOF；由该原柄创建只读节，并将窄权限元数据柄和节柄随 39 句柄向量实际继承给 V219 Root 接收组件。父组件保留 11 个原柄至子组件终态，再在同一柄上复核 File ID、长度、链接数和删除状态。

11 份正文摘要均与固定清单一致，11 个原柄前后身份均一致；子组件登记 39 个继承句柄、接收 11 对来源并转交 22 个副本，已登记峰值 61，最终 61 个已登记句柄关闭。父组件的 39 个启动副本、11 个源守卫及原子进程柄均确认关闭。父组件和子组件分别由原柄确认退出 0，stdout/stderr 各自 EOF。

父组件实际返回正文 **12,266,320 字节**；正文及 11 次 EOF 请求合计 **12,266,331 字节、111 次 ReadFile**。同柄前后 File ID 与标准信息共 44 次元数据查询。子组件记录来源正文请求 0、元数据缓冲请求 13,620 字节、工作 215／收尾 61 次。父组件的运行时加载、其它准备、外层采集和系统隐式 I/O 未计入这些小计，不能据此宣布正式 32 MiB 总账通过。

该组件使用普通账户和合成标准流，并未认证正式发行者、正式计划或真实 Root／S／P 执行；11 份源守卫的同柄摘要与子组件的清单元数据相互对应，但加载映像字节、预存可写映射和全部异常路径仍须独立核验。启动后子组件终态不明时，父组件会保留已持有的原柄及守卫并记录 UNKNOWN；这一异常保管路径尚未实际触发验证。此前来源交换的拒绝回证继续引用 V220。

正式 Native 启动 0 次、剩余 1 次。完整 G4、2 MiB／32 MiB、R1–R8 及正式发行者资格仍待证。

- [父组件的 11 项原柄记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_SAME_HANDLE_HASH_COMPONENT_V1/holder.terminal.json)。
- [外层原进程及双 EOF 回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_SAME_HANDLE_HASH_COMPONENT_V1/outer.terminal.json)。
- [父组件源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_SAME_HANDLE_HASH_COMPONENT_V1/holder.py)，SHA-256 `68bdcd1645799acd548741be22e6602627eabb2f334e939b72de8b8c3bab09ce`。
