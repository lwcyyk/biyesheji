# G2 当前主任务状态 V23

Goal active，上一轮及本轮均为实质进展。CC02正式两案156 PASS复用。正式Native、R56 14/20、原28/54仍0，正式额度消耗0，原目标INCOMPLETE。

## 已解决P8丢源码片段的具体接口原因

取得CPython v3.12.14的traceback.c、fileobject.c、tokenizer.c，逐字复算Git blob SHA-1并另锁SHA-256。原C source reader依次io.open(rb)→PyObject_AsFileDescriptor→原生编码探测→lseek(fd,0)→TextIOWrapper→逐行读取。P8的BytesIO.fileno失败使C直接返回，已有失败草稿及原字节保留。最早上游传输文本去掉末尾空行的V1副本另存；准确V2 blob作为来源，未混用。

## P9通用工程修复及实际保护对象

P9在现有最强通用不可变字节缓存基线上采用标准文件接口适配：编码探测保留真实只读源文件描述符；后续正文行从先前完整核验的原字节读取。文件描述符来自同一路径真实文件；正式使用仍以独立不可变文件及命名空间租约为条件。原C异常钩子、完整源码片段、原始输入读取义务保留，新研究候选/创新机制/分离主张0。

相对P7只有runtime修改，新增_source_view_file_open；另46个原函数/类及其余顶层状态保持原AST，仅SELF改为后继保护路径。特别是main、entered_main、admit、Native、controller、read_input、pinned、validate_limits、Evidence、Bus均保持。

工程文件：D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification_zip_source_view_v9.py。
保护文件：D:\G2-CC02-FormalHostCode-V1\g2_native_job_zip_control_v9.py。
实际长度97729，SHA-256 fb39f3ab3e7ecb3ee7bda367bda221f6e70ab682bcbcfe8c150350e3c6e29506，File ID ea66413a66410931fea51b00000005000000000000000000。
一次CREATE_NEW、完整同物回读、保护DACL与普通有效只读核对通过；发布SDK句柄最终0。原P7/P8、S15/Root11及旧保护对象/ACL未改。

工程源码和实际保护副本分别20项辅助检查通过，本轮联合40项通过。原C输出与基线逐字相同；40次C显示保持正文内存读取；实际Path.open原字节读取继续物理执行。其他8类签名、三个非READY状态、4并发读者及重复runtime准备均核对。实际保护副本使用原默认SELF，无重绑替换。辅助PID 2692、创建134403495283990125，原柄退出0、双EOF、原柄关闭；辅助Peak WS 26005504、Private 20844544，该峰值只覆盖辅助生命周期。

## 原生编码读取已经单列

同一活体原进程的三个门控快照由独立宿主调用GetProcessIoCounters。原C窗口读操作45、返回338244字节，其中正文39次，正文请求319488、返回317763，原生编码返回20480；窗口另含1字节原始stdin门控。P9适配窗口读操作6、返回20481，正文底层读取0，原生编码仍20480，另1字节门控。两窗Other I/O操作均80，C输出SHA相同。返回字节与请求字节分别登记，未将317763当作请求节省。

| 当前同例 | 原基线 | P9 |
|---|---:|---:|
| 正文底层读取次数 | 39 | 0 |
| 正文请求字节 | 319488 | 0 |
| 编码探测实际返回字节 | 20480 | 20480 |
| 窗口读操作（含一个门控） | 45 | 6 |
| 其他I/O操作 | 80 | 80 |

固定实际ucrtbase.dll完整SHA保持dedb7611e1abc1ff3852dcac3d4c93a048d729e25b061973b9969f22698f14ca。当前二进制disassembly及原始字节核对得到getc→fgetc→refill→buffer allocator→_read的数据流；分配成功大小4096，分配失败大小2，两分支均读取FILE的同一size字段。本机SDK源码辅助解释，当前补丁DLL的字节核对独立保留，23项检查通过。

固定P9首个ASCII docstring含下一行共334字节，以512字节保守覆盖。在不可变同物、无编码重解码、无setvbuf及本地同步常规文件语义条件下，每个新C编码FILE成功分配一次读4096；2字节退化分支至多256次/512请求字节。统一的每次SELF编码前缀条件上界为4096字节/256次ReadFile子集；fd复制、复位、元数据、关闭和总调用出现次数继续另计。该静态退化分支没有标成已经实测。

P9每个并存原字节视图保守另计97729字节，四个为390916；对象/类/allocator及完整Native并存仍须统一计费。当前样例不支持全失败域或完整R5。P7可选正文五次删除条件投影32226406，加P9九次SELF差额14976为32241382，对32MiB余1313050，仍为未计真实正式输入/隐藏框架/全失败的条件账，正式可选引用排除未生效。

## 后续实际门

当前实际来源组件仍为Root11/S15/P7，V9组件235项与组件费用23项复用。P9保护副本通过局部资格，正式选用false。下一步把其实际File ID/全SHA绑定到后继S/Root及独立加载前租约，再闭合C调用全族、准备前及其他路径、全部R1–R8/B–H和真实正式输入证书。原R56的真实H/L/W Driver.main链及原28/54继续待运行，辅助检查折抵0。

八类默认额度仍八个null，2MiB/32MiB保持。full_G4、full_B_H、full_R1_R8均false，实际全试验超限状态UNKNOWN。无需重复既有工程授权。

依据：G2_C_SOURCE_P9_RECONCILE_ACTUAL_V1.json、G2_C_SOURCE_FD_PROTECTED_HELPER_ACTUAL_V1.json、G2_C_SOURCE_FD_IO_COUNTER_ACTUAL_V1.json、G2_C_SOURCE_FIXED_UCRT_BOUND_ACTUAL_V1.json、G2_C_SOURCE_FD_PUBLICATION_ACTUAL_V1.json。历史原字节与锁保留，当前账按精确前摘要和可恢复快照追加。
