# G2-R52：范围与R51来源绑定

本轮完成最小动态故障验证的纸面准入包。裁决为 **R52_LOCAL_SPECIFICATION_FROZEN / R52_STATIC_ADMISSION_BLOCKED**。工程源码、测试实现和运行资源均保持本轮零变更。

授权原文为 `C:\Users\a1887\.codex\attachments\e2b0b263-1b4c-4801-8fd6-36a6a984b84f\已粘贴的文本.txt`。R51目录27份材料完整读取，包含六份报告、结构化合同、原字节快照、补丁和历史核验记录。来源及实际阅读范围见sources/R51_COMPLETE_READ_AND_BINDING.json。

| 对象 | 完整SHA-256 |
|---|---|
| R51 SOURCE_LOCK | `ea2dfcb343ff0b81bb7fd702e7c706a4e629983ab15a7040afba11dd6fabcb67` |
| 当前Driver | `d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238` |
| R43历史Driver | `28e9ccf96f20a634b274f5350e8044da87b33f0c73905448664a68a3c41c67fd` |
| Runner | `245a35d4786fdf4e43b532d11a70a9db1b9be1d5d81d1f6a3f78e1ecfd96646f` |
| Supervisor | `2bb2c5daeca2b668f756978aa93f1d1cccad909a40c79e3836677a266bbc2777` |
| Python | `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869` |

当前Driver与R51锁及后快照一致。R43 sources/DRIVER_SOURCE.py.txt与R51前快照一致。前后模块AST仅main不同；ERROR存储1061行、primary formatter1063行、诊断挂接1068行和outer formatter1082行按实际源码核对。原formatter/Collector/codec及全部原测试保持。

R51局部静态结论沿用：已知ERROR先登记；formatter失败保持已登记状态；登记失败不虚报确认；成功路径无新字段；两个诊断状态成员分别63/52字节，特定formatter失败RESULTS结构净增61字节。完整outer文本差额、L0、Unicode、来源闭包与容量仍待证明。

Supervisor第25行仍绑定旧Driver；PolicyValidator.validate通过资源证书、runtime来源、Driver读取和child pins等多处使用该值。当前差异登记为SUPERVISOR_DRIVER_PIN_MISMATCH。该门保持原拒绝语义。

本轮历史基线继承R51核验后的2742项，并增加R51的27份交付，合计2769项、52份旧SOURCE_LOCK及5个旧缺失状态。活Driver以已批准R51新哈希作为本轮基线。R52无活源码例外；前后须全部相同。

本轮工具只执行文档、SHA、AST、JSON和整数核查。目标导入、formatter、测试、测试Job/Child、数据库、网络、密钥、采样与ETW均为0；原28项/54变体保持NOT_RUN。原八类额度、2MiB及90/115/120合同维持。

本轮为知情模型辅助成熟工程规格审查，外部和动态验证待取得；原创算法贡献登记0。
