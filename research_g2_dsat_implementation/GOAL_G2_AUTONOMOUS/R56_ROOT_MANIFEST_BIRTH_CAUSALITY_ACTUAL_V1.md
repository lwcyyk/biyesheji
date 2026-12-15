# R56 ROOT manifest 与自身出生身份的依赖

当前 `R56_ROOT_QUALIFICATION_V1_SOURCE/root_provider.py` 要求 `--manifest-sha256`，并在入口按该值校验 manifest 全部原字节。manifest 又以路径、长度和 SHA 引用独立入口回证与资源证明；ROOT 对两份文件执行来源 pin。独立回证中的 `ROOT_identity` 必须等于本次实际进程身份，资源证明中的 `rss_guard.ROOT_identity` 也必须相同，且回证引用的资源证明须与 manifest 的引用完全一致。

因此，若按 **直接 CreateProcess 命令行启动**，摘要在 ROOT 进程创建调用前给定；实际 PID 和创建时间在进程创建后取得。已固定摘要的 manifest 只能接受它所绑定的回证和证明；对两个具有不同实际身份的出生轨迹，不能从同一预填身份保证两者都通过。这是对具名直接 argv 时序的条件性排除，依赖 SHA-256 绑定假设，不排除独立可信同进程入口或创建后的受控通道。

简化模型对身份 `1200/900001` 和 `1204/900002` 构造各自的合成证明、入口回证与 manifest，完整 SHA 分别为：

- `f278aefe5b97b5d632b2e04fefb2e35704fa8810336ce2fba56f892223fabab3`
- `201b40dbc2c3723fa3eb2b5504ec3a79b279748d14ea6d0a21d4c933ece20f89`

两份样例只用于展示摘要依赖，缺少正式计划的其他字段，不能当作 ROOT 准入、实际签发、执行或碰撞证明。原源码和真实历史文件保持原样。

## 可行接线的具体条件

可复用 H 已有的出生后摘要传递思路：独立入口先以固定镜像和参数挂起创建 ROOT，持同一进程句柄取得实际身份；再形成身份绑定的独立回证、资源证明及完整 manifest，取得最终摘要，并通过预先绑定的只读能力交给同一 ROOT。另一条路径是在已锁定、经资格验证的同进程加载入口中，出生后取得摘要，再调用 `main(argv=...)`。两条路径都须明确 ROOT 初始化前源码保管、实际发布与读回、子进程绑定、前置计费、截止和失败保管。

还要避免新循环：如果 manifest 以摘要引用回证，而回证本身又包含最终 manifest 摘要或在摘要写出后才能确认的事实，会形成 manifest 与回证的相互摘要依赖。此类后发生事实需要另一个经独立资格证明的观察或认证通道，不能预先写成已通过。已有 H 的只读固定 64 字节文件及 65 字节请求组件可供工程复用；对 ROOT 的真实发行者、同物继承、末写者关闭和完整费用尚未验证。

正式 R56 ROOT／H／L／W、原 28／54 回归以及正式 Native 本轮均未启动。正式 Native 已记录 0 次、剩余 1 次。V228 的 UNKNOWN 原样保留，未自动重跑。

- [ROOT 原入口及来源门](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_QUALIFICATION_V1_SOURCE/root_provider.py:482)
- [简化身份及摘要样例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_MANIFEST_BIRTH_CAUSALITY_V1/analysis.json)
- [既有 H 出生后摘要传递](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_PRE_RESUME_DELIVERY_CHOICE.md)
