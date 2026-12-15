# V180：Root30 父来源操作报告组件

在独立工作区复制 Root30，加入六个候选来源操作的名称及汇总枚举；正式 Root30 和原有源码保持原字节。诊断副本保留原有正式派发门，未接入父来源助手或发布保护副本。

以 Root25 既有报告夹具为基础，使用 Root30 的诊断报告编码器编译并运行：MSVC 严格编译退出 0，报告夹具退出 0，stdout 已保存、stderr 为空。夹具核对六个名称各有独立汇总行；`ParentQuery` 的 48 字节元数据请求与 `ParentBackingCheck` 的零值 NTSTATUS 均按当前编码保留。零值仍会进入“非成功形状”记录，消费端须结合 API 语义解释。

| 夹具条件 | 结果 |
| --- | ---: |
| 旧晚期形状、704 行，生产者读回，实际序列化样本 | 104,246 字节 |
| 同一夹具的通用共享桶条件上界 | 107,751 字节 |
| 旧预留 | 107,520 字节 |
| 通用条件上界证明缺口 | 231 字节 |

此处六个短名称的固定行共 376 字节，故通用上界比旧 107,135 增加 616 字节。V179 的 107,519 字节属于增加单次调用及每类查询上界后的收紧条件推导；它与本夹具的通用上界使用不同条件。

另外编译运行了合成报告压力夹具：在 704 条构造记录中放入 264 条父来源操作形状，其中包含 258 次、共 12,384 字节的 `ParentQuery`，并以最大错误码和时间字段构造输出；生产者读回及外层读回样本分别为 94,835 和 94,833 字节。两例退出 0，x64 `MEMORY_BASIC_INFORMATION` 的 48 字节宽度通过编译期断言。这两例验证具体编码输入，并不枚举所有可达失败路径，也不单独证明 V179 的通用上界。

当前正式链路仍有独立门：Entry24 的 `ENTRY_PROVIDER_ISSUER_PENDING`、Root30 的 `FORMAL_PROVIDER_S_FORWARDING_PENDING` 和 S34 的 `FORMAL_PROVIDER_ISSUER_AND_BUDGET_PENDING`。现有组件通过仅支持进一步工程接线；同一尝试的发行权源、句柄连续保管、真实受保护 ACL、完整调用和内存费用仍须核验。正式 Native 启动 0 次、剩余 1 次，G2 继续 active。

## 证据

- [诊断报告源码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PARENT_REPORT_FIXTURE_BUILD_V1/root_report_diagnostic.c)，SHA-256 `785a5e991493761e08023c0fdcd10f3ab6d4835741f4c2df90949f096cac00fc`。
- [报告夹具与结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PARENT_REPORT_FIXTURE_BUILD_V1/result.json)，SHA-256 `9505e37cd36675b6885293d6d243fd9a4bcdf803fb98619ba7b6328ae4c3a5e7`。
- [压力夹具与结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PARENT_REPORT_FIXTURE_BUILD_V1/stress.build.json)，SHA-256 `5b8d6da4ec2573a2b4cf456947c40e38597bac4722d315686a2ebc8445c65c6a`。
