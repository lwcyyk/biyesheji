# 加载映像与已保管 DLL 的同物实测

查询进程通过显式句柄列表取得原来的 8 个元数据副本及 8 个只读映射节。保管进程从已散列的同一原柄创建映射节，只授予 SECTION_MAP_READ。查询进程核验实际权限后清除继承标志，逐件核对路径、卷与 File ID、长度和映像后备对象。每次只映射一个 4,096 字节的只读数据视图，使用 NtAreMappedFilesTheSame 比较本进程已加载的 MEM_IMAGE 与该视图。比较完成即解除映射，代码没有读取视图中的字节。

| 项目 | 实际结果 |
|---|---:|
| V4 自然加载的已知 DLL | 3／8 同物 |
| V5 初始自然加载 | ntdll.dll、kernel32.dll、KernelBase.dll |
| V5 显式加载另外 5 个后的已知 DLL | 8／8 同物 |
| ntdll.dll 映像与 kernel32.dll 文件映射的错误配对 | STATUS_NOT_SAME_DEVICE |
| 保管方正文读取 | 103 次，11,814,144 字节，含 EOF 请求 |
| 两个版本的保管方工作／收尾选定调用 | 239／45 |
| 末态已知原柄 | 0 |

查询进程的退出记录依次编码 0x47000007 和 0x470007FF，由保管方在同一个原始进程句柄上观察。后者的低八位代表 8 个匹配项，接下来的八位代表首次快照中的 3 个模块。两轮的外层保管进程均退出 0，stderr 均为 0 字节。错误配对只有在返回指定 NTSTATUS 且所有必需正例完成后才能进入该结果分支。

与上轮 V3 相比，保管方新增 24 次工作调用和 8 次关闭，峰值句柄从 18 增至 26。V5 查询方的成功源路径为 154 次工作调用和 24 次尾部调用。它包含原始参数核对、元数据核对、显式加载 5 项、9 次比较以及最终引用释放和关闭。查询端正文读取额度为 0。模块装载的系统隐式费用仍须定价，4,096 字节仅是单个主动映射视图的实际长度，不能代替整个进程的内存和 I/O 证明。

结论适用于当前 Windows 构建、上述固定文件和组件作用窗。该接口观察内核的后备对象配对。它没有提供映像可写页的逐字节完整性、模块集合从启动到终止的全覆盖，或正式链中最早入口的独立信任。V5 的额外显式加载只用于覆盖固定 8 件，正式接线应从实际加载集合逐项核对。Root19／S22 旧件和正式预算尚未切换，正式 Native 启动 0 次，剩余 1 次。

- [V4 自然加载原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_SHARED_SOURCE_LEASE_BUILD_V4/stdout.raw)
- [V5 八件回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_SHARED_SOURCE_LEASE_BUILD_V5/stdout.raw)
- [V5 原进程终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_SHARED_SOURCE_LEASE_BUILD_V5/terminal.json)
- [Windows 文件映射文档](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-createfilemappingw)
- [Native 比较接口参考](https://ntdoc.m417z.com/ntaremappedfilesthesame)
