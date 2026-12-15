# G2：S自身终态及标准ZIP来源进展

本轮为progress，目标active、总体验收INCOMPLETE。原CC02两案156项结果继续复用。正式Native、R56 14/20、原28/54运行均为0；默认八类额度仍为null。

## S V3的实际补证

新增D:\毕业设计\auth-lifecycle\native\g2_native_supervisor_v3.c及对应构建配方。源码SHA e34fbc1fdfbcd14ba9753f5647dd9ff8d2cf179ba5481feb388adae21c016c2a；保护EXE为D:\G2-CC02-FormalHostCode-V1\g2_native_supervisor_v3.exe，253440字节，SHA 3e2828b85c5a4e6f991da2088236c05e91f573f396962b69429e9fd2209021cd。/W4 /WX、独立PE解析、标准SHA／JSON／路径测试及6-native足额、native不足、clock不足、独立tail准入测试通过。C1/C2及历史原字节保留。

V3补齐真实S身份、primary类型/elevation/integrity、child primary、QPC频率与epoch、Guardian提交／读回／accounting原字节，以及自身回报前峰值。已逐次在显式native入口发出前计费，包含QPC、QPF、SetLastError/GetLastError；工作和收尾分别准入。普通P、admit/controller/main、R/O/I与证据Codec保持原范围。

外侧源绑定观察器为D:\毕业设计\auth-lifecycle\scripts\observe_g2_native_supervisor_v3.ps1，保护副本已发布。它复用返回的原Process.SafeHandle，先读活体身份，再等真实终态并读同句柄峰值／退出。实际数据在G2_NATIVE_SUPERVISOR_COMPONENT_OUTER_ACTUAL_V3.json；组件主回证在G2_NATIVE_SUPERVISOR_COMPONENT_V3\supervisor_receipt.json。

| 真实观察 | 结果 |
|---|---|
| S原PID／创建FILETIME | 47180／134402956111713398 |
| S退出FILETIME／退出码 | 134402956114586421／0 |
| 同原句柄及活体映像 | PASS；目标V3 EXE |
| 终止后重新查询映像 | Win32 31，保留该失败；采用此前活体映像与同PID＋creation＋原句柄关联 |
| S回报前working峰值 | 7688192 |
| S完整lifecycle working峰值 | 7946240，较前者增加258048 |
| S回报前commit峰值 | 2441216 |
| S完整lifecycle commit峰值 | 2461696，较前者增加20480 |
| 外侧单调观察窗口 | 0.7189485秒；含输入pins至终态metadata，runtime/Add-Type准备在此前 |
| 组件child退出 | PID28796，真实退出0 |
| 原始流 | stdout/stderr各7字节，两个regular-file EOF、SHA和FileID确认 |
| Guardian | total1、active0，已保留144字节提交和读回以及48字节accounting |

组件普通角色及完整外侧终态观察PASS。观察器CLR／managed隐式费用和原生CloseHandle返回仍单列；Dispose返回、SafeHandle.IsClosed为true，原生CloseHandle结果未由Process.Dispose公开。原外侧FILETIME以精确JSON整数输出，复核结果已另存十进制字符串；后续正式序列化应使用字符串。

## 同次V3费用

原报告417条选定操作；最终回报和最后关闭后缀按原源码成功路径推导，由独立原S退出0佐证。

| 维度 | 工作 | 收尾 | 同次合计 |
|---|---:|---:|---:|
| 选定操作 | 300 | 151 | 451 |
| 全部源码具名native入口（含辅助） | 1803 | 906 | 2709 |
| 读取请求字节 | 447735 | 63577 | 511312 |

合计由451选定API＋1355 QPC＋1 QPF＋902状态捕获组成。按实际selected/native两组准入，工作native余5697、收尾native余1594；选定操作余900／185。R1时钟含QPF共1356。S与child接受正文合计32944。已知S句柄在审定退出0成功路径后为0。源码native计量与选定操作分列，CLR／loader／CRT／外侧增量继续待合账。

## 读取差额与真实新输入

保持原SourceFileLoader.get_data返回对象的实际钩子测到单运行时源码导入返回1139426字节。将当前文件来源布局、四角色同路径导入及外部PE具名价格合账后，条件前缀35038371，距33554432缺1483939；输入、metadata、失败和其它收尾尚待加入。正式实际超额仍为UNKNOWN。

标准代码归档内存往返将1598210原库字节编码为410527字节，SHA002cb3205697f247004dd442834b7686a78a989e2c561c8e764af4b914ef2e26。新只读输入为D:\G2-CC02-FormalHostCode-V1\G2_PY312_ZIP_V1，9个文件、root/DLLs/CACHE三目录。原exe/DLL字节保留，新18字节._pth只列stdlib.zip、DLLs和当前根。逐文件BA owner、受保护DACL、普通RX、FileID、完整SHA及同物回读通过。代码部署单列准备费用，正式32MiB读取／2MiB证据预算保持。

真实标准ZIP运行时钩子捕获92个源码打开、124次raw读取、1015808请求／返回字节、92次关闭；包含实际BufferedReader预读。pre-hook bootstrap仍待单列，数值覆盖钩子安装后的范围。

新增D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification_zip.py，86895字节、SHA2907d7c5ca5c617e27232cf50040effd4044026f9ab6974efddf71e3cc884479，保护副本已发布。只改SELF/PYTHON/CACHE与verify_module_origins；admit、validate_limits、controller、main、entered_main、Native、Bus、spawn、child_role、resume、unwrap的AST保持。frozen模块绑定真实PE代码提供者；ZIP模块绑定真实zipimporter.archive、成员及spec.origin；物理archive经原pinned函数核原字节。

实际逻辑来源组件PASS：49个ZIP模块、16个frozen名称；错误archive报STANDARD_CODE_ARCHIVE_REFERENCE，未声明成员报ZIP_MEMBER_SOURCE_UNDECLARED。实际ABI加载和来源函数均未替换；组件仪器具名列入来源表。该结果保留逻辑来源与完整物理G4的范围差别，完整证书门保持false。新增研究机制及创新分离主张为0，沿用标准代码包装和来源接口。

## 直接剩余门

1. 对ZIP bootstrap、真实PE／archive连续性、原P显式复读、准确输入、失败／格式化／shutdown及外侧费用形成同次完整32MiB账。
2. 将所有新原始字段、最后关闭和外侧基础设施的资格及费用闭合；规范FILETIME字符串。
3. 按新P精确源码／输入闭合B–H的正常、首失败、完整原文及P＋S的R6/R7包络，复用CC01已证结论。
4. 结合实际角色／线程／high-integrity信任范围、精确R3/R5/R8合同冻结完整一次性执行包，随后真实Native、R56和原28/54。已有概括授权继续适用，研究者当前无需重复表决。
