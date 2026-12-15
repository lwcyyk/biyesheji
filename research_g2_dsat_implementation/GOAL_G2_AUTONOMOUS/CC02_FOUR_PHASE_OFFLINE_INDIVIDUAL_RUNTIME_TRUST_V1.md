# CC02 运行时关键二进制的独立离线信任检查

## 可证伪的分离声明

输入族为当前固定加载图中的 coreclr、CoreLib、System.Management.Automation 和实际服务命令模块，加两个固定对照。具体取物理原件和 Appx BlockMap 已匹配的 SMA。单凭包体块校验，现有常规证据仍要额外满足整包时间戳撤销状态。最强通用的单件签名办法可以对同一物理文件另用 Windows Authenticode 和本机缓存验信，强制撤销核验、关闭 UI 和网络检索；若其自身具有可信签名，可能取得独立于待定包时间戳的单件证据。候选只测这一额外家族。预测足够有效的本机单件签名取得成功，签名缺席、离线撤销或链错误各以真实原始 HRESULT 保留。现成等价信任 API 可得到同一结果。

度量为原文件同柄、精确摘要和 File ID、嵌入 PE 证书目录与缓存限定 WinVerifyTrust 返回。即使某个关键件通过，也不能替代尚未核全的加载图。若真实 SMA 或其他必需件没有独立可验证结果，该独立单件路线尚不能折抵当前正式包依赖。只读指定的已知六个物件，不下载、启动、安装或修改证书存储。此证据属于资格诊断，不消耗正式四阶段额度。

## 原生结果

四个关键加载件和冻结 dotnet 对照的原生结果均为 0x00000000。无签名本地构建对照返回 0x800b0100，PE 证书目录为空。每次均使用只共享读的原柄，核物理路径、File ID 和准确 SHA。WinVerifyTrust 的缓存限定、全链撤销除根和无界面标志均固定，Provider 状态关闭通过。 [关键件与对照实测](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OFFLINE_INDIVIDUAL_RUNTIME_TRUST_ACTUAL_V1.json>)

原 Appx 物理块清单的 **279/279** 件均用这一独立方式通过。每件实际同柄 SHA-256 和 File ID 与冻结原清单相符，明确 SHA 内容读取 217,259,080 字节，耗时 4,146 毫秒。Windows Provider 内部请求不属于这项可见读取统计。未下载、安装、配置或写入保护区，也未更新旧 Appx 证书状态。登记状态的只读核验仍为 NotAvailable。 [完整逐件结果](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OFFLINE_ALL_TPA_TRUST_ACTUAL_V1.json>)

当前同内嵌 TPA 的公开 V29 宿主在 READY 时确载包内原生与已枚举映像。发现原 279 名册之外的 clrjit.dll，长度 2,095,912，原物理 File ID 为 b15eeaec8deaec5e28c20300000011000000000000000000，原 SHA-256 e33038c23f32074683e170b0ea74dae6ee74a05bb5e8ef6c9fd4cc43771b34cf。对活体期间观察到的该规范路径另持原文件句柄验签，真实返回 0。公开子进程原柄退出 0，双路 EOF。此证据区分活体路径与随后打开的物理原件，正式加载期间的同物连续性仍需实际控制。 [活体映像回证](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OFFLINE_LIVE_NATIVE_TRUST_ACTUAL_V1.json>)

Management 与 Utility 的两个实际 psd1 模块清单用同一只读路径验签，均返回 0。静态数据解析分别只列 Microsoft.PowerShell.Commands.Management.dll 和 Microsoft.PowerShell.Commands.Utility.dll，两个 DLL 都在已验 279 项内。未加载被检查的清单。首次清单诊断在 PowerShell 绑定 Span API 时停止，改用区间哈希后完成，没有完成额外的签名尝试。 [两个真实清单](<D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/CC02_FOUR_PHASE_OFFLINE_MODULE_MANIFESTS_ACTUAL_V1.json>)

## 对正式准入的影响

独立文件签名替代路线已有 282 个已知运行时物件的正向证据。旧 Appx 包时间戳的离线撤销仍未知，原字节和结论保持。新的待证项是正式角色实际加载闭包与当前信任来源的绑定和替换防护，以及不可省略的 R2、R5、R8 联合证据。公开 READY 观测不能推断正式成功和全部失败分支都只接触这些物件。当前包内文件验签资格通过，正式运行时及四阶段准入仍未完成。正式四阶段启动 0 次、余 1 次，凭据读取和保护写入均为 0，调度 active。
