# CC02 原生宿主的单笔 SHA-256 与精确读取

## 可证伪的分离声明

输入族为当前固定原生宿主和同一只共享读的托管程序集原件。取本机已锁 35,328 字节 DLL 作实例。现行通用路径先按原柄取长度再读正文，并用七个 CNG 入口取得 SHA-256。最强常规方法在已知精确宽度时末笔附加一个 EOF 字节，同时使用系统已定义的 SHA-256 伪算法句柄与单笔 BCryptHash。候选采用这一方法。预测完整原件在文件和元数据调用 5→4、CNG 明示调用 7→1 时得到同一实际验收，原柄关闭仍一次。短一字节、长一字节和等长错字节不得通过。允许同样定长数据和本机 CNG 原语的成熟办法可达到相同成本。

度量是实际明确发出的文件请求、末字节、完整原 SHA、原物理规范路径和类型、CNG 入口和原句柄关闭。Windows 10+ 的伪柄数值和 ABI 由本机 Windows SDK 核对，编译目标与本机条件一致。CNG 是否计入 R2 文件／元数据／进程项仍单列，不能用加减哈希调用掩盖其他漏项。只用真实原托管原件和本轮自有临时错配件，测试夹具不调用工作 Runner、四阶段或加载未经批准的目标。


## 实测结果

35,328 字节原件通过。文件和元数据请求从 5 次减为 4 次，SHA-256 的明示 CNG 调用从 7 次减为 1 次，文件读请求从 35,328 增至 35,329 字节。原柄关闭保持 1 次。短一字节、长一字节及等长错误内容分别拒绝。CNG 单列。文件净减 1 次已经纳入 V15 的 889 次条件账。[原始测量](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_NATIVE_HOST_SINGLE_HASH_ACTUAL_V1.json>)

LoadLibraryExW、GetModuleFileNameW，以及托管身份门的 IsProcessInJob 和两项 GetTokenInformation 必须另行计入工作账。令牌包装及辅助加载继续逐项核算。[当前原生入口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_EMBEDDED_TPA_V8.cpp>) · [当前托管入口](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_HOSTED_RUNNER_FIXED_ENTRY_V6.cs>)
