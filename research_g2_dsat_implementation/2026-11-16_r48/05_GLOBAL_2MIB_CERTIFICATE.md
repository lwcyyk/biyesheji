# G2-R48：全局2MiB条件与反例检验

完整证书为R48_GLOBAL_CAPACITY_CERTIFICATE.json；反例尝试记录为R48_CAPACITY_COUNTEREXAMPLE.json。当前完整预算结论未取得，存储前缀守卫仍有条件成立。

## 四项同时成立的责任

| 条件 | 当前值/责任 | 完整需求结论 |
|---|---|---|
| 每行serialized≤L | L=null；Pipe与有限子域有界，错误全文未界定 | UNPROVEN |
| 普通累计≤W−F | W/F=null；S/A/双Raw域未绑定 | UNPROVEN |
| 最终receipt≤F | 全域receipt界和F均未取得 | UNPROVEN |
| Child预留+W≤2097152 | 原码要求933888+W≤2097152 | 仅未来完整准入后的条件守卫 |

W最大可分配1163264B。仅499118B新增成员保守界与该容量相减，分量余量664146B；原有状态/样本/Pipe/receipt及完整Child义务尚未全部支付。因此NORMAL_PATH_TOTAL、WORST_FAILURE_PATH_TOTAL和完整REMAINING_MARGIN保持UNKNOWN。

字节上限由预收费、exclusive一次写和append-only协议控制，在FileIO实际扩展≤请求、独占新目录、无外部修改等前提下，已接受存储前缀≤933888+W。该守卫不能证明全部正常/失败Producer都能发射完整内容。

## 共存和重复费用

实际原生输出为Child最多8文件与Supervisor1个witness。未确认持久化、charged和confirmed是同一追加分配的不同知识视图，不能再把uncertain量叠加成第二份文件。完整落盘与需求大小、可用性分别核验。

Raw和Base64没有独立临时文件；两Pipe实际内核容量未知。原witness已提交前缀、最终receipt JSON、hash/LF副本和未知追加尾部可能共存。当前没有atomic rename和额外磁盘temp，额外磁盘发布temp=0；RAM/内核/对象头/codec工作区保持未知。

R47的一帧可见负载可保守写为875180+2q+2b(q)，在q65536为1181020B，再加source rows/private pins、cursor/receipt、对象与native分配器。此数值属于RAM分量，无法拿来与输出文件预算直接比较。ADMITTED编码发生于Child创建前，但来源记录与pins仍可在后续Raw/receipt阶段存活，不能假设已全部释放。

## 十类挑战的实际结果

来源K704没有命中2620或新1310条件。单来源行649B只是上界，未声称各最大值能同时出现。双Raw上限、A/S和L/W/F未批准，无法虚构一个完整有效packet实例。分片填充和头费用已证明，具体最大分片运行轨迹未取得。

完整error/traceback的最长合法实例仍缺少源码域证明；本轮未注入任意RuntimeError长串来冒充可达错误。正常/失败Producer同时取上界的联合可达性也未证明。

T16的dense输入属于源码有意测试MODEL TEST_RUNS拒绝；它没有变成实际Child文件容量超额。无磁盘temp反例，Child+W守卫的等式也无法用作必需需求超额实例。

所以 `R48_CAPACITY_COUNTEREXAMPLE_FOUND=false`：没有为当前冻结输入族建立完整、可达、数字齐全的容量超额见证。新的K1310结构排除是一般必要条件；真实nlink/文件类型拒绝属于来源接纳见证。二者都与当前固定K704的容量反例分开登记。

没有反例无法替代全称证明。当前缺少的参数、Producer界及L0对应关系已逐项定位，所以完整容量证书继续BLOCKED。
