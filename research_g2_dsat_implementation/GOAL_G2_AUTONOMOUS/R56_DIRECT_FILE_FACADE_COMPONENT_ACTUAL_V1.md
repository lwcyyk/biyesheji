# R56 同柄文件直接调用组件

候选对外层已持有的文件柄提供身份、末态、读取、写入、落盘、描述符和默认文件映射访问检查。描述符先按冻结 SDK 的保守口径计费；访问检查增加一次同柄描述符复查。原生返回帧在调用时保留，写入结果不明时不自动重试。实现沿用 Windows 标准接口，未提出新的研究机制。

[同柄 SDK 对照](R56_DIRECT_FILE_FACADE_COMPONENT_V1/compare_actual.json)中，文件身份、描述符、访问掩码 `2032127` 和读取内容一致；描述符改变被拒绝。对另一个合成文件，写入返回后注入 `MemoryError`，原结果保留 UNKNOWN，返回帧记录写入 7 字节，后续从同柄回读确认内容，未重复写入。该对照加载 ctypes 作为参照。

[无 ctypes 合成进程对照](R56_DIRECT_FILE_FACADE_COMPONENT_V1/actual.json)中，七字节写入、落盘、同柄身份和描述符查询、访问检查、回读及 EOF 通过，文件与令牌柄均已关闭。组件自身账为 17 次调用、10352 字节读取请求和 7 字节写入；创建文件、令牌准备与关闭、源码和解释器加载、父监督及其他尾部费用另计。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [直接文件候选](R56_DIRECT_FILE_FACADE_COMPONENT_V1/file_facade.py) | 5741 | `2ada15ce05f436157dd93009f0342acbabffa35f28ba166689acb6458d8b132e` |
| [同柄 SDK 对照](R56_DIRECT_FILE_FACADE_COMPONENT_V1/compare_actual.json) | 4798 | `4779a94bdba031864eea44372f02e517f24a1fe86c9874e4a7a7c40f44082b3c` |
| [无 ctypes 进程回证](R56_DIRECT_FILE_FACADE_COMPONENT_V1/actual.json) | 925 | `c91f317be88e32e3be194b98f5f24e10dba65d4ac2496ca04394268123ebdfde` |

该组件依赖外层持续保管柄和路径；目录、受保护角色、完整 SDK 接线、未决帧回收及正式 R1–R8 仍待验证。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
