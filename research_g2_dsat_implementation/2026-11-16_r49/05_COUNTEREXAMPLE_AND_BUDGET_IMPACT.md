# G2-R49：反例审查与预算影响

完整记录为R49_REACHABLE_COUNTEREXAMPLE.json和R49_BUDGET_IMPACT.json。结果为 `INPUT_DOMAIN_UNPROVEN`：没有建立当前冻结接口内触发、字段、全部字节和预算差额齐全的可达超额反例，没有证明可达无界输入。

## 已完成与尚待完成的见证

1. S局部五字段投影的deadline见证有明确源码/调度前提：分别在open入口和ADMITTED append入口超115秒，均生成110B相同投影，原traceback位置不同。它依赖未来独立准入前提，无法当作当前完整可执行输入，更没有反驳所有Witness字段的联合恢复能力。
2. Python双代理字符串的JSON非单射是普通字符域见证，大小14B，项目异常路由未证明，且没有超额。
3. 标准格式化器对16个Group叶节点省略第16个详情，源规则可复核；项目Group构造/到达未证明，未冒充当前异常输入。
4. _safe_string渲染失败时替换文本有源依据；当前允许的分配失败/中断能否在具体点发生，尚无故障运行或字节齐全的容量实例。

超长RuntimeError、任意多notes、任意cause图或虚构文件路径都没有直接加入合法输入。来源nlink/.pth冲突、null批准也没有被假定已经修复。

## 十类主动挑战

最长路径P尚未绑定；大量转义字符在源常量子域中未出现；异常链/长traceback的全输入界缺失；handler再失败可影响输出但未取得具体最大文本；同一错误两文件可共存，条件上界已证明；exit0 memory_error路由成立但全文未定界；F为null，不能选一个数值制造超额；380份源码最大行宽已检查；多个大Producer的联合可达取值尚未证明。

SourceC的格式化尝试最多2次；完整描述符可在2个文件出现。Group/notes/未捕获stderr的全域文本重复不能用2直接界定。SourceS的18个直接调用/投影上界也没有被当成18个最大消息联合可达证明。

## 容量阈值和真实需求

EARLY cap65536要求D≤65535；失败于第j项的RESULTS需要1413+D+3(28−j)。若同一D通过EARLY且其余写入正常，两文件安全包络132565B。它约束已经接受的成功共存分支，无法证明所有合法异常D都能进入。

若outer新故障替换为D2，EARLY只约束D2，原D1仍待RESULTS容量约束。完整所需字节为1414+D1+D2+3(28−j)，两份不同描述符不能相互借用尺寸界。

S错误自由receipt基准中primary的null替换增量为S_i−4；k项cleanup替换空数组的增量为ΣS_i+max(0,k−1)。memory_error还替换成功memory对象、增加键及复制，按实际位置逐一计费。原全L0缺失字段的必要增量仍UNKNOWN。

## 文件、内存和合同边界

没有新增磁盘temp或atomic rename。已存在文件与最终序列化缓冲共存；异常对象、TracebackException、linecache、join结果、JSON str/bytes和LF都可能占RAM。内存对象别名无法免除不同目的文件的字节。

原2MiB、Child预留933888、父W最大1163264、L/W/F/S/A/Raw/P未知状态和八类null批准保持。两个Producer即使以后取得完整界，也无法自动关闭其他来源/资源/T20/父尾部和完整Witness责任。

当前最小问题处于原字段保真映射与完整输入域；预算适配尚不能开展全数值结案。本轮将其形成可审阅的合同草案，未自动采用修复。
