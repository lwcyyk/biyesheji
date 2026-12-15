# S的Python3.12时钟域修补

只读实测：固定Python3.12.14 monotonic实现GetTickCount64，perf_counter实现QPC；同次样本两域差约35ms。S12把C.epoch（QPC秒）写入Policy.external_start_monotonic，未建立P内部期限使用的同域起点。正式Native尚未启动，该分支尚未运行。

本项为通用运行时兼容性修补，新增研究候选0、研究分离主张0。S13在任何P初始化和准入输入读取之前，用原API计数器采集GetTickCount64。以CPython3.12原pytime.c中的同一纳秒换算和volatile double除法生成Policy数值，保留原QPC外部监督域，分别登记来源、原tick及其QPC包围时点。有效tick范围至少1000且乘1000000可存int64；超界准确拒绝。P4原文、函数与所有期限数值保持，额外宽限0。

Root9仅绑定S13实际二进制和新增API表/存储字节；保留原出生Job、返回槽及保管。S13在本轮不发布、不正式运行；只做严格构建、纯换算内存向量及固定解释器的只读时钟比较。不创建实验Job或正式P/H/L/W，不读凭据或原件。

CPython源码另证明成功monotonic以int64纳秒返回/溢出拒绝，成功正值≤(2^63-1)/1e9<1e16。目标机已有起点≥1，repr最多17有效数字、区间[1,1e16)固定形式最多18字符；原18字符定价可在这一修正前提下继续使用。QPC频率不再作为Python monotonic的来源证明。参考源码与真实运行时实现分别留存，不把下载源本身宣称为发布DLL编译溯源已完成。
