# G2 当前主任务状态 V13

Goal服务active。本轮为实质进展：核实了P37的8KiB失败容量缺口，并修复独立S向固定Python3.12传递期限起点时的时钟域错误。CC02正式两案156 PASS、Root7/S11加载前保管228 PASS均复用。正式Native、R56 14/20、原28/54仍0；原目标保持INCOMPLETE。

## P37新增证据

旧ZIP基线与P4的Evidence/main/canonical/Bus及控制器尾部AST一致，旧28行矩阵分支关系可复用。本轮三个隔离解释器只调用抽取main/Evidence/尾部或最小表示替身，完整admit/controller/Native及实验参与者均未运行。原sys.__excepthook__输出保存为原始文件，父方原创建柄核PID、出生、终态和退出1。

| 具名投影 | P内存产物前缀 | 原stderr实测 | 加本行生成协议后的条件R6（父报告前） |
|---|---:|---:|---:|
| 16条最短记录的首H帧表示 | 551403（该列不作可达性主张） | 15172 | 只用于表示下界 |
| 首Witness写失败＋后续关闭失败 | 551403 | 500915 | 1223068 |
| 晚Receipt fsync＋关闭失败 | 1062969 | 496800 | 1730519 |

最小帧wire3366字节，P37的raw_stdout_hex及ReadFile payload_hex已分别至少占2份hex，即13464字节。对当前S.outer_stderr_cap8192，表示下界至少缺5272；该样例完整呈现缺6980。成功走到H首Child帧之前，仅构造/自身身份/已收Bootstrap/创建O就有至少16条完成Native记录，spawn另计。构造中的更短数值仅作长度下界，原数值状态的真实可达性没有被宣称。正式Native实际超限保持UNKNOWN。

完整投影改用6152原文对及18字符时钟角点；其余宽型参数仍是源型条件状态，完整失败包络继续false。P在Bus初始化中也设置ROLE_BUS，raw与IO两份表示不能漏计。当前8KiB外层stderr份额需先修订，正式运行继续停在容量门。

## 发现并修复的时钟域错误

固定解释器只读实测monotonic实现GetTickCount64，perf_counter实现QPC。同次样本：monotonic185373.375、QPC185373.410169，偏差约−35.169ms。S12原policy_instance却把QPC域C.epoch写给P.external_start_monotonic。P的内部20/25/30秒使用time.monotonic，因此原传递不具同域来源资格。

S13在读取准入输入及P初始化前，用现有计数器采集GetTickCount64，并照CPython3.12原pytime.c的int64纳秒与volatile double换算生成Policy值。原外部QPC监督、期限数字和P4函数保持；宽限增加0。记录原tick、QPC包围点、来源标签与换算值。超出有效int64纳秒范围或小于1秒的启动资格直接拒绝。

Root9只绑定S13实际PE和新增API表；新版本尚未发布或正式运行。12个换算边界向量通过（7个有效值逐bit相同、5个拒绝），现场C采样185950.312位于固定Python两次monotonic读数185950.296/185950.328之间。内外两个原创建进程均确认退出0，Win32调用仅用于只读身份/时刻查询，Job0。

参考源码来自CPython v3.12.14 GitHub：pytime.c的GetTickCount64分支、溢出拒绝、AsSecondsDouble，以及timemodule.c的get_monotonic。参考源和实测get_clock_info分别留存；PE编译溯源的完整G4不由下载源单独证明。

18字符时钟定价的正确前提已改为：成功monotonic的int64纳秒≤2^63−1，秒数<1e16，且本次起点≥1；固定repr最多17有效数字，区间内最多18字符。旧“monotonic来自QPC频率”的说明已失效，由本项更正；原报告字节保留。

| 后继 | 字节 | SHA-256 | 状态 |
|---|---:|---|---|
| S13源 | 110247 | d0bdab8ebccb0bf0fdb19e3bb4708b1a73f1854034ddf0ee99e9bb54dd02e9b0 | 严格构建、纯换算核验 |
| S13 PE | 270848 | 7b237aaff4060f7d43448739b656ad7c61d28fe27fa4645728fe8834d98fda34 | 未发布、S入口未运行 |
| Root9源 | 31918 | 25b55e7abf6e625073d43e0cce83d06fa1881dc228d41d66dfffc78120ffa503 | 严格构建 |

Root9 PE的实际长度/摘要见G2_P37_CLOCK_PROGRESS_RECONCILE_ACTUAL_V1.json。Root7/S11实证、Root8/S12和全部旧文件保持原字节；P4保持1fe50e…原源码。

## 更新后的报告及同次预算

原编码器核算已随S13/Root9重做，新S上界257256、存储余4888，Root上界215752、余46392。头部收敛有限审计扩大到两种公式的全部base≤262144，共1502352995状态；最多6次，原8轮保持。输出中S12/Root8标签表示原递推公式族，实际编码函数和当前源码摘要另有锁定。

另核两个有条件的晚失败父报告盒：S173401、Root103013。条件包括无产物收集、限定模块及关闭数、Root路径和登记/trace上界等；它们尚未成为生产资格。即使再假定更小控制前缀65536、后缀8192和小摘要份额，已列晚失败合计2100482，对2MiB仍有3330字节证明缺口。该值基于Root8/S12条件盒，当前后继元数据还需相应计价；实际超限仍UNKNOWN。

V12正常候选份额2083840及13312余量仍能支付新增报告字段，其正常需求投影更新为2025301、对2MiB余71851。候选仍未安装，完整失败域和其余资源资格保持false。时钟获取新增1次selected、6次已包装native入口、3次QPC及8字节标量元数据计价，原32MiB/2MiB保持。

## 直接下一门

1. 关闭晚失败父报告/控制前缀的同次上界及尚缺3330字节，再覆盖早期、组合、格式化和reader错误族；8KiB stderr修订须与全体预算一起冻结。
2. 完成错误导入/读取、完整CLR/PSRP及R1–R8；两份扩展来源引用精简尚未激活。
3. 将Root9/S13与V6后缀绑定实际保护对象及独立派发，依原顺序执行正式Native、R56和原回归。用户持续授权有效，当前停点是技术证据门。

本轮新增研究候选0、分离主张0、虚构SHA表决0。未改原文、ACL、预算或旧来源锁；历史内容以快照和前摘要守卫保留。核心证据：G2_P37_CURRENT_FORMAT_ACTUAL_V1.json、G2_CLOCK_CONVERSION_SANDWICH_ACTUAL_V1.json、G2_CURRENT_REPORT_ENVELOPE_ACTUAL_V4.json、G2_P37_CLOCK_PROGRESS_RECONCILE_ACTUAL_V1.json。
