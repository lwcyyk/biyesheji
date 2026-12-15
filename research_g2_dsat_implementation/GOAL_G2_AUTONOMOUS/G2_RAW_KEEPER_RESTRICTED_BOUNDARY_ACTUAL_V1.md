# 外部原始流保管的实际受限访问边界

在当前普通调用者上派生含 S-1-5-12 的写受限主令牌。首版在 TokenHasRestrictions 的长度假设处提前停止，启动数为 0。后继版本实测该调用在本机返回 **1 字节，值为 1**，随后按确切描述符创建一个合成父目录与六个空叶。CreateProcessAsUserW 对该派生主令牌的调用返回 Win32 5，获得子进程数量 0。合成保管者正常返回组件失败码并关闭已知句柄，具体拒绝原因仍未知。

S25 修复了本工程两处相同的读取假设。它接收 1 字节或带零填充的 4 字节布尔表示，其余形式拒绝。原权限、ID、完整性级别、限制检查及产物门保留。首个独立宽度测试错误地预期当前普通主令牌的布尔值为 0。修订组件另查 TokenRestrictedSids，实际结果如下。

| 当前普通调用者派生的观测对象 | 返回宽度 | TokenHasRestrictions | 限制 SID 数 |
|---|---:|---:|---:|
| 工具当前普通主令牌 | 1 | 1 | 0 |
| DISABLE_MAX_PRIVILEGE 与 LUA_TOKEN 派生 | 1 | 1 | 0 |
| DISABLE_MAX_PRIVILEGE 与 WRITE_RESTRICTED，S-1-5-12 | 1 | 1 | 1 |

这组值证明 TokenHasRestrictions 与限制 SID 清单要分开解释。S25 已严格编译，修订组件退出 0。实际高完整性 LUA 派生和后续正式角色出生仍须用受信宿主确认。

对已留存的同一合成父目录与六个空文件，以两个仅作用于探针线程的真实限制上下文分别执行 55 次 OPEN_EXISTING 权限请求。所有得到的句柄只用于观察权限并立即关闭，文件正文与 DACL 前后保持。

| 实际线程令牌 | 读取允许 | 预期受限位拒绝 | 其余实际授予 |
|---|---:|---:|---|
| WRITE_RESTRICTED，S-1-5-12 | 7／7 | 41／48 | 父目录 FILE_DELETE_CHILD、六叶 DELETE |
| 全限制 SID，S-1-5-12 | 7／7 | 48／48 | 0 |

写受限配置在该描述符上无法作为原始流文件的唯一保护。全限制 SID 提供该七对象的路径访问实证，派生主令牌的加载闭包、真实窄柄继承和正式停止收尾仍是独立准入项。正式 Native 启动 0 次，剩余 1 次。

- [S25 实现](D:/毕业设计/auth-lifecycle/native/g2_native_supervisor_v25.c)
- [限制布尔读取](D:/毕业设计/auth-lifecycle/native/g2_token_restriction_flag_v1.h)
- [实际宽度及 SID 数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_TOKEN_RESTRICTION_WIDTH_BUILD_V2/stdout.raw)
- [派生主令牌的启动拒绝](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_EXTERNAL_RAW_KEEPER_BUILD_V4/stdout.raw)
- [实际文件和父目录权限矩阵](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G2_EXTERNAL_RAW_KEEPER_BUILD_V4/thread-path-probe.json)
- [限制 SID 语义](https://learn.microsoft.com/en-us/windows/win32/api/securitybaseapi/nf-securitybaseapi-istokenrestricted)
