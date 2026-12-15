# M6-06 运行环境和实际部署

2026-11-18，Asia/Shanghai。**Docker Engine 已恢复，两处应用和实验网关已实际部署。** 本轮执行 docker desktop start --detach --timeout 20。启动前无 Docker 后端进程或可用 Server，本轮启动后 docker version 与 docker info 均退出 0。未出现需用户处理的 UAC 对话，未安装、升级或重置 Docker，未注销 WSL 发行版。 [启动和 Engine 验收原件](lab/evidence/DOCKER_RECOVERY.txt)

| 实际验收项 | 观测值 |
| --- | --- |
| Docker Client／Server | 28.5.1／28.5.1，Docker Desktop 4.50.0 build 209931。 |
| context 和 endpoint | 当前 desktop-linux，npipe:////./pipe/dockerDesktopLinuxEngine。default 仍为另一已配置命名管道，未改变 context。 |
| 环境覆盖 | DOCKER_HOST、DOCKER_CONTEXT、DOCKER_CONFIG、DOCKER_TLS_VERIFY、DOCKER_CERT_PATH 在预检进程中均未设置。 |
| WSL | 预检 Ubuntu-24.04、Ubuntu-22.04、docker-desktop 均为 WSL2，预检时停止。复验 docker-desktop 和 Ubuntu-24.04 为 Running，Engine 内核为 6.18.33.2-microsoft-standard-WSL2。 |
| 资源和存储 | 32 CPU，15.27 GiB，overlayfs 和 containerd snapshotter，cgroup v2，Docker Root Dir /var/lib/docker。 |

## 版本和隔离

| 组件 | 实际版本／linux-amd64 官方 manifest SHA-256 | 业务数据边界 |
| --- | --- | --- |
| OpenBao | 2.4.4 / 01bdba095690b1fe7cc1ec956ca422cfe01fd9a994ea28d9a6a2f84886dc9569 | 独立应用进程，Raft 目录 /openbao/data 和命名卷 dcl-m6-06_bao_data。 |
| Gitea | 1.25.5 / 301a793e34be8c6295d982e508b7ebd7607cb44eb53fa6fa2c1777891c462894 | 另一应用进程，命名卷 dcl-m6-06_gitea_data，分别保留 SQLite 应用数据及 Git 仓库。 |
| NGINX | 1.28.2 / 209331cfcaec00da781f5b8a38e0d1c0abd00cb2b51e6ad385a30abbbdb04e15 | 只负责本地实验入站和截止校验。唯一已发布端口为 127.0.0.1:18760。 |

