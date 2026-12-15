# G2-R51：范围与R50绑定

本轮已完成Driver.main单文件顺序修复和局部静态审查；目标执行准入继续BLOCKED。只有 `D:\毕业设计\auth-lifecycle\tests\test_dsat_runner_poison_classification.py` 的main行为发生变化。

授权原文：`C:\Users\a1887\.codex\attachments\a17d0564-2ebd-4f61-a9ca-a99d1d50902f\已粘贴的文本.txt`。R50实施申请、八部分合同和全部32份交付完整读取并核验。G2-O01原文要求在可失败日志/诊断格式化之前登记可靠取得的结果。原27项合同裁决及R37原9组状态保持。

| 对象 | SHA-256 |
|---|---|
| R50 SOURCE_LOCK | `55fb54ef119a401aa1ccc511a465d4031f5b246d9a62e41d8abad12c50718f59` |
| Driver修改前 | `28e9ccf96f20a634b274f5350e8044da87b33f0c73905448664a68a3c41c67fd` |
| Driver修改后 | `d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238` |
| Runner只读 | `245a35d4786fdf4e43b532d11a70a9db1b9be1d5d81d1f6a3f78e1ecfd96646f` |
| Supervisor只读 | `2bb2c5daeca2b668f756978aa93f1d1cccad909a40c79e3836677a266bbc2777` |

Driver从59239B变为59734B。修改前后完整快照和补丁分别为sources/DRIVER_BEFORE.py.bytes、sources/DRIVER_AFTER.py.bytes、sources/DRIVER.patch。对应函数/行、SHA和AST差异见R51_CODE_DIFF.json。

## 单路径替换及历史

原活Driver的nlink=2。先在证据目录修改惰性源码快照、核验AST和旧SHA，再用同工作区独占临时文件原子替换批准的leaf路径，避免经旧inode写入其他硬链接内容。安装临时文件已消失，其他别名未枚举或写入。安装后Driver的nlink实测1；源码身份变化仍需未来独立G4决定，没有自动来源接纳。

R50的2710项加32份交付形成2742项保护记录，51份旧SOURCE_LOCK、5个旧缺失路径。预期仅活Driver产生一项授权替换，其他2741项保持；原R43/R50源码快照和旧锁全部保留。最终比较见sources/HISTORY_AFTER.json。

本轮新增工程文件0，main外AST和PoisonClassification28源文本相同。Collector、profile、codec、CLI、28ID/54变体、fixture、Runner及Supervisor保持。没有运行/导入目标、执行--help、格式化器、故障注入、测试、Job/Child、采样或ETW。目标指标NOT_MEASURED，原28项NOT_RUN。

这是成熟工程静态修复；原创算法贡献登记0。独立动态/外部核验待取得。
