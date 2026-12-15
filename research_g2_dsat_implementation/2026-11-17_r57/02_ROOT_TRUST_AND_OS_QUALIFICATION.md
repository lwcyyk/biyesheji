# G2-R57：ROOT信任责任与平台资格

ROOT被定义为H之外的受信启动与监督主体，属于可信计算基。它在H初始化前绑定源码/映像/身份、单调时钟起点、资源和来源合同，持有独立执行域R的控制能力，并保存H最后Receipt之后的退出与持久化证据。当前没有实际ROOT来源、运行主体或资格证书。

依据：R54_HOST_INTERFACE_DESIGN.json、R54_EXTERNAL_HOST_ADMISSION.json、R56_TRUSTED_HOST_BOUNDARY.json；H源码283—294、320—321、744—763、882—898、954—962行。完整职责和证据等级见R57_ROOT_TRUST_AND_QUALIFICATION.json。

## 运行主体与职责

ROOT控制进程留在执行域R外，H/L/W处于R内。ROOT应持有R的query/terminate与必要配置/赋予能力，以及H等进程的身份查询、同步等待和相应终止权限。管理员组、父PID数值和单个Job句柄均只提供各自有限的信息，完整ROOT资格还包含启动前保障、独立监督、失败处理、资源及证据责任。

| 阶段 | ROOT必须承担的工作 | 当前证据 |
|---|---|---|
| H初始化前 | 锁定H/Python真实来源、PID/创建时刻/映像、指定R及其限额、批准来源和外部时钟起点 | 责任已定义，实际provider缺失 |
| H运行中 | 受控持有R和H身份；独立观察期限与H失效；按批准合同限制内存/I/O | H要求票据，实际监督实现缺失 |
| H崩溃/挂起/无Receipt | 独立终止R，等待指定进程退出，查询祖先accounting/PID集合，保留未知状态 | 文档提供接口依据，实际资格未验证 |
| H最后Receipt之后 | 保存最终write/fsync/close、原生exit及ROOT自身读取/写入/关闭费用 | 全部费用和持久化责任未闭合 |
| ROOT自身故障 | 明确进程崩溃、调度停止、内核/存储/断电边界；对无法保存的事实标未知 | 故障模型及外部保障缺失 |

H当前核对父PID、H的PID/ticks/image、any-job成员以及immediate-job的限额。它读取的受信票据还必须具有真实、受保护的发行来源。上述检查无法单独证明独立ROOT实际持有票据指向的指定R控制能力；这项责任由可信启动链补足。

ROOT provider读取受H的safe_path来源域约束。未来新provider路径须与BASE/Python/System32或固定源白名单相容。拟议合成探测文件只承担资格检查用途，其路径和源码不会自动成为当前H的ROOT provider。

## H失效后的独立终止与O清空

若ROOT在H初始化前持有并绑定指定R，且H属于R、L继承R并出生于O、W继承R/O后进入I、全过程无breakaway，则O/I的所有成员属于R。ROOT显式Terminate R后，通过保留进程身份/handle和R成员/active核验取得R空，便可推出O/I没有存活成员。

这条包含关系推论允许ROOT独立处理H失效。它要求实际R身份、继承和退出观察证据，当前仅为条件证明。Job对象销毁和全部外部内核引用释放还有独立责任。

ROOT若额外复制O/I查询句柄，最后句柄关闭条件将随持有周期改变。祖先R显式终止方案无须默认复制这些句柄；精确O快照和kill-on-last-close验证应分别设计。

## 官方平台前提

[UpdateProcThreadAttribute](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-updateprocthreadattribute)（W01）说明JOB_LIST按列表顺序赋予，要求Windows10/Server2016及更新系统。HANDLE_LIST要求真可继承句柄和bInheritHandles=TRUE，并要求属性值保持到列表销毁。

[Nested Jobs](https://learn.microsoft.com/en-us/windows/win32/procthread/nested-jobs)（W02）说明嵌套支持起于Windows8/Server2012，要求合法子集层级和相容的UI/会话/祖先限制。即刻Job的breakaway设置影响子进程继承。目标实际Build及部署环境当前未知；本轮只读取文档及静态PE头，未执行平台探测。

祖先终止向下传播有官方依据；进程停止、所有引用关闭和持久化完成必须分别核验。ROOT自身失效时的无条件退出和持久记录仍依赖明确的内核/调度/存储及外部监督故障假设。

## 分级裁决

ROOT_SPEC_DEFINED=true；ROOT_SOURCE_VERIFIED=false；ROOT_PLATFORM_COMPATIBILITY_REVIEWED=true；ROOT_RUNTIME_QUALIFIED=false。

ROOT_TRUST_CONTRACT_READY为CONDITIONALLY_PROVED，具体provider、完整成本和运行资格待绑定。UNSUPERVISED_WINDOW_EXCLUDED=false。唯一下一阶段申请见06报告和R57_MINIMAL_NATIVE_QUALIFICATION_REQUEST.json，当前执行权限保持关闭。
