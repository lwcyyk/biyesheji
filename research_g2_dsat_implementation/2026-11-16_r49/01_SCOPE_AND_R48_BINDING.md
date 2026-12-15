# G2-R49：范围、版本与证明输入

本轮完成两个异常Producer的源码/格式化语义审定、JSON文法核算和重复输出证明。完整输入域及原L0无损容量尚未证明，结果为 `INPUT_DOMAIN_UNPROVEN / LOSSLESS_CAPACITY_UNPROVEN`，整体 `R49_STATIC_PREFLIGHT_BLOCKED`。

授权原文为 `C:\Users\a1887\.codex\attachments\e509897a-0669-4ec2-b845-fa750de53481\Pasted text.txt`。全部工程源码、测试与fixture保持原字节；没有创建实现文件，没有执行目标模块、格式化器、故障注入或测试。

## 锁与读取

R48全部30份交付完整读入，来源锁SHA为 `23263e8aaaf36fbdf7102c1fd1d29d9cf3b657402705f8ed65fcbc04590a5618`。三份当前工程源码匹配该锁：

| 文件 | SHA-256 |
|---|---|
| Runner | `245a35d4786fdf4e43b532d11a70a9db1b9be1d5d81d1f6a3f78e1ecfd96646f` |
| Driver | `28e9ccf96f20a634b274f5350e8044da87b33f0c73905448664a68a3c41c67fd` |
| Supervisor | `2bb2c5daeca2b668f756978aa93f1d1cccad909a40c79e3836677a266bbc2777` |

详细入口、调用者、handler和异常源见R49_PROOF_INPUT_LOCK.json及sources/PROJECT_EXCEPTION_INVENTORY.json。R37原始表示合同、37组矩阵、R42当前28/54清单和1062B Journal seed继续绑定。

只读核对了9份相关标准库源码：traceback、linecache、JSON encoder/decoder、ctypes、pathlib和importlib两份bootstrap文件，SHA均匹配R48候选清单。本轮工具解释器来自同一固定EXE，版本3.12.14，64位AMD64；工具使用-I -S -B -X utf8。标准库源码语义与未来实际加载cache/frozen/DLL的一致性仍需G4，未用工具进程的模块加载作为目标来源证明。

R48候选380个Python源码文件的行宽重新只读核对：最大271码点、271 UTF8字节、275B JSON字符串（含引号）。该值仅覆盖这些文件的文本行，完整未来frame/loader路径未闭合。

## 可达性的范围

当前来源nlink/.pth冲突和null授权仍使完整运行入口关闭。本稿没有用空执行域作容量成功证明。源码内的可达分支、文档化API失败条件和未来独立准入前提分别标明；纸面路径没有伪装成实际OS日志。

项目自己抛出的常量错误、原生失败、运行时分配/格式化异常和开放依赖边界分别列域。独立调用renderer能够接收的任意异常对象，没有被自动加入冻结项目的合法输入族。

## 历史与执行

继承2643项加R48交付30项，共2673项保护记录，49份既有SOURCE_LOCK、5个旧缺失路径。本轮最终核对见sources/HISTORY_AFTER.json。

源码/测试修改0；目标Job、Child、采样、ETW、28/68测试和异常注入0，资源指标NOT_MEASURED。仅进行普通字符数据的编码/JSON整数核算；没有构造并注入目标异常样本，没有生成实际RESULTS/EARLY_FAILURE日志。

本轮属于当前对话内知情模型辅助静态工程审查，外部核验待取得，原创算法贡献登记0。
