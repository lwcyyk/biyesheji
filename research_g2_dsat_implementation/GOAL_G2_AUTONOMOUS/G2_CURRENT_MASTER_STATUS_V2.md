# G2 当前主任务：24 接口组件实测完成

完整 G2 主目标继续 active。CC02 正式两案 156 项通过的结果保留；真实 R62 R/O/I 资格和原 14/20/28/54 回归仍为0次。

## 已完成的新增结果

- 固定 Win64 ABI 的24个接口全部有真实组件调用；75次的进程/Job 对照退出0、外层双路EOF、已知所有权和pending均为0。
- 自有挂起进程出生即进入私有Job；后续加入第二Job、同物观察与只读Job副本、挂起259/258、恢复前计数1及固定退出37均核实。
- 实际Windows数值句柄复用暴露旧关闭标记问题，独立派生源已修复；原基线不改。同一live代禁止重复adopt，新的内核所有权可以复用旧数值。
- CREATE_NO_WINDOW 对照出现实际 conhost.exe。原目标37后，该成员仍使Job active1/total2。已记录真实身份、Stop返回、成员终态和随后空集；没有从时间邻近推断因果。
- DETACHED_PROCESS 对照与实际继承三路管道对照均通过；本次观测中 Job 只记录目标进程，stdin7、stdout7、stderr3及EOF匹配。派生spawn采用该已核标准接线，未来仍查实际Job全集。
- 真正CreatePipe返回后、Pythonadopt前抛MemoryError的回证通过：C保存两HANDLE，cleanup补登记并关闭，重复cleanup没有重复关闭，原错误及UNKNOWN保留。

当前派生驱动 80341 字节，SHA-256 0fc0b384f2157bbca920201aba4e05418b1f956749e21653f601422db4ba2da8。原admit、validate_limits、controller、entered_main、main与Bus的AST保持；原R62源摘要仍为bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73。全部旧源码版本和失败回证保留。

## 下一道实际门

尚待：实际四角色G4/完整来源，新增ABI Witness和恢复字段的B-H费用，完整Policy/Approval，以及统一R1-R8与真实执行包。新slot附加成员的独立最宽JSON界为每条 269 字节，必须再按实际副本、Relay及repr分别收费。该增量不替代完整2MiB证明。

原Native执行标志继续false，八项额度继续null。已测组件的替代加载器和合成预算仅支撑组件范围；完整主程序、真实独立权源及更广回归继续按原范围验收。当前无需重复例行源码审批，继续进行已有授权的后继接线和预算工作。
