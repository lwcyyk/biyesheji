# P固定控制报文预留的后继实现

使用已冻结的G2_P_CONTROL_WIRE_BOUND_ACTUAL_V1.json与G2_P_NORMAL_IO_COUNT_ACTUAL_V1.json。它们对当前代码证明：剩余P.control=4时，Bus.send在第五次发送的序列化和写入之前停止；原三个报文结构的最大线长度920，最多四次共3680字节。报文头与正文均使用原canonical，完整Hex及原字段保持。

本项为成熟的固定报文计价落地，新增候选研究机制0，创新或通用算法分离声明0。只新建一个P后继源，调整SELF常量、controller的四条控制预留表达式，并增加一个纯头部/固定正文容量计算helper。helper按实际固定Python版本、Windows build及DWORD/FILETIME身份宽度计算，要求meter.role=P和扣除S后control恰为4。其余函数AST、原拒绝门、正常/失败证书要求、2MiB/32MiB、Native与R/O/I保持。

新目标为D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification_zip_control.py，未来保护路径D:\G2-CC02-FormalHostCode-V1\g2_native_job_zip_control_v2.py。当前ZIP V1、R62基线与历史证据原样保留。

同时从S V7只派生PROGRAM_PATH和相应冻结程序SHA到S V8，保持其它字节。先写P并固定实际SHA，再写S，杜绝未定摘要。静态解析、AST差异、同一纯报文源的内存尺寸对照和静态构建后，仅准备新RX代码输入；原main、admit/controller及正式Native执行为0。完整来源和R1–R8仍待证，不生成虚假的生效证书。
