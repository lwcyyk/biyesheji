# G2-R59：完整输入与Producer域

已映射30类输入和八组显式Producer。完整外部/runtime输入域仍缺界，字段级缺口已具体定位，见R59_COMPLETE_INPUT_DOMAIN与COMPLETE_PRODUCER_MANIFEST。

## 源级可证输入上界

| 输入或对象 | 可核上界及范围 |
|---|---|
| 原始Policy/Approval | 每份直接read_input默认≤2,097,152字节；成功读取后仍需各层门。json.loads字节接口可识别UTF-8/16/32，代码没有UTF-8独占门。 |
| 两份原文hex | 合计≤8,388,608字节，只描述各原始读取cap诱导的松界，完整执行还受其它门。 |
| Source/Python/实施授权 | 固定SHA，分别66,268、107,312、24,555字节；每role直接复读。 |
| 运行来源目录 | K≤4096，目录长度和≤32MiB；实际必需K及物理加载闭包未得。 |
| run_id/nonce/digest | 成功路径分别64、64、64个ASCII十六进制字符。 |
| Native身份/返回 | DWORD数字最多10位，uint64最多20位；图像缓冲32768个UTF-16单元，JSON字符串安全松界196604字节，依赖Win32 ABI前提。 |
| Pipe消息 | body≤65536，长度头4字节；无效头在读body前拒绝。 |
| Native记录 | 在有限时钟/标准ABI前提下，单记录紧凑JSON≤284+digits(N)；全log仍依赖role的未批准N。 |
| sys.version、完整异常/stdio、外部尾部 | 记录来源与约束缺失，INPUT_LENGTH_UNPROVEN；没有用本机样本长度作全域界。 |

Policy未限制所有额外字段，也没有限制JSON末尾空白。更严格的字段白名单也会保留末尾空白这一扩张通道。容量证书只按source/scenario及approved_limits核对若干声明，没有机器核验的完整raw长度/输入域绑定。

## 八组Producer与副本

A：原Policy和Approval→raw→hex→SOURCE_AND_PLATFORM_LOCK。B：RELAY与四份底层native_prefix。C：实际pipe碎片→raw缓冲→read/write IO journal。D：Native、收到帧和Stop事件→Witness。E：进程/Job/成员/报告、Native_P与IO副本→身份表和OWNERSHIP_LEDGER。F：主异常、清理异常、原始IO前缀和ExceptionGroup。G：CPython/线程/loader/CRT的stdout/stderr。H：外部启动前输入档案及P最后Receipt之后的退出尾部。

每组给出了输入、变换、实际文件、序列化次数和确认点。前八组显式接口已定位；G/H及隐式加载/退出具体实现尚未闭合，因此完整ALL_PRODUCERS_ENUMERATED仍为UNPROVEN。

## RELAY有限深度证明

令l_i为第i层JSON原字节长度。一次成功解包须包含2(4+l_(i+1))个hex字符和至少2字节的字符串引号，故

`l_i ≥ 2 l_(i+1) + 10`。

JSON转义或UTF-16表示只会增加这个下界。成功内层至少为2字节对象，所以d层后

`65536+10 ≥ l_0+10 ≥ 2^d(l_d+10) ≥ 12·2^d`。

由49152≤65546<98304，得 **d≤12**。这是有界有效帧的深度上界，未声称紧性。

固定正常角色程序还有更强语法：W_s只发一次READY，L_s包装一次，H_s再包装；P四帧深度为0、1、2、0。因此该固定正常域深度≤2，P外层RELAY两份、嵌套封套合计三份。它通过真实调用点语法推导，未把Child数量直接代换成深度。

深度有限没有给出总字节保证。成功发出的native_prefix只是完整帧中的一个子值，携带字节≤F；canonical先于长度检查，完整待构造log、被拒绝candidate和失败错误图仍需要独立界。

## 正常帧副本的必要费用

令T为P收到四帧的完整wire总字节，d_i为对应解包事件的紧凑JSON字节：stdout.raw保留T；Witness的wire_hex保留2T及事件Σd_i；IO read journal保留至少2T；身份表child_reports再保留Σd_i。因此完整正常P文件至少需要

`L_A + 5T + 2Σd_i + 其它非负开销`。

每次真正relay/pipe写入还单独计入累计写入量。输入raw、序列化、pipe接受、文件返回、协议确认/未知和RAM副本分开；可读前缀没有自动升级成可靠持久化。
