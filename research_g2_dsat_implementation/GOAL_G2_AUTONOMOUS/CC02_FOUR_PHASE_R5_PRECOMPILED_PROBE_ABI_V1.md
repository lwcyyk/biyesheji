# CC02 Probe 原生声明的预编译对照

## 可证伪的分离声明

实际四宿主以同一 PowerShell 引擎轻量 Runner、公开预编译竞争、真实 JSON 往返及 seclogon 只读查询加载。公开后时点工作集 263,860,224 字节，原句柄终态的工作集峰值合计 269,467,648，超过原上限 1,032,192。具体对照由 V11 中 18 项实际 Reflection.Emit 声明和旧分段实测给出，动态类型初始化阶段工作集增加约 4.9 MB。最强常规方法可以在信任边界外预编译相同 P/Invoke 入口，并在成功绑摘要的同一 CLR 内装载；该具体部署无需付每角色动态声明代价。候选从实际旧类型反射生成声明，必须保持全部原签名、返回对象、调用约定、Unicode、SetLastError、ExactSpelling 和原输出参数方向。预测声明元数据一致、真实读对象和先前双竞争继续通过，且固定四角色公开样本的合计峰值至少减少所需 1,032,192 字节。等价预编译原生声明可达到同样效果。

这只变更公开 Probe 载入夹具中初始化原生声明的语句，正式保护文件与原角色仍保持。实际照同一组 Runner、V41 和外围二进制测量。任何声明错配、原句柄或 Peek 差异、超限仍登记拒绝。公开同现不证明正式全段资源。 [当前实际深测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_HOSTED_RUNNER_COMPAT_OVERLAP_ACTUAL_V1.json>) · [Probe 分段依据](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_PROBE_INIT_TRACE_ACTUAL_V1.json>)

## 实际 ABI 和四角色证据

从实际 V11 原动态声明产生的 .NET Framework 候选为 4,608 字节。18 项反射对照全部一致，涵盖返回与参数类型、引用／输出方向、入口、Unicode、Winapi、SetLastError、ExactSpelling 与 PreserveSig。真实竞争中成功查询了胜者原句柄 File ID，并按原 Close-Owned 释放。 [ABI 原始结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_PRECOMPILED_PROBE_ABI_BUILD_ACTUAL_V1.json>)

轻量宿主执行 JSON 往返及实际只读服务检查，Probe 则只把动态声明替换成预编译。在相同公开竞争后四原进程工作集合计 257,851,392，原柄生命周期峰值合计 263,426,048，低于固定限 5,009,408 字节。私有提交生命周期峰值合计 128,479,232。较相邻仍用动态声明的测量减少 6,041,600 字节。原进程均退出 0，双路 EOF 与自有临时资源清理均有证据。 [完整公开同窗](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_R5_PRECOMPILED_PROBE_ABI_OVERLAP_ACTUAL_V1.json>)

尚需验证完整角色和异常路径上的工作集、可信依赖和真实运行窗口。既有生产字节、保护副本及限额保持原样。正式四阶段 0 次。
