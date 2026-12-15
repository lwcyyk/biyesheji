# G2 当前主任务状态 V21

Goal active。本轮有实质进展；CC02正式两案156 PASS复用。当前Root11/S15/P7来源组件235项、组件费用23项、本轮复核33项通过。新实测同时定位P7原始C异常源码读取缺口。正式Native、R56 14/20、原28/54仍0，正式额度消耗0，原目标INCOMPLETE。

## 新来源组件实测

P7、S15和Root11原保护对象及全SHA保持。新V9目录只从26行physical refs去掉_bz2.pyd和_lzma.pyd两行，24行catalog、29份完整S source pins、36项加载前租约均实际核对。两份物理扩展、旧26行catalog和全部历史锁保留，正式可选导入排除保持false。

Root PID 38636 / 创建134403477404639711；S PID 18056 / 创建134403477404933474。两个原句柄退出0，Y总2/活0，四路原始流均空且各EOF，Authority句柄最终0并释放原件。Authority工作237、收尾194。实际S映像9，较V8仅少apphelp.dll；该DLL的目录引用及租约保持。最初验收器固定10映像的断言停点原样保存，V9B读取同一次原始回证逐映像/完整pin/同物租约核对，组件重跑0。

| 同一参与方 | V8 selected | V9 selected | V8源请求 | V9源请求 | 请求减少 |
|---|---:|---:|---:|---:|---:|
| S15 | 844 | 808 | 23250151 | 22990133 | 260018 |
| Root11 | 335 | 328 | 245693 | 245535 | 158 |
| Authority | 447 | 431 | 71498 | 69321 | 2177 |

合计减少59 selected、262353请求字节。S工作部分257359=扩展正文257120+catalog237+两项EOF请求2；S报告成功回读另减2659。Root、Authority差额按实际报告长度及调用列账。映像数量变化与动态数值变化保留在范围内，全部差额没有笼统归因到两份扩展正文。

## 冷启动及原始预Writer入口

两份固定CPython3.12冷进程实测runtime P4=786432、P7=819200请求字节；runtime加10种parser输入分别835584/868352。实际每角色差32768，四角色131072的ast预付得到支持。该对照只有原函数runtime/parser，完整Driver Native实例0。

另外实际加载完整冻结P4/P7源码体，并以原始main([])完成未提供Policy的预Writer拒绝。两者原main→entered_main→admit，Policy/Approval均UNREAD，Writer/ROLE_BUS为空，恢复EVIDENCE_INCOMPLETE，Native和controller调用0。原BaseExceptionGroup及原C异常打印落盘；各原进程确认退出0、双EOF、原句柄关闭。此辅助拒绝未消耗正式额度，也未折抵原28/54或R56。

## 关键修正：原C异常打印绕过linecache

在完整原main的真实未提供Policy拒绝中，独立包装io.open记录原sys.__excepthook__的实际原始读取。NOT_PREPARED和使用原_source_view_prepare完成65文本READY后，均实测5次P7源码打开、38次8192字节底层请求，共311296请求字节，全部关闭；仅这部分至少48次打开/读取/关闭。辅助包装自身的8192字节另列，未加到Driver数字。原_io.open_code计数前后保持相同，明确显示两条读取入口各自的范围。

因此P7对Python linecache固定视图、文本一致性和被测open_code/tokenize/stat/lstat表面的既有证据保留。旧helper的physical_source_attempts=0只覆盖它实际安装的阻断表面；其原C输出一致性测试未拦截io.open，不能支持原C异常打印全部物理源读取为0。原始历史回证字节保持，本轮追加此资格解释修正。P7原C-source-IO全闭合在这个READY输入上为FAIL；完整试验是否实际超预算继续UNKNOWN。

本次失败输入族为未提供Policy的原始main调用，度量为原C诊断的源码请求/打开数；这是现有通用基线工程的计费反例，无新研究候选、无优于最强通用缓存方法的分离主张。后续最小工程工作为核清原C实际source-open签名，复用通用不可变文本适配，或为其全部可达失败族定价。原异常钩子、完整字段与原字节读取义务保留。

若未来正式资格化五次验证都能去掉两扩展，正文条件差额1285600；上一轮33512006条件投影仅扣正文后为32226406，对32MiB余1328026。该值仍缺真实正式输入、隐藏框架、全部失败和本轮发现的C读取账，正式排除尚未生效。未提供Policy失败与完整正常前缀互斥，因此没有把311296机械加到正常投影来宣称实际超限。

## 后续准入

优先闭合原C source reader和准备前失败；随后完成实际canonical输入/动态导入名域、同构建全部R1–R8与B–H、Authority/CLR/PSRP/loader隐式费用，再绑定真实证书派发原Native。实际R56 14模板/20变体/12要求与原28/54保持待运行。八类默认额度仍八个null，2MiB/32MiB不变。

依据：G2_P7_24REF_AND_C_TRACE_RECONCILE_ACTUAL_V1.json、G2_ORIGIN_ACTUAL_ACCEPTANCE_V9.json、G2_ORIGIN_COST_RECONCILE_ACTUAL_V9.json、G2_P7_C_TRACE_READER_ACTUAL_V1.json、G2_P7_C_TRACE_READY_ACTUAL_V1.json。账本使用精确前摘要和可恢复快照追加，旧合同、代码和历史锁均保留。
