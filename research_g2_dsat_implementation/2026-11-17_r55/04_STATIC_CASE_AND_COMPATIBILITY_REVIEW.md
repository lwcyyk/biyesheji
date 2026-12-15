# G2-R55：静态矩阵与兼容性

矩阵通过冻结源码控制流、字面路径分量和标准Windows词法规则建立。没有导入模块、调用三个接口或为静态正例打开样例文件。独立历史SHA校验属于研究者明确要求的保护清单核对，未导出fixture内容或执行fixture。

| 项 | 范围 | 静态状态 | 判定 | 动态 |
|---|---|---|---|---|
| A | R54原始及混合分隔符遍历 | STATIC_CASE_SUPPORTED | PATH_TRAVERSAL_REJECTED | NOT_RUN |
| B | 同前缀根外和直接规范根外 | STATIC_CASE_SUPPORTED | POLICY_SCOPE or PUBLIC_INPUT_PATH_SCOPE | NOT_RUN |
| C | 允许根内普通既有control | STATIC_CASE_SUPPORTED | eligible under unchanged file/size/quota/caller checks | NOT_RUN |
| D | 目录/叶符号链接或junction指根外 | STATIC_CASE_SUPPORTED_CONDITIONAL | REPARSE_PATH_REJECTED | NOT_RUN |
| E | 文件超max、剩余读额度不足或操作预算不足 | STATIC_CASE_SUPPORTED | INPUT_FILE_SCOPE / INPUT_READ_GUARD / EXPLICIT_IO_CEILING / RESOURCE_BUDGET_EXCEEDED | NOT_RUN |
| F | 异常、失败和fallback | STATIC_CASE_SUPPORTED | propagate existing refusal/error; no fallback | NOT_RUN |
| G | 文件类型与SHA不符 | STATIC_CASE_SUPPORTED | INPUT_FILE_SCOPE before read; SOURCE_LOCK_MISMATCH after admitted read | NOT_RUN |
| H | check/open间替换或ABA | UNPROVEN_PLATFORM_BOUNDARY | UNPROVEN actual object binding | NOT_RUN |
| I | 14/20/12与合法调用者 | STATIC_CASE_SUPPORTED | unchanged supported semantics with safe spelling and available original quotas | NOT_RUN |

10条附加拼写覆盖正反斜杠遍历、`.. `尾空格、UNC、设备命名空间、drive-relative、ADS、DOS保留名、尾点、合法单点和根大小写变体。所有动态状态NOT_RUN，没有动态PASS/FAIL。

## 合法调用者

现有str、Path、os.PathLike[str]仍能进入同一Windows路径域；bytes继续TypeError。合法drive、普通分隔符、文件名中的内部空格和单`.`保留，未知设备/歧义拼写更早拒绝。

返回规范Path保留调用者大小写，未对路径值做normcase降格，避免破坏未修改worker_io_guard及来源catalogue的字符串对应。根大小写不同的合法别名须有非零、相等目录metadata身份；不确定时PATH_ROOT_ALIAS_UNCONFIRMED。固定文件及policy .json的原字符串/类型限制保持。

被冻结14/20/12常量、case_T入口、数据种子、预期、Oracle、parser和Native源片段相同。原28/54及fixture相同。文件读取前增加剩余额度与4次操作空间校验；不足时更早拒绝，具备原额度的稳定合法文件返回完整原字节。

## 留存边界

input读接口原来没有通用nlink==1门，本轮没有自动引入或豁免来源信任。未修改的artifact Oracle仍检查nlink==1。旧nlink、.pth、G4变化及缺失保持原审议状态。

8.3/驱动映射/物理硬链接和真实平台路径解析仍受既有来源/身份合同限制；本轮没有枚举别名或证明全部物理来源。目录reparse在稳定metadata下被拒绝；时间竞争可以发生在检查与open之间。post dev/ino/size/mtime与长度对照保留，但无法排除ABA或绑定实际opened object。

新增CaseAlias路径可能多一次既有lstat；ACTIVE_BUDGET路径增加一次期限准入查询。规范普通路径的显式read_bytes调用计数形式2d+5保持；完整native/clock/诊断文本成本须按新版本独立复核。

新源码行位移可能改变traceback文本和资源费用，因此本轮没有把R54容量分量、Oracle状态或静态规范适配直接升级为完整容量/运行通过。
