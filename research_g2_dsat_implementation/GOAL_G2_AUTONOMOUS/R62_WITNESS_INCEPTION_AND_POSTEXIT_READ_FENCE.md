# R62 原 Witness 从创建到提前终止的独立保全

上一轮的未读推论需要原 Witness 的完整前缀。现在复核了两项真实约束。冻结 P 要求两级输出目录都尚未创建，并由自己以 `xb` 模式独占创建 Witness。此前同物只读副本的 NTFS 实测起点则是已有的 `GENERIC_READ|GENERIC_WRITE` 打开对象。**不能直接把这项已通过的只读副本证书套给冻结 Witness。** 现机两级目录和目标文件均未出现；最近存续的研究父目录现有八条 DACL 项，全部继承，未设 DACL 保护。 [原证据文件创建](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:394) · [历史同物权限实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FINALIZER_READ_ALIAS_SHARE_CONTINUITY.json)

## 已确认的两个时间切点

| 观察阶段 | 冻结行为或既有对象保障 | 还缺的实际证明 |
|---|---|---|
| P 创建文件以前 | `Evidence.__init__` 同时检查父、子目录不存在，随后逐级创建，再先打开 Witness。事先预建这两级目录或文件会离开原入口合同。 | 外层须在最初实际创建前已取得对祖先名称和创建者的独立约束，或有经过审定的替代接口。 |
| P 活着并写 Witness | `Evidence.open` 使用无缓冲二进制独占创建 `xb`，Python 层只有写能力。先前的只读副本证明依靠一个已有读写权的受信打开，原实验独立的只读禁止写共享打开在写端仍存时返回 Win32 32。 | 要证明实时保护，需用实际许可的共享组合取得相容的属性或身份观察句柄，并独立排除其他改写、截断、删除和写映射。 |
| P 真正停止后 | 可以审议持有原受信身份锚、关闭最后写端后按真实 File ID 取得只读且拒绝冲突写入和删除共享的读柄。 | 验该同一对象确由实际 P 创建，全部写侧与在途 I/O 已结清。后开获得强共享边界不能填补创建后的早期空窗。 |

`DUPLICATE_SAME_ACCESS` 本身保持源句柄已有权利。模式 `xb` 不提供 Python 层的读接口；实际 Win32 创建掩码和分享模式在正式入口尚无同次观测。若考虑对现有写柄另请求读能力，必须用真实授权及该对象的规则验收。当前资料只支持“不能继承旧读写对象的成功结论”，未断言所有有权限的重新打开都会失败。标准独立打开的访问模式与分享模式均受同一对象所有已开柄的相容性约束。只读句柄也不能替曾有写能力的对象执行要求写权限的 `FlushFileBuffers`。原 P 的已确认 fsync 和外层自己的读取是分别可核的事实。 [Python open 模式](https://docs.python.org/3/library/functions.html#open) · [微软 DuplicateHandle](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle#remarks) · [微软 ReOpenFile](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-reopenfile) · [原外层同步权限实测](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_W_STDERR_OBJECT_FINALIZATION_AND_CAPACITY.md)

## 仅靠最后读到同一 File ID 仍不足

考虑两条符合下述弱外层观测的纸面轨迹。第一条的 P 写出有效前缀 V 后退出，没有追加所查的恢复触发行。第二条已在同一物理对象中成功同步追加触发行，随后该对象仍存在另一个未经排除的可写能力，结束时把正文变回 V。外层只在最后打开、固定同一 File ID 并读取完整 V 时，两条轨迹的 File ID、长度、正文摘要和规范上下文可完全相同，实际恢复许可历史却可不同。该反例的前提是取证合同未排除持久行被删改；它不声称当前机器上曾发生改写。已有终态签名若只绑定这份最后可读正文，同样不能推出早期前缀未被修改。 [原前置行与未读证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PRERESUME_WITNESS_AND_UNREAD_PROOF.md)

当前只读检查验证了实际研究父目录存在、非重解析，两级目标目录及实际 Witness 均不可见。该父目录 DACL 为八条继承 Allow ACE，其中四条为对子对象继承的 InheritOnly。这是描述符和路径元数据，未通过这些条目推断任一未来角色的有效访问。先前的具名写受限令牌对该父目录的 `FILE_ADD_SUBDIRECTORY` 拒绝另有 `AccessCheck`，该回证只适用其观察时点和实际令牌。当前冻结输出对象尚不存在，因而无法声称已经持有其创建至终结的同物证据。 [已有受限令牌及实际描述符核验](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WRITE_RESTRICTED_PATH_ADMISSION.md)

## 可进入正式评审的两条强基线路径

- **保留 P 的原创建顺序。** 从 P 消费启动许可前就在存续的更高一层祖先建立独立、可证的保护。它允许本次已核主体创建指定两个新目录和唯一 Witness，持续排除无关进程抢占名字、改写 ACL、替换祖先、写入或截断、删除及可写映射。已确认 P、独立保护者和实际进程树的身份与权限必须足以支持这项排他条件。外层可在文件创建后以实际相容的元数据、禁止共享删除或其它等效方式持续持有身份，条件性支持原路径。已有的名称空间约束可以覆盖取得身份锚之前的区间。创建前的实际 BASE 权限和正式身份均待授权与运行核证。
- **审定受信外层参与创建边。** 在独立批准的源版本和实际受保护根中，以确切的打开权限和对象身份绑定，先把真实 Witness 所属的同物身份观察或已核读锚交给独立外层，再允许 P 进入相关记录或恢复许可的路径。这要明确记录成功返回、保守拒绝、访问范围及挂起区间。预给外层可读取的冲突分享方式无法免除保全已有写端的检查。若采用外层预建或句柄入口，必须审定冻源所需改变，保留新鲜目录、独占写入、容量、语义、身份、原始记录格式和失败停止约束。已有 ABI 编写请求与两文件早拒绝请求均没有给出这项正式改动。 [现有源码范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_DIRECT_ABI_SOURCE_AUTHORIZATION_REQUEST_V1.md) · [早拒绝的现有两文件作用域](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_EARLY_SUPERVISOR_AND_TWO_FILE_APPLICATION.md)

两条都要在外层确认 P 和所有可能写者结清后，以最终受保护的同物做长度、精确读回、File ID、校验和原始成功持久行的边界核验。若需一次新增全文读，在旧明确预留 **385,421** 字节的 Witness 配置下请求最多 **385,422** 字节，实际已计同物读只有经证能承担这次职责时才可复用。如果正式记录中要增加新签名、持有者或复制副本，另依实际资源付费。未能证明此时原 Witness 的完整性，缺恢复前置行的否定结论保持 `UNKNOWN`。 [既有 Witness 额度及前缀否定条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PRERESUME_WITNESS_AND_UNREAD_PROOF.md)

`R62_WITNESS_INCEPTION_CUSTODY_AND_FINAL_READ_FENCE_CONDITIONAL`。本轮验证了真实当前路径和父目录属性、原 AST 及旧同物样本的访问方向。下一项是在明确权限范围内择定可审定的创建边，并锁到仍存续的实际独立监督者。没有修改历史 ACL、源码或输入，未执行正式诊断、Job 或回归。 [当前审批事项](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
