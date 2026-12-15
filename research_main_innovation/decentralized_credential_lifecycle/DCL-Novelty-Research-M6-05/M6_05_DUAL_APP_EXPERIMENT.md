# M6-05 双应用隔离实验

2026-11-18，Asia/Shanghai。**部署在容器运行时预检停止。** 已安装 Docker 客户端 28.5.1，当前宿主没有可连接的本地 Docker Server。按照本轮明确的运行时停止条件，未拉取镜像、建卷、启动应用或发送业务请求。 [原始预检](lab/evidence/RUNTIME_PREFLIGHT.txt)

## 决定性预检

| 实际检查 | 结果 |
| --- | --- |
| Docker 客户端 | C:/Program Files/Docker/Docker/resources/bin/docker.exe，28.5.1，build e180ab8。 |
| docker --context desktop-linux version | 退出码 1。找不到 dockerDesktopLinuxEngine 命名管道。 |
| docker --context default version | 退出码 1。找不到 docker_engine 命名管道。该输出另带默认 Windows 配置的通用提升权限提示。 |
| docker desktop status | 退出码 1，无法取得 Docker Desktop 状态。 |
| 系统与可替代运行时 | com.docker.service 状态为 Stopped。PATH 及所查本机标准安装位置未发现可用 Podman。 |

该裁决采用本轮实测的本地连接结果。读取 M6-03、M6-04 和 GOAL_STATUS 后沿用合格业务提交面 0、原候选 COVERED_BY_G、严格分离实例 0 和实施门 CLOSED。Casdoor 和 Keycloak 的原认证范围继续保持，未重查已淘汰对象。 [原阶段裁决](../DCL-Novelty-Research-M6-04/M6_04_FINAL_SEPARATION_DECISION.md)

## 一组待核的业务组合

只初筛了 OpenBao 与 Gitea。业务线拟由一处真正的凭据保管写入与另一处非秘密引用的 Git 文件更新组成。当前能回读 OpenBao 集成 Raft 存储说明、Gitea 1.25 文档的文件更新条目及独立 SQLite 配置说明。固定提交函数的源码直取超时，OpenBao KV v2 API 正文的直取遇到本机 TLS 撤销查询不可用。当前没有达到候选组合的源码、原生截止与实际持久性资格。应用版本、镜像 digest、运行身份和请求关联字段均未锁定。 [只读来源核验](lab/evidence/PUBLIC_SOURCE_PREFLIGHT.txt) · [OpenBao 存储](https://openbao.org/docs/configuration/storage/raft/) · [Gitea API](https://docs.gitea.com/api/1.25/)

下一次在已可用的运行时内核对时，应把 OpenBao 凭据版本和 Gitea 实际 Git 提交及引用读回作为各自原生语义的候选取证点，另外核对数据库和审计关联。共享业务 lineage 需要实际的两处记录绑定。若采用标准网关的有效期拒绝，只能登记网关作用域，需要确认请求未进入应用并读回底层状态。对截止前已放行的请求仍需各应用的提交证据。未采用或测试网关，未将 HTTP 结果倒推为零副作用。 [标准网关的有效期语义](https://nginx.org/en/docs/http/ngx_http_secure_link_module.html)
