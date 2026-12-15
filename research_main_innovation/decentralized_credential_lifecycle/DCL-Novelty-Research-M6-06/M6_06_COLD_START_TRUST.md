# M6-06 空缓存与跨域 TLS 验证

2026-11-18，Asia/Shanghai。**已建立 LAB_ONLY_TRUST_ANCHOR。** 生成离线实验根，公开证书与签名清单绑定两应用身份、镜像 digest、证书摘要和 epoch。根私钥为加密的实验材料，在 lab 的隔离私有目录保存，未挂载进容器。生产 PKI 和历史回环证书继续原范围。 [公开实验根](lab/evidence/trust/root.pem) · [签名的当前清单](lab/evidence/trust/manifest-epoch2.json) · [CMS 签名](lab/evidence/trust/manifest-epoch2.p7s)

## 两个空目录验证及真实 TLS 轮换

| 核验 | 实际证据 |
| --- | --- |
| 空状态验证清单 | 两个分开的空目录各启动新的 OpenSSL CMS 验证进程，明确只供给实验根，关闭对默认系统信任库的依赖。当前清单验签通过。每个验证域均证实改动内容后验签失败，无根时验签失败。 |
| 旧纪元 | 两个 OpenSSL 上下文可认证旧清单的签名真实。清单 epoch 1 低于另行选定的当前实验 epoch 2。仅验签不足以阻止回滚，未将实验比较写成原生持久防回滚协议。 |
| 对端实际身份 | Gitea 容器内 curl 按实验 CA、对端名和叶公钥 pin 访问 OpenBao。OpenBao 容器内 wget 将实验 CA 作为信任输入访问 Gitea 原生版本端点。两向在 epoch 1 和 2 均成功。 |
| 实际轮换与拒绝 | 两侧 HTTPS listener 由 epoch 1 更换为 epoch 2。Gitea 容器仍用旧 OpenBao pin 时退出 90。OpenBao 容器用错误信任文件访问 Gitea 时证书验证失败，退出 1。 |
| 状态延续 | 两个应用 TLS 容器重建及 OpenBao 解封后，再读同一 KV 版本及 Git 引用，保留前一轮业务结果。 |

[原始 OpenSSL 测试](lab/evidence/trust/OFFLINE_VERIFICATION.json) · [真实双向 TLS 验证总结和原件目录](lab/evidence/trust/native-transport/RESULT.json)

此阶段的实际边界是：应用容器内的客户端验证对端 TLS，两个隔离 OpenSSL 进程验证签名清单。OpenBao 和 Gitea 的业务主进程原生处理或双向验签同一清单仍未证明。无根的实测是空验证上下文不提供根文件，远程信任权威断连及生产回滚安全无实测。实验信任验证支持隔离对照，不开放候选机制或部署门。 [分离裁决](M6_06_FINAL_SEPARATION_DECISION.md)


---

## 补充验收｜两应用原生验签

上一节的待证项已补到**应用原生接口按次验签**。相同的 epoch 2 清单字节 SHA-256 为 `0f1edb25a06c3acacd15b9bf50ba72c5ffb66ad150c8f3fbc14943fbc8b50a75`。离线实验根签署单独的角色登记材料，将两枚公开夹具签名键绑定到该清单摘要和应用镜像。两个空工作目录独立使用 OpenSSL 验证角色登记，结果均为提供实验根时通过、缺根时失败。角色签名由宿主的试验夹具生成，两个业务应用接收公开键。登记时的根验签发生在离线验证器。 [角色登记](lab/evidence/trust/native-manifest-verification/peer-verification-52d554544497/enrollment.json) · [离线复验](lab/evidence/trust/native-manifest-verification/peer-verification-52d554544497/offline-enrollment-verification.json)

| 应用和接口 | 原生对照结果 |
| --- | --- |
| OpenBao Transit `/verify/gitea-fixture/sha2-256` | 导入 RSA 公钥后，准确字节返回 `valid=true`，更改清单内容后返回 `valid=false`。新进程解封后再次返回相同结果，两次新请求 ID 分别为 `03c74940-2a70-6dc0-7458-fcc4044f1e29` 和 `23785ae6-abf9-4cea-c2c8-c6003c0e3fbe`。 |
| Gitea Commit API `/git/commits/{sha}?verification=true` | 初始账号公钥只完成添加，源码要求该路径的账号公钥已通过持有证明。初始两份提交均返回未验证。使用 Gitea 原生 `TRUSTED_SSH_KEYS` 加载实验角色公钥并重建服务后，登记签名提交 `462be66a69e77ae6d21185e44f289b0039e7e1c4` 返回 `verified=true`，未登记签名提交 `85813c0e8cc7125becca5816f28572e7d819e78c` 返回 `verified=false`。 |
| 清单字节对照 | Gitea Contents 按提交读取的首次请求返回 500，原件保留。随后从原生仓库以只读 Git 命令取得已验证提交对应 blob。内容逐字节等于 OpenBao 所验清单，两份 Gitea 提交引用同一 Git tree。 |