[官方 manifest](lab/evidence/REGISTRY_MANIFESTS.txt) · [逐层验证和本地映射](lab/evidence/OCI_IMPORTS.json) · [当前容器和卷读回](lab/evidence/DEPLOYMENT_READBACK.txt) · [OpenBao 官方镜像](https://openbao.org/docs/next/install/) · [Gitea 官方镜像](https://docs.gitea.com/1.25/installation/install-with-docker/)

Gitea 从官方仓库用摘要直接拉取。两个另有发布的官方镜像在 daemon 拉取时出现 EOF、not found 或 CDN 传输中断，随后从官方 GHCR 下载，校验原 manifest、config 和每层大小及 SHA-256，再经 OCI archive 原字节导入。OpenBao 和网关的导入 ID 各与原 amd64 manifest 一致。Docker 对导入名的查找失败后，按已验证的不可变 ID 建本地规范名称，Compose 使用该映射和 pull never。失败处置限定在实验目录并保留部分下载。 [限定故障及恢复记录](lab/evidence/LAB_RECOVERY_DIAGNOSTICS.txt)

配置修复限新卷顶层所有者、声明式 OpenBao 审计及网关网络。两应用无发布端口，均在 internal bridge 上。网关另接一条标准 bridge，以便只绑定 Loopback。容器 Privileged=false，挂载限指定文件和实验卷。两处应用进程、存储和身份独立，仍共享本机 Docker Engine、WSL 核心、网关和管理员故障域。结论限于隔离实验。只有合成身份、无真实凭据和生产业务连接。所有原件导出后仍保留实验卷。 [Compose](lab/compose.yaml) · [网关模板](lab/conf/gateway.template.conf)

Docker 事件只导出事件类型、时间和实验容器名。一次诊断查询显示 Docker exec 会记录合成解封参数，完整参数未写入交付证据，原事件未改动。实验 CA 根从未通过这些容器命令传入。 [去参事件读回](lab/evidence/DOCKER_EVENTS_REDACTED.txt)


---

## 补充验收｜原生验签配置与进程重启

Gitea v1.25.5 使用实验专用 Compose 覆盖文件加载标准 `[repository.signing] TRUSTED_SSH_KEYS`。仅重建 Gitea 服务容器，前后均挂载 `dcl-m6-06_gitea_data`。OpenBao 随后单独重启，取得新的启动时间、PID、密封及活跃记录，继续使用 `dcl-m6-06_bao_data`。HTTP 解封请求经容器内 curl 的标准输入送入经 CA 验证的对端 TLS。公开原件只含命令、返回状态及筛选后的响应。两应用镜像摘要与业务存储保持原锁。 [Gitea 覆盖配置](lab/conf/gitea-manifest-trust.yaml) · [Gitea 重启原件](lab/evidence/trust/native-manifest-verification/peer-verification-52d554544497/14-gitea-apply-native-trust.json) · [OpenBao 重启原件](lab/evidence/trust/native-manifest-verification/peer-verification-52d554544497/17-bao-restart.json)

新增工具仅包括实验 API 调用和只读取证脚本。新增状态限实验签名角色、公钥、测试仓库和合成 KV 路径。初次验签、文件读取和采集中的失败证据均已保留，已有数据卷保留供复查。后续复现 Gitea 可信键加载时使用 `docker compose -f compose.yaml -f conf/gitea-manifest-trust.yaml up -d --no-deps --pull never gitea`。 [签名试验脚本](lab/native_manifest_probe.py) · [验签读回脚本](lab/native_manifest_readback.py) · [反向顺序试验脚本](lab/reverse_order_probe.py)


---

## 补充验收｜内网发布端与可逆故障实验

信任材料发布端使用原先已冻结的 NGINX 1.28.2 镜像，只连实验 internal bridge，未绑定宿主端口。容器使用 UID 101、只读根文件系统及小型临时文件系统，向两个应用提供签名材料。叶证书和 TLS 叶私钥部署到发布端，签名根的私钥留在宿主实验私有目录。最后一次 Docker inspect 确认发布容器停止，无宿主端口绑定。实验 OpenBao、Gitea 和既有网关仍运行。 [发布配置](lab/conf/authority-compose.yaml) · [实际终态](lab/evidence/trust/authority-availability/publisher-final-state.json)

提交时间测试分别暂停、恢复两个应用的现有实验容器。每个新请求使用新合成记录，保存了暂停位、恢复位、网关时钟和原生结果。两组证据均确认目标容器恢复运行。 [试验命令和采集源码](lab/admission_cutoff_probe.py)


---

## 补充验收｜标准 TUF 实验运行环境

TUF 6.0.0 及 securesystemslib 1.3.1 的纯 Python wheel 经 PyPI 摘要核对后解包到 `lab/private`。Windows 本地缓存符号链接探针返回 1314，实际客户端使用现有 Ubuntu 24.04 的普通用户 Python 进程，在 Linux 临时目录创建独立缓存。两组下载仍分别经原应用容器的现成 wget 或 curl。 [依赖锁](lab/evidence/trust/tuf-baseline/DEPENDENCY_LOCK.json) · [实际运行环境](lab/evidence/trust/tuf-baseline/RUN_ONLINE.json)

实验发布端沿用已冻结 NGINX 镜像，经隔离内网提供签名元数据。服务 UID 101、只读根文件系统、无宿主端口，循环完成上线、停机、恢复和最终停止。两个业务容器经 ID 回读始终为原实例。 [启动参数](lab/conf/tuf-authority-compose.yaml) · [发布端终态](lab/evidence/trust/tuf-baseline/tuf-publisher-final.json)


---

## 补充故障环境｜无 HTTP 回复的对照

用原已冻结 NGINX 镜像另起一次性代理。它保留实验入站票据与 TLS 上游校验，只绑定动态分配的回环端口。调用方断开后保留上游请求的配置仅用于故障对照。试验完成后代理停止，原 OpenBao、Gitea 和主网关均实际回读为运行且未暂停。 [代理配置](lab/conf/closed-reply-compose.yaml) · [终态证据](lab/evidence/dual-app/closed-reply/run-440fdce53c/fixture-final-state.json)


---

## 补充运行读回｜两个业务卷的实际故障边界

两个应用保持各自的 Docker 命名卷。读取各自挂载命名空间的 `mountinfo` 后，OpenBao `/openbao/data` 和 Gitea `/data` 都解析到同一个来宾 ext4 块设备 `8:64 /dev/sde`，挂载根仍为不同卷目录。OpenBao 原生 Raft 读取只有一个成员。服务或文件状态的独立性已有证据，两个独立块设备故障域未验收。 [挂载原件](lab/evidence/dual-app/storage-durability-audit/GUEST_STORAGE_READBACK.json) · [Raft 成员原件](lab/evidence/dual-app/storage-durability-audit/BAO_RAFT_RUNTIME_MEMBERSHIP.json)


---

## 补充恢复环境｜异项目冷恢复

OpenBao 恢复节点使用相同固定镜像，在不同 Compose 项目、独立 internal 网络和新建试验卷上执行，未发布宿主端口。两次早期尝试分别停在新卷权限与 unseal 输出解析，失败原件保留。完成尝试先校验备份摘要，并且仅在新试验卷上初始化和恢复。两个临时恢复服务最终均已停止。Windows 拓扑读回显示 C: 和 D: 是磁盘 0 的两个分区。该读回未定位 Docker 数据 VHDX 的完整宿主路径。 [恢复运行结果](lab/evidence/dual-app/native-restore-drill/fresh-target-after-clone-cli-fix/RESULT.json) · [Windows 磁盘映射](lab/evidence/dual-app/native-restore-drill/WINDOWS_BACKUP_DRIVE_READBACK.json)


---

## 补充恢复环境｜先后检查点对照

使用同一个固定 OpenBao 镜像，分别在新建试验卷与两个独立内网恢复轮换前后快照。两恢复实例均无宿主端口，使用同一份已有实验 CA。Gitea 则用同一个恢复后的 Git bundle 及 SQLite 在线备份副本。检查后两个临时恢复服务均已停止。 [配置](lab/conf/mixed-checkpoint-compose.yaml) · [试验回读](lab/evidence/dual-app/mixed-checkpoint/RESULT.json)


---

## 补充恢复环境｜同一写前快照的隔离重放

对照使用索引 130 的相同 OpenBao 备份，在新 Compose 项目、专用命名卷和独立内网恢复。首次预期回环端口未实际发布，随后改为容器内 HTTPS，经实验 CA 验证实际 127.0.0.1 端点。初次内部命令的 stdin 转义失败，重启对照节点并确认仍为 v1 后完成一次真实 v2 写入。失败原件保留。最终恢复容器已停止。 [原生调用与终态](lab/evidence/dual-app/native-receipt-fork/internal-https-complete/FORK_FINAL.json)
