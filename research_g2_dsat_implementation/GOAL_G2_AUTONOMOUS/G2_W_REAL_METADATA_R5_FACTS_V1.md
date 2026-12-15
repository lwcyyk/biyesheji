# Worker ordinary-token / working-set component facts

依据[SetProcessWorkingSetSizeEx](https://learn.microsoft.com/en-us/windows/desktop/api/memoryapi/nf-memoryapi-setprocessworkingsetsizeex)和[GetProcessWorkingSetSizeEx](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-getprocessworkingsetsizeex)，本组件对刚创建且一直保有原柄的辅助子进程设置min204800、max67108864与硬最大标志4，并回读原生实际状态。工作集驻留页峰值、private commit峰值及commit硬限制分别登记。

本次仅在当前工具父进程自己的已有主令牌中临时启用SeIncreaseWorkingSetPrivilege，取得PreviousState后恢复并关闭令牌；没有修改账户权限分配。它适用于Win11现有普通账户，不要求把该辅助进程提升为管理员。

实际Native构造得到type1、elevation0；实际working-set flags6表示min-disable2及max-enable4。设置发生在辅助解释器/源码视图准备后、GO与Native构造前。原进程lifetime peak覆盖本次启动及后续，观察到WorkingSet25440256与private commit20512768。当前证据没有证明从出生开始的硬WS约束或commit硬上限；完整G2 R5仍未资格。

Source runtime、Native、current_stdio、Meter、Bus、child_role及main实际使用当前源码。SELF在组件内绑定到已核项目文件，完整admit/entered_main以组件入口替代，Claim来自受控工具父进程；它们保持原始flag=false，实际父进程不是研究L角色。Worker的已有Job归属是工具Job，没有新建R/O/I/Y。因此该回证不替代真正Native Job或完整H/L/W。
