# G2-R49：最终裁决与唯一下一步

本轮完成两个Producer的直接调用/handler核查、21类异常域审查、重复输出证明及JSON/格式化语义核算。**完整无损输入域和容量仍未证明，R49_STATIC_PREFLIGHT_BLOCKED。**

新增可核对结论包括：S最多2个memory_error、直接error_record调用≤18；C格式化调用≤2，同一描述符能写入RESULTS及EARLY两文件；S当前五字段没有完整异常映射；C标准库格式化含必须审定的省略/替代语义；全Python字符串JSON域存在双代理非单射，当前项目到达路径尚未建立。

## Q1—Q14

| 问题 | 实际答复 |
|---|---|
| Q1 S真实异常族？ | 受保护require的AdmissionError、Native/文件OSError子类和分配/中断条件路由已定位；其他运行时/格式化边界未闭合。pretry来源/策略错误不进入S。 |
| Q2 memory_error与exit0？ | 有源码允许的after_exit=True路径；其余退出/EOF/清理条件成立时可返回0，本轮没有实际执行。最多2条memory描述符。 |
| Q3 C可达输入？ | 两个Exception handler接收未消费的oracle/Refusal/预算、Native、导入/发射错误及formatter再失败。预期synthetic故障通常被局部消费；裸BaseException不直接进入。 |
| Q4 类型名完整界？ | 已知类子域有限；全部Native/依赖类型域未闭合，机器str包络仅条件成立。完整预算界UNKNOWN。 |
| Q5 消息长度？ | S字面量代码超集≤39ASCII，五字段投影≤149B；C原生RSS消息子域≤47ASCII/49JSON。Locale、路径、formatter等全域仍UNKNOWN。 |
| Q6 frames/源码/chain/notes？ | 窄K32错误到catch为2帧；380份文本行≤271码点/275JSON。完整帧/链/notes及实际loader覆盖未闭合，禁止借默认15/10/3作为输入限制。 |
| Q7 JSON最多多少？ | 精确S式54+五值J，C式58+J(type)+J(trace)。全域适配上界UNKNOWN；字符规则和条件机器包络已列。 |
| Q8 RESULTS/EARLY可共存？ | 可以，同一完整D各存1次；outer失败可改EARLY为D2而RESULTS保留D1。 |
| Q9 同一异常复制次数？ | 直接C描述符最多2个原生目的文件；S单次事件可有2个操作投影，memory记录最多2个出现位置；S全图投影出现安全界18。Group内部和外部stderr的全域重复尚未闭合。 |
| Q10 正常/失败字节？ | C没有调用时描述符0；同D成功共存包络132565B；全失败需求UNKNOWN。S正常exit0仍可能含memory错误，整体正常/失败异常需求UNKNOWN。 |
| Q11 真实可达超额反例？ | 未建立。局部投影/通用Unicode与Group见证均按范围登记，没有冒充当前容量超额。 |
| Q12 完整无损容量成立？ | 尚未证明；S缺完整L0对应，C格式化和Unicode前提未闭合，完整内容/重复和参数仍有缺口。 |
| Q13 最小缺口类别？ | 输入域及原字段/渲染表示保真在先，源码未实现的映射与L/W/F等资源参数分别保留；未证明固定2MiB已必然不够。 |
| Q14 唯一下一步？ | 独立审批R49_MINIMAL_LOSSLESS_CONTRACT_REQUEST.json中的逐字段无损合同草案。 |

## 状态

SUPERVISOR_MEMORY_ERROR_ROUTE_COMPLETE、RESULTS_EARLY_FAILURE_MULTIPLICITY_PROVED按源码作用域为true。字符前向编码式、容器常数和已知子域尺寸成立；完整类型/消息/traceback/chain/source域、全域可逆性、S/C完整容量均未PROVED。UNBOUNDED_REACHABLE与REACHABLE_CAPACITY_COUNTEREXAMPLE_FOUND均false。

R49动态/源码修改/测试均0，目标Job、Child、采样、ETW和异常注入0；原28项NOT_RUN。八类批准值仍null，执行入口关闭。

R48全局容量、G2完整L0、G3九组表示批准缺口、G4的704候选/25个nlink2/1个pth/旧7差异5缺失、T20、父尾部/内存与严格120秒继续独立。D1B1部分实现及D1-B2/P1a/P1b/P2/S3-B2/S5未获授权状态保持。

## 唯一下一步的具体内容

已提交R49_MINIMAL_LOSSLESS_CONTRACT_REQUEST.json，可逐字段审阅：保留S五字段并要求原traceback/args/chain/notes的实际无损内容或可恢复引用；C需证明标准渲染与原必需信息对应；字符串域先证明实际可逆前提，若确有非标量输入再单独批准可逆表示；未取得的全文长度/hash保持UNKNOWN，不得将替代文字视为原全文。

这份草案保留R37原全文义务，全部候选长度界继续null，未选择截断、摘要替代、帧数限制或新codec。仅请求一项合同逐字段裁决，源修改、实现、资源批准及测试仍须独立授权。

成功会固定真正要保留的异常对象/文本域和允许表示，随后容量证明才有确定目标；失败会留下明确的原字段与渲染域冲突，继续保持不完整状态。当前并未证明需要提高预算或削弱原L0。

本轮为当前对话内知情模型辅助静态审定。外部与Windows执行核验待取得，原创算法贡献登记0。
