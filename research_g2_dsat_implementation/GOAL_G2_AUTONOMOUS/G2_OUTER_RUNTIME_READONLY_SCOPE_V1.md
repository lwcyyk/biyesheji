# 既有PowerShell外层的运行时来源只读盘点

现有外层观察器使用PowerShell、Add-Type及托管FileStream/SHA。其CLR/托管隐式来源费用保持未证。本项在Windows PowerShell5.1和当前Codex自带pwsh中各执行一次同一只读盘点：复用原C5的Add-Type声明，做自身小文件SHA及运行时元数据查询，枚举本进程native modules和已加载managed assemblies。

逐文件只查询路径、长度和卷号/File ID，以物理身份去重；文件正文完整哈希未执行，未知身份保留UNKNOWN。对“每个当前已识别代码提供者都需完整读一次”的编译方式计算条件来源价格，允许识别其是否与原32MiB预算相容。该条件价格不构成所有通用方法的下界。

只创建两个具名JSON盘点回证及原输出，不启动S、P、H/L/W、Job、测试、正式Grant/Attempt或凭据读取，不改ACL/系统配置。完整G4/R1–R8继续待证。新增研究机制0，本项只决定既有外层实现能否沿用。
