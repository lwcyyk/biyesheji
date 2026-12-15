# S V3：原始字段、辅助native与外侧原句柄

本项延续既有标准Win32工程移植。新增研究机制与创新分离主张为0；通用方法采用相同接口，创新差距0。保留C1/C2与历史原字节，新增V3源码／配方／保护副本。

V3只补齐现有S协议的缺项：S实际PID、创建FILETIME、映像、primary类型／elevation／integrity；child实际primary字段；QPC频率、epoch和tick；Guardian提交、读回和最终结构原字节；S自回报前的真实内存峰值；显式辅助native逐次计费。正式P、R/O/I、barrier、终止场景与8份原产物保持。

R2分列selected操作与全部源码具名native入口。一次CALL成功路径包含3个QPC、SetLastError、主API、GetLastError共6个入口，逐次在发出前收费。独立now及启动QPF另计；工作／收尾分别准入。R1时钟及R2 native分量保持独立记账。CRT／loader内部调用仍有独立未证范围，按事实登记。原2MiB、32MiB、10000明示I/O及默认八类null保持。

外侧只读观察器复用启动S时返回的原Process.SafeHandle，查询真实PID、创建／退出FILETIME、退出码、映像和lifecycle峰值，记录单调时钟边界和自己的新增费用。源和manifest精确绑定；失败保留UNKNOWN、原文件和原额度状态。观察器所在既有工具基础设施的身份、源码、runtime资格与增量费用分别列明，完整G4及全局资格继续待证。

必要验收用一个新版本的固定七字节组件，正式Native／R56／28/54为0。新字段、native收费、足额／不足额静态准入和实际原句柄观察完成后，再合入联合包络；完整数学与执行资格保持原门，不自动签发完整证书。
