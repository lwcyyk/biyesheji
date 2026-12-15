# G2-R58：单文件合成驱动

代码实现四个受控入口P/H_s/L_s/W_s。顶层仅常量、定义及__main__保护入口，无顶层import、文件或Native动作。所有导入和操作均位于main后的明确路径；本轮只通过AST检查。

## 结构与唯一场景

进程树为P→H_s→L_s→W_s；Job成员集合目标为R={H_s,L_s,W_s}、O={L_s,W_s}、I={W_s}。P位于R外。当前环境可能另有祖先Job，其兼容性仍需实际Build和权限条件核验。

源码只提供一条成功的合成轨迹：所有规定归属和Barrier成立，P显式终止祖先R并取得三份真实退出和R空证据，随后完成本地取证。这里的正常完成包括计划中的强制终止。没有增加第二条自然退出suite，也没有故障注入重跑入口。

## 执行拒绝门

默认无policy即RESOURCE_LIMIT_NOT_APPROVED，发生于Native/Job/Child/输出之前。指定policy后按原八类名称与单位要求全部APPROVED字典；再检查独立运行批准、源SHA/Python pin、实施授权原文、精确场景、角色、三Job/三Child、固定输出和自动重跑0。

运行还要求独立runtime/capacity证书，明确覆盖物理来源、bootstrap/shutdown、完整正常失败P37、RSS/pipe/reader线程/外部P尾部等责任。上述证书当前均缺，字段不能由驱动自封。源名单32MiB、显式I/O 10000和联合payload2MiB守卫继续；读取前按剩余容量裁定，读取长度也受剩余额度约束。

首份公共policy的有界bootstrap读取在读取其额度前发生，费用必须由独立启动合同覆盖；解析后立即收紧为该role批准份额。运行来源中的文件/缓存/frozen模块检查是受信证书的局部核对，整体加载对象和TOCTOU资格继续未证。

## 固定创建和许可

P创建R并实际查P∉R，保留控制句柄，在任何Child前启动独立截止监督线程。H_s通过JOB_LIST R挂起出生；P核对PID、FILETIME、映像和R，再要求ResumeThread前值1。

H_s创建O，再以JOB_LIST O挂起创建L_s。P按真实进程句柄打开L_s并复制O的只读查询权，核对L_s∈R/O、H_s∉O后发送精确identity许可。创建者再次查询O才恢复L_s。

L_s创建I；W_s挂起出生继承R/O，Assign I并查询。P独立打开W_s、查询R/O/I以及L_s∉I，再发送恢复许可。P在终止场景前关闭临时O/I查询副本。

所有Child使用同一固定Python与SELF文件，继承名单恰为三个stdio句柄；没有Job句柄继承，没有真实H/Driver/业务Worker子程序。bootstrap在恢复后发送，Child在获得绑定其身份和父角色的bootstrap前只能准备并等待；该安排避免把pipe大小提示当作预恢复写入容量证明。

## 管道、线程和状态

每条父子边使用三条匿名pipe，控制协议为4字节长度+完整规范JSON。每个写目的句柄独立计序，接收端按channel查序号。Relays保存原wire十六进制及角色/恢复前缀，P实际成员/退出查询与Child声明分别标注。

九个reader线程负责上行控制和下行协议/错误流；P额外一个截止监督线程。因此总计十个辅助线程，新增Child仍为三个。Reader完整片段先保留再解析，超限片段进入显式emergency/IO前缀。队列、字符串、hex和异常对象费用全部纳入待证内存责任。

源码捕获新返回句柄早于易失败的证据输出；部分spawn/import未返回的进程句柄也能被cleanup发现。未确认的创建、重复close、未完成Native及仍活跃reader/watchdog对应的句柄均隔离。P线程或内核/调度/存储自身失效继续需要外部故障模型。

## 命令与状态

Parser只提供--role、--policy、--approval、--approval-sha256和三个Child stdio handle参数。P入口不接收Child handle。未来命令语法见sources/FUTURE_COMMAND_CONTRACT.json；完整policy/approval路径、Build、额度与证书未定，因此actual_argv=null且不可执行。

源码合同READY仅指接口及控制流已静态装配。全部实际平台、业务与资源资格维持原状态。
