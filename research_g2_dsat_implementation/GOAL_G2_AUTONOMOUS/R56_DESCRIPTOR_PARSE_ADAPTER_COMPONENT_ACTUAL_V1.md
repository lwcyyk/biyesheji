# R56 描述符解析与直接 ABI 接线组件

候选解析器从有界自相对描述符中提取 R56 使用的所有者 SID、保护位及 SHA-256；候选适配器通过已有直接 ABI 从持有的对象柄读取描述符，再调用解析器。该工作复用 Windows 格式和标准接口，未提出新的研究机制。解析器只提取所需字段，描述符的来源、ACL 有效性、对象身份和访问授权仍由外层证明。

[解析对照](R56_DESCRIPTOR_PARSE_COMPONENT_V1/actual_v2.json)中，一个普通合成文件及实际受保护 ROOT 目录的所有者和控制位均与 Windows 接口一致；目录的所有者为 `S-1-5-32-544`，保护位为真。20 组不同 authority／subauthority 数量的 SID 格式与 `ConvertSidToStringSidW` 一致，10 个畸形描述符对照被拒绝。早期对拒绝读取数据的合成文件重新开柄得到 Win32 5，结果单独保留在[初次尝试记录](R56_DESCRIPTOR_PARSE_COMPONENT_V1/initial_attempt_actual.json)；后续对照改用可读对象。

[适配器对照](R56_DESCRIPTOR_ADAPTER_COMPONENT_V1/actual.json)在同一普通文件和受保护目录上读取的原始描述符与独立 Windows 查询一致；零柄在计费前拒绝，另一个无效柄返回 Win32 6。组件的计费钩子对每次原生描述符查询记录 1 次调用和 4096 字节请求。Python 内存、散列、模块来源、内部原生辅助调用、失败收尾及与 AccessCheck 后继的第二次查询仍需纳入正式联合账。

| 文件 | 字节 | SHA-256 |
| --- | ---: | --- |
| [解析器](R56_DESCRIPTOR_PARSE_COMPONENT_V1/r56_descriptor.py) | 1832 | `95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9` |
| [解析组件回证](R56_DESCRIPTOR_PARSE_COMPONENT_V1/actual_v2.json) | 3410 | `842228a0ede14049f1ce573ce465bd3c5a313a659064fa48573013d72d0da68a` |
| [适配器](R56_DESCRIPTOR_ADAPTER_COMPONENT_V1/r56_descriptor_adapter.py) | 1446 | `d26cdfbeeb59213a93c1136377d78a0101581601e5bbb414169ca6f73efaafe2` |
| [适配器回证](R56_DESCRIPTOR_ADAPTER_COMPONENT_V1/actual.json) | 1470 | `c06e123bb8015835f707409456ea8977895695e22802173ad8e7120fb546140c` |

两个候选尚未接入 R56 SDK，也未获得正式源码保管资格。提升角色、完整 SDK 行为、异步异常后的回证、完整来源闭包和 R1–R8 仍待验证。正式 Native 启动 0 次、剩余 1 次；G2 目标继续 active。
