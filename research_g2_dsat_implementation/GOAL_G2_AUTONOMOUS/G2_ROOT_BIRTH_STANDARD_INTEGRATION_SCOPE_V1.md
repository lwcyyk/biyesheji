# 现有权源下的通用出生时约束接入边界

## 已有实证与授权

研究者持续总授权有效，本次不需要新的逐阶段表决。PID14132、创建FILETIME134401493420937842为原管理员Windows PowerShell；原主令牌、映像和无Job状态已有只读证据。G2_ADMIN_AUTHORITY_PSRP_READONLY_ACTUAL_V1.json实测在其独立临时Runspace中执行只读命令，并完整关闭该Runspace。后续控制使用该标准本机PSRP接口，保持用户交互Runspace原样；该接口本身尚未计作完整G4或R1–R8资格。

本项复用S9已选通用CreateProcessW/PROC_THREAD_ATTRIBUTE_JOB_LIST、查询句柄及原始返回槽方法，研究新候选机制0、对最强通用方法研究差距0。研究候选的正分离门继续保持。

## 允许的最小后继

1. `auth-lifecycle/native/g2_native_supervisor_v10.c`：从S9派生，绑定实际P4及Root6。增加一次恢复前/等待环节的原Root存活检查，死亡或查询失败进入原G停止与回收路径。修补`wide_json`的固定容量输出边界；合法终止文本保持旧编码，未终止输出保留固定原缓冲hex并标记UNKNOWN，避免扫描到缓冲外。其他原准入、Policy、R/O/I业务及返回槽继续保留。
2. `auth-lifecycle/native/g2_native_outer_entry_v6.c`：从Root5派生，接收既有权源在创建时传来的只读Y及原父进程查询/等待柄。首次读入实验控制数据前，核实际权限、原父PID/出生/主令牌/映像/无Job、Root已在Y、Y启用字段及hard WS；不再为已启动Root补加Y。Root/S的stdio、原始句柄及UNKNOWN保管沿用。S10真实SHA和PE长度在实际构建后填入，当前为TBD。
3. 研究目录中的独立出生入口C#源及薄PS加载器：在已核验的管理员进程中创建并回读唯一Y，暂时启用并恢复必要的本进程配额权限。通过CREATE_SUSPENDED、DETACHED_PROCESS、CREATE_UNICODE_ENVIRONMENT及JOB_LIST在创建Root时提交Y；环境仅固定系统路径。Root原二柄在检查BOOL前保留，恢复前核原PID/出生/映像、成员关系、令牌、WS与内存峰值。传递2个查询授予柄及精确stdio白名单。
4. 高权限本机PSRP客户端：只在独立临时Runspace调用上述摘要固定入口。运行前再次以原句柄核对宿主；不调试或暂停交互Runspace，不读取其变量、凭据或系统口令。采用实际回证决定终态，禁止观察超时后重新启动。

构建/加载依赖均需源摘要锁定。S10、Root6、出生入口、后继执行包的实际SHA当前均为null，不填推测值。P4保持未发布未运行，原所有版本和证据保持。

## 出生入口与保管责任

既有管理员权源拥有Y的控制柄，Root/S只获得查询权。权源持有原Root进程柄至真实终态，Source原柄、raw句柄和Y不得在未知状态提前释放。静态字段须保存已返回原柄和一次性发出状态，RPC断开时保留前缀及原柄，可在同一宿主进程只读复核；重启状态未知时保留UNKNOWN。

外层权源可对自己创建的Y发出至多一次停止，不属于该Y的既有宿主保持独立。停止后的Root真实退出、Y active=0、全部raw EOF和原生Close返回逐项登记。最终LastResult应包含封存后计数和关闭状态，避免用托管Dispose返回代替原生Close成功。

权源在首次实验动作前取权威QPC，90/115/120沿R57 checked口径覆盖Root前置、执行及末段；严格120秒完成承诺继续false。完整入口、PSRP传输、stdout/stderr、关闭和失败费用计入联合账，未完成的费用保留UNKNOWN。

## 实际组件与完整Native分开

下一组件最多创建Root与S各1个、Y1个，P/H/L/W和G/R/O/I均0；只有摘要、真实输入、资源和剩余组件消费状态齐备才运行。正式Native的完整G4、B–H、R1–R8及真实执行票继续false。成功组件只证明其实际范围，不能替代完整Native、R56或28/54回归。

完整预算优先绑定P4通用依赖精简：保留原5来源引用的正常模型已有518577字节条件余量；无关压缩扩展引用的额外1285600节省继续等待全错误导入闭包。现有待审R2分配仍超739000，R6待审分配超294912，须按同一构建重新分配；正常投影余量与全路径准入分开。
