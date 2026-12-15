# R62 全限制诊断的令牌查询费用与解释器来源边界

**冻结请求所列的 13 次 `GetTokenInformation` 成立。** 明示查询缓冲的累计请求上界为 **40,972 字节**。此外，AMD64 结构宽度给出父脚本本地最多 **1,533 次 `EqualSid`** 的保守上界。这些都是请求宽度与源码控制流的结论，完整实际物理 I/O、运行时开销及严格时间仍须按正式作用域验收。 [全限制冻结原文](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_LOADER_DIAGNOSTIC_REQUEST_V1.json)

## 核验明示调用

冻结父脚本先额外查询一次源令牌的 `TokenUser` 以保存比较身份。随后对源令牌、派生令牌和实际子令牌最多各运行一次 `inspect_token`。每次分别请求 `TokenUser`、`TokenRestrictedSids`、`TokenGroups` 和 `TokenElevation`。前三种调用各用 4,096 字节，最后一种恰用 DWORD 的 4 字节。失败前缀没有查询补跑，所有已发请求仍有各自费用。当前源码因此给出

`1+3×4=13` 次，总明示缓冲请求 `4,096+3×(3×4,096+4)=40,972` 字节。

这两个数是通过达成完整源码路径得到的上界，不宣称所有查询均成功或真的返回等长。在当前 AMD64 上重核原结构同形布局，`SidAndAttr` 大小为 16，`GroupsHead.first` 偏移为 8。对于每个组查询，源码先要求已回长度足够，并检查 `8+16n≤used≤4096` 才遍历，故 (n≤255)。两份组各遍历至多 255 次，每次组成员的 `EqualSid` 至多调用一次，另有每轮一次当前用户比较。三轮上界为 `6×255+3=1,533`。如果 SID、组宽度或实际已回长度异常，原读口在访问或比对之前按冻结检查拒绝；不会把未检查的返回视为通过。 `IsTokenRestricted` 另有最多三次明示调用。这些上界只统计名称已见的函数调用，不等同于完整 Win32、CRT、系统读取或正式 R1–R8 批准。 [冻结 `token_buffer`、`groups`、`inspect_token`](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_LOADER_DIAGNOSTIC_REQUEST_V1.json)

## 实际解释器来源与保护窗口

在目标路径的只读复核中，解释器的实际 SHA-256 与请求保持一致，仍为 `50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869`。另对解释器及其直接父目录执行 `Get-Acl -LiteralPath`。两对象所有者都匹配当前账户，DACL 保护标志均为 false，均对当前 SID 有一条继承的允许 `FullControl`。这两项只证明所述描述符状态。没有尝试通过文件共享获得真实写、删除权限，也未更改任何对象。 [当前冻结解释器](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_FULL_RESTRICTION_LOADER_DIAGNOSTIC_REQUEST_V1.json)

源码使用同一路径 (T) 进行前后属性及一次 107,313 字节请求的哈希校验。进入实际创建前，这次读取的文件流已经离开上下文。其后 `CreateProcessAsUserW` 接受路径 (T)；实际子进程映像也仅由 `QueryFullProcessImageNameW` 回成路径 (T)。成功返回的同一路径和事先 SHA，不能把中间没有连续保护的已验证对象，当作子进程实际加载到的相同文件节。当前实际路径还存在前述账内可写 ACE。若验收要求物理同版本，须在正式来源证明中加入逼近实际映像的独立对象核验，或完整、已核的命名空间与版本保护区间。此处只是对两份公开的现有证据按量词分类，没有制造替换或实际启动。 [进程映像接口仅返回名字](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-queryfullprocessimagenamew) · [加载诊断的实际接受范围](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_ORDINARY_LOADER_RESULT_ACCEPTANCE.md)

普通单次诊断仍可在明确的实验假设及批准范围内观察该候选的初始实际令牌、到达脚本及同柄退出。完整 G4 另核授权前后与实际加载相符，不能由扫描该固定路径的回执代替。当前六项实际审签决定均为 UNDECIDED；原全限制请求的范围、实测次数和候选源码保持原记录。 [当前审签](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V2.json)
