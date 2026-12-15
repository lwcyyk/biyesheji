# 通用原生创建器迁移的审议对象与前置边界

当前操作总授权继续有效。本文件澄清研究指令的适用范围；它没有生成新的用户APPROVE事件。原生创建器源码、二进制及实际SHA均待定，实现代码0。

## 已有证据

当前Desktop CLR宿主的Automation NGen提供体为34720768字节，单文件超过33554432。逐次完整ReadFile核证路线受该条件排除，正式实际来源超额UNKNOWN。当前签名缓存查询对该文件返回1168；旧CoreCLR证明对应其它物理路径，无法直接承接当前Desktop CLR。

原先的《通用原生Win32外层基线接入》已将通用Win32独立观察器列为工程基线，研究新机制和分离主张均0。Root19实际来源检查使用9个原生映像，文件长度合计12038904；这一事实可作为工程参考，未来创建器的实际提供者集合和费用仍需独立核验。

来源：

- G2_NATIVE_OUTER_BASELINE_SCOPE_V1.md
- G2_OUTER_PROVIDER_ROUTE_COST_ACTUAL_V1.json
- G2_OUTER_CACHED_SIGNING_METADATA_ACTUAL_V2.json
- G2_NATIVE_CREATOR_REUSE_COVERAGE_ACTUAL_V2.json

## 已核复用覆盖

当前Authority7具有39项DllImport声明、38个不同入口，库仅kernel32.dll与advapi32.dll。38项声明可在S22／Root19找到直接调用；GetCurrentProcessId可采用已存在的GetProcessId(Self)等价表达式。初次审计仅查S22而遗漏Root19，原断言停点保留；修订审计覆盖两个既有源文件。

从现有源码提取的公开字段：Call 6、Slot 4、Lease 10、Binding 4、Admission 16、Result 76。后续工程必须保留完整身份、原始创建输出、逐API结果、来源租约、消费状态、原始流、前缀／最终后缀、终态及UNKNOWN保管义务。

复用责任包括：

- ValidateAdmission／FreezeAdmission：准确冻结准入及三份最终文档。
- VerifyHost／MakeY／MakeRoot：实际主令牌、Job提交回读、挂起出生、原创建输出、query-only交接及恢复前WS核验。
- AddLease／PreloadSources／RecheckPreload：创建前持有至终态后复核。
- PollRoot／AccountY／FinishRaw／SealRecord：原句柄、Job活跃数、两路原字节／EOF、按真实结果关闭和保留。
- 既有C侧file_identity、hash_handle、publish、sink_finalize、create_child、wait_terminal、cleanup_subject等通用实现。

## 编码前仍需冻结的接口

1. 明确从最早新增动作起的信任与计费边界，保留加载器、触发器和收集器责任。
2. 绑定创建器实际PID、十进制创建FILETIME、映像、主令牌及初始Job／内存保护；现有固定14132的宿主合同需要准确沿用或明确后继绑定。
3. 维持Root恢复前原生Job归属、来源持有和硬WS证据。早期自建Y基线无法单独替代当前挂起出生回证。
4. 将任何新增辅助进程／Job纳入R3／R5／R8及联合费用，保留原P／H／L／W与R／O／I场景。
5. 保留2MiB证据、32MiB来源、完整Hex和原证据字段。实际编译及提供体范围确定后再冻结最终费用。
6. 完整资格与唯一额度核验成立后才允许正式派发；当前仍关闭。

候选最小目标为一份通用原生创建器源码与对应构建配方，消费者只做必要后继绑定。目标文件、源码长度、SHA和原生新角色参数在未实现时保持待定，禁止填造实际值。

## 待澄清的指令范围

本会话AGENTS.md指令原文：

> 任何候选机制，在给出“可证伪的分离声明”之前，禁止编写任何实现代码。分离声明 = 一个具体的输入族 + 一个度量指标 + 当前最强通用方法 + 预测的差距。只有先构造出（哪怕一个）通用方法必须付更高代价的输入实例，才允许进入实现阶段。

需要区分其对“保持既有协议和安全义务的通用C／Win32语言迁移”的适用性。当前证据给出指定托管入口的来源费用限制；它尚未给出相对最强通用方法的科学分离。通用Win32本身属于已知通用方法，运行时替换不能登记为研究创新。

已在聊天提出唯一范围问题：分离前置针对新研究机制，还是也覆盖此类通用语言迁移。研究者真实答复到达前，创建器迁移保持设计／复用核验状态。现有读取、核算和证据完整性工作继续在授权内推进。
