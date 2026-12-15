# R62 Witness 的独占创建与 Windows 共享边界

在固定 CPython 3.12.14 来源和现机 UCRT 文件上，静态核对得到 `Evidence.open(..., "xb", buffering=0)` 的具名 Win32 参数为 **`GENERIC_WRITE`、`FILE_SHARE_READ | FILE_SHARE_WRITE`、`CREATE_NEW`**。因此，独占创建只约束名称在首次创建时不存在。只要对象的实际安全描述符允许，原写者存续时，另一个能满足共享兼容性的主体仍可能另开写柄。这个结果排除把 `xb` 本身当作 Witness 内容的排他保护。没有正式 P 或访问尝试运行。 [冻结入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:413) · [上一轮原物连续性要求](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_INCEPTION_AND_POSTEXIT_READ_FENCE.md)

## 源码、导入和本机实际二进制

- **Python 层。** 实际固定库中的 `pathlib.Path.open` 转交 `io.open`。CPython 3.12.14 上游的二进制无缓冲打开使用 `FileIO`，默认无自定 opener 时走 Windows `_wopen`。模式 `x` 产生 `O_CREAT | O_EXCL`，无加号的写模式再带 `O_WRONLY`；Windows 分支设置 `O_BINARY` 和 `O_NOINHERIT`。这五项按现有 SDK 常量得到 **0x8581**。实际冻结代码没有向这个调用传入自定 opener。 [CPython 3.12.14 FileIO 源](https://github.com/python/cpython/blob/v3.12.14/Modules/_io/fileio.c#L273) · [CPython 3.12.14 I/O 模块](https://github.com/python/cpython/blob/v3.12.14/Modules/_io/_iomodule.c) · [微软 CRT 创建和打开方式](https://learn.microsoft.com/en-us/cpp/c-runtime-library/reference/open-wopen)
- **导入证据。** 本机固定 `python312.dll` 的 SHA-256 为 `2282a411081ddcb1a0ccac97b9bf9cdc1ab2b0d2976a7aeb5b3985096be92597`，PE 导入 `api-ms-win-crt-stdio-l1-1-0.dll!_wopen`。具名的 `C:\Windows\System32\ucrtbase.dll`，版本 `10.0.26100.9711`，SHA-256 `dedb7611e1abc1ff3852dcac3d4c93a048d729e25b061973b9969f22698f14ca`。该字节摘要也出现在此前普通环境的来源观察。正式 P 启动时的实际加载仍须在运行窗口独立核验。 [已有正常普通运行的来源记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_ORDINARY_READALL_MODEL_AND_REPLAY.json)
- **本机静态参数映射。** 在上述 UCRT 字节上，`_wopen` 导出 RVA 为 `0x80860`，其内部路径将固定共享参数设为 `0x40`。已在现有 Windows SDK 的 `corecrt_share.h` 核对该值为 `_SH_DENYNO`。UCRT 的共享参数转换对它产生位掩码 **3**，即读和写共享。没有临时删除标志时，该路径不会追加共享删除位。访问模式的非追加只写转换给 `0x40000000`，创建的 `O_CREAT | O_EXCL` 组合转换为 **1**。通过参数传递和 IAT 独立核对，RVA `0x1f316` 调用的是 `api-ms-win-core-file-l1-1-0.dll!CreateFileW`。这与官方各项常量、访问和共享定义一致。冻结 FILES 的八个输出均经同一打开函数创建，结论同时约束这八个原始文件的创建和共享方式。 [微软共享常量](https://learn.microsoft.com/en-us/cpp/c-runtime-library/sharing-constants) · [微软 CreateFileW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew)

上述检查仅使用 `dumpbin`、`objdump`、只读 PE 进口表解析及本机 SDK 头文件。可用 ImageBase `0x180000000` 与相应 RVA 对照。关键字节范围为 `0x808ad` 的共享参数赋值、`0x1f8a8` 的共享转换、`0x1f7dd` 的写访问加值、`0x1f865` 的新建处理和 `0x1f316` 的导入调用。没有通过执行 `_wopen`、`CreateFileW` 或新建合成文件取得结论。完整的物理来源仍以正式运行实际绑定为准。

## 能成立的保全与仍需排除的写能力

| 具名情况 | 由已核规则可推出的边界 |
|---|---|
| 事先有人持有同名 Witness，P 按原 `xb` 创建 | `CREATE_NEW` 排除使用这个已存在名称继续原创建，符合原一次性拒绝。 |
| 活的 P 写柄已允许读写共享。外层只读开柄，同时不共享写 | 与活的原写访问不兼容，因此不能用这一新开柄在正常写入还活着时取得所需的强保护。在旧读写对象对照上同类冲突实际返回 32。 |
| 活的 P 写柄仍然存在，另一角色请求相容的普通就地写入 | 读写共享条件本身不构成拒绝。需要由确切 DACL、进程信任和现存各柄限制额外正文修改能力。没有继承原句柄也不能替代这项访问检查。 |
| 唯一正式写能力已结束，受保护原件重新以只共享读打开 | 如果真实原物、ACL、实际返回和无可写映射均已证，可以承担后续不接受冲突写柄的回读。关闭前的已有改写及历史未知仍依各自证据处理。 |

共享掩码在各自开柄存续时有效。活的 P 柄未声明分享删除，不能据此推断关闭后原名称仍受同一保护。另一个主体是否可以修改、替换或改变 ACL，由真实有效令牌、其已持有权限、路径祖先、对象所有者与可写映射分别核验。此轮没有在现行研究根下试开、写入或删除对象。 [微软实际兼容性规则](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) · [旧相容与阻断对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FINALIZER_READ_ALIAS_SHARE_CONTINUITY.json)

若 P 与子角色在同一受控文件上以同等有效令牌请求同样的**新**写能力，静态 DACL 无法按角色标签予以分别授权。已有 P 唯一写稿柄属于另一项能力。可以审议在子角色产生前封闭后续写打开，同时按现有权利只保留 P 的已验原柄。此路还须独立排除新开、所有者改权、可写映射和从 P 取得写别名，核实际 ACL 切换顺序及其失败保全。没有证据证明原 `CreateProcessW` 继承边会自行完成这些隔离。另一标准路线是审定能明确控制分享和已授权持有者的独立创建接口。两者均须与最初独占建名、关闭、同步和前缀保真的原合同相容。 [原冻结子角色创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [既有具名令牌边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WRITE_RESTRICTED_PATH_ADMISSION.md)

`R62_WITNESS_EXCLUSIVE_CREATION_NOT_A_WRITE_SHARE_FENCE_STATICALLY_VERIFIED`。这项证明将本机静态共享模式明确定为 3，原创建方式无自带的正文防改写保证。下一项归于实际授权的根和写能力，审定首次建物至外层回读之间由谁持续防住新写柄、改权限和替换。历史和工程源码未编辑，正式目标和原件未操作。 [现有实际审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