[原生验签原件索引](lab/evidence/trust/native-manifest-verification/peer-verification-52d554544497/RESULT.json) · [OpenBao 重启后正例](lab/evidence/trust/native-manifest-verification/peer-verification-52d554544497/21-bao-native-post-restart-original.json) · [OpenBao 重启后反例](lab/evidence/trust/native-manifest-verification/peer-verification-52d554544497/21-bao-native-post-restart-altered.json) · [Gitea 首次取证失败](lab/evidence/trust/native-manifest-verification/peer-verification-52d554544497/FAILURE.json) · [OpenBao v2.4.4 原生验签源码](https://raw.githubusercontent.com/openbao/openbao/v2.4.4/builtin/logical/transit/path_sign_verify.go) · [Gitea v1.25.5 原生验签源码](https://github.com/go-gitea/gitea/blob/v1.25.5/services/asymkey/commit.go#L367-L439)

两应用处理了同一清单的不同标准签名载体。OpenSSL 空目录核验与两应用重启后的原生验签有各自的证据。已有的角色配置跨重启保留。业务启动直接消费根签 CMS、业务提交前强制验证清单新鲜度、原生旧纪元拒绝和远程权威失联下的结论仍待证。旧清单签名依然有效，显示真实性与当前纪元是两项独立条件。TUF 根更新规范已有版本单步推进、前后密钥阈值签名和过期控制，可作为共同基线。当前实验根范围为 `LAB_ONLY_TRUST_ANCHOR`。 [旧纪元对照](lab/evidence/trust/OFFLINE_VERIFICATION.json) · [TUF 规范](https://theupdateframework.github.io/specification/latest/)


---

## 补充验收｜信任材料发布端实际停止与恢复

两个应用容器的新客户端进程均用预置实验根验证发布端 TLS，获取与原锁逐字节相同的清单和 CMS 签名。宿主为每个客户端启动独立的空工作目录及 OpenSSL 验证进程。发布端正常时，当前 epoch 2 和旧签名 epoch 1 的 CMS 均验证通过。初始信任锚为实验 CA 公钥，发布端只提供已经签署的材料。 [发布端结果](lab/evidence/trust/authority-availability/RESULT.json) · [旧纪元原件](lab/evidence/trust/authority-availability/online-old-signed-bao-cold-cms.json)

实际停止发布容器后，OpenBao 容器 wget 失败并返回 1，Gitea 容器 curl 返回 6。两个新进程均得到零字节，失败发生在同一 Docker 内网的名称解析。两个存量应用的读探针通过。启动原发布容器后，两个空工作目录再次独立获取并验证当前 epoch 2。该实验覆盖一个实际停止的发布进程。跨管理域故障和业务服务启动时自动强制根签清单校验仍待证。 [OpenBao 失败原件](lab/evidence/trust/authority-availability/publisher-offline-bao-epoch2-json-transport.json) · [Gitea 失败原件](lab/evidence/trust/authority-availability/publisher-offline-gitea-epoch2-json-transport.json) · [恢复验签](lab/evidence/trust/authority-availability/recovered-current-gitea-cold-cms.json)

对失联时的最新性，令冷启动观察仅含同一预置根、仍有效的 epoch 1 原件及无发布端回复。在世界 0 中 epoch 1 仍是最新，在世界 1 中 epoch 2 已发布但此次不可见。两世界的观察相同。要求世界 0 接受 epoch 1，同时要求世界 1 拒绝同一原件，会给同一输入规定相反输出。当前实验根、CMS 和 TLS 完整性无法补出这个判定位。若共同合同要求作最新性判断，当前观察只能给出 `UNKNOWN`。这条不可区分结论适用于候选及 G*。 [本轮分离裁决](M6_06_FINAL_SEPARATION_DECISION.md)


---

## 补充验收｜TUF 空缓存和原生应用验签的完整绑定

以标准 TUF 6.0.0 作为双方都可采用的共同基线。初始 `1.root.json` 由既有离线实验 CA 生成分离式 CMS 签名。两个空缓存的客户端分别验证它，随后经各自应用容器 TLS 下载。根角色从 v1 轮换到 v2，v2 根带旧、新根签名。应用签名和 TLS 证书与 TUF 根角色是独立的信任材料。取得的 epoch 2 清单和角色登记字节分别与冻结原件匹配。未提供实验 CA 的两项初始根对照均失败。 [引导根与轮换](lab/evidence/trust/tuf-baseline/METADATA_FIXTURE.json) · [双客户端结果](lab/evidence/trust/tuf-baseline/PAIRED_BASELINE_RESULT.json)

| 两个客户端均完成的场景 | 实际结果 |
| --- | --- |
| 空缓存引导、发布端当前 | 认证根 v1，验证轮换至 v2，取得并验证 epoch 2 清单及角色登记。 |
| 已验 v2 后收到签名仍有效的 v1 | 两侧均返回 `BadVersionNumberError`。 |
| 空缓存只持有初始根时收到签名仍有效的 v1 | 两侧均取得并验证 epoch 1。已知可信的新鲜度状态为空。 |
| 相同长度篡改内容、错误签名、有效签名但已过期 | 分别得到 `LengthOrHashMismatchError`、`UnsignedMetadataError`、`ExpiredMetadataError`，均无已接受清单。 |
| 发布容器实际停止并恢复 | 停机时两侧 `DownloadError`；恢复后各自从新空缓存取得 epoch 2。 |

[16 项实际用例与摘要](lab/evidence/trust/tuf-baseline/PAIRED_BASELINE_RESULT.json) · [TUF 客户端规范](https://theupdateframework.github.io/specification/latest/)

随后读取两个活跃 HTTPS listener 实际出示的叶证书，DER 摘要分别等于已验证清单；容器双向信任检查通过。OpenBao Transit 验证了同一份清单字节上的既有角色签名，Gitea 原生 API 重新验证绑定同一 blob 的 Git commit。该链条已有从空状态外部标准客户端到实际应用原生验证的证据。TUF 客户端在应用服务主进程外运行，原生业务启动时强制应用 TUF 结果的属性仍待证。 [双应用原生绑定](lab/evidence/trust/tuf-baseline/native-binding/RESULT.json)
