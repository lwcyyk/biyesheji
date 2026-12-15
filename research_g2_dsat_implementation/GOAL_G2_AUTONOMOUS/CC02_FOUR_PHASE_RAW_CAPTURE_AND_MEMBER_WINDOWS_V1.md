# CC02 诊断原文与成员解码的同窗核查

## 可证伪的固定输入

以前一轮测得的真实 Probe、Runner 和 Receiver 为基线。取一个阶段的 8,192 字节 stdout、65,536 字节 stderr，以及同时仍存活的已加载 Probe。度量为保存全部确证原字节、允许未决读只访问未提交尾部所需的具名缓冲。在当前强常规的即时 Base64 归档做法中，65,536 字节必须占 87,384 字节，且现行 `Frame` 在启动前实际构造 99,168 字节 Wire。把当前可读前缀保留为原字节，等真实终态再编码，或在终态未证时原样封存，理论可让活体捕获降为 `8193+65537=73730` 字节。一个能够改格式和延迟编码的成熟原文捕获同样能达到此界。预测输入中所有极值原字节仍可重建，且冻结时其它读者只能改尚未确认的后缀。若必须在保有活体 Probe 源文本时材料化全量 Wire，或精确截取无法在原预算内保存，否决新路径。 [当前固定 Frame](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V12.ps1:954) · [原同窗反例](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_TOOL_NAMESPACE_AND_PACKING_V1.md)

同一对照另量化阶段专用源。输入仍是原普通 Before、Writer、Recovery、ObserverAfter 条款，固定角色使其它 `switch ($Phase)` 分支不可达。按完整 V9 整件加载的最强常规方案要保留全部 53,713 个 ASCII 源单元。若只保留实际阶段及可达函数，可以减少每个阶段装载的确切原文本。现代按成员读取的常规方法也能利用这一边界。本轮只在内存中作 AST 投影和长度测量，核对原角色范围，未把减少尺寸登记为实际语义等价或发行证明。对照保留原冻结源码和所有历史。

## 实际测量与回证

| 阶段 | AST 投影后的 ASCII 字节 | 已列同窗项，含完整 UTF-8 和 UTF-16 |
|---|---:|---:|
| ObserverBefore | 30,807 | 225,104 |
| Writer | 38,487 | 248,144 |
| Recovery | 37,645 | 245,618 |
| ObserverAfter | 37,645 | 245,618 |

源序言中的 `#requires` 保留。按原 `switch ($Phase)` 选择既有源码块，去掉 8,732 个纯注释源单元，并从静态命令引用图计算不可达函数。源码没有动态命令名或作用于该菜单的 `break`／`continue`。四个投影重解析通过，分别有准确 SHA。尚缺完整语义等价、真实载体入口、相同源身份和授权的生产证明。使用已列 73,730 原文捕获、12,849 Supervisor、46,104 Runner 可能仍留存的源，再为投影目标预留 UTF-8 和 UTF-16。Writer 最大局部组合 **248,144**，余 **14,000 字节**支付未列具名加载缓冲。若用完整 53,713 字节源配相同原文捕获，已列合计 293,822，仍超 31,678 字节。 [真实源码投影回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_PROBE_MEMBER_SHAPE_ACTUAL_V1.json)

双路原文分配实测为 `8,193+65,537=73,730`，比既有帧 123,749 小 **50,019 字节**。仅调用具有原 SHA 的 V12 `Frame` 数据方法，对空、残余字节、普通输出以及 8,192／65,536 满载，分别验证旧单层和包裹最终格式。十个原文转码结果逐字节一致，最长测试包 98,440 字节。原组件的启动及角色方法均未进入。候选 `Wire` 仅可在该角色真实终止并释放其源缓冲之后分配。按极值 99,168 及同一剩余成员保守相加，已列末态内存为 **231,851 字节**，其余 R3 条目仍须补。 [原文与 Base64 回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RAW_CAPTURE_PRIMITIVE_ACTUAL_V1.json)

终态未证夹具固定已确认的 8,191／65,512 字节，再模拟两个未确认后缀在冻结后的变化。自有文件通过同柄的三次写、一次同步和一次定位读，实际保全 **73,815 字节**。两份原始元数据、两路原始前缀和 UNKNOWN 状态均精确复核，整条记录 SHA 相同。临时文件已清理。该试验验证界和同物持久，后缀变化是合成输入，并未重现系统未返 I/O。正式晚段应保留当前读线程自己的后缀，冻结边界后禁止其改变已提交的 `Count`；监督器不应在 Runner 活体未证结束时分配独立全量读回。 [通过版实际执行文本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_RAW_CAPTURE_PRIMITIVE_EXECUTED.ps1.txt)

该原文记录的候选最大元数据头 `32+320+320=672`，加 `8192+65536` 后为 **74,400 字节**。晚段三次写、一次同步，相对已承认的一次正文写和一次同步增 **2 次**。若还实际完成同叶复用并用连贯原柄移除 Receiver 独立 journal 关闭，则沿旧条件账 `118−1+2+9=128`，已无追加余量。真实持有人、定位摘要与读取恶化仍须合账。正式接入还须允许只传可核的 UNKNOWN 原文定位和摘要，即使最后阶段的终态未证，同时保持原 R8 截止及挂起交接归属。 [原同叶候选](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_SINGLE_LEAF_AUTHORITY_V1.md) · [原晚段账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OUTER_CUSTODY_AND_SOURCE_REUSE_V1.md)

本轮只完成内存投影和公开同物原文保全。生产候选与保护根无新实现或发布。四阶段、凭据和受保护写入均为零。整体 R3／R6、已安装来源成员装载及提升无 Job 的三进程实际宿主待证。
