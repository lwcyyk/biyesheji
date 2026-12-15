# G2-R54：最终裁决与唯一下一步

**R54_STATIC_ADMISSION_BLOCKED。** 四份源码匹配，14/20/12保持；独立宿主、完整运行来源、八类额度、完整证据和硬截止仍未闭合。本轮新增一条优先级更高的具体路径接口反例，下一步收束为单文件最小修复及静态复核。

## Q1—Q15

| 问题 | 答复 |
|---|---|
| Q1 完整SHA匹配？ | 是，R53为1ddb3a34cc845950ed1dfc481039bad25c439af9a7706ffdd5d8daa60ada3a45，Driver为d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238；Runner/Supervisor也与已锁版本一致。 |
| Q2 采用哪个宿主？ | 选A的独立H→L/W监督设计。H文件尚未实施，ROOT预初始化时间/来源/资源保障也未取得；旧Supervisor不直接适用。 |
| Q3 是否排除未监督窗口？ | 当前尚未排除。提出H出生时JobList绑定L、W自动继承O再分配I的条件方案；H/ROOT实现与实际平台行为待证。 |
| Q4 Job/Child/句柄静态闭合？ | L→W局部顺序和ownership可以源码核对；完整H/ROOT、nested Job、实际关闭/退出及尾部证据仍未闭合。 |
| Q5 旧pin如何处理？ | 继续SUPERVISOR_DRIVER_PIN_MISMATCH，旧源码/锁保持。B条件性变更单休眠登记，非活跃申请。 |
| Q6 来源闭包完整？ | 尚缺完整局部闭包。R48历史25项nlink冲突中本轮观察24项仍2，旧Driver nlink变化不等于旧合同接纳；.pth及G4旧7变化/5缺失独立保留。704清单原样超过32MiB与10000-call守卫。 |
| Q7 八类名称/单位/候选？ | 原八类逐项保留于矩阵及审批表；R1为多维次数，R2为按owner/API计数，R3对象总数/峰值，R4目录数，R5各类内存字节，R6累计写字节，R7完整serialized证据字节，R8时间及确认。R52内部候选与H/联合缺口分列。 |
| Q8 哪些有数值依据？ | 37故障、20变体、66 callback、22内部目录、76目标文件尝试、374目标source操作等有限分量已核算。完整H/RSS/implicit IO/全文/收尾限额未证，所有approved_limit=null。 |
| Q9 正常完整需求？ | 总量UNKNOWN。LOCAL_RESULTS固定正常schema13196字节等分量有条件成立；完整描述符、Witness、Ledger/控制、Pipe和宿主成本仍待证明。 |
| Q10 最坏失败/收尾需求？ | UNKNOWN。17路径逐项审查，完整异常/Receipt、raw溢出/内核接受量与H/ROOT尾部尚未界定。 |
| Q11 1294336足够吗？ | 目前只能说明cap之和；没有完整需求适配证明。原2MiB全局结论UNPROVEN。 |
| Q12 费用归属正确吗？ | 已按H/L/W及源文件/Pipe/副本/Receipt重列；内部L/W是条件分量，H费用仍缺。未知持久化不重复加，跨文件/pipe真实副本分别计费。 |
| Q13 90/115/120覆盖全生命周期？ | 尚未证明。外层须覆盖H初始化，内20/25/30覆盖L出生前起点；按最小适用截止，不加grace。ROOT、OS阻塞及最终尾部责任待证。 |
| Q14 可执行命令/授权？ | R53组件Parser存在；H入口不存在，且路径接口/来源/资源未闭合，argv=null、approved_runs=0、execution_authorized=false。 |
| Q15 唯一下一项？ | 独立批准仅修改R53文件的checked_path/read_bytes/validate_policy，修复读取前路径规范化/根检查并静态复核；14/20、fixture和全部其他源保持。 |

## 最关键的新证据

现存公开合成fixture `D:\毕业设计\auth-lifecycle\tests\fixtures\dsat_commit\FROZEN_INPUTS.json` 为14062字节。通过research根下的`..`拼写，当前词法is_relative_to为true，规范路径已经在根外。源码第216行读取、218行才核对schema；路径别名可以在批准/资源拒绝前触发该越界读取路径。

证据为源码、标准路径语义及实际公开文件metadata/哈希；没有调用目标函数/CLI或访问生产秘密。它限定为预批准输入接口反例，不影响R51已登记ERROR保持的原证明。

另有具体来源编译排除：704项70,126,955字节，超过33,554,432共36,572,523；完整读取至少19976包装调用，比10000多9976。小闭包是否可行仍待证明。

## 唯一申请与后续边界

R54_NEXT_AUTHORIZATION_REQUEST.json只激活R54_PATH_INTERFACE_REPAIR_REQUEST.json。范围为现有单文件的三个接口，当前不实施、不新增Python文件，也不申请测试或资源额度。修复须拒绝遍历/歧义路径并在内容读取前按路径分量验证根，保留原类型/SHA/reparse等门及全部测试预期。

H设计、完整来源、八类额度、证据/Receipt、旧B方案及T20均列为独立后续责任。本轮SOURCE_MODIFICATIONS、TEST_MODIFICATIONS、动态测试、Job、Child、采样、ETW均0；14/20及原28/54继续NOT_RUN。

历史基线2827项、54份旧SOURCE_LOCK和5个缺失状态按最终记录核验。G2完整L0/容量、G3、G4、T20、严格120秒、D1-B1部分实现及其他真实部署授权保持原状态。

本轮属于知情模型辅助静态审查，外部与动态核验待取得，原创机制/算法贡献0。
