# CC02 独立回证与 R3 最小源码修订申请 V1

**待表决。批准只授予三份新源码及静态验收。** 现有 Runner V3、Probe V3、保护副本、两次准入回证原字节保留。G2 调度为 `blocked`。

## 一、实际停点

提升包装 PID 55220 与普通宿主已完成双向 PID 互认，后者 PID 为 55624。最后确证是 ACK 发出。包装退出码 2，stdout 为零字节。原运行输出记录普通宿主创建时刻为 `134397353627717821` FILETIME。历史账本用 JSON 数字转存后末位变为 820，实际绑定使用完整整数，故这项记录精度差异不能解释退出。未来回证使用十进制字符串保留 FILETIME。 [原准入终态及既有审计](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:941)

本轮只读查 2026-11-21 19:49:22.7717821 至 19:49:37.7717821（上海时间）和包装 PID 55220。现机无可访问的 `PowerShellCore/Operational` 通道，`Microsoft-Windows-PowerShell/Operational` 没有匹配事件。沿用既有合成账户安全审计结果，不能确认提示是否实际显示、是否发出 LogonUserW 或在何处退出。认证调用次数保持 **UNKNOWN（0–1）**。先前额度不恢复，不补发登录。 [冻结准入账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/GOAL_STATE.json:3660)

## 二、失败编码和独立监督的具体净缺口

- **Probe 的失败序列化。** 既有固定 JSON 上界 4,903 字节，UTF-16 单元按最多 6 字节转义。现有 `ExceptionType.FullName` 在分配前缺少可覆盖实际异常类型的 548 单元证明。仅将长度判定保留在 8,192 字节分配之后无法补证。拟定最小修订是通过固定类型标签表保证至多 96 个 UTF-16 单元，未知标签给出有界 UNKNOWN，避免先取未限长的 FullName 或异常正文。已取得的原始诊断以及封存身份保留，限界失败显式记 UNKNOWN。按最坏转义，新 UTF-8 上界为 **5,479 字节**，两份 UTF-16 和一份 UTF-8 最多 **27,395 字节**。原最终序列化窗口 43,937 字节减去该项，余 **16,542 字节**给其它未列缓冲。这个数依赖字段表与真实生命周期验收。现有发布 Probe 按 V3 保留，修订通过后再决定是否独立发布。 [旧字段证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:941) · [类型字段与编码位置](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V3.ps1:758)
- **未知终态与外层收包。** 尚未验证独立观察者在原进程句柄关闭前拥有同物 query／wait 句柄。活体窗口余 1,628。仅在确证释放 argv 和口令预留后，已列同窗余 4,854。若此时仍未证 Probe 终止，8,192 字节接收区差 **3,338 字节**。即使以 4,854 为每读上限保全最坏 98,308 字节 Base64 正文，也要至少 21 次读，EOF 另计。尾部 R2 旧余量 1 次，不能视为直接可用。选定的最小修订是先认证同物句柄，令其真实终点信号控制大接收区分配。若 probe 终点仍未知，只保留经独立证明的有界前缀，继续保有已核能力和未知状态。明确核接收并不阻塞真正退出的依赖链。不能证明非重叠的路径按实际收费，超限不准入。 [原资源条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md:947) · [Runner 原证据对象](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_RUNNER_V3.ps1:900)

## 三、新增文件和允许的最小改动

| 唯一拟新增文件 | 允许改动 |
|---|---|
| `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_RUNNER_V4.ps1` | 从 V3 派生。独立准入通道在 ACK 后报告安全提示被请求、返回或取消。通过有界记录保留 LogonUserW 的调用前承诺、原生返回已见、BOOL 和 Win32 错误码。保留抛出位置和有界异常类型／编号。仅在合成模式用受限权限交付原进程的 query／wait 引用，并按实际确认的所有权控制尾部。四阶段、stdout 原文、两路 EOF、File ID 和单叶 DACL 判据沿用。 |
| `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_SUPERVISOR_V1.ps1` | 提取现有临时入场包装的可审源码，另提供独立监督分支。继承双向 PID 互认及入口 ACK，使用带次序、限长的独立阶段回证和原始输出通道。实际 Probe 原柄交接后，只保有同一对象的查询和等待能力。凭终态证据和计费控制大接收区。无通用目标枚举、无额外权限或关闭无主对象。 |
| `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_SYNTHETIC_SLOT_QUALIFICATION_PROBE_V4.ps1` | 从发布 V3 的原稿派生。只改最终失败字段和序列化边界。固定有界类型标签，编码前验收字段上界，原始诊断与 UNKNOWN 语义保留。其它读取、重新认领、发布和判定原结构保持。V4 副本若要发布，另行批准。 |

回证字段不包括口令、SecureString、密码长度、指针转储或含参数的异常／栈全文。安全提示的请求、已返回对象和原生调用返回分开记录。调用前只有承诺或进入记录、没有原生返回时，计数仍须按 UNKNOWN 处理。声明零次须有闭合的登录前停止证据。修订后的回证不回填本次历史调用数。

## 四、最小验收与运行前置

1. **静态验收。** 核三份源码的实际字节和 SHA，语法与无调用编译，定位每条回证和唯一调用点。证明 ACK 验证先于安全提示和调用。通道在最终 stdout 缺失时仍可表明已知前缀、调用返回或有界异常。检查没有重放、口令回报或额度自动恢复。
2. **内存与外部观察。** 给出整个失败字段转义上界和各份 UTF-16／UTF-8 的生命周期。独立观察者须于原柄释放前接收并验同一对象的创建时刻、PID、权限和返回值，保持到真实等待完成。限定接收区域和实际释放顺序。逐分支复账，包括额外回证、复制句柄、EOF、失败收尾和最后回报。保持 256 KiB R3、4 MiB／1,024 次 R2 与原收尾预留。旧主动及尾部余量只能在重新计费时使用。
3. **单独的动态准入。** 源码静态通过后，先冻结实际监督者、代码版本、独立回证通道、同物权限、描述符前置、计费、命令和终止动作。后续描述符取证另行定次数与审批。不得复用本次未知次数。合成角色的单次执行另签 `CC02_SYNTHETIC_SLOT_ONE_RUN`。本源码票不批准真实登录、任何执行、ACL 修改、再发布或原件读取。

~~~text
SHA-256=<本申请完整 SHA-256>
CC02_SYNTHETIC_SLOT_EVIDENCE_R3_SOURCE_SCOPE=APPROVE
~~~
