# G2-R54：外部宿主与生命周期准入

推荐保留方案A：独立可信宿主H监督R53 launcher L，L再监督worker W。H拟用单文件`D:\毕业设计\auth-lifecycle\scripts\run_r53_local_main_host.py`，当前不存在。**HOST_IMPLEMENTATION_READY=false**。当前唯一下一项先修复已有policy路径交接接口，H实施在后。

## 角色和时间根

ROOT是独立、预先可信的启动权威，须在H初始化前绑定源码、进程身份和外层时钟；本项目尚未提供其合格实现或证书。H负责O外层Job和L/W全树的源/资源/退出/收尾。L负责I内层Job与W具体故障验证。H自身的来源、bootstrap、内存、IO和证据也要计费。

```mermaid
flowchart LR
  R[ROOT：预初始化时钟与宿主准入待证] --> H[H：独立宿主，尚未实现]
  H --> O[O：L与W出生时受控的外层Job]
  O --> L[L：R53 launcher]
  L --> I[I：内层Job，W活动数1]
  I --> W[W：20变体，尚未执行]
```

建议H采用R47已存在的SDK接口合同：显式handle list和PROC_THREAD_ATTRIBUTE_JOB_LIST，在CreateProcessW创建L时完成O归属，保持suspended，核对PID、creation time和映像后再resume。O至少容纳L/W两个进程，禁止breakaway。W由L创建时自动继承O；R53随后分配I并核对后才恢复W，因此内层赋值前的kernel/加载成本需要O承担。

这些是有前提的静态顺序。当前H缺失，L的“属于某个Job”检查不能证明指定O的额度/时钟，H自己的启动又缺ROOT保障。**当前全部未受监督窗口尚未排除**；不能把CREATE_SUSPENDED或Job commit限制单独当作完整资源证明。

## policy晚绑定

R53完整policy hash绑定host_guard，而host_guard的launcher PID/creation time在创建L前未知。未来H须在先获独立master批准的固定源码/资源/测试/输出合同下，创建受控suspended L，取得实际身份，有限派生host_guard、policy和approval_record后才resume。

该派生权需要研究者明确批准其字段集合和算法，当前未授予。H不得自行把null额度或未知证明写成APPROVED/true。控制记录及H收尾须在独立命名空间，避免提前创建R53要求不存在的verification_runs根。

## 路径B比较

旧Supervisor实际固定旧Driver、28个测试ID、r45/r43策略、--execution-lock argv、8产物及active-process-limit1。R53需要launcher/worker模式、20变体、嵌套子进程及新目录树。改一个Driver SHA仍缺策略、身份、argv、额度、输出和来源对应；L/W两进程也不符合旧active1。

原SDK结构/原型和出生Job list声明可作静态参考，原R45 ABI审查不提供本轮实际OS验证。B的条件性修改事项在R54_SUPERVISOR_ALTERNATIVE_CHANGE_REQUEST.json中休眠登记；没有本轮代码改动或活跃B批准申请。

另一个名字含host的run_dsat_authority_read_host_tests.py是24项H1合成runner，源码中没有进程/Job监督调用，无法充当外部watchdog。

## 时间与清理

外层90/115/120从ROOT覆盖H初始化的时点计算；内层20/25/30从L出生前计算。必须按适用截止的最小值执行，不能相加或追加grace。若承诺局部全流程在外层90秒work-stop前完成，可保守要求t_inner+30≤T_outer+90；当前时长需求尚未证明。

H/L分别只终止并关闭自身持有的O/I、进程和pipe句柄，真实wait/exit独立确认。R53未确认关闭值保持隔离，禁止数值句柄重试。H最终receipt无法自行确认其最后write/fsync/close和native exit，ROOT仍承担尾部观测。静态全生命周期因此未闭合。
