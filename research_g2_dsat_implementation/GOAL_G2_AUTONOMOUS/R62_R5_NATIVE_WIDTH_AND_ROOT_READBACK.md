# R5 原始额度、Win64 原生字段与显式生效限制

本轮把此前的正整数表示域疑点推进到真实 ctypes 缓冲区检查，并核对旧 R56 外层的读回谓词。正式 R5 需要贯通三件事：批准的原始数值保真、可无损进入原生结构、实际启用的限制与原值相合。没有设定或创建任何实际 Job。 [上一轮嵌套上限的数学模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_NESTED_JOB_MEMORY_LIMIT_PROOF.md)

## 1. 固定源码的实际字段

R62 对每个角色的 `commit_bytes`、`working_set_bytes` 和 `tree_commit_bytes` 使用真正的正整数类型判定。本轮隔离执行该原谓词，提取冻结 `Native.__init__` 中实际声明的 `IO`、`BASIC`、`EXT` 结构和原 `job`。使用当前 Win64 ctypes 完成赋值和读取，只在系统调用边界设内存替身。实测 `c_size_t` 是 **8 字节**，原 `EXT` 是 **144 字节**，两个内存限额偏移为 **112、120**。没有导入或运行完整 R62。 [原正整数门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:286) · [原 ctypes 结构](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:487) · [原赋值和调用边界](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:625)

| 给原谓词和结构赋值的替身额度 | 原前置谓词 | 原生字段的实测结果 |
|---|---|---|
| 64 MiB 与 128 MiB | 通过 | 保留原值 |
| 两项均为 \(2^{64}-1\) | 通过 | 两个八字节字段均为全 1 |
| 两项均为 \(2^{64}\) | 通过 | 两字段均成为 **0** |
| 原 64/128 MiB 各加 \(2^{64}\) | 通过 | 与未加值生成 **逐字节相同** 的 144 字节结构 |
| 两项均为 \(2^{53}+1\) | 通过 | ctypes 精确保留 **9,007,199,254,740,993** |
| 把应为正整数的角色提交项设为布尔值 | 拒绝 | 未到结构赋值 |
| 仅改变逻辑工作集数值 | 通过 | 此处同一原生提交结构，不反映工作集额度 |

原 64/128 MiB 与加 \(2^{64}\) 的对应结构 SHA-256 都为 `5fd25eb9e1cd80b563e7688b99d36fe3c2c46d949e19e2323c9138f8ddd9f77c`。因此读回的原生数值或结构摘要都无法独立恢复之前批准的 Python 整数。测试没有调用 Windows 设置 API，尤其未推定真正传入 0 时系统会放行、报错或产生何种资源后果。工作集字段只改变逻辑输入，不能从这一实际提交结构读回。 [Windows 两类提交限额的启用条件](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information)

## 2. 原文到数值的独立一关

在原生位宽内仍有独立的转录风险。用当前 binary64 JSON 解析器对原数字 **9,007,199,254,740,993** 做解码后再序列化，得到 **9,007,199,254,740,992**。作为十进制字符串传输则保留原值。这是实际的数位丢失见证，说明不能从经过 binary64 的汇总回写重建原审批值。原 R62 的 Policy 仍须使用其既定整数类型和完整原字节摘要。外置证据可用已审核的精确整数表示，但直接把 Policy 的整数改为字符串将无法通过原类型门。不能静默改写已批准的材料。 [原批准原文绑定](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:208) · [同类 64 位时刻回写实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LIVE_CLOCK_OBSERVER.md)

对真正要进入 `SIZE_T` 的量，在当前 AMD64 路径中，正整数只在 **1 至 \(2^{64}-1\)** 内无损进入字段。真实范围还须符合机器、角色、树、初始分配和时间条件；能装入字段仅为必要条件。若先取最大值再赋给无符号字段，原先的正整数验证无法补上这项范围证明。正式记录应绑定原文、解析后的精确值和实际将提交给已核 Job 的值。真实读回应由同一已核对象核验标志、宽度和实际额度，不能只对后来显示的十进制文本做核对。 [上一轮 Job 读回差异](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_NESTED_JOB_MEMORY_LIMIT_PROOF.md)

## 3. R56 的现有读回范围

另外提取旧 R56 外层的 `ROOT_CONTAINMENT_UNCONFIRMED` 纯谓词。两个数值相同的合成根限制输入，一份带 `JOB_OBJECT_LIMIT_JOB_MEMORY` 位，一份缺少，原谓词两者均接受。加旧禁止的 breakaway 位或令额度超过声明上限，则被拒绝。测试只核了该读回谓词，未测试旧 R56 真实票据或上游是否已独立证明 `ROOT` 实际内存限制。这表明沿用 R56 的目录、监听及来源方法时，正式 R62 仍需明确谁提供并验证实际启用的整树聚合限制。单凭该旧读回的内存数字不能补足。 [旧 R56 外层检查](D:/毕业设计/auth-lifecycle/scripts/run_r53_local_main_host.py:888) · [Windows 字段启用语义](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information)

下一项是以已冻结的数值、Job 层级以及 P、W 出生条件，核定实际可提交审议的额度与读回责任。原生资格依正式主体、R1–R8 和独立执行权源。本轮未改工程源码、未提交实际 Policy 或 Approval，也未签发 Grant。
