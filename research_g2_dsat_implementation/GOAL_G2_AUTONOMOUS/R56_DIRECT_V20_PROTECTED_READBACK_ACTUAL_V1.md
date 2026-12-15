# R56 V20：管道对端元数据 ABI 的受保护来源包

后继包共 16 份文件、309355 字节，已在独立 V20 目录逐份 CREATE_NEW 发布。发布方及独立普通进程确认目录与 16 个文件的物理身份、全文 SHA-256、EOF、受保护 DACL 和普通令牌权限。15 项 loader 绑定和 H→Validator 摘要一致，加载门保持关闭。[发布回证](R56_DIRECT_V20_PROTECTED_PUBLICATION_V1/publication.actual.json) · [独立回读](R56_DIRECT_V20_INDEPENDENT_READBACK_V1/actual.json)

相对 V19，11 份正文完全相同；改动是命名空间及摘要重绑定，加上两个仅返回对端 PID 的标准 Win32 元数据 ABI。新增 ABI 34304 字节，SHA-256 `b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f`。独立继承管道对照已通过，其证明范围见 [接口对照](R56_PIPE_PEER_ID_ABI_ACTUAL_V1.md)。

这些文件的物理 File ID 均属于新发布对象；现有 V19 守卫不能直接据旧身份加载它们。新来源守卫绑定、实际接收端创建者核验、发行者出生时间、保管者失效处置及完整联合费用仍待接线。现行 H/L/W 正文读取和 ROOT 单链接门保持原逻辑；正式 Native 启动 0 次、剩余 1 次，历史 UNKNOWN 保留。[审计](R56_DIRECT_V20_PROTECTED_READBACK_AUDIT_V1.json)
