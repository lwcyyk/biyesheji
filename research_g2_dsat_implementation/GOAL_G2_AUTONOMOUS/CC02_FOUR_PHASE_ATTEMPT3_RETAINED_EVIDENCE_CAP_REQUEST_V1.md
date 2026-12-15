# V34 第三次尝试的共存证据额度申请

决定项 CC02_ATTEMPT3_RETAINED_EVIDENCE_CAPS_13_620368 待明确决定。已有“追加尝试，直至成功”的工作授权，继续据此完成静态准备。本次决定针对超出既有 11 文件／524288 字节上限的具体新资源范围，并启用其中一次独立四阶段尝试。

第二次已经执行并消耗对应额度。原 Outer 与 Supervisor 均退出 2；原 Worker PID 19596 在 136.1071 毫秒后退出 2。Receiver 尚未识别控制通道对端，ObserverBefore、Writer、Recovery、ObserverAfter 全部为 NOT_RUN。已保存各上层原始流、各自 EOF、真实终态和可确认的局部 R2。

当前缺陷已在本机独立复现。主令牌只以 Query 打开时，IsInRole 抛出 SecurityException 并报告拒绝访问。Query|Duplicate 在同一实际普通主令牌上正常返回真实角色判断。此前只用通用宿主验证固定命令集，对这项前置覆盖不足。V34 的 Worker V19 在原令牌打开中请求两项权利，保留提升、SID、Job、主令牌、映像和引擎门。错误阶段采用已有退出字段。冻结环境与继承环境公开宿主对照均通过，这些证据支持修复选择，第二次正式回证不含原 Worker 内部异常。

| 项目 | 当前批准 | 第三次所需 |
|---|---:|---:|
| R4 最大共存文件 | 11 | 13 |
| R7 最大共存逻辑字节 | 524288 | 620368 |

两次失败的四份原件共 264848 字节，在原位留存。一次活跃尝试连同已发布 Probe 的现有上界为 355520 字节，合计 620368。新尝试使用 after.attempt3.json 和 CC02_FOUR_PHASE_ADMIN_OBSERVER_ACTUAL_V3.bin，未回填已用槽。工作 120 秒、收尾 30 秒、原有的零自动重跑和首次失败保全规则继续适用。R2 调用 928／144、读请求源码上界 2791552／298226；R3 具名容量 392917／393216、48 个句柄；R6 写入 174786／129687；R5 两项各 256 MiB。R4/R7 的增加仅用于同一监测式尝试并保留历史原件。

| 实际构建 | 字节 | SHA-256 |
|---|---:|---|
| CC02_FOUR_PHASE_OUTER_FORMAL_ENTRY_CANDIDATE_V34.dll | 181248 | 389f16840baba490f077e924c4b220f640aa3f7d4aae11547a40be11ccd32d0a |
| CC02_FOUR_PHASE_SUPERVISOR_PRIMARY_ROLE_A3_V1.dll | 124928 | 94f56a1eac761f6c847075d64c78c3236a4443ce3e5b81c879af856cc03fad0d |
| CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V19.exe | 730856 | 223e4e23d698bcc2be9f17e9ad46061d502b9fc8ebf343a5ee9b8b347158a70b |
| CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V19.dll | 38912 | 0c72f060da37186b2c66fb63046ecc0c44dc5591df89668ea1396f7eec4821a4 |
| CC02_FOUR_PHASE_ADMIN_OBSERVER_V10.dll | 26624 | 621bd801d72540b506c82dad6c35239e02db98b8e4580a67ae0fe258b392498d |
| CC02_FOUR_PHASE_ADMIN_OBSERVER_LOADER_V9.ps1 | 2129 | 6066e78fd55c9f7ba9bf46324c6abbb6b2635b396afd9ff06cd7a81e6c7f9606 |
| CC02_SYNTHETIC_SLOT_RUNNER_V40.ps1 | 24459 | a8a5374fdc5eb81491e9c1686299d5bc2006388cdb3100cd33034a5bdcfe24a8 |
| CC02_RUNNER_V33_NATIVE.dll | 54784 | 29961c76618429ec78f5edc89b6cfca06e3d5a6292def3db8cc8e4d9991e1563 |
| CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V17.ps1 | 51005 | 729f2ad7768fb6be744bd634abc97ed9cac71b924bfc0f5e373c196aa189ad42 |

已核 V34 及 Supervisor 对 620368 接纳、620369 拒绝。当前新 Master、独立回证与派发包均缺席。批准后只复查当前身份、来源、活体和新叶状态，以真实决定绑定派发包。该包继续只支持本机固定合成数据。完成以实际四阶段、原进程退出、两路原始流及各自 EOF、资源和回收证据为准。
