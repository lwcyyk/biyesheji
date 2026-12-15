# G2-R50 最小无损异常合同（可签署审议稿）

合同ID：G2-R50-EXCEPTION-L0-PROJECTION-v1-DRAFT。审议状态：REVIEW_COMPLETE / 新增条款APPROVAL_PENDING。本稿没有修改R37、源码、测试、预算或执行授权。只有本稿标明的既有等价义务继续沿R37生效；待批准附录未自动生效。

## 第一部分：原合同保持与恢复目标

R37的37组、16组原义务批准、12组限定批准及9组待修改状态保持。原全文、原参数、相关OS字段、所需frame/source数据、原错误上下文与保护头不得借有界诊断替换。诚实缺失标记保留完整验收false，摘要与长度不能替代内容。

本合同恢复目标为原约定的证据投影P37(x)。原契约未要求整个活Python异常、__dict__、frame locals或runtime对象指针。应证明 `R(E(x))=P37(x)`。只有原合同明确要求完整对象且定义了对象等价关系时，才可另行要求 `R(E(x))=x`；当前没有这项通用授权。

P37分量依原适用profile绑定：保护头/已知原生错误号与分类事实；原异常消息、原args数据及相关filename/filename2/strerror；原要求的frame文件/模块/函数/行号/摘录；原完整诊断与case错误上下文；原必要日志。非基本args对象的值语义和可逆编码仍须明确。

原消息/错误文本应绑定原生产器F_ref、版本、输入与既有脱敏rho。历史源中failure文本为rho(join(traceback.format_exception(...)))；case文本为rho(unittest父方法的_exc_info_to_string(...))。保存其完整产出无需恢复已由原脱敏投影移除的秘密；没有新增脱敏或删改原受保护事实的权限。

原脱敏、原unittest清理属于历史生产语义。它们无法授权对其他字段新增过滤，也不能把原身份/费用/结果事实降级。Source excerpt候选0仅描述未渲染状态，未豁免原摘录义务。

## 第二部分：Supervisor字段表

| 字段/语义 | 必需内容与允许表示 | 恢复条件 | 当前实现 | 后续责任 |
|---|---|---|---|---|
| operation | 实际操作标签；适用原stage/code/category事实另保留 | 真实调用点绑定，不能把SUPERVISE当全部来源位置 | 已存标签 | 完整保护头对应仍需profile核对 |
| type | 原观测简名及实际要求的分类信息 | 同一读值、可逆文本；不能宣称恢复live classidentity | 已存__name__ | module/qualname独立义务不得自动新增 |
| message | 原适用消息目标T_m完整值/原文或已批准可逆引用 | 转换成功、F_ref/rho/编码域明确、完整内容可取 | 保存完整str返回值，没有本地切片 | 转换失败或目标未保留时FULL_MESSAGE_NOT_PRESERVED；全异常仍不完整 |
| errno/winerror | 已知Native整数及真实可用性 | 原Native描述符来源确认；未知有原因，非0 | getattr值或None | None的not-applicable/未知映射需明确 |
| args | 原异常证据profile中的完整原参数投影 | 已声明JSON值语义/顺序；非基本值不可用repr冒充 | 未单独采集 | 适用范围/编码先冻结，确认缺失后另批代码 |
| OS filename/filename2/strerror | 原相关字段及路径事实 | 完整值或有效引用；消息显示尚无已批准逆变换 | 未独立保存 | 不从str默认反推 |
| frame/text/excerpt | 原profile实际要求内容与顺序 | 原F_ref、source身份、摘录范围与恢复关系已确定 | 五字段未采集 | 保持缺失责任；不默认全部heap/frame locals |
| chain/notes | 已在原必需文本/参数/描述中要求的内容 | 恢复原目标，不新增隐藏关系图 | 五字段未采集 | 独立raw notes/隐藏graph须新批准 |
| completeness | 真实已保存、未取得、未渲染、未确认分别表达 | 不能用替代文本/摘要冒充全文 | 局部桥接未完整 | 原完整义务不由missing标志解除 |

memory_error是资源观测失败描述符，底层OSError是其来源；两者分别定义恢复对象。P_obs包括实际owner/PID与creation绑定、API、sample/phase、UNKNOWN结果和可靠错误事实。把底层Python异常的完整P37异常profile普遍加入每个资源事件，需要明确适用绑定，当前不能凭函数共用自动推定。

两个owner事件必须分别保留。内容恰好相同可共享一个完整body，但事件位置/身份/来源仍各自保留并满足引用条件，禁止按message/hash合并成一个事件。已证上界为memory_error2条；全异常模型的S直接调用18次，仅属局部计数。

## 第三部分：Child字段与双文件

