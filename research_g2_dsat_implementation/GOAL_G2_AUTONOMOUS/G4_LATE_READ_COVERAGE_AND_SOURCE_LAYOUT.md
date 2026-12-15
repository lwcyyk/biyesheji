# G4 第四角色的原位读取与来源布局下界

## 审查范围

沿用四角色 D 盘条件账。两份 OLE 对象独立全文校验、满 `S=128000` 和四份固定正文仍计入。若前三个角色已经获得旧样本中 44+2 份编译正文的最大合法合并，第四角色还须净省至少 **153,444 字节**。这个数已把所有未量正费用取零；前三个角色的合并资格也仍待证。当前 R62 在 `runtime` 中先加载 `argparse` 与 `subprocess`，其后构造 parser，读 Policy 和 Approval，到 `origin["files"]` 时才由 `pinned` 按当时实际文件和额度执行打开、完整读取、关闭及摘要核验。第四角色指四角色里剩余一个角色。在同样的准入前缀下，下列论证也适用于其他三个角色。 [具名账](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_DIRECT_D_PE_PATH_AND_CTYPES_READ_BOUND.json) · [首次导入](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:60) · [准入顺序](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:1276) · [来源循环](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:248)

具名集合 46 个路径的当前投影中，最大两份为 `argparse.py` 的 **101,155** 字节及 `subprocess.py` 的 **88,747** 字节，均为现有 D 盘文件且在原 `runtime` 明示导入。单替换一份最多少 101,155 字节，仍差 **52,289 字节**。两份全文一共 **189,902 字节**，只看正文账可多出 **36,458 字节**。问题是能否在减少原位正文请求的同时保留其真实拒绝责任。 [46 个路径及原始计数](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_LATE_COMPLETE_READ_VS_SPOTCHECK.json)

## 受限路线反例

在两个与所选源等长的新建合成文件上，先完整获取正文与 SHA，随后由另一自有句柄在文件体中部持有一个字节的排他锁。实际晚读使用新鲜读取句柄。打开、首字节读和尾字节读全部成功，文件 ID、大小和修改时间保持一致；请求整份正文和一个哨兵的 `ReadFile` 两次均返回 Win32 33。随后解锁，重新取得覆盖该范围的共享锁，完整正文再次成功且 SHA 相同。两个样本、目录和全部柄均已回收。此次只使用合成字节，未执行 R62 驱动、读取正式原件或启动正式角色、AppContainer、Job 或回归。 [合成原始记录及可复现输入](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_LATE_COMPLETE_READ_VS_SPOTCHECK.json)

令候选保持原位的新鲜路径和权限检查，内容上重用早读完整正文，且文件在两个时点间允许从独立句柄获得任意合法的字节范围锁。候选晚读只观察选定的区间、版本元数据和这些 API 的结果，掌握区间允许随已取得的结果自适应选择。候选没有独立掌握整段锁状态，也没有连续持有覆盖整份请求的保护锁。比较无锁成功轨迹和仅一个遗漏正文位置上留有排他锁的轨迹。先固定成功轨迹。在所有晚读请求的并集中若缺一个正文位置 `b`，则可在早读完成后、晚读开始前取得只锁 `b` 的排他柄。两条轨迹上其余输入、版本、打开结果和选定区间的返回完全相同。由观察前缀归纳，自适应方案也会选同样的所有区间并给出同一结论。原位整读覆盖 `b`，因此在两条轨迹上分别成功和返回 33。允许内部随机时，对于要求每次执行都保真者，固定成功轨迹的随机选择即得同一结论。 [原位请求与 EOF 处理](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:130) · [Windows 字节范围锁](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-lockfileex)

因此，在这类现时抽读路线中，匹配原整读的拒绝语义要求成功轨迹覆盖每个正文字节。按实际显式请求字节计费，区间长度之和至少为正文字节数。重叠和短读重试都不会降低下界。此处只给正文下界，哨兵、关闭失败及全部日志仍有独立义务。首尾抽读加缓存最多产生纸面扣减，无法使两份源获得净正文节省。前三个角色即使已取得最大抵扣，第四角色在此路线仍有 **153,444 字节**缺口。 [相同正文在原冻结包装中仍可拒绝的独立回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SOURCE_READ_LOCK_FAILURE.json)

本次实际额外请求了整段非阻塞共享锁。它在两份样本上都正确发现了单字节排他锁，并返回 33。故本反例排除只检查所读区间的路线，未排除可真实检查全范围状态的机制。已有共享锁普通诊断还确认连续持有的共享锁可排除区间内的外来排他锁。两者覆盖的是已查的锁冲突。原准入的实际全读操作还须分别处理短读、EOF、真实 I/O 错误及关闭结果。仅记录共享锁成功无法证明实际全读也将成功。若将持续保护期写入源资格，须覆盖早读至最后消费，核实际主体、状态、授权和锁、柄、日志费用，并明确什么拒绝转到哪个阶段。现有源合同尚未批准用锁结果代替原始 `ReadFile` 结果。 [共享保护实证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_SHARED_SOURCE_BYTE_RANGE.json) · [原位权限与替代合同](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_READ_AUTHORITY_AND_FIVE_READ_BOUNDARY.json)

## 保留真实读门时的下一个布局检查

