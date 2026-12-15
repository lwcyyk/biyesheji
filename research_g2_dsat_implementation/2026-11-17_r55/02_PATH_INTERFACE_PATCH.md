# G2-R55：三个接口的最小修复

## checked_path

新增可选内部access类别，默认metadata保留已有只探测调用者；read_bytes固定使用input，validate_policy固定使用policy。该参数由代码调用链选择，不从未验证policy内容取得。

先用一次os.fspath取得原始str表示，保留str/Path及既有os.PathLike[str]输入域，bytes仍为TypeError。统一斜杠后，在normpath之前检查原始分量，真实`..`立即拒绝；绝对本地驱动器、UNC/设备命名空间、ADS、非法字符、尾点空格和DOS保留名均前置处理。单个`.`按原Path语义规范化，合法混合分隔符保留。

采用纯词法normpath并保留大小写拼写，避免破坏现有worker_io_guard/catalogue的字符串对应。对规范Path按组件核对研究根、Python根、原固定文件或System32 DLL类别；policy额外保留研究根及小写.json合同。范围拒绝先于所有filesystem probe。

保留逐祖先exists/lstat和symlink/reparse拒绝。大小写不同而词法等价的根，需要已知、相同的dev/ino目录身份；无法确认时PATH_ROOT_ALIAS_UNCONFIRMED。未引入resolve、句柄级打开或新SDK封装。

## read_bytes

调用checked_path(access=input)，先检查参数、路径类别、普通文件/大小、原32MiB剩余累计读取额度，以及既有显式I/O上限和ACTIVE_BUDGET余量。打开前保留open/read/close/stat的4次计数空间，未提高任何上限。

读取请求最多min(maximum+1,remaining)。对稳定合法文件，该值不小于已批准metadata大小，返回原完整字节；文件增长/变化由原post长度和dev/ino/size/mtime检查继续拒绝。原finally关闭、累计返回字节核查及调用者SHA验证保留，无fallback或再读路径。

数值守卫是原接口的bounded bootstrap/read contract，不能当作八类运行资源批准。ACTIVE_BUDGET存在时继续执行其时限及额度门；null执行额度不会由本轮代码填充。

## validate_policy

MODE先于文件操作检查；使用checked_path(access=policy)完成原始拼写、规范根和.json类别接纳，再进行有界公共control启动读取。JSON/schema、资源/批准和证书检查保持在读取后，它们没有被计作读取前授权。

除移动MODE与调用已修复路径门之外，raw read起的原JSON/schema、八类、独立批准、来源、资源证书、宿主及返回数据流AST保持。没有提前伪造schema或执行许可。

## 证据映射

R54遍历反例对应raw `..`前置拒绝；同前缀根外及直接规范根外对应组件范围检查；Win32歧义对应语法拒绝；权限与预算顺序对应显式access类别和preopen资源检查。具体修改行与全量diff见R55_CODE_DIFF.json。

完整module AST只允许三函数节点不同，其他定义原文片段、全局常量、14/20入口、Oracle、Native、parser、H依赖、资源数值及测试预期均相同。
