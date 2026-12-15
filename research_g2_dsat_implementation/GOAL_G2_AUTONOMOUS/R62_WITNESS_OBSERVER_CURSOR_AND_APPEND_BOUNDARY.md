# R62 外层只读别名与 Witness 写位置的相互影响

**只读别名也可能使已同步的 Witness 记录被后续正常写入覆盖。** `DuplicateHandle` 复制的是同一打开对象，并共享当前文件位置。同步 `ReadFile` 使用显式偏移后也会更新该共享位置。原 R62 Witness 使用无缓冲 `xb` 流，普通顺序写不按文件尾重新定位。因此，上一轮提出的同物只读别名可以保留为身份和共享保护锚；若还要在 P 存续时读正文，必须另证位置隔离。 [微软 DuplicateHandle](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle#remarks) · [同步 ReadFile 的位置语义](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile#synchronization-and-file-position) · [冻结 Witness 写和同步](D:/毕业设计/auth-lifecycle/tests/test_job_membership_native_qualification.py:447)

## 使用原事件函数的内存对照

本轮只从冻结 R62 源码提取 `Evidence.event`、规范序列化和原拒绝函数。以标准内存流替代文件、以内部继续执行的内存提交点替代 fsync。始终由同一可信 P 对照调用原事件写入。每行长 **81 字节**，以 `01`、`02`、`03` 作为明确标签。先写前两行，将当前写位置推进到 162。随后在外层读第一行的切点做两组对照。

| 模拟读取方式 | P 再写前的实际位置 | 三次模拟同步后的规范行 | 原 confirmed 计数 | 最终文件正文 |
|---|---:|---|---:|---:|
| 同一打开对象的别名，显式从 0 读 81 | 81 | 01、03 | 243 | 162 |
| 同一原文的独立打开位置，从 0 读 81 | 162 | 01、02、03 | 243 | 243 |

第一行中，外侧对文件正文只有读操作，第三条确切由原 P 顺序写。它把曾经写成且已模拟同步完成的第二条整行覆盖。三次原事件都观察到完整写入返回及同步成功。最终两行仍可以正常按 JSONL 解析。如果 P 在后续提供独立持久元数据前提前结束，仅凭终态文件语法不能发现被覆盖的行。本轮是原函数的内存对照，未调用 Win32 读取、实际 fsync、子角色或原输入。本机共享位置规则另有旧临时样本及官方接口约束。 [原普通共享位置对照](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R56_ROOT_PRE_RESUME_DELIVERY_CHOICE.md) · [微软 WriteFile 的顺序位置规则](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-writefile#synchronization-and-file-position)

原 `prefix.confirmed` 逐次累加已接受的完整行长度，因此不是独立验证的物理 EOF。读位置被外方移动时，两者可能分离。即使再增加一次“写前位置等于 EOF”的普通检查，外方也可能在检查与写之间移动共享位置。把为四角色独立读取已封存 Approval 仿真的同步显式位置直接套到**活的顺序写者旁的同文件对象**，会违反此前同物证书中“别名不改变其他进行中操作”的适用条件。 [既有显式位置只读适用边界](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_APPROVAL_SAME_FILE_EXPLICIT_OFFSET.md)

## 两类可审的同物保全

- **原写语义，外层晚读。** 独立监督者可以保留同一打开对象的已核只读子集作为锚。P 活着时只用明确不会移动文件位置的身份及属性查询。在确认本案 P 真实退出、所有实际写柄和映射结清、没有未决 I/O 之后，才允许该锚取得原正文。正式同一对象保全仍须证明只有获准写者、原对象没有被改权限或替换。计划若依靠原写打开拒绝新写柄，必须先对实际开启的分享施加要求。冻结 `xb` 的当前 UCRT 共享模式是读写共享，复制一个别名会沿用这个打开对象，不能补出缺少的防改写。 [冻结共享模式](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_XB_AND_UCRT_SHARING.md)
- **需要实时读时，保持独立的打开位置。** 设已审定的新路线由 P 持有具有读写能力、仅共享读的独占新建对象。外层另开一个只读句柄，分享只设为与实际原写柄相容的读／写组合，按真正 Volume 和 File ID 等证据核回原对象。文档支持通过独立 `CreateFile` 打开得到不同的文件位置。此独立读柄允许原写柄继续存在，也不移除原打开对象的禁止其他写入兼容条件。P 的最后写柄关闭前，外层仍须通过同对象保留的已验锚或其它受信权限证明把保护延续到末态。若以只读独立打开替去此锚，后续分享和 ACL 会改变可用写入范围，须重新核定。旧普通试验同物之独立读打开与持有别名已有正向证据，正式 P 尚无此真实接线。 [微软 DuplicateHandle 的独立位置对照](https://learn.microsoft.com/en-us/windows/win32/api/handleapi/nf-handleapi-duplicatehandle#remarks) · [微软 CreateFileW 共享兼容](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) · [原同物观察](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/OBSERVED_G4_FINALIZER_READ_ALIAS_SHARE_CONTINUITY.json)

在另行批准的写接口中，每次写位置由实际文件尾规定、并继续满足同物同步，可以避免默认顺序写受读取游标影响。此处不将它等同于冻结 `FileIO.write`。若实现改为仅追加访问权，仍要满足上一轮核实的 `FlushFileBuffers` 公开合同和逐条完成的许可顺序。 [微软 WriteFile 指定文件尾](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-writefile) · [原逐条同步核查](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_WITNESS_APPEND_ONLY_AND_SYNC_CONTRACT.md)

只有在原既定保护均已落实时，同物锚和独立实时读柄才可同时承接这两类职责。在具名分项中，P 写、外层同对象锚、外层独立读柄若同存，峰值至少列 **3 个文件柄**，临时建立、层间别名和失败关闭另计。以此前条件 Witness cap **385,421 字节**为例，一次有界末态读取为至多 **385,422 字节**。另外实际发一次同界实时回读，合计 **770,844 字节**请求，两次已发生的读量分别计入 R2。只有双方实际使用同一已付读取时才可按同一份收费。正式实时取证需区分已同步行的真实边界和临时可读行；不以有界普通读立即承诺最终保全。 [原 Witness 上界和前置行证明](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/R62_PRERESUME_WITNESS_AND_UNREAD_PROOF.md)

`R62_WITNESS_READ_ALIAS_CAN_MOVE_LIVE_WRITER_OFFSET`。下一项可在真实独立角色和源码范围经审定后，确认外层需要的是末态原件读取还是活体独立观察，并分别验收共享位置、身份、同步和提前停止。没有修改工程或 ACL、打开任何正式证据文件、启动目标或扩展原权限。 [当前审批入口](D:/毕业设计/research_g2_dsat_implementation/GOAL_G2_AUTONOMOUS/HUMAN_APPROVAL_BUNDLE_CURRENT_V1.json)
