# G2-R50：Child格式化与双文件审定

本轮先区分三个值：原异常的指定字段P_fields；原合同参考生产器的P_text；当前C格式化器实际生成的T_C。它们需要明确对应，不能只凭字符串名full_traceback相互替代。

## 原参考与当前调用

历史failure文本经过原State.redact及traceback.format_exception，后者使用compact=True。历史case文本通过unittest父方法：清理相关框架帧、capture_locals配置、compact=True，按buffer状态追加输出，再沿原redact。

当前C从异常对象直接调用TracebackException.from_exception(capture_locals=False)，未显式传compact，默认False，再format(chain=True)。它没有调用原State.redact或unittest清理。完整映射需要绑定失败profile和原参考，不能以当前输出反过来定义原golden。

## 条件等价的窄域

对同一异常/同一frames，若cause/context均不存在、无Group、notes为空、格式化无失败/副作用，使用同一源码/linecache/global tracebacklimit，原rho对结果为恒等，则compact差异不影响生成字段，F_C与原failure的标准格式化文本相同。若比较原case，还需原unittest清理不改变frames、buffer=false、tb_locals=false等条件。

该结论只是窄域定理，条件没有被当成新的允许输入限制；当前完整异常族覆盖仍未证明。其他原args/OS属性/结构化frame义务也不由文本等价自动解除。

## 默认格式规则

15对应异常组宽度，10对应异常组深度，3对应重复帧摘要阈值。原F_ref本来采用的显示语义可以进入P_text定义，但不能把这些数字写成原始输入上限，更不能据此省略独立要求的args或其他数据。

chain=true依cause优先、未suppress时context的规则显示。原需要的链内容保持；全部隐藏边、循环身份图和rawnotes对象不从这一调用自动获得新强制义务。若结构化存储用于再生成原文本，必须保留足以再现选择/顺序的元数据。

safe_string的替代、notes getter失败、缺失source行和格式化再次失败，都须与成功原文区分。保存全部“实际生成文本”只说明该文本完整，不证明原必需内容已全部取得。

## 双文件

innerhandler生成的D被result/failure引用，EARLY和RESULTS在都成功时各有一份同样的canonical(D)子内容；完整文件因容器不同而不同。第二份序列化不调用第二次格式化。

若outer失败生成D2，EARLY可改存D2，RESULTS仍保留D1；两者不能合并为“同一错误”。格式化次数≤2、原生目的文件≤2、同D成功共存132565B条件界保持。大D无法通过EARLY时，后续RESULTS可能根本未发射。

引用复用只能在完整D本体已可靠持久化、两个事件/位置/身份都保留、原EQ_REF全部条件满足时采用。当前没有具体引用实例通过证明。

## 已确认的最小源码缺口

main中 `result.update(status=ERROR, failure=record_bounded_failure(error))` 先求值failure关键字表达式再调用update。formatter失败会使已知call异常留在RUNNING。该缺口直接对应R37 G2-O01/test_outcomes的先登记义务。

因此最小实施申请仅允许未来单独批准Driver.main顺序修复及诚实诊断状态；不改formatter、codec、原28/54或原测试期望。完整格式化等价仍为UNPROVEN。
