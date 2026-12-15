# G2-R51：双文件关系与局部容量

Formatter成功且D挂接完成时，原结果字段及D保持，failure变量仍引用该D。EARLY先发射，随后ledger/logs，最后RESULTS。相同D在两个文件各计一份；outer新D2只替换全局EARLY目标，RESULTS内原D1和ERROR仍保留。

Formatter抛出普通Exception时，新result含ERROR及FORMAT_FAILED_FULL_MESSAGE_NOT_PRESERVED，原D1未取得。outer formatter描述实际格式化错误E2，其context可能包含E1；它没有被改名为E1的完整原文。最初三文件发射与旧formatter失败路径一样被跳过，后续文件是否写入由原outer/finally及writer决定。

诊断挂接失败使用UNCONFIRMED，保留已登记ERROR。D1是否已挂接不作猜测。若marker本身失败，旧ERROR仍在，新的登记异常继续通过原outer或BaseException路径传播；诊断字段可能不完整。

“RESULTS已完成后EARLY再次失败”在当前源码顺序下不适用：EARLY只有一次且位于RESULTS之前，没有retry。EARLY失败时RESULTS未执行；RESULTS失败时EARLY可以已经确认。R51_RESULT_OUTPUT_MATRIX.json按这些实际路径列示。

组内事实分两层处理：main在首个用例Exception后break或raise，实际路径只会登记一个顶层ERROR，先前PASS与后续NOT_RUN行继续保留。内部54变体的观察仍由原suite.witnesses及Runner合同负责。已有内存记录保持原容器；snapshot、cleanup或STATE_WITNESS输出失败时，其完整持久化仍待验证。R51没有新增组内继续执行、汇总或恢复流程。

## 新增字段

只有失败诊断路径新增一个diagnostic_status成员：

| 值 | JSON字符串 | 新成员（comma+key+colon+value） |
|---|---:|---:|
| FORMAT_FAILED_FULL_MESSAGE_NOT_PRESERVED | 42B | 63B |
| DIAGNOSTIC_RECORD_UNCONFIRMED | 31B | 52B |

失败case至多1个，formatter成功无新增字段，marker无新完整错误描述符或第三次格式化。新增的marker写入动作仍可能产生新的登记异常，由既有outer格式化它；不能把“调用数没有增加”写成“诊断内容全路径不变”。

## 原遗漏ERROR的新可达负载

沿R49的相同Schema基准，记n=28−j。旧formatter失败但outer/writer完成时，RESULTS为1404+3n，失败case仍RUNNING且无D1。新路径为1465+3n：status由RUNNING转ERROR减少2B，加63B成员，结构净增61B。

EARLY仍为D2_new+1。其traceback引用改后的main源码、行号与异常context，不能假定D2_new=D2_old。完整差额为 `61+(D2_new−D2_old)`，后项尚未证明。

挂接失败的旧dict.update可以部分完成，无法统一套用旧RUNNING基准；新增常量成员≤52B，完整负载仍需实际分支分析。新的ERROR计数0→1保持一位宽度，stdout计数容器结构不增字节，数值纠正属于修复效果。

## 结论与口径

已证明新增常量metadata上界63B，LOCAL_CAPACITY_IMPACT_STATICALLY_REVIEWED=true。全路径LOCAL_CAPACITY_DELTA_PROVED=false；完整诊断、Pipe未捕获文本、源码引用和登记失败比较仍有UNKNOWN。

没有新增原生输出文件、临时输出或原子发布步骤。安装补丁的静态tmp独立于未来运行资源。异常对象/诊断D/JSON副本等RAM可能共存，未推导整进程峰值。

2MiB、8文件933888Bcap、L/W/F/S/A/Raw/P和R37义务保持。原完整容量、132565B条件界及Formatter/Unicode未证状态没有被本次元数据界升级。
