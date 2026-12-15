# 从创建起受保护的正式根

旧 Archive 曾授予普通账户完全权限。输入实例为该普通账户在收紧 DACL 前取得的 WRITE_DAC 能力。度量为收紧 DACL 后能否排除所有历史写能力，以及所需的外部回收动作。当前通用原地硬化方法改变后续访问检查，既有能力仍须独立回收或证明不存在。若保留同一对象，要额外查清或撤销既有能力。候选复用合成验证的 CREATE_NEW 加创建时保护描述符，在此前不存在的同卷根建立正式槽，预测普通账户从未取得该根的写能力。创建碰撞、父链可删除子项或普通令牌写权限检查通过，都推翻该资格。

新根选择 D:\G2-CC02-FormalRecovery-V1。已读 D 盘根的权限表，Authenticated Users 的本层权限不含 FILE_DELETE_CHILD，且所有者为 SYSTEM。后续使用真实普通令牌验证其有效拒绝，不从该表单独宣布实际隔离通过。

S 增加 ApprovedAttempt.archive_identity，默认仍为原根身份。Supervisor 的 Grant 检查和同卷检查改用该受信计划字段。这样原调用者继续取得原默认行为，新宿主可以绑定新根的实际 File ID。既有 Grant 形状和记录协议保持其原规格。原 S 完整字节先归档，P 与 R62 的冻结拒绝位置继续按原 SHA 和 AST 验收。

P 的解释器选用现有 C:\Program Files\Python314\python.exe。该目录、映像和 python314.dll 的当前 Owner 为 SYSTEM，ACL 给普通用户与应用包读取执行权限。后续核源码闭包、实际映像、AppContainer 加载和普通令牌写入拒绝。该选择避免把曾由普通账户可写的运行包作为新的信任起点。

本次接线沿用研究者的持续授权。SourceLock 追加原 S 与新 S 的关系，实际根、配置、Source SHA、所有权和逐案 Grant 均重新绑定。两案实际验收仍要求完整原件、后置 L、一次消费、原始流和独立进程恢复。
