# R62 全限制 SID 选择与 C 盘准入的只读实测

找到了一组能同时满足当前来源描述符读取和私有正文拒读的候选条件。**同一非提升用户采用全限制 `0x1`，只将本机已存在文件授权里的 BUILTIN Administrators SID 放入限制列表时，144 项正文／通用读取和 33 项执行检查均通过，私有 Approval 模板及两份实际已封存种子的正文读检查仍拒绝。** 普通管理组属性在派生前后均为 `0x10`，即仅拒绝，未转为启用身份。当前仍需验证真实子进程启动和前置读对象交付。 [原始权限回证及复现文本](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_FULL_RESTRICTION_LIMITING_GROUP_COMPATIBILITY.json)

## 限制组选择的对照

使用当前非提升用户，`DISABLE_MAX_PRIVILEGE=0x1`，由实际 Windows API 分别构造限制列表，在 `GetTokenInformation` 核回相同用户与所有限制 SID。仅以复制令牌完成内存 `AccessCheck`，未安装它们到线程或进程。本轮把普通授权组的属性和限制列表分别回读。实际管理员组均仍为 `0x10`，与现有 WinSDK 的 `SE_GROUP_USE_FOR_DENY_ONLY` 一致。限制列表测试只评估已有普通权限与第二轮限制检查的交集。没有提升操作，也没部署新的管理角色。 [微软对限制 SID 的检查说明](https://learn.microsoft.com/en-us/windows/win32/secauthz/restricted-tokens) · [微软令牌 SID 属性](https://learn.microsoft.com/en-us/windows/win32/secauthz/sid-attributes-in-an-access-token)

| 完整限制列表 | 实际 C 盘正文／通用读通过数，满 144 | 映像执行／通用执行通过数，满 33 | 固定 `python.exe` 读／执行 | 私有 Approval 模型正文读 |
|---|---:|---:|---|---|
| 旧 `S-1-5-12` | 0 | 0 | 拒绝 | 拒绝 |
| BUILTIN Users | 22 | 22 | 拒绝 | 拒绝 |
| Authenticated Users | 0 | 0 | 拒绝 | 拒绝 |
| Users 与 Authenticated Users | 22 | 22 | 拒绝 | 拒绝 |
| Everyone | 0 | 0 | 拒绝 | 拒绝 |
| BUILTIN Administrators | **144** | **33** | 允许 | 拒绝 |
| Administrators 与 Users | **144** | **33** | 允许 | 拒绝 |

本轮固定 C 盘解释器的现有 DACL 确有 BUILTIN Administrators 的有效允许项，描述符及归属均未改。这能解释为何写入限制列表的内存结果会因组而变。宽权限组参与第二次检查时，第一轮仍取实际普通授权。给限制组额外读权限的 Policy 模板可以通过；该模板仍只用于内存，不能给实际 Policy 新增任何 ACE 或授权其他人员。私有 Approval 模板在限制组没有可信正文许可时仍拒绝本组模型读取。 [原 C 盘实际文件清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SAME_RUN_ORIGIN_CENSUS.json) · [前一组限制 SID 的 0/144 证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_APPROVAL_AND_STOCK_RUNTIME.md)

## 补核固定控制来源与预备原件

以只含 BUILTIN Administrators 的限制列表为代表：

- 已测 C 盘清单的 **26 个祖先目录**均通过 `FILE_READ_ATTRIBUTES` 与 `FILE_TRAVERSE` 的描述符检查。
- 冻结驱动、固定实施准入文件、R61 CC01 记录三项均通过 `FILE_READ_DATA` 与 `FILE_GENERIC_READ` 检查。这里只读它们现有的安全描述符及属性；冻结驱动本身另按 SHA 用于静态提取路径。未读取实施准入或 R61 原文正文。
- 两份实际已封存的合成种子均拒绝上述两种正文读请求。检查前后只核原物元数据，没有打开正文。这是现有种子的真实描述符结果，不能用来声称某份未来 Approval 已封存或实际业务阶段已经触发。

与 144 个叶文件一致，目录和补核对象所得结论均属描述符授权模型，不覆盖实际 Win32 文件打开、分享、文件系统驱动、启动或解释器加载闭包。受检配置对实际保护种子的拒读意味着若正式角色选用这个令牌，必须按获准范围取得已核原物的只读句柄。冻结普通 `read_input` 按路径开读的行为仍要按独立来源和读门审查，不能以运行时叶准入代替对 Policy、Approval、内联 Hex 和终态的访问约束。 [现有已封存的两个实际种子](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_ROLE_BINDING_REQUEST_V1.md) · [R62 冻结来源步骤](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:228)

## 对现有运行审签的实际影响

当前内存证据保留了 stock-C 的一条具名全限制候选。它并未否定前一轮针对 `S-1-5-12` 的特定排除，也未给历史 `0xc0000142` 定位。已准备的普通加载诊断 V1 绑定的是 `0x9 / S-1-5-12`，与本组 `0x1 / S-1-5-32-544` 是不同作用域。若采用本候选，要独立冻结实际启动范围，核真实初始主令牌、限制列表和普通组状态，同时检验实际映像加载、能否进入脚本、原退出与回收。已有请求记录仍原样保留。下一层的正式 Policy／Approval、源改动、R1–R8、实际 Job 及定向回归均不由本轮权限比较生效。 [V1 现有普通诊断的固定范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_DIAGNOSTIC_REQUEST_V1.json) · [当前集中决定](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)

`R62_FULL_ADMIN_LIMITING_SID_STOCK_C_READ_GATE_CANDIDATE`。本轮只做实际 Windows 元数据读取与内存访问检查。未安装模拟令牌、修改 ACL 或工程源码，也未运行诊断、真实角色或目标。
