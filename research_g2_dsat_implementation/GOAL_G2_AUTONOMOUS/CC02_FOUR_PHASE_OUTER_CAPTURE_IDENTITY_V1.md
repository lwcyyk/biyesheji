# CC02 原进程相同而收集器不同的终态反例

## 可证伪的分离声明

输入族为已经启动且保有唯一原进程柄的一个 Supervisor，同一外围在自己命名空间另外建立两条有效本机管道。具体实例中，另两条管道的写端正常关闭，收集器都收到零读及实际 EOF。调用 `Start(target,...)` 时沿用原来的 `target`，所以零输出的不同收集器可满足 V1 的 `BothConfirmedEof` 和 `BoundTo(original,pid,birth)`。两个谓词在真实管道和外来空管道上不可分，V1 关闭前缺少这一检查；V12 封存入口同样只比较进程。最强通用方式须额外验证每个收集器所持的实际管道，或保留端点配置时的同一对象关系。候选用实际创建的收集器生成私有身份并随快照传递，检查无需新增 Windows 查询。与持有相同创建对象关系的通用方法等价。

度量为外来但同进程的双 EOF 是否能启动封存或服务器释放、拒绝调用数、正式收集器原字节、真实退出和资源保管。预测真实空管可生成外来 EOF 且进程谓词为真，但外来观察在关闭与封存处均被拒绝，0 次新增原生调用，原组两路仍可精确收集。封存与释放绑定同一已持身份，失配不占真实封存次数。身份仅用一个短托管对象，快照不额外持有整个收集器；两个原缓冲的所有权仍由原外层保管。若外来两路可改变合格状态或消耗真实原槽，撤回候选。

适用范围是当前 CC02 提升外围的公开自有对象验证，角色主事务和正式四阶段为 0。验证版仍沿用 128 次收尾额度；它不据此宣称全路径资源通过。 [收集器 V1](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_RAW_CAPTURE_V1.cs.txt>) · [提升原柄和双路端点的 V1 实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_INHERITED_LANES_ACTUAL_V1.json>)

## 实际同进程反例

两条另建的真实空管道都返回 EOF。外来观察使用完全相同的 Supervisor 原柄、PID 和创建 FILETIME，旧的两个谓词均为真。V2 关闭与封存均拒绝，且拒绝未消耗原封存资格或原生释放计数。之后真实两路完整保留，原进程真实退出 0，扩展双路原值 8,192 字节在原主件上读回复核，第二次释放拒绝。比较只覆盖公开夹具。 [原始 V2 对照](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_INHERITED_LANES_ACTUAL_V2.json>)
