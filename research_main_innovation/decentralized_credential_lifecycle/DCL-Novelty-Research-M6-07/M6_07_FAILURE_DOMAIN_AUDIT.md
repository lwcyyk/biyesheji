# M6-07 故障域审计

2026-11-18，Asia/Shanghai。**`SECOND_FAILURE_DOMAIN_NOT_AVAILABLE`。** 当前已配置资源中有网络地址线索，尚无具名、获准用于 DCL 且可证明独立失效的第二处存储。复核了 M6-06 故障域原件与证据清单中的 SHA-256，摘要为 `78bb0763921668f4f47ea2ec43ea764395dfc8018369332e670c332c165d267f`。M6-06 的本机实验验收 `M6_06_EXPERIMENT_COMPLETE` 和既有分离裁决按原范围引用。 [M6-06 故障域原件](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-06/lab/evidence/I_AB_EXTERNAL_FAILURE_DOMAIN_AUDIT.json>) · [M6-06 分离裁决](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-06/M6_06_FINAL_SEPARATION_DECISION.md>) · [研究状态](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research/GOAL_STATUS.md>)

## 只读发现结果

| 来源 | 实际读回 | 资格判断 |
| --- | --- | --- |
| Windows 与运行中的 Ubuntu-24.04 Docker 客户端 | `docker context ls` 和 `docker context inspect` 只列出 `default`、`desktop-linux`。Windows 分别为 `npipe:////./pipe/docker_engine`、`npipe:////./pipe/dockerDesktopLinuxEngine`。Ubuntu 读回也是本地 socket 或 pipe，当前进程无 `DOCKER_HOST` 覆盖。 | 两个已配置 context 仍指向本机。 |
| 本机物理设备 | `Get-Disk` 见在线 NVMe 磁盘 0，容量 1,024,209,543,168 字节。`Get-PhysicalDisk` 同样只见一块 SSD。C: 和 D: 分别为磁盘 0 的第 3、4 分区。 | 未发现第二块可见物理磁盘。 |
| Windows 已连接网络存储 | CIM 的网络盘数为 0，`Get-SmbMapping` 为 0，PowerShell 网络驱动器数为 0。`net use` 退出 0，未检出 UNC 映射。 | 已映射存储中无候选。`Get-SmbConnection` 返回拒绝访问，未映射 SMB 会话状态未知。 |
| Ubuntu 网络挂载 | `findmnt` 读取当前挂载类型。未检出 NFS、SMB/CIFS、SSHFS、rclone、DAV、Ceph、GlusterFS 或 virtiofs 存储挂载。 | 未见可沿用的网络挂载证据。 |
| Windows OpenSSH 配置 | 14 个显式别名均有非回环地址提示。只选取 `Host`、`HostName` 及代理声明作本地核对，配置槽位没有 Include。 | 14 个别名是待识别线索，实际主机身份、物理存储和 DCL 授权范围均未核实。 |
| Ubuntu OpenSSH 配置 | 用户配置未检出，系统配置有 Include。标准 `/etc/ssh/ssh_config.d/*.conf` 检查未列出显式别名。 | 无已识别的 DCL 主机。 |
| 云与其他配置 | 在受检 Windows 和 Ubuntu 命令路径未发现 AWS、Azure、Google Cloud、OCI、DigitalOcean、阿里云、Hetzner 或对象存储客户端。检查的常用配置位置未发现对应配置。两侧的 `kubectl config get-contexts -o name` 均无条目。Codex 只列出默认云配置，未提供具名试验主机或存储身份。 | 未发现可绑定到 DCL 的云主机、对象存储或集群配置。 |
| 既有 DCL 授权记录 | 定向查找 M6-03 至 M6-06、Goal 审批材料及既有裁决中的远程授权和相关别名。未找到把具体别名绑定到本实验及存储故障操作的记录。 | 当前授权覆盖本轮有限只读发现，远程写入及故障注入仍待具名批准。 |

Windows SSH 别名为 `pi`、`ubuntu`、`server50`、`server`、`ri-client`、`ri-management`、`ri-norn-a`、`ri-norn-b`、`ri-r1`、`ri-r2`、`ri-r3`、`ri-authdns`、`ri-monitor`、`ri-test` 。这些条目对应 12 个去重后的字面 IP 地址，均未与本机当前网卡 IP 匹配。地址和别名仅表明配置的连接目标。

## 八项资格对照

| 条件 | 第一故障域 A 的已知证据 | 第二故障域 B |
| --- | --- | --- |
| Host identity | Windows 本机与 Docker Desktop。 | 只有 SSH 配置别名，实际主机未读回。 |
| Storage identity | Windows 磁盘 0。M6-06 两业务卷共享来宾 ext4 块设备 `8:64 /dev/sde`。 | 物理设备或存储服务身份待证。 |
| Failure domain | 当前两个业务卷受同一来宾块设备影响。 | 与本机 NVMe 的独立性待证。 |
| Persistence | M6-06 有真实原生提交与服务恢复后读回。 | 原生持久提交能力及合同待证。 |
| Network | M6-06 本机隔离网络与网关。 | 仅有地址提示，实际路径与失联行为待证。 |
| Administration | 本机既有试验授权。 | 目标责任人与试验授权待证。 |
| Isolation | 独立命名卷、同一来宾块设备。 | 共享卷、共享 VHDX 或共同后端关系待证。 |
| Recovery | 本机服务恢复和原件读回已取证。 | 独立故障后的恢复及原件读取待证。 |

当前范围为本地配置读取与存储枚举。远程登录、远程写入、服务状态变更和故障注入均为 0 次。已配置别名需由用户指明实际用于隔离试验的对象，下一次核验以该具名目标为范围。 [M6-06 部署与存储拓扑](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-06/M6_06_ENVIRONMENT_AND_DEPLOYMENT.md>) · [第二故障域输入表](<D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-Novelty-Research-M6-07/M6_07_SECOND_DOMAIN_REQUEST.md>)
