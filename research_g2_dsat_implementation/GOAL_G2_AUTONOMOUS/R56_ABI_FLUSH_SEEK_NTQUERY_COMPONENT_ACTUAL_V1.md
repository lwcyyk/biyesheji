# R56 落盘、指针复位与对象查询 ABI 组件

本轮在 V276 后继上增加两个固定 Win32 调用：`FlushFileBuffers` 和对 `FILE_BEGIN` 的零偏移 `SetFilePointerEx`；再增加 ROOT 启动使用的 `NtQueryObject(ObjectBasicInformation)` 固定 56 字节形态。调用延续预分配返回槽，并对 NTSTATUS 单独保留有符号返回值、原始 32 位值和返回长度。均采用现有系统接口，未提出新研究机制。

- 落盘与复位：一个新建 7 字节固定夹具在同一文件描述符上写入、调用落盘、从偏移 7 复位到 0、回读原字节并观察 EOF；两项无效柄调用均返回 Win32 6。该对照覆盖函数返回和回读，断电持久性与目录落盘仍待证。[原始回证](R56_ABI_FLUSH_SEEK_COMPONENT_V1/actual.json)
- 对象查询：一个新建只读 64 字节夹具返回 NTSTATUS 0、长度 56；文件属性和实际访问掩码与同句柄的 ctypes 参照一致，且满足 ROOT 的只读掩码条件。无效柄保留 `0xc0000008` 及有符号值 `-1073741816`，短缓冲和只读缓冲在派发前拒绝。[原始回证](R56_ABI_NTQUERY_OBJECT_COMPONENT_V1/actual.json)

两个独立后继均经 MSVC `/W4 /WX` 编译，退出码 0。查询版直接链接 `ntdll.dll`；PE 依赖检查还列出 KERNEL32、ADVAPI32、python312、VCRUNTIME140 和 CRT API 集。`ntdll.dll` 的实际映像来源与完整运行时读取账仍须在正式链中绑定。

| 来源 | 字节 | SHA-256 |
| --- | ---: | --- |
| [落盘／复位 C 源](R56_ABI_FLUSH_SEEK_COMPONENT_V1/g2_platform_abi.c) | 32203 | `9887cb1bdcbf54fb3e3d7f1e83b99db2c2cb7ff896cac1fd23c9e77c344c7545` |
| [落盘／复位二进制](R56_ABI_FLUSH_SEEK_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd) | 29184 | `3396b43d771db4596341bfd9398dc47b35dc60b5c2ef47f6fecd23decaf31e7e` |
| [对象查询 C 源](R56_ABI_NTQUERY_OBJECT_COMPONENT_V1/g2_platform_abi.c) | 32630 | `d66582d18ee3656126da545d41d94f9d173a91191cbb07e7a16264ee6c9ce216` |
| [对象查询二进制](R56_ABI_NTQUERY_OBJECT_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd) | 29184 | `f3ec38eb4b49aed650c8c7930ce23e9c317b26d7ce2e3b30a2688802847570e1` |

这些结果为各自二进制的组件证据；查询版继承的其他接口还需在新二进制及 R56 链中验证。`NtCreateFile`、安全描述符处理、`AccessCheck`、正式来源连续性与 R1–R8 联合预算继续待证。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
