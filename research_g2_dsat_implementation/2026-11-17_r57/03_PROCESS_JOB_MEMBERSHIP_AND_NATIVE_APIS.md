# G2-R57：进程归属与原生API静态证明

冻结源码具备从挂起创建、显式归属核验到单次恢复的条件链。全局平台资格仍为OS_MEMBERSHIP_PROOF_PENDING。

```mermaid
flowchart TD
 ROOT[ROOT 独立监督主体] --> R[R 祖先执行域]
 R --> H[H 外部宿主]
 R --> O[O 包含 L 和 W]
 H --> O
 O --> L[L 受信 Launcher]
 O --> I[I 包含 W]
 L --> I
 I --> W[W 固定20变体]
```

ROOT控制进程处于R之外；图中R/O/I为Job，H/L/W为进程。

## 源码顺序

1. main先admit全部source/resource/ROOT/capacity条件，再构造Native。H核对自身身份及当前Job限额，随后创建独占输出和O。
2. O配置active2、kill-on-close和commit额度，breakaway两个标志均未开启。H使用两个STARTUPINFOEX属性：3项stdio HANDLE_LIST、单项O JOB_LIST。
3. L以CREATE_SUSPENDED/EXTENDED_STARTUPINFO_PRESENT/UNICODE/NO_WINDOW创建。process/thread立即归入所有权集合，随后核对O、PID、创建ticks和Python映像；固定的派生控制文件写入后再查O，ResumeThread须返回1。
4. 受信L创建I active1。W仍以suspended且无breakaway出生，依据文档继承R/O，再Assign I和显式查询I。scope/bootstrap协议物化后，L单次恢复W。
5. H收集固定L产生的OS绑定receipt、Worker身份及实际20项结果，并结合O accounting核对。Worker自声明未用于授予监督资格。
6. L终止/等待/关闭其I/W对象；H终止/查询O并等待L；H外部的ROOT承担R及H失效与最终尾部责任。

定位：H691—774、777—879、882—964；L/W1239—1400和1130—1162。R57_PROCESS_AND_JOB_OWNERSHIP_PROOF.json逐项列出源位置、前提和结论。

## API与平台矩阵摘要

| 接口/对象 | 静态核验 | 实际资格缺口 |
|---|---|---|
| CreateProcessW+JOB_LIST | 明确application、可变cmdline、属性值生命周期、挂起标志、固定环境/cwd | 目标Build、父Job、出生归属及创建者中断 |
| HANDLE_LIST | 3项可继承stdio，TRUE继承，Job句柄继承数0 | 实际句柄/ACL/所有权周期 |
| AssignProcessToJobObject | W挂起时Assign I，随后查询；I起初为空 | 有效嵌套、无UI限制、同会话及权限；进入I前分配的内存独立计入R/O |
| IsProcessInJob / QueryInformation | 显式Job查询与NULL查询各自使用 | NULL分别仅证明any-job和immediate-job，指定ROOT R须独立绑定 |
| ResumeThread | 前置成员检查，返回值要求1 | 无竞争恢复者、实际挂起/出生时序 |
| GetProcessTimes / image查询 | retained handle对应PID/ticks/image | FILETIME身份时间与monotonic期限分别管理；物理加载来源待核 |
| TerminateJobObject | 仅处理有所有权的Job，祖先传播有文档依据 | 返回后仍需wait/成员退出确认 |
| Wait/GetExit | 0/258/失败区分，259保留为未确认 | 实际退出、pendingIO、睡眠/调度迟滞 |
| CloseHandle | 一次close attempt，未确认数值句柄隔离 | 全部引用关闭与内核资源实际释放 |
| Accounting/PID list | class1/class3，48/24字节静态声明 | 两次查询构成不同观察，未形成原子生命周期快照 |
| Commit/Working Set | 额度与字段用途区分 | 全进程RSS硬保证、ROOT自身费用及实际峰值 |
| 单调时钟 | ROOT映射到H的Python monotonic合同 | 实际epoch、调度和阻塞时延 |

完整版20行平台矩阵、API权限及官方文档ID见R57_WIN32_PLATFORM_QUALIFICATION_MATRIX.json。W21旧误路径404已记录；正确官方IsProcessInJob来源为W26（jobapi.h）。没有循环重试失败入口。

## ABI与计数器语义

WindowsAMD64静态布局：SA24、FILETIME8、IO48、BASIC64、EXT144、STARTUPINFO104、STARTUPINFOEX112、PI24、ACCOUNT48、两项PID数组24字节。Python exe的PE机器类型按文件字节解析为0x8664；该文件事实与实际ctypes/FFI资格分别管理，本轮ctypes构造和Native调用均0。

H输出字段terminated对应TotalTerminatedProcesses，它记录限额违规导致的终止。所有退出总量应结合其它字段判断。TotalProcesses还可能包含超限关联尝试。PID列表与accounting分别查询；H未显式比较assigned==listed，全生命周期完整性依赖有效active2、受信创建链和实际平台行为。

## 新的局部计费更正

R56的失败清理“<=16”分量有一条源码路径少计：L创建返回跨过90秒工作门，H已保留O、6个pipe端点和L的process/thread共9句柄；下一work调用拒绝。L保持挂起，随后reap可执行：首次Job查询2、Terminate1、初次Wait1、observe_exit重复Wait及GetExit2、最终Job查询2、关闭9句柄9，共17次。创建函数finally的Delete属性表再独立计1次。

这是纸面源路径和计费反例，尚无实际Windows观测。R57采用条件17次reap分量和独立1次属性清理；R56原记录保持。64预留credits仍为拒绝守卫，完整失败成本和时限继续未证。逐步推导见sources/CONDITIONAL_COST_DERIVATIONS.json。

## 结论与范围

WORKER_CAN_EXECUTE推出所需批准、R/O继承和I绑定的结论，依赖冻结受信源码、protected handles、真实批准与文档平台前提。OS映像映射和加载I/O在用户代码恢复前也需计费。实际嵌套、创建者死亡微窗口及pre-H监督仍待原生资格证据；UNSUPERVISED_WINDOW_EXCLUDED保持false。
