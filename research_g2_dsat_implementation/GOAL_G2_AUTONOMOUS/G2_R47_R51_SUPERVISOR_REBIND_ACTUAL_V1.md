# 原 28／54 监督器与 R51 Driver 的来源重绑定

原 R47 监督器固定 Driver SHA-256 `28e9ccf96f20a634b274f5350e8044da87b33f0c73905448664a68a3c41c67fd`。当前工程 Driver 的实际摘要为 `d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238`，与 R51 的补丁后快照原字节一致；旧摘要与 R51 补丁前快照一致。因此原监督器的完整源码校验会拒绝当前 Driver。

已新增独立后继 `auth-lifecycle/scripts/run_dsat_poison28_supervisor_r51_rebind.py`，只把 `DRIVER_SHA` 常量替换为当前实际摘要。原监督器 74,737 字节和全部历史来源锁均保持原样。后继同为 **74,737 字节**，SHA-256 `65eaf9105ebce91d4b7c4e8bb9490894631293c37bcbb102424b0a3659454b0f`。原始字节比较仅一处等长替换，AST 比较仅一个 `DRIVER_SHA` 赋值改变；R51 Driver 补丁前后除 `main` 外 AST 一致。当前 Runner、28 项 manifest 及 Driver 文件的摘要均与原来源锁匹配。

该后继为原 28／54 路径的源码候选。R56 的既有 H／Validator 继续引用原监督器，R56 原有 14／20 路径没有因本候选改变。R47 已知的输出费用、读后容量及失败收尾问题继续独立处理；本次单一摘要变更没有证明这些义务，也没有形成运行时来源、资源证书、完整 2 MiB 适配或实际执行资格。后继未导入或运行，原 28／54 与 R56 14／20 实际执行均为 0；正式 Native 启动 0 次、剩余 1 次。V228 的 Keeper UNKNOWN 不受影响。

- [独立后继源码](D:/毕业设计/auth-lifecycle/scripts/run_dsat_poison28_supervisor_r51_rebind.py)
- [原始字节、摘要和 AST 核验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_R47_R51_SUPERVISOR_REBIND_V1/static_acceptance.json)
- [R51 补丁前后范围](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r51/02_DRIVER_MAIN_ERROR_ORDER_PATCH.md)
- [原 R47 输出与尾部限制](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_TERMINAL_OWNER_AND_NATIVE_RESERVE.md)
