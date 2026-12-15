# V181：Root 继承向量形状组件

以 Root30 当前 51 项参数为基线，针对拟增的 `--parent-source` 与两个来源句柄建立独立形状检查组件。候选仅解析内存中的参数和标准句柄数值；未接入 Root30 或 Entry24，既有发行链和正式门保持原样。

候选向量共 39 个值：3 个标准句柄、2 个父进程／Job 句柄、8 个外部原始流句柄、2 个 Root 来源句柄、22 个提供者句柄和 2 个父来源句柄。候选参数数为 54；组件按固定位置核对模式和标记，拒绝零值、超出规定范围的伪句柄值、十进制溢出及任意两位置相同。失败时输出向量清空，调用方仍须把实际继承对象所有权记录为 UNKNOWN，直至原进程终态或其他合格回证确认。

MSVC `/W4 /WX` 编译成功，两次独立内存夹具均退出 0、stderr 为空：基础 9 项覆盖有效形状、跨组别名、标准句柄别名、伪句柄、溢出、错误标记和参数数量；附加夹具逐一构造全部 `39×38/2=741` 对别名，均被拒绝。所有数值为合成整数，没有查询活体句柄，也没有声明真实句柄权限或关闭结果。

进入实际接线前，须将提供者数量与当前构建常量绑定，核验真实标准句柄、继承标志、具体访问权和独立来源，保证原有分组接管不会对已登记句柄重复 `hold`。39 个对象的登记、失败保管、逐柄关闭、时钟与 trace、映像范围、报告宽度及各类资源须纳入同一构建的联合账。保护原柄和外层生存期仍须独立证明。正式 Native 启动 0 次、剩余 1 次；G2 保持 active。

- [向量组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_INHERITED_VECTOR_COMPONENT_V1/root_inherited_vector_v1.h)，SHA-256 `ca6456143a57114187f388b7cbd255d9951f86f628917e863e4871db9a52bfef`。
- [基础夹具结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_INHERITED_VECTOR_COMPONENT_V1/result.json)，SHA-256 `f53e26368e483001a3eb237d3b032551e5bd56649020529fbc6a88a7c4221ec1`。
- [741 对别名夹具结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_ROOT_INHERITED_VECTOR_COMPONENT_V1/alias.result.json)，SHA-256 `22863484980d6c16d84691a4a4f0cbcaa95e9d8ba3e68e82e5db03e1a7cae834`。
