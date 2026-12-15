# G2 当前主任务状态 V58

Goal active。CC02 正式两案 156 项 PASS、V57 的当前 Root16/S19 真实来源保管区间及全部历史回证继续引用。正式 Native、原 R56 14/20/12、原 28/54 回归与正式额度消耗均为 0，剩余正式额度 1。

## 本轮新增证明

原 P 的显式协议异常进入 failure 后，诊断成功时 local_ok 为 false，controller 返回 1；后续原异常组路径同样排除成功返回。S19 与 S18 的 run_subject 完整函数字节一致，P 非零退出门在归档读取之前。由此得到明确 P 非零退出条件下的 NO_ARTIFACTS 分支。仅有 W 故障的历史情形继续保留独立判定。

使用原 canonical、Bus.send、unwrap 做纯内存序列化，4096 字节 W stderr 的 L 失败帧体为 17104，经过 H relay 后为 35328。命名失败分支的 P 条件源投影为 3106976。只替换该 P 投影并扣除有独立前提的 S 分支差 520200，局部联合上界为 33595656，相对 32MiB 有 41224 字节证明缺口。其他失败费用继续待证，实际超限 UNKNOWN。条件上界各角的同次可达性保持独立。

保护 python312.dll 的实际 PE 静态链已核对：PyImport_Inittab→time initializer→PyModuleDef→monotonic 方法→GetTickCount64→有界 signed64 纳秒乘法→溢出错误或除 1e9 后生成 PyFloat。当前方法 RVA10b06c、共享时钟 RVA10b274、IAT28e530。18 字符条件数值界已有该机器路径依据，活体 builtin/IAT/provider 全区间资格与全部 G4 继续待证。

## 后续工程入口

原 P 命名 Native 配额的敏感性表已保存，200 至 188 仅为计算，全部未选定、未应用。全失败分支、H/L 读取与隐式诊断、ABI/分配器/finder/CRT 及外层 CLR/PSRP/收集器费用仍需联合封闭。八个默认 null、2MiB 证据及 32MiB 源预算保持。旧 AV 中止测试重试 0。

本轮工程源码修改 0、研究新机制及分离主张 0，正式 G2 整体验收 INCOMPLETE。
