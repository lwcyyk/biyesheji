# R56 V19 目录枚举候选隔离暂存

V19 将通过限定合成对照的目录枚举 ABI、FileFacade 及 ROOT 接线整合到独立 16 文件暂存包。相对 V18，下列六个文件包含候选、更名空间或必要摘要更新：

- `direct_loader.py`：6341 字节，SHA-256 `f797e895a723d857ee439088b6e1f6ed5297edb022598e3f502425ec26b8d1ce`。
- `file_facade.py`：9256 字节，SHA-256 `02f3f3a8fc69b9200f6296cae23af8fb888b5be84d8ede6b126e5ed3c5b9f5b5`。
- `g2_platform_abi.cp312-win_amd64.pyd`：34304 字节，SHA-256 `9744d6fcf68615031ba7726ca5b81168d5d510bf9fefa6df2ba6e7d395c889d9`。
- `root_provider.py`：58330 字节，SHA-256 `79c8c3b305bfd8e62ed4d5929a84ac1352325e59399d5565a661acc4a9139408`。
- `targeted_validator.py`：81222 字节，SHA-256 `ec784b65e1f2e947ace1c1396836404629bfa680ab9b5e156c2b5328c426a17c`。
- `trusted_h.py`：62034 字节，SHA-256 `b44e14a375b7f4562e9e91ca566a518fe2a62f3e93fecd68684663ba01983f76`。

暂存前逐项核对 V18 受保护来源的长度和全文摘要；暂存后 16 项再次核对，15 个 Python 文件语法通过，加载器 15 项长度与摘要及 H 对 validator 的绑定一致。正式加载门保持关闭。

本次没有导入或执行暂存包，也未发布 V19。原六项目录与超长名称对照 UNKNOWN 保留。R2 仍使用 V360 所述条件缺口，正式发行者、来源同窗、动态闭包和完整 R1–R8 待证。正式 Native 启动 0 次，剩余 1 次。
