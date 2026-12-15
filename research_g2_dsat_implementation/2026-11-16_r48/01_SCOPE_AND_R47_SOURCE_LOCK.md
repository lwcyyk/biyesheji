# G2-R48：范围与R47最终版本绑定

本轮完成只读来源取证、候选目录冻结、Producer核读及容量推导。完整容量证书未闭合，裁决为 `R48_STATIC_PREFLIGHT_BLOCKED`。新增材料全部位于本目录；Runner、Driver、Supervisor及历史交付保持原字节。

正式授权：`C:\Users\a1887\.codex\attachments\b6a5e5c0-1ef1-4b15-ac87-e13bb78242a2\Pasted text.txt`。R48仅批准静态来源和容量研究，八类资源批准值保持null，动态执行授权为false。

## 版本和完整读取

R47目录27份文件完整读入并核对其来源锁；R35—R39根目录中的L0、异常、表示批准及容量材料按原字节/JSON读取复用，共110项历史阅读定位。详细记录为sources/INPUT_READ_AND_SOURCE_BINDING.json。

| 对象 | SHA-256 |
|---|---|
| R41 Runner | `245a35d4786fdf4e43b532d11a70a9db1b9be1d5d81d1f6a3f78e1ecfd96646f` |
| R43 Driver | `28e9ccf96f20a634b274f5350e8044da87b33f0c73905448664a68a3c41c67fd` |
| R47 Supervisor | `2bb2c5daeca2b668f756978aa93f1d1cccad909a40c79e3836677a266bbc2777` |
| R47 SOURCE_LOCK | `89451c74de8008dced855cce55bea0f1c7c0c5ef4d774333c4267506b6c62961` |

三个工程文件均做全文/AST静态核读，没有导入、compile执行、测试或资源采样。原28项ID、54个变体和所有原测试断言保留。R39的68项完整L0状态仍未证明；本轮按当前28/54实际代码重新推导，未把68回调数套用于当前运行。

## 历史保护

R47授权的活Supervisor替换已记录于新基线，旧953d…版本的快照和来源锁保持。继承2616项加R47的27份交付，共2643项字节保护记录、48份历史SOURCE_LOCK及5个既有缺失路径。最终核对记录位于sources/HISTORY_AFTER.json。

本轮 `SOURCE_MODIFICATIONS=SUPERVISOR_MODIFICATIONS=DRIVER_MODIFICATIONS=0`；新可执行Python文件0。目标Job、Child、采样、ETW、测试均0。所有目标运行资源指标NOT_MEASURED，28项NOT_RUN。

标准库只读工具用于stat/lstat/resolve、SHA、PE文件字节解析、AST和整数/JSON文法算式。工具自身的静态取证文件读取与报告写入没有计入未来Supervisor运行成本。PE读取没有加载DLL；未调用ctypes或Windows资源API，没有接触数据库、密钥或真实认证服务。

候选来源文件清单代表本次磁盘快照，G4实际加载来源、签名/安装者、文件系统竞态和未来再次核验继续独立。本轮属于当前对话内知情模型辅助静态工程研究，外部核验待取得；原创算法贡献登记0。
