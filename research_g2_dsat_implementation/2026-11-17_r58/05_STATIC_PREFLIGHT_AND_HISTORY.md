# G2-R58：静态验收、费用与历史

局部源码装配已完成；完整执行预检维持BLOCKED。R58_STATIC_PREFLIGHT.json列出20项源级检查及其平台/信任/资源前提。全部检查属于源码、声明、调用顺序与责任检查，未进行任何动态验证。

## 静态检查

已解析最终AST，核对唯一新增文件、顶层无import/动作、15项标准库、24个允许API、固定SELF启动argv、三Job/三Child、成员/identity先于恢复、禁止breakaway、带序号的Barrier、独立Stop/Wait/GetExit/R空证据和部分所有权隔离。

所有八类批准值保持null，真实argv未发布；默认缺policy先RESOURCE_LIMIT_NOT_APPROVED。未运行--help、任何角色、原生探测、H、Driver.main或14/20/28/54。没有使用模拟Native函数或调用目标函数的复制品来冒充静态证明。

静态元数据构造时曾对OUTPUT的BASE+字符串表达式使用literal_eval，得到ValueError。随后改为读取R57冻结JSON中的准确路径；目标源码/函数均未求值。事件见sources/STATIC_TOOLING_NOTES.json。

## 本轮独立计费

令R_x为各role的ReadFile尝试数，w_P为P对三个process handle的非终态等待迭代总数。Child未进入自身收尾的基础分支，其显式Native包装费用为（祖先终止传播竞态的额外项另计）：

| role | 条件公式 |
|---|---|
| P | 90+2w_P+R_P |
| H_s | 34+R_H |
| L_s | 31+R_L |
| W_s | 7+R_W |

P的90由停止前固定70、正常cleanup16和4次协议WriteFile组成。cleanup16独立推导为Terminate1+最终Wait/GetExit6+关闭7+Job查询2；非终态poll另计2w_P。本轮未套用R56的旧16或R57的指定17。

对每role，接收正字节总数B_x及reader数s_x给出R_x≤B_x+s_x，后者允许每stream一个EOF/错误/最终pending。全体s=9，条件总Native≤171+2w_P+ΣB_x。该松界描述显式包装，实际B、poll份额和原生隐式成本尚未确定。被强制终止的Child还可能未开始某次末尾read，故不存在已观测固定调用总数。

完整正常协议发送14帧、接收14帧，源码messages计费28；总显式新建Job3、Child3、pipe对象9、注册handle条目31，另有9份继承stdio。九reader加一watchdog；P输出FileIO峰值8；目录2、文件8。

失败cleanup条件界独立写为1+2c+2w+h+2，其中c为已知/发现的process handle数，h为注册handle数；P c≤3/h≤9，得18+2w，H_s/L_s c≤1/h≤9，得14+2w。每个已初始化属性表另计1次Delete。96个cleanup保留credits仅提供拒绝守卫，完整可行性另需费用证明。

全进程RSS、CRT/线程锁/loader/API隐式对象与I/O、完整JSON/hex/traceback/queue峰值及P外部尾部均未得全界。原八类名称和单位原样保留，完整proposed_limit与approved_limit均null。完整推导见sources/RESOURCE_INTEGER_DERIVATION.json。

## 历史与证据

继承保护域3016项、58份历史来源锁、5个原缺失状态。H/R55/Driver/Runner/Supervisor/Python与所有旧交付逐项哈希核对，前后结果存HISTORY_BEFORE/AFTER。新增文件另以源码快照、Diff、R58_SOURCE_LOCK和最终SOURCE_LOCK封存。

原704项70,126,955字节与19,976条件读取费用，以及旧nlink/pth/7变化/5缺失继续继承；本轮未枚举新运行来源目录、未删源、未提升32MiB/10000。

NQ01—NQ08为同一次未来轨迹的检查面，全部NOT_RUN；NQ08失败分支的存在不代表正常轨迹已实测全部失败。未来若需要额外故障campaign，须独立授权。

## 状态边界

SOURCE_ASSEMBLY_STATIC_REVIEWED成立。R58_STATIC_PREFLIGHT_PASSED=false、R58_STATIC_PREFLIGHT_BLOCKED=true，原因是完整来源、真实Build、八类全界/批准、完整正常失败容量及独立P尾部未闭合。

ROOT_RUNTIME_QUALIFIED=false、FULL_OS_MEMBERSHIP_VERIFIED=false、GLOBAL_UNSUPERVISED_WINDOW_EXCLUDED=false。G2/G3/G4/T20/D1-B1及所有部署授权保持原状态。

## 祖先终止传播的额外分支

文档中的逐层终止允许父角色在自身被终止前短暂观察到Child EOF，进而进入源码finally。故不能仅凭直接TerminateProcess的语义排除这段窗口。基础公式另加δ_H、δ_L：按本轮h≤9、c≤1的保守cleanup包络，δ_H≤14+2w_H，δ_L≤15+2w_L（含至多一次通道失败帧）。结合Read字节松界，全体显式包装保守界为200+2(w_P+w_H+w_L)+ΣB_x；隐式CRT/异常/线程/持久化仍独立未证。可能的原始stderr也须纳入R6/R7完整生产者域。所有这些是纸面条件界，原生运行仍0。
