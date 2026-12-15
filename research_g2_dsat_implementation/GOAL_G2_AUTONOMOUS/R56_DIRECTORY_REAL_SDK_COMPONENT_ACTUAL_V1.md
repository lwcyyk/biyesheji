# R56 目录桥接与实际 SDK 句柄组件

在本地隔离组件中，候选目录桥接函数调用了冻结 R56 的实际 `Bridge` 类和 SDK 的实际 `OwnedHandle` 类。`Protection` 的正式构造和父目录资格未执行；父柄及额度均来自合成夹具。本组件导入了现有 ctypes SDK，不能据此计算正式运行的 ctypes 消除收益。

[原始回证](R56_DIRECTORY_ABI_BRIDGE_COMPONENT_V1/real_sdk_actual.json)显示，正常创建和原生返回后的 `MemoryError` 对照均取得原始目录柄。异常对照通过保留帧识别该柄并显式纳入实际 SDK 句柄账，读取 File ID 后关闭；父柄和全部登记柄关闭后，`Bridge.live_handles=0`、`retained=0`。夹具账记录 9 次调用、48 字节读取请求、2 次目录额度，计入了三个 SDK 关闭；解释器初始化、源码读取、父柄创建及外层监督仍需另计。

异常对照的原始待处理状态仍为 `CALL_DISPATCHING`。人工关闭柄本身不会让冻结 ROOT 的 `Protection.close` 自动认定该记录已恢复；可审计的独立恢复权源、状态转换及失败收尾仍需实现和验证。该结果不能作为完整 ROOT 接入或正式资格证明。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [实际 SDK 组件](R56_DIRECTORY_ABI_BRIDGE_COMPONENT_V1/real_sdk_component.py) | 5445 | `73b411b4090a19a15084c12e244c37b9d948c356611899f666197ac5b8587dbe` |
| [实际 SDK 回证](R56_DIRECTORY_ABI_BRIDGE_COMPONENT_V1/real_sdk_actual.json) | 2250 | `60aa8ed738e480a17827fcf2e200729452e99c95e7a487f3fb7d86a48ecdca51` |

组件使用已有标准接口，未提出新的研究机制。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
