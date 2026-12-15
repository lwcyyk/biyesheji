# Root 继承向量与来源转交的同次组件

使用 V219 未发布 Root 的原 `g2_root_pending_capture_v2`、来源接收和批量转交函数，在同一组件中完成实际句柄交接。父组件建立 17 个合成事件及 11 对实际来源元数据／只读节句柄，通过显式继承列表交给子组件；额外 11 个只读源守卫由父组件保留至子进程终态。标准流位置采用合成事件，正式 Root 的标准流绑定仍需独立验证。

| 对照 | 接管与转交 | 回收 |
| --- | --- | --- |
| 正确来源 | 39 个继承句柄全部登记、待登记 0；11 对来源元数据核对通过，22 个副本转交；已登记峰值 61 | 子组件 61 个已登记句柄关闭，父端 39 个启动副本及 11 个源守卫关闭返回均确认 |
| 交换两份来源元数据 | 39 个句柄已登记；路径身份检查以 `PHYSICAL_PATH_SHAPE` 拒绝，转交 0 | 子组件 39 个已登记句柄及父端对应对象均确认关闭 |

两条子组件均由各自原进程柄确认出生和退出，退出码 0，stdout/stderr 分别 EOF。正确样本子组件记录工作 215／收尾 61 次、元数据缓冲请求 13,620 字节，显式来源正文读取 0；父组件准备、完整正文散列、外层采集及系统隐式费用不在该计数内。

这些来源对象的元数据与固定清单匹配，夹具没有在同次完整散列 11 份正文，也没有认证发行者或正式计划。源守卫的同句柄末态和全部异常路径未由本组件证明；夹具启动器发生异常且子进程尚未终态时的保管也未作为正式证据。Root 正式路径中的 `ROOT_PENDING_INTEGRATION_QUALIFICATION_PENDING` 和 `FORMAL_PROVIDER_S_FORWARDING_PENDING` 仍保持，组件结果没有开启这些门。

正式 Native 启动 0 次、剩余 1 次；完整来源、2 MiB／32 MiB 和 R1–R8 联合资格仍待证。

- [正确与错配回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PENDING_PROVIDER_HANDOFF_COMPONENT_V1/terminal.json)。
- [子组件源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PENDING_PROVIDER_HANDOFF_COMPONENT_V1/receiver.c)，SHA-256 `0e7329baaca766d232ada87da3e4d260ec8a6a6dece405b5694bfd93e9d1128d`。
- [父组件源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PENDING_PROVIDER_HANDOFF_COMPONENT_V1/holder.py)。
