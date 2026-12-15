# R56 同对象描述符与 AccessCheck 组件

在 V277 后继中增加针对 R56 默认文件权限映射的固定调用：调用前复制 20–4096 字节的调用者描述符；通过原对象柄重新读取 OWNER、GROUP、DACL 描述符，只有字节与副本一致才调用 Windows `AccessCheck(MAXIMUM_ALLOWED)`。返回槽分别保存读取阶段、长度、比较结果、访问状态、授予掩码和错误。标准 Win32 接口与字节比较属于工程接线，未提出新的研究机制。

[首个合成文件回证](R56_ABI_ACCESSCHECK_COMPONENT_V1/actual.json)中，普通识别令牌得到的授予掩码 `1507775` 与 ctypes 参照一致；长度越界在派发前拒绝。描述符变化停止在比较阶段，文件柄无效和令牌无效分别记录 Win32 6。[第二个合成文件回证](R56_ABI_ACCESSCHECK_COMPONENT_V1/denied_actual.json)对单个新建夹具设置了拒绝读取数据的 DACL，所得掩码 `393216` 与参照一致，读取数据位为 0；相关文件柄和令牌柄均已关闭。该 ACL 修改限于这个新夹具。

描述符不匹配时，`access_reason=2`，`last_error=0`：后续调用方必须按比较失败处理，保留 UNKNOWN 或拒绝；不能把零错误码当作成功。该调用要求外层持续持有并保护同一对象柄和令牌柄。对调用中断，阶段仍处于派发中时须保留 UNKNOWN。

与原 SDK 直接对已取得的描述符调用 `AccessCheck` 相比，该候选另有一次最多 4096 字节的描述符读取及其调用费用；本调用还需最多 4096 字节描述符快照、4096 字节系统输出与 1024 字节权限缓冲同时存在。句柄、栈、Python 对象、计时和失败收尾的联合费用须另计。这些数值属于局部上界，尚未证明正式 R1–R8、32 MiB 或 R5 全链上界。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [候选 C 源](R56_ABI_ACCESSCHECK_COMPONENT_V1/g2_platform_abi.c) | 36156 | `3d3b3deeb92f2e10110dae8e673cdfe9fc2b42f239d08eda3c990da87119516a` |
| [组件二进制](R56_ABI_ACCESSCHECK_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd) | 30720 | `538a55364f8d2a88bef28a39479c1f5651983dfc58314f8774e9aca41bd9ab4e` |
| [允许路径与失败对照程序](R56_ABI_ACCESSCHECK_COMPONENT_V1/component.py) | 5362 | `7b9eef8e44d5a825fb62823211cd09145ef8bcda0f38c5a6e9474485378e6a73` |
| [拒绝读取对照程序](R56_ABI_ACCESSCHECK_COMPONENT_V1/deny_component.py) | 4811 | `7414582273fceb461d9be7609c34c9fb8311339d695e866322730e753472dc67` |

MSVC `/W4 /WX` 编译退出 0。提升角色链、目录对象、ACL 变化的竞争场景、R56 SDK 接线及新二进制所有继承接口的完整验收仍待证。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
