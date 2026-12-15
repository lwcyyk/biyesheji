# CC02 描述符取证 V2 入口单文件实施申请

本申请用于补齐实际启动和独立回证入口。现有 Runner V5、Supervisor V2、Probe V3 保护副本均已通过只读来源核验。可见进程中未核到已绑定的普通监督者和提升 worker，独立调度器／收集器暂无冻结源码、实令牌回证或资源账。登录执行票待审。 [只读预绑定回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_DESCRIPTOR_ADMISSION_V2_PREBIND_RESULT_V1.json) · [已批准的预绑定范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_SYNTHETIC_SLOT_DESCRIPTOR_ADMISSION_REQUEST_V2.md)

## 仅需批准的工程范围

如存在等价且可核的入口，直接提交入口绝对路径、源码及映像摘要、实际参数、运行者和资源账。否则仅新增 `D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_V1.ps1`，完成静态验收。该文件只接现有 Supervisor V2 的 `Admission` 和 Runner V5 的 `DescribeAdmission`。旧稿、保护副本和目录 ACL 保持原样。

- 启动与绑定采用两阶段。现有普通协调进程先取得经用户正常批准提升的 worker 的原进程句柄，worker 等待启动门。记录原 PID、十进制创建 FILETIME、映像、SID 和提升状态。再接 Supervisor V2，提供该组固定 worker 参数，并从实际监督者的进程句柄取得反向所需参数。待两个方向和管道就绪证据核齐才可向同一个 worker 交接 Runner 参数。候选入口须与两秒连接和控制 ACK 时限兼容。实际取证前仍需独立登录执行票。任何缺项或归属不明均停止，不重新调度。
- 在同一个普通协调进程内实现收集，保留启动取得的进程句柄。提供继承的同步 stdout 写端并并行排空两流，从原句柄取得真实退出。stdout 字节上界是 816 字节固定回证加 16,384 字节描述符正文，合计 17,200，另计一字节 EOF 观察请求。完整性和 SHA-256 按原始字节。对 stderr、碎读、EOF、关闭、持久化和失败前缀分别设限和计费。保留已观察的原始前缀及未决状态，不重放未知写入，不补发登录。
- 静态冻结入口形状、两组命令和可绑定的参数类型。动态字段包括两端 PID、十进制 FILETIME、实际映像来源、同一个 32 字符十六进制 ID、执行票摘要及由哪个进程持有哪条句柄。论证启动顺序和双路 EOF 不形成等待环，登录权限在正式执行票前为 false。禁止把口令、口令长度或安全输入结构写入命令和回证。

## 计费与验收

已冻结脚本的描述符模式分别计 Runner 和 Supervisor，合计硬上限为正常 192 次及明示读请求 135,168 字节，收尾 51 次及明示读请求 100,048 字节。两脚本的收尾请求写入合计最多 116,512 字节。新增入口须单列进程创建与绑定、主令牌查询、源固定、就绪交接、两流有限读取与 EOF、持有缓冲和句柄、真实等待、封存、关闭及异常收尾的最坏分支。当前增量为待证，保留原限额。此账只适用于描述符取证。未来四阶段的 128 次收尾无余量，另行结合其实际入口审定。

静态验收只核源码、语法、已具名接口、完整参数模板、失败停止条件和单次资源账。获取真正的活体回证和启动资格另签。只读预绑定票和这份源码票均不授予进程启动、取证演练、登录或保护副本发布。

```text
SHA-256=<本申请实际 SHA-256>
CC02_DESCRIPTOR_ADMISSION_V2_ENTRY_HOST_SOURCE=APPROVE
```
