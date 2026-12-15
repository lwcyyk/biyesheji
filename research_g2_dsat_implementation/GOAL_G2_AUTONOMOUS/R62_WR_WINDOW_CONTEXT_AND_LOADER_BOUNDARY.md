# R62 受限令牌的当前窗口站与桌面检查

**当前普通诊断运行在 `WinSta0\Default`，三种令牌都通过该组对象的十项权限检查。** 历史两个失败进程的实际窗口站、桌面和 `lpDesktop` 未留证。这个结果排除了「当前这两个描述符的所测权限被拒绝」的解释，不能确定历史 `0xC0000142` 的故障模块。这将后续诊断集中到本次启动真实选到的 Windows 上下文及首次失败的 loader 阶段。 [原 Win32 读证与复现](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_WR_WINDOW_CONTEXT_ACCESS.json) · [上一轮 C 盘来源清单](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WR_STOCK_C_CENSUS_ADMISSION.md)

## 真实读取对象和实际权限

同一固定 CPython 3.12.14 下，用 `GetProcessWindowStation` 与 `GetThreadDesktop(GetCurrentThreadId())` 取得当前进程窗口站及实际线程桌面的借用柄。`GetUserObjectInformationW(UOI_NAME)` 实际得 `WinSta0` 与 `Default`。`GetUserObjectSecurity` 从原借用柄取得 Owner、Group 和 DACL，不需改权或打开额外执行柄。以当前普通令牌、`DISABLE_MAX_PRIVILEGE|WRITE_RESTRICTED=0x9` 加 `S-1-5-12` 的派生令牌，以及 `DISABLE_MAX_PRIVILEGE=0x1` 加 `S-1-5-12` 和 `S-1-5-32-545` 的派生令牌分别进行只读 `AccessCheck`。派生句柄没有安装到线程，也没有交给实际目标。 [窗口站访问权](https://learn.microsoft.com/en-us/windows/win32/winstation/window-station-security-and-access-rights) · [桌面访问权](https://learn.microsoft.com/en-us/windows/win32/winstation/desktop-security-and-access-rights)

| 当前借用对象 | 实际检查的请求 | 普通／写受限／全限制 |
|---|---|---|
| `WinSta0` | `READATTRIBUTES`、`ENUMDESKTOPS`、`ENUMERATE`、`ACCESSGLOBALATOMS`、`WRITEATTRIBUTES` | 三种令牌各五项均允许 |
| `Default` | `READOBJECTS`、`ENUMERATE`、`CREATEWINDOW`、`CREATEMENU`、`WRITEOBJECTS` | 三种令牌各五项均允许 |

这些是已读真实描述符上的具体访问决定。包括 `CREATEWINDOW` 的「允许」也没有实际创建窗口。尚未核真正目标启动时的完整访问掩码、进程选择的窗口站、作业限制和 GUI 初始化语义。公开文件表不能推成不同登录会话、服务窗口站或指定非交互式桌面的权限。 [原十项结果](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_R62_WR_WINDOW_CONTEXT_ACCESS.json)

## 已有档案与失效阶段范围

现有 `OBSERVED_CC02_PRIMARY_TOKEN.json` 与 `OBSERVED_CC02_LOGON_TOKEN.json` 均没有记录 `lpDesktop`、历史窗口站名称或 `CREATE_NO_WINDOW` 在该次实际执行的形状。旧 `full_restricted` 和 `write_restricted` 子进程均确实创建、有限制主令牌，随后退出码 `0xC0000142`。当前权限读回既不改变这些实际记录，也不补出该次生效对象。Windows 的 `CreateProcessAsUserW` 对桌面选择与交互访问有独立要求，文档说明 `lpDesktop` 为 NULL 时继承父进程窗口站与桌面，并对实际指定交互桌面要求该用户／登录会话能访问。冻结 R62 的 `CreateProcessW` 与历史普通受限令牌诊断并非同一条已执行出生链。两者都需要确切重建实际环境。 [历史受限子进程观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_CC02_PRIMARY_TOKEN.json) · [Microsoft CreateProcessAsUserW](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-createprocessasuserw) · [R62 冻结出生与属性](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:803)

现有正常 C 盘普通 census 的映像中实际出现 `USER32.dll`、`win32u.dll`、`GDI32.dll`、`gdi32full.dll` 与 `IMM32.DLL`。这个结果只说明这些映像与已测普通进程相关，不能据此把受限退出归因于其中任何一个。也不能据当前窗口站的描述符许可，就建议改变窗口站或桌面 DACL。若要在获准诊断中定位，应保留同一次主令牌、会话、真实窗口站／桌面或 `lpDesktop` 选择、创建返回、实际映像与阶段原码，再对同一子进程取得独立首次失败证据。 [已封存原普通映像表](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_STOCK_C_SAME_RUN_ORIGIN_CENSUS.json) · [原有 144 项文件权限边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WR_STOCK_C_CENSUS_ADMISSION.md)

`R62_CURRENT_WINSTA0_DEFAULT_RIGHTS_GRANTED_HISTORICAL_INIT_CAUSE_OPEN`。当前不增加任何窗口站、桌面或系统配置变更。真实初始化、已授权的输出根和持久消费槽仍须一起审定。该工作仅只读核当前描述符，无 ACL 修改、GUI 动作、派生角色启动、正式 Job 或真实输入读取。 [正式资格和准入范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/FINAL_ACCEPTANCE.md)
