# G2-R54：八类资源与审批责任

八类原名称及单位逐项保留，R54_EIGHT_RESOURCE_ADMISSION_MATRIX.json含proposed/approved、source bound、normal/failure demand、cleanup reserve、supervisor cost、observation、enforcement及uncertainty。**全部approved_limit=null**，本轮批准变化0。

| 类别 | 原名称 | 已有依据/有限分量 | 候选范围与缺口 | 已批准 |
|---|---|---|---|---|
| R1 | fault injection/clock-transition arms total | 37次注入、20变体、66 callback已按源码计数；时钟查询/宿主控制另列 | 完整H/L/W额度UNPROVEN | null |
| R2 | metadata/read/write/flush/fsync/open/close call ceilings | 目标操作374；正常root文件40；Native包装条件上界1708；隐式/来源IO另计 | R52内部10000/4096等仅候选，全树UNPROVEN | null |
| R3 | lock objects and in-memory fixture/stream counts | 20主体/560行/6映射；源码Native句柄峰值9，继承及H对象另计 | R52内部16对象/流guard；全树UNPROVEN | null |
| R4 | maximum newly created directories | 内部22目录；建议独立H另需2目录，条件合计24 | 内部22保持；全树新配额UNPROVEN | null |
| R5 | whole interpreter RSS/working-set budget and enforcement | Raw内容131072、pipe请求hint69632等有限分量；RSS未知 | 内部128/256MiB只是提案，H未知 | null |
| R6 | actual total cumulative payload write-byte ceiling | 内部cap和1294336；含假定raw生产量及bootstrap条件合计1429504 | 完整写入/pipe接受/H成本UNPROVEN | null |
| R7 | complete normal/failure evidence demand within each artifact cap | LOCAL_RESULTS固定正常schema13196；其余全文/Receipt需求未知 | 逐产物cap保持，完整需求UNPROVEN | null |
| R8 | 120s external supervision/abort/cleanup contract | 外90/115/120、内20/25/30；ROOT起点/硬终止未闭合 | 无grace；完整时间责任UNPROVEN | null |

37仅计冻结异常注入raise，不能覆盖时钟查询、变体数、宿主配置或失败清理。原R52提案属于内部L/W，H须单独计费并满足联合预算。新H过程/Job/目录/控制记录都无法免费复用原局部数字。

## 可逐项复算的R2

目标source API操作：open76、write74、flush74、fsync调用点74、close76，共374；其中2次fsync在模块代理内拒绝，成功原os.fsync为72。2次write admission在实际write之前拒绝，audit中的NATIVE标签不能当作实际系统调用证据。

仅源码已知11个precheck读取，每个L/W分别682409字节、173次包装调用；另有5个未定control及K项runtime，按每次2d+5另计。policy路径还被预检查一次，cache检查和隐式导入另列。

在全部正常预期成立、普通固定路径及无附加错误前提下，worker后段3901次显式调用由374目标操作、2888次文件Oracle检查/读取、20次目录枚举、280次目录预留、300次Driver读取、19次LOCAL_SCOPE读取、3次bootstrap流操作、15次root文件写入、2次summary操作组成。launcher后段58次。每轮cache检查仍另计。

令S_K为catalogue每项2d+5之和，U为5个未知control的同类计数，C为所有cache检查，d_p为policy路径分量数，则正常显式包装总量为 `4305+2*S_K+2*U+4*d_p+C`，再加未覆盖的formatter linecache/import/shutdown等边界。它没有变成完整Win32或物理I/O。

L的Native包装在m≤320次poll下条件上界101+5m，W正常7次，合计≤1708；这是可见包装的上界。CRT fsync、time.monotonic、DLL解析及loader等操作未因此全部计量。64次Native cleanup reserve也没有覆盖所有文件、异常和H收尾。

## R3—R5

source-owned FileIO对象总76，单variant最多8个已关闭/存活包装对象，实际同时打开的目标证据stream峰值1；Oracle/source/stdio/native/H对象另列。内部Native管理集合峰值9，不等于全进程或全树句柄峰值。

Raw bytearray内容上限和CreatePipe请求hint都无法直接推出整进程RSS。Job commit、Working Set与shared mappings分别管理；对H/L/W各峰值求和只有在每项已证时才给保守联合上界。当前均无实测；轮询超额后终止也不能自动证明从未超过RSS阈值。

未来最小测量可先在获批受控宿主中冻结bootstrap/来源读取工作量；测量范围、保护额度、observer成本与输出必须单独授权，不能绕过R53完整gate先跑20变体。当前外部H尚未实施，本轮测量0。

## R6—R8

记录内容、serialized bytes、write requested/returned、confirmed与unknown为不同视图。未知持久化部分已经属于同一写入，禁止当成新文件重复相加；Pipe生产写入与raw文件副本则确有独立费用。

H需要派生控制文件、源记录、raw、正常/失败Witness与最终Receipt。其容量、目录、内存、bootstrap及尾部成本均未有数值证明。现有2MiB剩余数字只是在若干cap/条件分量后的差额，不能据此填批准额度。

原L/W/F/S/A/Raw/P及完整Child/H分配仍null，正常和失败全容量、Receipt、严格120秒全部UNPROVEN。详细可审阅表见R54_RESOURCE_APPROVAL_REQUEST.md。当前唯一批准请求为路径接口修复；资源表保留待证/待批状态。
