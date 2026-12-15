# R56 直接加载探针的映像后备对象对照

隔离 ABI 后继增加只读文件节、视图映射／解除和 `NtAreMappedFilesTheSame` 的标准调用。初次对两个普通数据视图的断言失败，[错误及记录](R56_ABI_IMAGE_BACKING_COMPONENT_V1/initial_failure_actual.json)保留，精确原生状态未记录，也未重跑该场景。另一个独立的[自身映像—文件视图对照](R56_ABI_IMAGE_BACKING_COMPONENT_V2/actual.json)返回同物状态 0，错配返回 `0xc00000d4`；两视图、两节及源文件描述符均报告关闭。

在[三角色加载探针](R56_DIRECT_LOADER_MAPPING_COMPONENT_V1/actual.json)中，一个普通账户保管进程打开并同柄散列 17 个具名来源，持有文件柄和只读节直到 ROOT、H、L 三个非正式子进程终态。每个子进程均用继承的窄权节验证其实际加载的 17 个映像：51 项同物比较全部返回 0；三个错配对照均返回 `0xc00000d4`。各节访问掩码为 `0x4`，继承标志清除，映射视图解除，节柄关闭；三个原进程退出 0，stdout/stderr 经 `communicate` 完成，保管方跟踪柄结束为 0。样本进程未加载 ctypes。

17 个来源中，12 个为系统文件，4 个为已发布运行时文件，均核对了历史 File ID、摘要、所有者、保护位及普通令牌权限。第 17 个是普通可写研究目录中的候选 ABI；它在本次保管窗口内完成同物对照，正式受保护来源资格仍为 UNKNOWN。现有证据也未排除保管前已存在的可写映射，未覆盖 W 的独立工作或正式加载前整条来源链。

保管方 SDK 账为 790 次调用、`21571293` 字节读取请求，峰值 52 个跟踪柄；另有 3 个真实非正式子进程。将子进程来源请求、映像查询缓冲、节查询缓冲和 stdin 高层读取上限加入后，[局部请求账](R56_DIRECT_LOADER_MAPPING_COMPONENT_V1/price_actual.json)为 `22379597` 字节，距 32 MiB 余 `11174835` 字节。该账未覆盖父子进程初始化、缓冲管道实际原生请求、stdout/stderr、其他来源、W 和失败收尾，完整预算仍为 UNKNOWN。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [ABI 后继源码](R56_ABI_IMAGE_BACKING_COMPONENT_V1/g2_platform_abi.c) | 43240 | `f9bf86b6fab5b3e2e04f1f2cb67731655349bdca5583223d5ea52c5f5ce06028` |
| [ABI 后继二进制](R56_ABI_IMAGE_BACKING_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd) | 34304 | `515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb` |
| [加载探针](R56_DIRECT_LOADER_MAPPING_COMPONENT_V1/child_loader.py) | 10843 | `4eccdcb304c972b677ecf7103147e41d3721ba59e45b80919f2b1c78c895277a` |
| [三角色原始回证](R56_DIRECT_LOADER_MAPPING_COMPONENT_V1/actual.json) | 82023 | `01393d9b599b1ab7263bf97555621d58eb1121965c5ab45f6da97232e18e990b` |

该工作复用标准 Windows 映像／节接口，未提出新的研究机制。正式可信加载、候选 ABI 受保护发布、提升角色、W 及 R1–R8 全链继续待证。先前 88 项封存失败保持 UNKNOWN；正式 Native 启动 0 次、剩余 1 次，G2 目标继续 active。
