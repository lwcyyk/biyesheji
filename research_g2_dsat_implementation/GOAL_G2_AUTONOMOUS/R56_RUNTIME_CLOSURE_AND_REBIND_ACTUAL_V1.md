# R56 受保护运行时的独立闭包候选

基于已有受保护 `G2_PY312_FROZEN_V1` 的 72 个文件，在研究目录逐文件复制并回读，另从固定 CPython 3.12 输入补入 16 个具名文件：标准库源码、`ctypes` 包、`_ctypes.pyd`、`libffi-8.dll` 和 `__future__.py`。V2 研究副本共 **88 文件、9,799,773 字节**；较原 72 文件正文增加 **618,928 字节**。每个文件的源、长度和 SHA 均保存在两份组装记录中。该副本由普通账户创建，**尚未获得正式只读保护资格**。

首个副本补入 15 个文件，独立导入夹具在 SDK 的 `from __future__ import annotations` 处因缺少 `__future__` 退出 1；原进程终态、两路 EOF 和 stderr 已保存。另建 V2 副本，在核对 V1 原文件后加入 5,218 字节 `__future__.py`。V2 用自己的 CPython 和 `-I -S -B -X utf8`，依次装载具名 ROOT、H、L/W 定义并调用各自 `runtime()`，再装载现有 SDK 定义；对照退出 0，两路 EOF。观察到的模块来源限于该副本、四个明确测试源和内建／冻结模块；`_ctypes.pyd` 与实际加载的 `libffi-8.dll` 路径均指向副本，SHA-256 使用 `_sha2`。对照未调用任何正式 `main`、准入或目标测试。

另建三文件隔离接线候选，将 ROOT、H、L/W 的解释器常量统一指向拟发布路径 `D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe`，并将 H 的 Validator 摘要绑定更新后的 L/W 原字节。静态 AST 比较除这两个常量名外一致；用 V2 研究副本实际导入新候选并检查三者路径和 Validator 摘要，结果通过。

| 候选文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| ROOT | 58,262 | `60e545bd5d881ca73664349fe594ea486a25beb48cb4ab7a291707b10a68877b` |
| H | 61,323 | `98056d3dc54ee690abf8af421308850224d5bf464830c2706fab569123af1326` |
| L/W | 77,381 | `5900d55cb12b9fa0ce5a631131fe2d4a7f21f476c485539a2b215df5aa507f21` |

拟发布路径当前不存在。导入样本不能证明所有运行分支、原生模块及系统 DLL 的完整来源闭包，也没有证明源码装载前保护、正式 ROOT 身份或联合资源上界。研究副本的准备写入量与正式 32 MiB 读取／2 MiB 证据合同分别计算。原 28／54 Driver 自身的 `PYTHON_FILE` 仍固定旧 C 路径，其独立完整准入不能从此次 R56 接线推得。实际受保护发布、四角色来源及 R1–R8 仍待闭合，正式 Native 上次登记启动 0 次、剩余 1 次。

- [V1 组装清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_CLOSURE_STAGE_V1/assembly.json) · [V1 缺项与终态](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_CLOSURE_STAGE_V1/imports.terminal.json) · [原始 stderr](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_CLOSURE_STAGE_V1/imports.stderr.raw)
- [V2 组装清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_CLOSURE_STAGE_V2/assembly.json) · [原候选导入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_CLOSURE_STAGE_V2/imports.terminal.json) · [重绑定候选导入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_RUNTIME_CLOSURE_STAGE_V2/rebind.terminal.json)
- [三文件候选及静态验收](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_PROTECTED_RUNTIME_REBIND_CANDIDATE_V1/static_acceptance.json)
