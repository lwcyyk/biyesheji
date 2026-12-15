# M6-03 跨域冷启动信任锚

2026-11-18，Asia/Shanghai。**COLD_START_TRUST_ANCHOR_UNRESOLVED。** 已验签的本机信任材料和历史 issuer 路径可复核。尚缺两个独立应用从零缓存认证对方身份和提交证据的已批准根、签名清单或创世检查点。

## 真实材料与作用域

| 材料 | 复核结果 | 信任范围 |
| --- | --- | --- |
| M6-02 TLS 证书 | 公开资产与可信目录公开副本原字节一致。自签名验签通过，CN=online-state-local-test，SAN=127.0.0.1。DER SHA-256 为 7c115cd2b7d96b80197ce574b5aa081a0981d20cf9b5734c9bd0b2780a21e5b8。PEM 文件 SHA-256 为 8606644de5b4036e0cc81481b3399de6db2d652b1af2b3ec527e8b599c48714c。 | 本机实验传输。由可信搭建程序通过角色配置分发。没有独立组织、应用提交角色及 epoch 的绑定。 |
| 原生 issuer 与 JWKS | 两个 AS 的历史 issuer 和 JWKS 地址保存在 L1 锁，均为历史回环 HTTP。归档 witness 使用取回的 RSA 验证键及 issuer、aud、期效、subject 约束。 | 依赖已认可的本地运行与认证服务地址。对于跨域提交，尚无独立发布者认证与根发现记录。 |
| M6 审计公钥 | 冻结代码与权限记录给出本机生成及 RSA-OAEP 封存职责，评分域解封。 | 历史加密保全材料，没有跨域签名发布者或新委员会根的作用。 |
| D1 近期锚和部署清单 | 规格要求用户认可近期锚、完整 Stop 链、最高已接受 epoch 的持久 pin，以及密钥生命周期故障界。R4 明载未安装实际四副本 PBFT。 | 设计前提。未找到部署的独立签名清单、创世原件或证人注册。 |
| 外部 CA／DID／见证 | 未在目标配置、索引和已审公开材料中找到能绑定两处真实应用提交身份的原件。 | 项目层的独立冷启动信任包缺失。 |

[公开证书](../../../mainline_native_isolation_v1/batch01/M6-02/assets/server.crt) · [历史权限矩阵](../../../mainline_native_isolation_v1/PRINCIPAL_MATERIAL_CHANNEL_MATRIX.md) · [L1 环境锁](../../../auth-lifecycle/experiments/l1/environment.lock.json) · [D1 重配置](../D1/BFT_RECONFIGURATION_PROTOCOL.md) · [R4 部署精化](../DCL-R4/R4_DEPLOYMENT_REFINEMENT.md)

## 十项验收

| 项 | 实际答案 |
| --- | --- |
| 1 首次取得 | 实验客户端通过搭建配置安装本地公开证书，源代码将它作为 TLS 验证输入。跨域零缓存的引导路径 UNKNOWN。 |
| 2 发布者 | 已核实本机实验装配程序生成实验材料。独立域发布方及授权标识 UNKNOWN。 |
| 3 发布者认证 | 原来依托同机可信用户、受限 SID、DACL 及受控批次配置。无外部签名链或用户认可的独立域身份绑定。 |
| 4 签名核验 | 公开证书自签名验签通过。issuer 的 JWT 有归档验证规则。业务提交签名主体、信任键、用途和签名上下文 UNKNOWN。 |
| 5 防回滚 | M6 旧缓存须查询在线权威。D1 的最高可信头持久 pin 是规格约束。设备全丢后的独立新鲜度与回滚拒绝证据缺失。 |
| 6 轮换 | 原令牌轮换事实沿用。未取得跨域信任锚的旧新根衔接、退役和接受判决原件。 |
| 7 撤销 | 旧令牌撤销只属于 AS 作用域。没有已认证的跨域根或见证密钥撤销清单、生效时间与传播证据。 |
| 8 不可达 | M6 权威停机期间 A/B 均 UNKNOWN。对独立根不可达的实际退化规则、缓存资格和恢复记录 UNKNOWN。 |
| 9 共享关系 | 两个本地 issuer 独立命名，历史实验主机及初始配置职责共享。业务级信任根究竟共享还是分离 UNKNOWN。 |
| 10 相互核验 | 无证据支持从零缓存互验提交与截止原件，也未运行此类测试。 |

[Kintsugi §2、§3](https://api.repository.cam.ac.uk/server/api/core/bitstreams/bc37adab-7a49-41f7-b006-9d01e0eb7b49/content) 的门限口令恢复不赋予获取最新应用权威的证据。作者明确指出 DHT 不提供完整性，原型未实现 Byzantine 恢复所需全套协议。前向安全签名配置过渡可用于强基线，依赖实际的根传播和退役条件。附加日志的证明只验证给定头的关系，仍需要可信的头来源。 [重配置原文](https://drops.dagstuhl.de/storage/00lipics/lipics-vol179-disc2020/LIPIcs.DISC.2020.27/LIPIcs.DISC.2020.27.pdf) · [RFC 9162 §2.1.4](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1.4)

所需外部材料是**发布者可认证的公共根或已签名初始清单**及两应用提交角色的绑定。需包含独立获取路径、代次和可核的新鲜度依据、轮换和撤销链、不可达验收规则，以及双方空缓存时对同一证据的验证记录。仅需要公开／授权只读材料。无需复制任何私钥、令牌或恢复秘密。
