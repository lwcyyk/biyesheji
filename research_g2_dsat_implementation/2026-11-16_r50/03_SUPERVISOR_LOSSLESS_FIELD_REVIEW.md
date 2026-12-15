# G2-R50：Supervisor字段审定

完整13项表见R50_SUPERVISOR_FIELD_DECISIONS.json。当前五字段只能按各自目标分量审查，没有whole-exception恢复证明。

| 当前字段 | 可以确认的分量 | 仍需前提/责任 |
|---|---|---|
| operation | 实际传入的操作标签 | 不能替代全部原stage/category/code或traceback位置 |
| type | 实际__name__简名 | 原name/分类语义保持；不宣称qualified/liveclassidentity |
| message | str成功时取得的完整返回值，源码无本地切片 | 原目标T_m/F_ref/rho一致、输入域可逆、可靠保存；不从message恢复args |
| errno/winerror | 实际getter取得的已知数字 | 原native字段来源、安全值域、None/不适用/UNKNOWN理由映射 |

对新建AdmissionError且无属性修改的窄域，native错误号不适用；这不覆盖OSError。可靠Native整数必须完整保留，0是实际整数值，无法替代未知；同样不能把所有None都解释成已知缺省。

原参数/OS属性/必要frame与文本字段在适用exception profile下有完整义务，目前S未采集。完整消息如果确已取得且可逆保存，可以满足其消息分量；message缺失、转换失败或不符合原目标时才记录FULL_MESSAGE_NOT_PRESERVED，不能因为缺traceback便断言已取得消息本身必然缺失。

原类型名与完整classidentity分别裁定：简名可满足原简名字段；在一般类域中两个类可同名，不能用它替代新强identity。R37来源模块的object binding不能自动移用。

## memory_error的数据类型

memory_error是资源观测错误描述符；底层OSError是来源。原始恢复目标首先应绑定P_obs：owner/PID/creation、API、sample/phase和UNKNOWN结果、可靠错误事实；资源UNKNOWN不等于内存0。

R37的generic来源/费用/错误号等事实按原语义保持；将完整原生异常profile普遍加给每个新资源事件需要明确适用表。此处没有选择一个弱profile来豁免已经要求的原数据，也没有默认把资源描述符变成整个throwable。

最多两条记录需分别保留实际owner/event。相同body可在已批准EQ_REF前提下复用，但两个event引用与来源仍不能合并。18次直接记录安全界、2条memory_error及exit0共存源码路由按R49保留，实际运行0。

## 缺失与未来修改

若适用原args/OS/frame/text义务，没有取得完整内容或有效引用，必须保持完整验收false。当前perfield完整性/原因桥接未完整，原长度/hash未处理时为UNKNOWN。

本轮没有批准S全域新增rawnotes/hiddengraph/typeobject身份。当前准确缺失字段与适用范围在合同附录中保留；S全文补采代码不列入下一项最小Driver顺序修复。
