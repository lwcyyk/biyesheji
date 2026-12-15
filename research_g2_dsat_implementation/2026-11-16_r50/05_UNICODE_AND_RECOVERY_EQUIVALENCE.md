# G2-R50：Unicode与恢复等价

当前Unicode裁决为分支C，UNICODE_REVERSIBILITY_UNPROVEN。R50_UNICODE_REVERSIBILITY_DECISION.json逐项记录真实字符串来源与未证明部分。

## 条件可逆域

在原约定JSON语义及Unicode标量序列域D中，ensure_ascii编码把每个标量唯一转为其JSON表示，解析恢复同一标量。非BMP标量编码为一对UTF16转义，解码回同一原标量；容器按原语义恢复，得到R(E(x))=P(x)。

这条证明不自动覆盖任意Python str。R49普通字符数据已确认：单码点U+1F600与双码点U+D83D,U+DE00得到相同JSON。它仅排除全Python字符串域的单射，当前异常路径到达尚未建立。本轮没有把通用反例升格为实际运行缺陷。

消息可来自原生/locale文本、路径、stdlib错误、source行和notes；目标三份源码没有完整标量域检查。局部ASCII控制码、锁定source文本与其他边界分别审查，不能用局部已知字符串排除全部未知来源。strict UTF8不可编码值也不能伪填原字节长度/hash。

若原合同已有足够输入域限定，只需证明两个Producer实际满足该前提。若确有允许的非可逆输入，新增codec或排除该输入都会需要独立表示/范围批准。本轮仅提交停放的静态域证明申请，没有采用新codec。

## 可恢复引用的八条件

R37 EQ_REF已限定批准抽象可逆关系。必须同时满足：全文/对象实际存在；source/event身份准确；原协议可靠持久化；body/locator完整性；确定恢复；保留期可用；失败明确识别；body、ref、重复与共存费用全计。

对原v和同一可用不可变B，定位X(B,l)在原语义域已核对等于v，decoder重复这些检查并返回X，故恢复v。完整性摘要只在继承信任假设下绑定；单独SHA/length或一个对象id没有提供逆变换。

引用不得用未观察的期望值替代实际source/结果/费用。相同body下不同owner事件仍独立。若body缺失、定位歧义/循环、过期或内容不等，标记REQUIRED_EVIDENCE_MISSING及完整接受false。

1024B ref、512B locator和0新增runtime路径保持原范围，该规则未提供新的文件/读取许可。当前具体decoder、locator、保留期值及本体持久化实例没有通过，所以“引用合同抽象证明”与“实际引用可用”分别登记。

## 表示矩阵

全文字节、原约定JSON树、指定异常投影、文本+结构化值、现有codec可在明列条件下无损；抽象EQ_REF在其完整域内已证明。hash-only替代原文为LOSSY，任意原生对象的通用序列化没有原合同授权。

现有codec只能恢复其输入原字节，无法修复在生成原字节前丢失的chain、args或字符串区分。没有使用平均压缩率充当最坏容量界，未作2MiB全局通过判断。
