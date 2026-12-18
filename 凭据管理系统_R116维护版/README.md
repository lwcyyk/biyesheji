# R116 本地研究维护版

在 Windows 上使用原业务版的 Python 和运行依赖，双击根目录的 `启动维护版.cmd`。启动器按 manifest.json 校验文件，随后运行 base/maintenance.py。也可单独执行 `python -B verify.py`。校验清单用于检查文件一致性，不能代替来源认证。

默认使用独立的 `%LOCALAPPDATA%\CredentialResearchDesktopR116`，请使用新建的合成测试库。base/启动系统.cmd、base/system.py 和 base/verify_delivery.py 属于原验收版对照。原入口可能打开原版数据目录。

## 如何阅读核对记录

任务详情中选择“核对原回执”，然后在“操作记录”中查看或导出最近 500 条事件。新记录详情分三段，例如 `示例短标识 · 本地阶段=QUARANTINED · RESULT_DUPLICATE`。

- 首段保留原请求标识的前 9 个字符，仅作辅助定位。
- 中段记录本次处理后的本地阶段。UNKNOWN 表示仍待核，QUARANTINED 表示已隔离，RESULT_AVAILABLE 表示找回结果。
- 末段保留权威答复。RESULT_DUPLICATE 仅表示已登记过结果，不能单凭这一段认定本地已完成同步。

历史事件沿用原格式。旧导出工具如果假设详情恰好只有两段，需要兼容三段。保存报错后先重新开库核对历史和待核状态，再决定如何继续。若存储已完成替换，界面未收到成功答复也可能已有新记录。隔离仍保留历史责任。

维护入口保留 R104 的两个修复。R116 只补充核对记录和隔离默认数据目录。验证范围为临时合成库、同机交接和浏览器业务操作，P0 来源仍为 UNVERIFIED，不产生执行授权。外部 SC、Qwen、真实来源和独立故障域均未在此版本验收。
