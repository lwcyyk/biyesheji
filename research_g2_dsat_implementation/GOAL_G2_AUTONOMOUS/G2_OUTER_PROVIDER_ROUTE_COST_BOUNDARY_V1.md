# 外围来源资格：当前入口的准确费用边界

现有管理员宿主14132的只读库存实际记录101个原生模块及64个托管程序集；库存前后原生模块集合稳定。三项文件元数据和普通令牌AccessCheck已复核，正文读取0，Root／S／P等实验角色启动0。

| 来源文件 | 实际长度 | 与32MiB上限关系 |
| --- | ---: | --- |
| clr.dll | 10001720 | 单文件内 |
| mscorlib.ni.dll | 23457968 | 单文件内 |
| System.Management.Automation.ni.dll | 34720768 | 单文件多1166336 |
| 三项合计 | 68180456 | 多34626024 |

条件模型为：本次尝试内用ReadFile逐文件重新读取完整物理提供体并验SHA，且没有已合格的来源证明可复用。在该模型下，单个Automation NGen文件已无法放入32MiB。现有S22 hash_handle会在SOURCE_SIZE门准确拒绝该文件。将旧262144外围份额替换为三项完整读取，原条件总量升至101310896，费用证明差额67756464。实际正式超额保持UNKNOWN，正式运行0。

已加载模块库存只能说明宿主现有范围。它无法单独证明全部101项都属于最小必要TCB，也无法把元数据、文件只读DACL或空Location程序集升级为完整来源证明。三项普通写权限位均0，映射内存到实际文件的连续绑定和已有完整提供体资格仍待证。

下一步保留两条现成通用工程路线：核清既有平台提供体的完整资格与连续复用，或复用现有Win32创建／租约／回收实现。后一条在冻结启动边界、角色数量、R3／R5／R8及完整费用之前保持设计状态。现有MakeY、PreloadSources、MakeRoot、PollRoot、FinishRaw和SealRecord语义必须保留；可复用C侧file_identity、hash_handle、publish、sink_finalize、create_child、wait_terminal及cleanup_subject等通用接口。此处新研究机制0、分离主张0，新增创建器实现0。

本次原记录V1的AccessCheck使用了主令牌，返回Win32 1309并释放全部句柄；V2仅复制同一普通令牌为Identification检查主体后完成只读复核，原UNKNOWN保留。没有更改ACL、身份、服务、正式输入或预算。
