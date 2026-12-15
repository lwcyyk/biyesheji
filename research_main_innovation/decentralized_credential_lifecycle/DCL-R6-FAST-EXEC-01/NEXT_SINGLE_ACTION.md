# NEXT_SINGLE_ACTION

**唯一优先行动：单独审议“单文件探索入口的最小静态维护许可”。** 拟定权限名`EXPLORATORY_ENTRY_STATIC_ONLY`，当前状态`PROPOSED_NOT_AUTHORIZED`。本轮停止于入口阻断，模型运行0。COVERED_BY_G与CURRENT_CANDIDATE_NOVELTY_NO_GO保持。

|项目|精确内容|
|---|---|
|具体阻断文件|[run_batch.py:5](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/run_batch.py:5)，依赖[guard.py:513](D:/毕业设计/DCL-R6-isolated-verification/ra01/src/guard.py:513)。|
|实际失败条件|现有入口要求旧FORMAL上下文/完整资格并调度整批；缺读取两份原JSON、只执行两例的独立路径。|
|当前已有能力|两份输入及六份模型/检查/参考/驱动源码均SHA一致；数学API已存在；本次探索授权已经给出。|
|拟审议的唯一新增文件|`D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-02/src/exploratory_entry.py`；该路径仅为维护申请对象，本轮未创建源码。|
|限定职责|静态定义两个冻结JSON的verify/read与F1.run、既有F4比较/参考API的调用绑定；明确处理guard依赖和隔离I/O，保留原函数体/参数及独立性。|
|Import边界|逐项列明导入依赖与Budget接口映射，审核其对行政计量/费用与失败分类的影响；保留原require_formal_admission，不伪造FORMAL ticket/成功gate，不把宿主直接调用包装成旧入口已准入。未审清依赖时保持静态阻断。|
|输出边界|仅未来FAST-EXEC-02的隔离原件/结果目录；原JSON/模型/历史目录及正式账保持只读。|
|实施前提|该维护属于成熟执行基础设施适配，当前已覆盖候选的原创机制实施门继续关闭；任何候选机制代码仍服从严格分离前置要求。|
|所需独立授权|只允许上述单文件维护差异和静态依赖核验；明确允许必要的探索调用适配，模型业务源码修改0、原gate修改0、新监督器/collector/journal/meter实现0、模型及资格测试运行0。|
|不随此授权取得的权限|新FORMAL_ONLY资格、全92输入执行、运行时/WSL部署、原生C09/MR/B1复跑、T0/预算建立及任何资源通过状态。|
|完成标准|得到可审查的精确单文件差异、完整依赖/写入sink绑定和两输入命令形状；仍不执行模型。|

当前用户明确排除新driver/adapter，因此这项维护需要后续独立许可。现有探索执行授权继续作为两例的范围依据；它未覆盖该新增代码。上述为具体权限需求记录，本轮没有发起默认批准或实施。

这项维护本身也不构成运行准入。未来任何模型调用前，均须由已安装成熟工具实证绑定≤60秒、≤512MiB、CPU、业务子进程0、双流各≤8MiB、聚合临时空间与可核退出/清理；较严格旧适用值优先。本轮在首个入口阻断后停止，平台能力检查保持NOT_REACHED。后续若仍需新监督器，继续停在该具体条件。

证据：[预检机器记录](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-01/evidence/PREFLIGHT_RESULT.json)；[本轮结果](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-FAST-EXEC-01/FAST_EXEC_RESULTS.md)。后续行动只列此一项，无自动推进。
