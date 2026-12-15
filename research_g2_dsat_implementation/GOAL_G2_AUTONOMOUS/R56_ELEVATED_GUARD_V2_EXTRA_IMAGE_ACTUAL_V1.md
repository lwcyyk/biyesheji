# R56：提升守卫 V2 的新增映像停点

V2 诊断程序已在独立受保护目录发布并由普通进程复核，文件 **286957 字节**，SHA-256 `bbbd8d5f0866b4491798b2472be395b3e92f23fe09fc370a289fac6c0919caa2`。[发布](R56_ELEVATED_GUARD_PROTECTED_PUBLICATION_V2/publication.actual.json) · [独立回读](R56_ELEVATED_GUARD_INDEPENDENT_READBACK_V2/actual.json)

一次新的非正式提升对照中，守卫实际通过关联令牌类型与关闭检查：关联令牌为 `TokenImpersonation`、`SecurityIdentification`；108 项来源首态检查通过。同窗普通调用方的查询权限可用，复制句柄、进程写入／操作及改 DACL 请求均返回 Win32 5。该对照仍处于工具 Job，访问拒绝原因没有单独归因。[同窗普通访问回证](R56_ELEVATED_GUARD_LIVE_DIAGNOSTIC_V2/ordinary_peer.actual.json)

ROOT 非正式角色随后在预期映像集合检查处退出 1：预期 17 项均在，另外观察到 `C:\Windows\SYSTEM32\apphelp.dll`，当次路径元数据长度为 **678520 字节**。此文件当时未纳入守卫，尚无该次实际映像与已核文件同物的证明。守卫按原逻辑记录 `UNKNOWN_OR_FAIL`，没有完成来源末态复核；108 个来源柄和 19 个节记录关闭。外层因收到不足四角色回证而停止，原始结果保留。[提取的 ROOT 双流与审计](R56_ELEVATED_GUARD_V2_FAILURE_EXTRACTION_V1/actual.json)

此为不同源码 V2 的一次新诊断，V1 未重跑。额外文件的当前身份、完整摘要、权限及预算重叠仍需核实；正式发行者、完整动态闭包和联合 R1–R8 继续待证。正式 Native 启动 0 次、剩余 1 次。
