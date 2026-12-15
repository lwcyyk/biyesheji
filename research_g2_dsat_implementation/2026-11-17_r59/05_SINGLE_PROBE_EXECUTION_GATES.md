# G2-R59：单次执行、时间与尾部门

Parser存在，命令语法已按实际add_argument逐项核对。真实参数、完整来源、容量、额度和平台仍缺，因此actual_argv=null、COMMAND_EXECUTABLE=false、APPROVED_RUNS=0、EXECUTION_AUTHORIZED=false。

## 命令和执行域

固定Python路径、驱动路径/SHA、cwd、P入口、3Job/3Child、READY/ARM/latch场景及输出namespace沿用R58。允许参数只有--role、--policy、--approval、--approval-sha256和三个Child stdio handle；未虚构选项。

源码全路径及模板在R59_SINGLE_PROBE_COMMAND_LOCK.json。P默认入口缺policy即拒绝；未批准JSON尺寸样例会在资源门退出，不能作为运行包。最大suite候选1，自动重跑0。

## 内部30秒的精确语义

Meter.start来自policy.external_start_monotonic。按合同意图应为独立调用者在P初始化前绑定的实际单调起点；源码自身没有采集和验证这一启动事件。先完成admit后才创建Meter，P的deadline线程又晚于R创建和P在R外证明。

所以来源/审批预检与bootstrap虽必须由独立合同覆盖，当前这段源内没有实时deadline检查。之后work/read/cleanup按start+20/+25/+30作准入检查，资源表中90/115/120只被核为冻结常量；可信同一起点及真实进度还须外部证据。

R58只检查epoch为int或float。当前CPython JSON解码器明确接受Infinity；对于有限now，now<Infinity+k恒真。未来数值start同样可以平移截止。这证明源谓词没有独立建立有限、可信的真实期限；其它poll或资源门仍可能停止，当前没有实际执行这类输入。

已保存纯文本epoch片段和decoder源定位。该片段仅表达待审字段；完整Policy、批准与真实argv仍待形成。

## 停止、安全、活性分别登记

源代码实现了P在R外查询、creator成员检查后恢复、持有R和三份process identity、独立watchdog、一次request latch、wait/GetExit、R空与close确认。缺初始P排除证明时R被隔离，后续处理保留未知。

但checked admission不提供API完成迟滞；同步read/write/fsync、CreateProcess、调度和pendingI/O可能跨越截止。准入前来源读取若阻塞，P监督线程尚未启动。带无界延迟的模型只能登记CONDITIONAL_DELAY_COUNTERMODEL，本轮没有把它写成已测Windows反例。

DEADLINE_CHECK_IMPLEMENTED=true；TERMINATION_REQUEST_OBSERVED、EXIT_CONFIRMED、CLEANUP_CONFIRMED均false。INTERNAL_30S_BUDGET_PROVED及STRICT_120S_COMPLETION_PROVED均false，无grace。

## 外部P尾部

P源码Receipt明确complete_success=false，自身最后write/flush/fsync/close及P原生exit不可由该Receipt自证。预拒绝原始输入档案和P自己的stderr还需独立主体承接。

当前没有合格外部观察者、源码、费用、持有权限或故障模型。EXTERNAL_TAIL_OBSERVER_REQUIRED保持；ROOT_RUNTIME_QUALIFIED、FULL_OS_MEMBERSHIP_VERIFIED和GLOBAL_UNSUPERVISED_WINDOW_EXCLUDED均false。

未来单次合成探测即使取得真实证据，也仅支持指定Build/代码/权限/归属轨迹；业务系统ROOT、G4、T20和D1-B1仍有独立责任。

## 分级准入

22项完整合同门已分别登记。显式Producer定位、571字节下界、RELAY深度和副本公式作为局部新结果单列；全输入、全Producer展开、正常失败完整容量及全部执行门继续UNPROVEN或BLOCKED。静态PE/ABI只给条件证明。

本轮不提交真实执行请求或资源签署表。平台信息申请为后置inactive，活动申请唯一为R59_MINIMAL_CAPACITY_FIX_REQUEST.json。
