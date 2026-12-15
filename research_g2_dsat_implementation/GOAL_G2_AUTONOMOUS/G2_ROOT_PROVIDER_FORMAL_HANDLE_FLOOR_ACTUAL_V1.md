# Root 正式路径句柄下界与转交 trace 预算

## 版本核对

当前 Root 编译器包含记录使用 `G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1/g2_root_source_grant_v2.h`。V2 在 Root 自身来源绑定后保留映像节，供后续提供者绑定；旧 V1 中的提前关闭不适用于当前构建。两版及当前构建记录均保留原样。

## 按当前接线推导的必要持有量

当前正式观察模式存在明确停止门，以下数字是将来这些门在真实资格证明后接通、其余接线保持不变且成功走到转交之前的静态必要条件；并非实测正式状态。转交前的 39 个继承句柄由向量接管并保持：包含标准流、父与 Job 查询、原始流、Root 来源对、22 个提供者句柄及父来源对。其余必需的不同活体句柄为：

| 具名来源 | 最少新增句柄 |
| --- | ---: |
| `prepare_authority` 留存的普通角色令牌 | 1 |
| 已固定并保留的 manifest 句柄 | 1 |
| `root_prepare` 的研究目录父链锚点，至少 D 根、毕业设计、研究目录及 GOAL 目录 | 4 |
| 控制根目录句柄 | 1 |
| 父来源同物检查留存的 guard | 1 |
| S 来源文件守卫 | 1 |
| `root_runtime_and_resource_proof` 受保护文档的读取与 pin | 1 |
| `root_start_S` 输入管道两端和两个独立查询句柄 | 4 |
| 原 39 加上述项 | **至少 53** |

分析按源码目前的持有次序，不将临时已关闭的 token、映像节、模块检查文件或发布读回句柄重复加入。更深控制路径或其他仍活体对象会增大数量；完整成功路径和每个异常分支的上界尚未证明。

## trace 必要界和组件对照

在待登记为 0、清理额外槽为 4、时钟保护开启、22 个句柄逐个完成复制／属性查询／旧柄关闭且期间无其他 trace 的条件下，若转交前活体数为 L、trace 数为 T，则最后一次属性查询要求 `T+64+(L+1+4+1)≤704`，即 **T≤634−L**。因此依上面的静态下界 L≥53，成功转交要求 **T≤581**；其他资源门可能更早拒绝。与 V223 的 43 句柄局部夹具相比，这一界收紧 10 条。

| 实际夹具 | 结果 | 转交后／清理后活体 | 转交工作／清理调用 |
| --- | --- | --- | --- |
| 注入 T=581、53 个活体 | 22 个副本转交，峰值 54 | 53／0 | 66／53 |
| 注入 T=582、53 个活体 | 最后一次属性查询前拒绝；副本属性未确认，保留 UNKNOWN | 54／0 | 64／54 |

夹具接管真实的 39 个继承句柄，使用真实管道和查询句柄，再另建 10 个合成事件占用登记槽；事件创建属于夹具开销，未当作正式前缀调用账。trace 数为人工注入，两个原进程均确认退出 0、双 EOF，39 个父端启动副本及 11 个源守卫按记录关闭。该组件没有重现令牌、正式 manifest、保护目录或完整 Root/S 调用链，也没有证明 T≤581 对正式执行充分。

当前正式发行者、来源守卫长期资格、动态受保护计划、真实转交前 trace、R1–R8 及 2 MiB／32 MiB 联合账仍待完成；实际正式超额为 UNKNOWN。正式 Native 启动 0 次，剩余 1 次。

- [两项组件原始回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_FORMAL_FLOOR_COMPONENT_V1/terminal.json)
- [当前 Root 的成功路径和停止门](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_GUARD_CANDIDATE_V1/root_cap_candidate.c:469)
- [实际编译包含记录](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_PROVIDER_MOVE_GUARD_CANDIDATE_V1/root.compiler.stdout.raw)
- [V2 Root 来源助手](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1/g2_root_source_grant_v2.h:59)
