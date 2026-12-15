# R62 Approval 同物句柄和显式读取位置的验收边界

正式完整分支可审议同一受保护原件的只读句柄交付。标准 Windows **同步** `ReadFile` 允许在单次调用上传入显式字节偏移，即使几个句柄共享当前文件位置，各次调用也可明确从零开始。冻结 R62 的 `bytes_read` 沿用当前游标，并把已读字节另记为 Hex。直接把 Approval 送进该包装，既缺显式位置，也产生未计的原文副本。本轮核对的是标准 API 合同、冻结 AST 与纸面调用顺序。 [Microsoft ReadFile 的同步规则](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile#synchronization-and-file-position) · [冻结 bytes_read](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658)

## 同一个文件与同一次打开分别绑定

同一归档文件可有多个打开的文件对象，独立打开也须各自核对卷号和完整 File ID。基于真实文件句柄调用 `GetFileInformationByHandleEx(FileIdInfo)` 的返回适合比较这些物理身份。在一条可信授权、租约、活柄与持久提交链中，保留受信读柄贯通交付和实际读取，可以排除仅核路径属性的缺口。请求长度、允许访问、时效和原件不可变性另有各自前提。 [Microsoft FILE_ID_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_id_info) · [上轮冻结路径对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_EXISTING_APPROVAL_READ_WITNESS_REUSE.md)

| 具名方法 | 能够证明的对象与位置 | 适用的附加条件 |
|---|---|---|
| `DuplicateHandle` 加默认顺序读 | 副本仍指向原打开对象，共用当前文件位置 | 必须串行授予游标。每次归零到读完之间，所有其他共享别名均不得移动位置。用 `seek(0)` 再读的两个动作不形成原子的定位读取。 |
| 已核 `CreateFile` 锚上的 `ReOpenFile` 或受保护路径的独立打开 | 可按受准访问重新取得句柄，实际返回须逐件核卷号和 File ID。独立顺序读的位置也需验证 | 核当前访问权限和已有共享兼容性。不得用份数、同路名或固定哈希代替实际文件身份；已有写者或删除权仍可能妨碍开读。 |
| 受保护的同步只读柄加显式偏移的 `ReadFile` | 每次本机文件读取由调用自己指定位置，首读均指定零。文档允许系统更新公共文件位置和该次 `OVERLAPPED`。下一次仍用独立初始化的偏移参数 | 每次保有自己的参数、缓冲和实际完成，禁止把任一角色的默认顺序读混进同一游标。此用法仍是同步调用，不能据此推断严格时限。 |

一个两读者对照即可排除无串行保护的归零方案。A 归零、B 归零、A 完整读完，B 随后使用默认位置时可只见 EOF。两者实际 File ID 一致，失败只来自共享位置。按文档为两次同步读各指定显式零，位置由各自调用给出，先前另一角色更新过的公共游标不参与本次起点。已在内存替身复算这两种轨迹，未在正式对象上调用 Win32。旧 R56 的临时文件实测确认共享位置现象。 [Microsoft DuplicateHandle 的文件位置规则](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle#remarks) · [Microsoft ReOpenFile](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-reopenfile) · [原共享位置实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_PRE_RESUME_DELIVERY_CHOICE.md)

## 逐角色放行后读取的充分条件

1. **先确证阶段，再取得只读权限。** Approval 在各自原门和独立权源允许前，不向实际角色交付可读正文的句柄。它事先可用于定位的属性锚也须另经允许。获准后，S 核本案 Approval Commit、受保护不可变原件、实际角色及其受信来源，确认稳定卷号、File ID 和合法长度。实际移交可以使用有权限的只读副本，授权方需要合法的源／目标进程访问以及可验证的真实交付。句柄数值只对实际目标进程有意义。S 关闭自己的副本并不会撤回角色持有的句柄，后继吊销和收尾须观察角色实际关闭及其他别名，或者按已核定的有界权限处理。
2. **默认只读这个已认证的开柄对象。** 对正长度的获准 Approval，若以批准长度 a 从零请求一次 `a+1`，在确认同物保护、文件长度及无冲突锁的条件下，完整成功应返回 a 个字节。需要保留实际请求、完成返回、原件精确摘要和负责人的可信记录。选择「精确读 a，再从偏移 a 请求 1」时，两次请求总量仍为 `a+1`，但多一次 I/O 动作。终点要区分原生文件 EOF、部分接收、取消、权限拒绝和未知结果。文件范围锁与哨兵有冲突时按真实错误处理。可与冻结容量合同比较同柄长度核验的替代证据，当前未采用。 [Microsoft ReadFile 的 EOF 与锁规则](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile#remarks)
3. **把完成归给实际角色。** 后置业务帧只在已核可信执行且唯一读入渠道是此句柄时，才能和原 Commit 组合为成功读回证据。角色在返回后、产生产物前退出，仍须独立观测作用对象及结果，或按原获准失败合同记录 `UNKNOWN`。确权、开柄、复制及应答均不可凭最后结果逆推。两个预 Writer 早拒绝案例都没有 Approval 权限，仍保持 `UNREAD`。 [R63 读回与恢复](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:309) · [原阶段放行范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ROLE_APPROVAL_RELEASE_AND_READ_EVIDENCE.md)

在四角色各读一次、每次预算包含一个哨兵时，纯 Approval 正文请求上界为 `4(a+1)`。沿已证 `p≥3079` 和 `p+a≤128000`，该项至多 **499,688 字节**，不含真实外侧回读、授权读取及身份查询。与同样付四次真读的旧计费模型对照，这项可以按有确切替换证明的角色读取项入账。申请中的其它读取、额外调用和无已付证明的观察者必须重计。一份可持久保存的物理原件仍足够支持合法的四次读，读请求量不会因此合并为一次。 [原最小 Policy 及成对读取](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_W_LATE_SOURCE_FAULT_UNIFIED_R1_R8_LEDGER.md)

## 冻结包装的三条不适用证据

- 第 665 行的 `ReadFile` 最后一参为 `None`，依赖当前游标。包装只把 109 当作正常终点标记，对文件的 `ERROR_HANDLE_EOF` 没有相同处理。正式读取也不得由这一管道规则处理失败。 [冻结文件／流分支](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:658)
- Approval 在 `admit` 内读取。冻结 `entered_main` 的 `admit` / Meter 行号分别是 **1278／1281**。既有 Native 观察器用于之后的流程，无法直接提供这一前置阶段的计费与回执。要使用独立获准的本机前置读取，需要具名调用、按实际原件的只读能力，以及单列的源和时限。 [冻结入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276)
- 冻结包装对每次成功接收都存 `payload_hex`，P 的 `OWNERSHIP_LEDGER.json` 会序列化 `native.io_results`。若把该次 Approval 读入原样纳入这个已有持久化分支，仅原 Hex 正文就增加 **2a**。以最短 179 字节的批准形状计至少 **358**，比当前具名 R6 余量 14 多 **344**，尚未计字段、前置读 ACK 或失败诊断。原 `original_approval_hex` 仍按原八项产物合同保存。不能为证明读入而自动保留第二份完整 Hex 并沿用老余量。 [冻结账本](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1242) · [旧 14 字节模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_RECEIPT_INPUT_ARCHIVE_JOINT_BUDGET.md)

`R62_SAME_FILE_CAPABILITY_EXPLICIT_OFFSET_CONDITIONAL_FROZEN_WRAPPER_EXCLUDED`。下一项应结合获准的独立角色和阶段，冻结前置持柄读取怎样分别记实际身份、偏移、结果和退出，给成功及无回执失败各一份真实证据方案，并复核仍能使用的已计产物。这里只核读 Microsoft API 规则、冻结 AST 与内存顺序。工程源码、ACL、正式原件和执行权限均未变更。 [当前集中审批入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
