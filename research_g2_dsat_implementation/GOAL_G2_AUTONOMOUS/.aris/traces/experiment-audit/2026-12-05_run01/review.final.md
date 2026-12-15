来源：/root/g2_v577_private_host_review 最终反馈（转存；原始消息保留于 native agent 会话）。

派生 V4 在限定范围内可用于未来 V577 回证核验。同系列暂定（same-family / provisional）；本次只读审查，现场候选目录与保护退出回证仍缺，实际验收尚未执行。

两项具体缺陷已修复：旧 accept_actual.py:65–70、派生V2:183–188 使用publisher.*.raw，会拒绝真实wrapper生成的host.*.raw；V4:189–196已与实际输出一致。旧稿仅核对观察者结果摘要，允许同字节、不同FileID的替换文件通过关联检查；archive_checks_v2.py:1–5联合检查固定路径、实际FileID、记录长度、实际长度和SHA，V4:202调用该门。

确认V4为16422字节，SHA-256 fbd356e7580151333038217292c36b6105c201737827b6730e832f89253116bc。

V4:116–136独立重新打开issuer.trace.prefix.bin，核对实际FileID、长度、摘要，独立解析两次读取并与报告比较。控制读取所属通道依赖冻结原生控制流。冷读核验封存的实时EOF记录及归档内容；从未恢复的Entry自身EOF保持范围外（:154–158）。

10个文件容量上限合计1212416字节，另10字节EOF及少量元数据；最多约12个同时持有SDK句柄，满足8MiB工作读、512句柄、8000调用门。冻结原生trace实际上限229376字节。

瞬时Python内存另列：1MiB trace容量门下产生bytearray、bytes、元组和列表，SDK快照无法证明这些分配满足默认named_bytes。仅报告自身计量快照、保留完整bootstrap／最终记录后缀／R3-R5全账开放的范围表述成立。

12项内存控制明确simulation_only，支持判定分支。完整正式G4、各主体R1–R8、正式Native与正式回归继续开放。实际模型与effort无独立证明，审阅器未执行候选或修改源码。
