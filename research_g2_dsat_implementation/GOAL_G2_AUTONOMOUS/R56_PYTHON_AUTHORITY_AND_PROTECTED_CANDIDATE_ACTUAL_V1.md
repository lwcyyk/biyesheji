# R56 固定解释器的来源冲突与受保护候选

V246 ROOT 固定的解释器为用户缓存中的 `python.exe`。`main` 要求它出现在 `manifest.sources`，随后对每个来源调用 `pin_source`；该方法调用 `Protection.protected`，要求受信所有者、受保护 DACL，以及普通识别令牌不具备 `0x000d0156` 中的写入类权限。

对现存管理员控制台的实际链接识别令牌，使用相同的 `Protection.protected` 函数核验了当前固定解释器及其直接父目录：两者所有者均为普通用户，DACL 保护位均为 false，普通令牌最大权限均为 **`0x1f01ff`**，与排除掩码的交集为 **`0x0d0156`**。解释器文件及父目录的实际身份和描述符摘要见原始回证。因此，在此次观测的描述符和令牌条件不变时，当前固定解释器会被 ROOT 的来源保护门拒绝。该结果是对实际对象的权限检查，没有运行正式 ROOT 或修改运行时 ACL。

发现已有受保护副本 `D:\G2-CC02-FormalHostCode-V1\G2_PY312_FROZEN_V1\python.exe`。同一只读、禁止写共享的文件柄上，目录与解释器的 `Protection.protected` 检查通过；解释器 107,312 字节的完整 SHA-256 为 `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869`，与原固定解释器摘要相同，EOF 和末态身份确认。对象身份、权限及句柄关闭详见回证。此样本尚不证明加载前后持续保管。

该副本的真实隔离解释器以 `-I -S -B -X utf8` 启动一次非正式模块定位夹具：23 个具名模块中，`ctypes`、`_ctypes`、`base64`、`dataclasses`、`datetime`、`hashlib` 和 `typing` 的 `find_spec` 均未找到。ROOT 的 `runtime` 直接导入 `ctypes`；H/L 和 SDK 还引用其他缺项。该目录按现状不能仅靠更换路径支持当前链；模块的传递闭包、原生扩展及加载来源还需要完整核验。模块定位没有导入正式 ROOT 或 SDK，也没有代替真实加载证明。

ROOT、H、L/W 各自固定了原解释器路径；任何后继接线须统一绑定实际受保护路径、相应来源摘要和新的源码摘要，并维持原身份、资源和 2 MiB／32 MiB 合同。当前未改源码、受保护运行包或任何 ACL。实际发行者、完整运行时闭包及联合资源账仍待证；正式 Native 上次登记启动 0 次、剩余 1 次。

- [固定解释器权限拒绝回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PYTHON_SOURCE_AUTHORITY_COMPONENT_V1/actual.json)
- [受保护候选的同柄权限及散列](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROTECTED_PYTHON_CANDIDATE_COMPONENT_V1/actual.json)
- [受保护候选隔离模块定位](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROTECTED_PYTHON_CANDIDATE_COMPONENT_V1/census.terminal.json)