另一类调整是重新核定完整运行时的真实物理来源，保留对实际来源的原位正文读。以 CPython 已有冻结模块机制为对照。仅改 `__spec__.origin` 无法消除读费。R62 还检查绝对 `__file__` 与原始 `__cached__`；若两条来源仍出现，就继续列账。设受信构建将一组具名模块绑定到已验证的实际映像，模块身份、构建输入、异常位置、真正加载对象及冻结项均可证明，且这些模块的独立编译与逐条 pin 原文确实共同消失。这是一项待核布局前提。若这些前提成立，在没有其他节省、把新增映像正文和所有正费用取零的最优条件下，每份被移除的正文最多省四角色各两份。 [模块来源判断](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:163)

因此双 OLE 具名差额 3,653,760 字节，至少需要移除总长 **456,720 字节**的此类原模块。这 46 项的最大五项共 431,455 字节，即使原正文读和新增成本全按上述乐观条件，仍差 **202,120 字节**。最大六项为 `argparse.py`、`subprocess.py`、`enum.py`、`ipaddress.py`、`locale.py`、`threading.py`，共 491,655 字节。它们最多会给新增的全部费用留下 **279,480 字节**。这个数字是允许继续核定布局的边界，映像实际增量、构建和错误观测责任尚未证明。没有修改解释器或源码。 [具名 46 项尺寸](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_LATE_COMPLETE_READ_VS_SPOTCHECK.json)

### 现有标准库冻结来源仍带绝对 `__file__`

在准备目录的直接 D 解释器上，实际观察标准冻结模块 `os`、`stat`、`io`、`abc` 与 `_collections_abc`。这些模块的 `origin` 均为 `frozen`，`has_location` 均为 false，然而都有 `sys._stdlib_dir` 下的绝对 `__file__`，五个文件实际存在，`__cached__` 均为空。已核同版本标准导入器的 `_resolve_filename` 与 `create_module`。当标准库原名和 `sys._stdlib_dir` 都存在时，仍解析并附上绝对文件。这说明若额外冻结的模块沿用同一标准库路径关联，R62 仍靠 `origin["files"]` 的原文 pin 核定这些地址。六项最多只扣四份编译正文即 **1,966,620 字节**，仍差 **1,687,140 字节**。若映像增量取零，至少要选 46 项中最大的 17 项才接近门槛，且届时至多留 **32,088 字节**。原标准库观察未更改冻结表、文件、解释器配置或驱动。 [实际模块属性](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STANDARD_FROZEN_ORIGIN_ABS_PATHS.json) · [现有准入门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:163)

### 按新增冻结正文计费的排除

以本机已装 CPython 的无优化编译与 `marshal` 测量具名 46 份现有源，使用具名合成 `co_filename`，只取长度，没有执行或持久化任何编译产物。若每份冻结内容采用未压缩、互不重叠的序列化正文，且原已计费映像内容保持，验证新增映像真实使用的完整正文仍至少单付一次；那么文件 `i` 的最大净扣减为 `4s_i-m_i`，分别以原正文大小与该布局中的对应序列化大小记账。可选任意子集，最高扣减为 `sum(max(4s_i-m_i,0))`。实测尺寸代入的上限为 **3,434,952 字节**，即使忽略表项、对齐、证书及全体边界，还差 **218,808 字节**。该排除依赖所测编译参数与具名布局。映像实际尺寸、已有区段可释放空间及其它读取义务仍需独立核算。按绝对地址关联、保留源 pin 且新增未压缩正文逐个计费的这条路线停止。 [编译对象尺寸表及条件](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/G4_FROZEN_STDLIB_ORDINARY_MARSHAL_COST.json)

### 标准 zipimport 的物理归档与模块路径

用准备目录的 D 解释器经标准内置导入成功加载了只含一份合成模块的 ZIP_STORED 归档。归档是实际常规文件。模块的绝对 `__file__` 和 `spec.origin` 都是 `<归档>\<成员>`。对这个绝对成员路径执行 `lstat` 得 Win32 3，普通二进制打开也失败。由此可裁定直接接入冻结 R62 的两类清单。只列实际归档时，`verify_module_origins` 根据不同的成员路径拒绝。把成员绝对路径也列入时，前面的 `pinned` 在普通文件元数据或打开处即拒绝。名字匹配与可读取的物理对象在原三字段 pin 中无法同时表达。此处验证的是标准导入及原路径合同，档案实际读取是否可安全共享仍待证。前两次普通归档诊断未取得有效成功记录。首次捕获只留下父侧断言，第二次记录了准备包的 `importlib.import_module` 缺失，第三次用普通内置导入取得上述实测。临时物均已回收。 [第二次原始失败回证](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_ZIPIMPORT_ORIGIN_PATH.json) · [实际导入及失败码](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_ZIPIMPORT_ORIGIN_PATH_RESULT.json) · [实际来源门](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:154)

下一项只核查以物理归档加成员映射表达来源的纸面合同，要求当前角色真实打开验证、成员解码的实际来源、原件授权阶段及该布局下的晚读拒绝均具备可判定条件。先与原 R62 归纳的四角色授权及故障要求逐项对照，再判断净费用差与是否值得单独审签。CC02 的独立授权和正式 Windows 验证继续按原目标管理。
