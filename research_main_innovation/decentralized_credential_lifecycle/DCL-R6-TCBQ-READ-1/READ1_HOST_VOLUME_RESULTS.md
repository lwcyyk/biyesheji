# 宿主VHDX与物理卷结果

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**PROVED：VHDX为动态扩展类型。PARTIAL：已分配宿主字节已取得，未来保留能力仍缺。** [HOST_VHD_ALLOCATION.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/HOST_VHD_ALLOCATION.json)

|字段|本次观测 / 边界|
|---|---|
|注册VHDX|D:\WSL\Ubuntu-24.04\ext4.vhdx|
|类型|7-Zip报告Method=dynamic、Fixed=-、HasParent=-|
|虚拟容量|1099511627776 bytes（1TiB）|
|启动前宿主长度/AllocationSize|82377179136 / 82377179136 bytes|
|VHDX block/sector|block1048576，logical sector512，physical sector4096|
|宿主卷|D: NTFS，allocation unit4096，disk0 partition2|
|启动前D:空闲快照|130338152448|
|配额|接口支持，fsutil query返回错误5/拒绝访问；未提升权限|


FileStandardInfo采用FILE_READ_ATTRIBUTES＋OPEN_EXISTING，未请求写权限。现有7-Zip解析得到动态/虚拟参数；文件已分配字节包含VHDX结构和当前数据，无法直接证明每个特定guest inode对应的宿主extent。[OFFLINE_QUERY_REGISTER.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/OFFLINE_QUERY_REGISTER.json)

host_control和VHDX继续共享D: NTFS及同分区。其他D:消费者仍可消耗动态增长所需空间；guest虚拟空闲块也未成为宿主预留。本轮所有新raw、输入副本和研究包取得完整SHA；83GB VHDX自身未作全文件摘要。镜像在离线读取时逐次校验size/mtime稳定，授权启动后的正常OS写入另属启动效果。

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
