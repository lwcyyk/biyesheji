# R104 本地研究维护版

在 Windows 上安装与原版相同的 Python 和运行依赖，双击根目录的 `启动维护版.cmd`。启动器先按 manifest.json 校验文件，再运行 base/maintenance.py。可单独运行 `python -B verify.py` 检查文件。清单用于检查文件一致性，来源请核对 Git 提交。

默认使用独立的 `%LOCALAPPDATA%\CredentialResearchDesktopR104`。请使用新建合成测试库。base/启动系统.cmd 与 base/system.py 保留供原版对照，可能打开原版数据目录。base/verify_delivery.py 的历史验收范围仅覆盖原版。

维护入口保留保存失败时的原始异常，并在权威结果与请求字段匹配时同步隔离状态。待核责任继续保留。复测范围为本地合成业务和同机联合流程。P0 来源仍为 UNVERIFIED，未授权执行。外部 SC、Qwen 与独立故障域未验收，外部依赖另需配置。