当前C保存type简名、joined标准格式化文本、statusERROR、retryfalse。可以确认原样保存成功生成的T_C，不得由字段名full_traceback推断T_C等价全部P37。

F_ref与当前F_C必须独立比较：当前from_exception默认compact=False；历史format_exception及unittest路径采用compact=True，后者还清理unittest帧、按buffer配置追加输出并沿原rho。字段投影、过滤、版本、脱敏与输入域匹配后，才可声称等价。源码位置、原args、OS字段或原必要source信息没有被文本逆变换证明时保持未完成。

默认15是Group宽度、10是Group深度、3是重复帧摘要阈值；这三项规则不对应15帧/10成员/3层的输入域批准。原F_ref本来具有的显示规则可以是P_text的生产语义，但不得据此省略其他原必需args/字段。新限帧/删链/删notes仍需独立批准。

inner完成的D可同时进入EARLY和RESULTS，均计费；outer替换为D2不能覆盖RESULTS内D1事实。格式化调用≤2，直接文件位置≤2；同D成功共存条件上界132565B保持该范围，不能扩为全失败容量。

已知call异常结果须先于可失败格式化登记。当前main的result.update关键字参数先执行formatter，可能把已知失败留在RUNNING。该顺序缺口属于原test_outcomes/G2-O01义务，可在单独代码授权下最小修复，不依赖新增raw notes或Codec。

## 第四部分：Unicode域

当前为分支C：实际完整输入域可逆性UNPROVEN。Unicode标量序列上的现有JSON反变换可证明；全部Python str域有U+1F600与U+D83D,U+DE00同JSON表示的通用反例，当前项目到达路径未证明。

不能凭通用反例宣称已有运行缺陷，不能凭未找到路径宣称原值可逆。先证明实际message/path/locale/source/notes字符串域；若确有非可逆输入，再另批新可逆表示或明确输入合同。没有新Codec、静默替代或新输入排除授权。

## 第五部分：容量与引用责任

完整消息/type/frame/chain/notes/args等未证全域上界全部null。局部S18次、memory2条、C2次格式化及132565条件界保持。L/W/F/S/A/Raw/P、八类approved_maximum均未填新值；2MiB及90/115/120规则保持。

可恢复引用只有在以下条件下等价：完整原body真实存在；原source/event身份准确；已按原协议可靠持久化；body与引用有完整性保护；定位与恢复确定；保留期内持续可用；失败明确可见；body、引用、重复和临时共存费用全部入账。

形式证明：对原值v，已有同一可用不可变B和定位器l，实际核对X(B,l)=v（在原约定域内）后，恢复检查B/l并返回X，得到v。SHA仅按既有信任假设绑定内容；不能以其数学单射性代替原值相等。原EQ_REF对象1024B、locator512B、0新增路径保持；具体locator/decoder和保留期尚未核实，当前实例未通过。

## 第六部分：确需另批的条款

待批事项仅为R50_CONTRACT_CHANGE_APPROVAL_REQUEST列项：新要求整个异常/live type身份；独立raw notes或所有隐藏关系图；改变原profile适用范围或把当前F_C定为原F_ref而无等价证明；超出原JSON域的非基本args新语义；新Unicode编码/输入排除。

九组R37待修改有损规则维持原状态。保持原义务、完善既有字段的代码实现与上述语义变化分别管理，不能因源修改申请自动批准新义务或减损。

## 第七部分：实施边界

本轮源码改动0。唯一建议下一阶段为Driver.main单文件静态修复，范围仅已知异常结果先登记、诊断状态诚实和原结果不被outer/formatter失败擦除。细节见R50_MINIMAL_IMPLEMENTATION_REQUEST.json。

原args/TB补采、Supervisor profile、Unicode编码、引用实现均不在该最小申请中。任何新字段若改变原语义应先审批；保持同一原值的表示改进仍须冻结逆变换、源码差异及容量。

## 第八部分：验收与签署

静态验收须核对：每项字段的P37来源与状态；没有whole-object隐含义务；保持原rho与保护事实；每个E/R逆关系与域；current与F_ref输入/输出一致性；UNKNOWN与确知None/0区分；引用八条件；所有费用及未证长度；knownERROR先于formatter；原源码/测试/fixture及R37/历史锁未改。

动态检验只在独立授权后设计执行，至少覆盖formatter前后失败、D1/D2替换、同内容不同owner、引用缺失/歧义/损坏、原字段保真与Unicode实际域、原28/54不变。合同签署不提供运行/资源/来源/容量批准。

签署状态字段：研究者对既有等价确认与各待批附录分别记录；当前新增条款批准=false、implementation_authorized=false、execution_authorized=false。本稿完整形成，可审阅签署；未签附录不会自动生效。
