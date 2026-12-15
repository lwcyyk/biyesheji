# 客体根文件系统与关键路径

## Material Passport

DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。

**PROVED：当前boot的根为/dev/sdd、ext4。** PID1 systemd、UID/GID0、Python3.12.3，内核6.18.33.2-microsoft-standard-WSL2。[RUNTIME_IDENTITY.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/RUNTIME_IDENTITY.json) [FILESYSTEM_AND_QUOTA_FINDINGS.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/FILESYSTEM_AND_QUOTA_FINDINGS.json)

根挂载选项：`rw,relatime,discard,errors=remount-ro,data=ordered`。/dev/sdd为本次boot动态名称；长期绑定应使用当前FS/设备generation与原件身份。

|statvfs字段|根路径采样值|
|---|---|
|f_blocks|263940717|
|f_bfree|237899493|
|f_bavail|224473625|
|f_frsize|4096|
|f_files|67108864|
|f_ffree|66617324|
|f_favail|66617324|
|f_flag|4096|
|f_bsize|4096|


|路径|device / inode|owner/mode|对应FS|
|---|---|---|---|
|/|2096 / 2|0:0 / 0o755|ext4 /dev/sdd|
|/var/lib/dcl-r6/batch14|2096 / 283588|0:989 / 0o750|ext4 /dev/sdd|
|/var/lib/dcl-r6/batch14/inputs|2096 / 283589|0:989 / 0o750|ext4 /dev/sdd|
|/var/lib/dcl-r6/batch14/inputs/root_private|2096 / 283592|0:0 / 0o700|ext4 /dev/sdd|
|/var/lib/dcl-r6/batch14/inputs/root_private/boot|2096 / 283597|0:0 / 0o700|ext4 /dev/sdd|
|/var/lib/dcl-r6/batch14/out|2096 / 283591|999:989 / 0o700|ext4 /dev/sdd|
|/var/lib/dcl-r6/ra01|2096 / 283516|0:0 / 0o755|ext4 /dev/sdd|
|/mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-RuntimeAdapt-Fix/authorization/batch14-r1|71 / 281474978429279|0:0 / 0o777|9p/DrvFS D:|


RootIPC private、BC.Store boot、out/main日志预定目录和native输入/输出均位于同一ext4。host_control通过/mnt/d的9p/DrvFS访问D:，具有不同st_dev但共享同一宿主物理分区。本次C09主日志尚不存在，cursor仍无冻结实现；这些路径按缺席事实记录。

df总量与statvfs总量均为1081101176832 bytes；statvfs空闲为974436323328，bavail为919443968000 bytes。df可用量较该API采样相差4096 bytes。df、API及superblock不同时间点有少量block/inode变化；启动后常规OS活动未冻结，原始查询文件没有改写。

DrvFS的f_files=999、f_ffree=1000000属于该接口报告的合成值，不能推导NTFS保证可用MFT数。[KEY_PATH_FILESYSTEM_MAP.json](D:/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-TCBQ-READ-1/evidence/KEY_PATH_FILESYSTEM_MAP.json)

B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。
