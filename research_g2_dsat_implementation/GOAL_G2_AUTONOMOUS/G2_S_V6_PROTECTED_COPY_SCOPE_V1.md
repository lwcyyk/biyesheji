# S V6新保护副本准备

现有用户总授权已覆盖必要源码、保护副本发布及环境准备。本项只把已经构建的S V6发布为新的只读可执行输入，旧V5及所有历史原件保持。

源：G2_NATIVE_SUPERVISOR_BUILD_V6/compile01/g2_native_supervisor.exe，253440字节，SHA-256 49ad025c86f7867b3529a374bd4844d019cab6bc6a5c05ae80f2ef0435f3a76c。

目标：D:\G2-CC02-FormalHostCode-V1\g2_native_supervisor_v6.exe。最多一次CREATE_NEW发布；既有同名对象存在或身份不明时保留现场并停止。复用原发布SDK，核验实际管理员、代码父目录、同一卷号/File ID回读、完整SHA、BA所有者、保护DACL及普通角色的RX和无改写权限。只给新叶子设置原RX描述符，既有目录ACL保持。

一次提升准备器负责这一新文件的创建、发布和回证。日志、原进程句柄和真实退出由外层保留。凭据读取、S V6执行、P/H/L/W、R/O/I和正式Native启动均为0；完整G4与R1–R8保持待证。此准备作用于后继S代码输入，正式Native的2MiB证据及32MiB来源读取额度保持原值。
