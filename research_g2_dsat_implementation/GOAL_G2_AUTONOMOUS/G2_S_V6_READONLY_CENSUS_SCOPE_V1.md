# S V6保护副本的单次只读映像取证

复用当前用户总授权和刚完成的RX副本回证，只启动该已核验S V6的既有`--census`分支一次。该分支在S正式入口、prepare_authority、Token创建、Guardian、P创建和formal_proofs之前返回，只枚举自身映像并查询文件身份。

固定命令为`D:\G2-CC02-FormalHostCode-V1\g2_native_supervisor_v6.exe --census D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_S_V6_READONLY_CENSUS_ACTUAL_V1.json`。原进程句柄用于PID、十进制FILETIME、映像、退出码和峰值核验；stdout/stderr原字节分别保存并在真实退出后确认普通文件EOF。

既有wmain计数与守卫保持。外层取证超过10秒时保留UNKNOWN并继续保管原句柄；本项额度保持一次。S正式模式、P/H/L/W、Job、凭据读取、ACL变更、保护副本修改和正式Native运行均为0。冷态映像与以前C5完整组件暖态映像分别登记；完整S角色与G4资格保持待证。
