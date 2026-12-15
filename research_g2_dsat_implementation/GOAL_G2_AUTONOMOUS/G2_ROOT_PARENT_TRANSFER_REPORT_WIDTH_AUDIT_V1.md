# V178：Root 父来源转交的报告宽度与计数审计

本项为源码与既有夹具的静态复核；尚未接入 Root、运行正式链路或修改预算。调度状态为 active。正式 Native 启动 0 次，保留额度 1 次。

## 已核事实

Root25 与 Root30 从 `static const char*root_api` 至下一 `g2_native_role_source_chain_v1.h` include 前的片段，经 CRLF 归一后均为 8,929 字节，SHA-256 均为 `ae88cf34affb8989cc7131bd5fea8933097122cd39c0af7ad6e6dc343456333c`。Root30 的 `API_phase_counts` 逐编号遍历到 `ROOT_STOP`。V176 助手的六个 `O_LAST+110` 至 `+115` 编号超出该范围：直接调用时，这六类操作不会各自进入汇总；符合 `non_success_shaped_return_rows` 条件的记录仍会以数字编号进入该列表。修复须显式枚举六个编号、建立唯一名称及校验编号不碰撞；直接把遍历上限扩大到 `+115` 会额外生成中间未知编号行。

`non_success_shaped_return_rows` 使用 `stage!=2 || !returned || error` 这一返回形状。`NtAreMappedFilesTheSame` 的成功状态为零，因此成功比较也符合该形状；非零 NTSTATUS 在 `GetLastError` 为零时未必符合该形状。分析者必须依据操作编号、完成阶段和原始 NTSTATUS 判断，不能将该字段的行数等同于实际失败数。该问题同样影响相应汇总行的第五个计数。

## 候选六行的条件编码账

以下是保持现有 JSON 行格式、每行全零、包含一枚前置逗号时的 ASCII 字节。名称仅用于本次宽度推导，尚未冻结为协议。

| 说明性名称 | 字节 |
| --- | ---: |
| `CreateFileMappingW_parent_image` | 80 |
| `MapViewOfFile_parent_image` | 75 |
| `MapViewOfFile_parent_data` | 74 |
| `VirtualQuery_parent_view` | 73 |
| `NtAreMappedFilesTheSame_parent` | 79 |
| `UnmapViewOfFile_parent` | 71 |
| 合计 | 452 |

沿用 Root25 夹具的晚期 704 条 trace、74 个 API、两个阶段和联合桶模型：桶位由 148 增至 160。计数字段三类的十进制额外位数上界不变；两个读写字节字段各有 10 个阈值由 148 增至 160，因此合计增加 `2×10×12=240` 字节。固定行与桶位调整合计 692 字节；以原先生产者保留读回的 107,135 字节条件上界作比较，得到 **107,827 对 107,520，条件上界证明缺口 307 字节**。

这是对旧夹具模型的保守上界运算，依赖 704 条、32 个句柄槽、原字段宽度和旧输出形状等条件。它并非一个可达的具体输出，也未证明 Root30 集成后的完整上界，更不能说明实际运行超额。新接线可能增加句柄槽、失败行、计数、报告字段以及最终封存／读回费用；阈值法还须对新报告生产函数和实际条件重新核定。

## 助手局部调用范围

成功路径中，映像区域数为 `r` 时，六类新增操作合计 `r+8` 次：映像节创建 1、两次映射、`VirtualQuery` 的 `r+2` 次、比较 1、解除映射 2。映像节的 `CloseHandle` 及元数据、ACL、同物终态核验另计。V176 夹具中的 5 个区域对应 13 次；V175 的 Entry24 独立观察有 7 个区域，若实际同一路径也为 7 则为 15 次，该值仍属条件推导。成功路径中源码允许至多 256 个区域，相应新增六类调用至多 264 次；异常路径可在第 257 次区域查询后拒绝，并需分别计入已取得资源的清理及 UNKNOWN 保管。实际 Root 可达路径、R1/R2 调用、R3 映射、R5 峰值、R8 和隐式 I/O 的完整联合账均待证。

## 保持关闭的门

Entry 加载映像、Keeper 所散列原件、Root 接收的句柄及连续保管仍需同一次真实尝试的权源证明；受保护 ACL 正向、挂起创建和失败收尾尚待独立验证。无完整来源与资源资格前，保持正式签发方门关闭；V171 的重复读取缺口仍未扣除。2 MiB 证据预算和 32 MiB 来源预算保持。

## 来源

- Root25：`D:\毕业设计\auth-lifecycle\native\g2_native_outer_entry_v25.c`，SHA-256 `c05379b8120943e578fbd5cb8eb882e07e9c2da719517c04d2d9ddd5ad70ac32`。
- Root30：`D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_ENTRY_ROOT_S_BINDING_REBUILD_V1\root\root_v30_candidate.c`，SHA-256 `ca74ded29033f3ef4084402fca12393c8dcf9dd5916837a8ca72fbe116a1c8d8`。
- V176 助手：`D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_PARENT_SOURCE_TRANSFER_HELPER_BUILD_V2\g2_parent_source_transfer_candidate_v2.h`，SHA-256 `24898d2555c26d932d3502c7fd1effccda5394b1eb3a859b2fd873f637c83c82`。
- 原宽度夹具：`D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS\G2_ROOT25_REPORT_WIDTH_COMPONENT_V1.c`，SHA-256 `55822cdb5cb898cb39558ff1610adc5dd78bd89f6aaa68423629980b73278802`。
