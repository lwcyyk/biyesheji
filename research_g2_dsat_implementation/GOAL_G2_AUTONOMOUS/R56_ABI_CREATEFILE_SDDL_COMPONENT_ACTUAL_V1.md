# R56 独占文件创建直接 ABI 组件

候选采用 R56 输出文件使用的固定 `CreateFileW` 参数、`CREATE_NEW` 和 SDDL 转换，将原始句柄、Win32 返回码及描述符释放状态保存在预分配返回槽。候选沿用标准 Windows 接口，未提出新的研究机制。

[普通账户合成文件回证](R56_ABI_CREATEFILE_SDDL_COMPONENT_V1/actual.json)显示，创建后的原始柄完成七字节写入、落盘、复位、回读与 EOF；重新打开后 File ID 一致。同名创建返回 Win32 80，原文件保持；无效 SDDL 返回 Win32 87，三个不合格路径在派发前拒绝。相关文件柄和描述符均报告已释放。

[管理员所有者 SDDL 普通角色对照](R56_ABI_CREATEFILE_SDDL_COMPONENT_V1/admin_owner_actual.json)转换成功，文件创建返回 Win32 1307（无效所有者），描述符释放成功。该对照仅表明当前普通角色的结果，提升角色的成功路径仍待验证。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [候选 C 源](R56_ABI_CREATEFILE_SDDL_COMPONENT_V1/g2_platform_abi.c) | 42448 | `4ced4629f403fb8f19749913e7d5b677a1e5f99653dbd9d6c83e3d084ba494ad` |
| [组件二进制](R56_ABI_CREATEFILE_SDDL_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd) | 33280 | `d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0` |
| [合成对照程序](R56_ABI_CREATEFILE_SDDL_COMPONENT_V1/component.py) | 4140 | `f39032e618f109c27f3026dd7c277db4e949bcbaeb75c2320949525e4de2f452` |
| [合成对照回证](R56_ABI_CREATEFILE_SDDL_COMPONENT_V1/actual.json) | 1564 | `6ab30d9c607f25082c063a5c1b3bd242f77fbc68ae23fa668511a36ed6737729` |

MSVC `/W4 /WX` 编译退出 0。候选仍需接入 ROOT，证明输出返回槽在 Python 异常时的保管，并闭合来源、资源、提升角色和完整失败收尾。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
