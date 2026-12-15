# G2-R55：内容读取前的检查与权限

本轮验证的是三接口的路径类别授权及有界读取顺序。原合同允许从固定公共输入类别读取控制文件后解析policy；执行授权仍由后续独立门接纳，当前维持false。

源级执行顺序为：原始输入/类型 → 原始遍历/歧义拒绝 → 规范化 → 组件范围授权 → 逐祖先metadata/no-reparse/必要根身份 → 普通文件、大小、累计读取及操作预算 → OS open执行ACL → 有界内容read → close与post identity → SHA/JSON/schema及独立执行批准。

原遍历拒绝位于新源码146行，normpath位于159行，首个filesystem probe位于178行。内容open/read分别在207/209行。原始`..`会在所有后续点之前拒绝。

validate_policy的有界control读取、JSON解析、schema与完整执行批准分别在269/270/271/281行。路径类别许可与完整run许可分别管理；没有把解析后的schema当作先行路径权限。

## 逐读取点

R55_PRE_READ_GUARD_AUDIT.json列出全部checked_path/read_bytes/read_pin/document调用者。固定source与control、R52锁/fixture、runtime清单、Driver原字节及独立文件Oracle，都通过read_bytes的input前置门。

read_pin仍在获准有界读取返回后检查完整长度和SHA。文件类型不符在open前拒绝；SHA不符在读取后拒绝。后者是完整性验证，不能替代读取范围授权。

直接pipe读取另列：worker bootstrap检查既有policy/source/resource与继承stdin OS句柄及pipe类型，再有界读取4字节头和≤4092字节body；parent drain读取owned pipe。它们不接受文件路径参数，没有路径失败后的替代读分支，本轮未改。

隐式stdlib/import/linecache/DLL/interpreter内容读取没有路由到这三个接口。它们仍需独立的来源/启动/宿主与成本证明，本轮SOURCE_CLOSURE_INCOMPLETE；局部静态结论没有升级为所有进程读取均已授权。

## 异常与剩余保证

路径拒绝、预算拒绝及读取失败均向原调用者传播，read_bytes只在finally尝试关闭owned stream。源码无重新读取、历史路径fallback或用户路径替代分支。

OS权限由实际open强制，本轮没有执行ACL或可读性探针。预先inode/stat及post对照只能提供稳定文件系统下的快照关系；check/open间替换、ABA、驱动映射、hardlink物理身份及native行为仍保留独立验证责任。

本轮没有增加防竞争打开接口或第四函数。若需以held handle/no-follow/fstat/native FileId提供更强保证，应另行提交受限申请。
