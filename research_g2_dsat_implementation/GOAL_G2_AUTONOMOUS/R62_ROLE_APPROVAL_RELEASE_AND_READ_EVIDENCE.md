# R62 Approval 阶段放行与逐角色真实读取

冻结 R62 在每个角色读 Approval 前都没有独立的外侧发布屏障。已核的普通 Windows 组件可支持无正文的单向放行事件；这类事件只承载通知，实际受权主体、阶段和原件仍须通过独立绑定验证。单个角色若采用两个具名 JSON 控制帧，即使不带任何对象或角色字段也要 **71 字节**，超过上一算例的 **14 字节**余量。以下对比现有通用原语，冻结工程和正式执行继续按原范围。 [前一阶段顺序及容量](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ORIGINAL_APPROVAL_GATE_BOUNDARY.md) · [实际普通 Windows 证据](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_INDEPENDENT_ENDPOINT_BIRTH_AND_ACK_CUTOFF.md)

## 实际角色边和权限边界

1. **P、H_s、L_s、W_s 各有自己的读门。** `entered_main` 首先调用 `admit`，之后才构造 Meter，并在孩子分支调用 `child_role`。原 `BOOTSTRAP` 的收包、Nonce 与上游认证在后者。三个子进程由各自父角色挂起创建，每次 `CreateProcessW` 的显式继承只有 stdin、stdout、stderr。本轮对冻结 AST 重核此列表及第 835 行的实际创建调用。正式阶段放行必须另有可信的出生对象与独立端点，不能把普通组件的两项端点登记为项目已经拥有。 [角色入口](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [冻结继承和进程创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803) · [实际 BOOTSTRAP 验证](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:884)
2. **事件只能授权继续。** 若读取仍靠路径，须检查当时实际令牌和路径在卷、File ID、访问权和保护生存期上的约束。两个进程对同一对象使用同等有效令牌、相同权限请求及安全描述符时，DACL 无法按 P、H_s 等应用标签区分。只有当实际开放窗口排除了其它未获准主体，并在下一角色出生或授权失效前结清，时间隔离才可承担同令牌路线的部分责任。角色链按父先过门再生孩子有助于核可见的这四个角色，无法据此排除工作树外的同权限进程及已打开的文件别名。已核普通事件组件也只证明了实际所交付句柄的权限。 [角色与真实令牌边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_INPUT_AND_STAGE_BOUNDARY.md) · [标准事件权限与普通对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_INDEPENDENT_ENDPOINT_BIRTH_AND_ACK_CUTOFF.md)
3. **已存在的另一份原文表示也受约束。** P 写出完整 `original_approval_hex` 的锁文件后才生 H_s。若承诺的是「过门前没有读取能力」，除 Approval 原件还要核这个锁文件及它的所有读柄、映射或已流出的正文。若只承诺经核源码沿原门调用，实际读次序须证明，能力层结果仍单列。前置端点认证不能依赖提前读取这份锁文件来取得其中的 Nonce。 [内联原文与子角色出生](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1141) · [原分阶段范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FORMAL_INPUT_AND_STAGE_BOUNDARY.md)

## 逐案放行和成功判据

对每个真实角色，先把实际进程出生身份、已批准源码、该案 Grant 与 Policy Commit 及角色专属端点绑定。已有组件是证据管道加只允许子进程等待的无名事件。建议核对的必要次序为：角色在获准范围通过原 Approval 上游门 → 外侧获得可信阶段证据 → 它核当案 Approval 的实际持久提交、原件身份和权限 → 外侧放行该角色 → 角色从确切只读对象获得实际原文 → 终点确认并收回。父角色通过及存在一份可恢复的 Approval 都不能自动产生其他角色的阶段事实。允许各角色在自己的门后引用同一份已确认的 Approval Commit，归档正文继续只落一次；每份实际读取仍要独立证明。同一底层文件可采用独立读位置的受准句柄，需真验权限、从零读取及关闭。 [独立阶段与物理读取合同](D:/毕业设计/research_g2_dsat_implementation/2026-11-18_r63/R63_CC02_QUALIFICATION_AND_RECOVERY_PROOF.json:300) · [同物读端的既有组件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_READ_HANDLE_HANDOFF.json)

- **复用一个双向事件有确定的失败调度。** 若同一个初始无信号的手动复位事件同时用于角色发「已过门」和角色等「外侧已准许」，角色先成功设置信号、随即等待即可在外侧没行动时返回成功。自动复位也存在角色先消费自己信号的允许调度。若从两方向都移除设置信号权，则无法完成该协议。有两个独立、新建、非公开的对象时，角色只持可发 READY 的端点和只可等待 RELEASE 的端点，外侧持相应反向权限。在无管理员旁路、无法取得另一端或伪造出生身份、角色的阶段产生器真实受信的条件下，角色自己的信号无法满足自己的等待。一份已设置的 RELEASE 无法延用到另一个角色或 Attempt。只看到 READY 也无法区分授权的代码位置与同一持柄进程中的提前设置。实际源码和载入必须可信，或有独立的受信阶段观察。 [既有只等待句柄实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_EXPLICIT_EVIDENCE_AND_WAIT_ONLY_EVENT_CHAIN.json) · [同步对象权限](https://learn.microsoft.com/en-us/windows/win32/sync/synchronization-object-security-and-access-rights)
- **成功放行无法证明实际读取。** 在保管对象和许可事件都相同的条件下，可以有两条记录前缀。第一条角色收到放行后，在开始读前退出。第二条角色读取了同一份完整原件，在留存读取回证前异常结束。若只留前置 Commit 和放行事实，两个前缀的持久证据相同。要登记实际使用，须有实际原文读回与该角色身份相绑定的后续证据。超时、缺失回执和写侧清理未确认均按原三态处理，消费令牌仍不得重用。 [保管、消费与完整恢复的区分](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_LOST_LAUNCH_ACK_RECOVERY_PREFIX.md)

## R6、R3 和持久证明的具体代价

原冻结写帧每条用 4 字节长度加 canonical JSON。只给 `{"event":"APPROVAL_GATE_READY"}` 或 `{"event":"APPROVAL_COMMITTED"}`，按实际 compact ASCII 和尾 LF 复算分别为 **36**、**35** 字节。一对即 71，当前 14 字节口径缺 **57**。若同一具名双帧应用于全部四角色，仅传输就需 **284**，缺 **270**。该比较固定了这两条 JSON 样式并对它们的新传输逐项计价。原帧若正式已承担相同阶段且双方证明同一传输，可复用原收费；冻结旧 `BOOTSTRAP` 来得太迟，当前不满足。 [冻结 canonical](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:71) · [冻结帧写入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:720) · [上一轮 14 字节 R6 模型](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_LATE_RECEIPT_INPUT_ARCHIVE_JOINT_BUDGET.md)

具名的双事件布局只计 READY／RELEASE 两个方向，每个活跃角色需要两件事件及四个实际拥有的端点句柄。四角色的对应对象均事先建立且同存时，该分项为 **八件事件、十六个句柄**，另计创建、传递、临时别名、读柄、观察者和失败清理。若实际排程允许前一角色完全结清后才创建下一对，事件分项可按串行条件核较小峰值。每个成功角色还须至少有两次设置和两次等待，涉及真实创建、限制转交、失败停止和逐柄回收。原普通四层样本实证的是一条证据管道和只等待事件，不包括项目四角色的双事件接线和实际隔离。

事件的设置及等待动作本身无管道正文，也不会自动产生持久证据。仅当已计的同案证据可以独立核验新阶段事实、真实提交和实际读取时，才有条件主张零新增持久正文。否则按真实记录、R1/R2、句柄、超时及失败分支补账。这里的 14 字节仍属于具名晚回执分支，并且当前正式预算和实现范围未获批准。因为这些放行发生于原 Meter 之前，现有 Meter 也无法替外层对新动作计费。 [实际等待超时与先行发送的关系](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_INDEPENDENT_ENDPOINT_BIRTH_AND_ACK_CUTOFF.md) · [原资源含义](D:/毕业设计/research_g2_dsat_implementation/2026-11-17_r59/R59_EIGHT_RESOURCE_COST_AND_APPROVAL.json:191)

`R62_ROLE_APPROVAL_GATE_TWO_DIRECTION_ENDPOINTS_AND_DURABLE_READ_PROOF_REQUIRED`。排除旧出生／BOOTSTRAP 原样承担阶段放行，排除单事件双向用法及未计价的具名双 JSON 帧。下一项可用已冻结的完整分支拟采源，审核能否把实际过门和读回合法映射到原已计的证据，而非另增无法计费的权源记录。CC02 早拒绝两案和已有 ABI 源码请求仍按当前范围独立。未编写阶段实现、修改文件权限，或启动任何目标。 [当前集中审批](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
