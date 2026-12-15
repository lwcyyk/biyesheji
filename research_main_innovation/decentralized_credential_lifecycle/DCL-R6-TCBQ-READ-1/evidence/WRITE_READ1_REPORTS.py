"""Write READ1 evidence reports; no platform query or model execution."""
from pathlib import Path
import json
from BASELINE_AND_INPUTS import ROOT,PREVIOUS,OUT,E,RUNTIME,read,save

def link(p,label=None):
    p=Path(p);return '['+(label or p.name)+']('+p.as_posix()+')'
def ev(n):return link(E/n)
def cell(v):
    if v is None:return 'null'
    if isinstance(v,(dict,list)):v=json.dumps(v,ensure_ascii=False,separators=(',',':'))
    return str(v).replace('|','\\|').replace('\n',' ')
def table(head,rows):return '|'+ '|'.join(head)+'|\n|'+'|'.join('---' for _ in head)+'|\n'+''.join('|'+ '|'.join(cell(v) for v in row)+'|\n' for row in rows)
PASSPORT=('DCL-R6-TCBQ-READ-1；READ1/review-1；2026-11-16，Asia/Shanghai。'
    'READ_ONLY_HOST＋READ_ONLY_GUEST_OBSERVED。目标Ubuntu-24.04启动一次、单Linux查询会话；'
    'boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。DCL业务、故障注入与F1/F4执行0。')
FOOT=('B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；'
    'MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；RESOURCE_GATE_PASS=NOT_OBTAINED；'
    'F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；'
    'FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。')
def report(name,title,parts):
    (OUT/name).write_text('# '+title+'\n\n## Material Passport\n\n'+PASSPORT+'\n\n'+
        '\n\n'.join(parts)+'\n\n'+FOOT+'\n',encoding='utf-8')

def main():
    fs=read(E/'FILESYSTEM_AND_QUOTA_FINDINGS.json');paths=read(E/'KEY_PATH_FILESYSTEM_MAP.json')
    objects=read(E/'PRECREATED_OBJECT_ASSESSMENT.json');witness=read(E/'SYSTEMD_AND_WITNESS_ASSESSMENT.json')
    qualification=read(E/'PROVIDER_QUALIFICATION.json');cost=read(E/'QUERY_RESOURCE_COST.json')
    host=read(E/'HOST_PREFLIGHT_RESULTS.json');allocation=read(E/'HOST_VHD_ALLOCATION.json')
    guest=read(E/'GUEST_SESSION_EXIT.json');gate=read(E/'STARTUP_GATE.json')
    commands=read(E/'GUEST_COMMAND_REGISTER.json')['commands'];offline=read(E/'OFFLINE_QUERY_REGISTER.json')['queries']
    post=read(E/'POST_HOST_OBSERVATION.json')['commands'];b=read(E/'CONTRACT_BINDINGS.json')
    formal=read(OUT/'proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json')
    manifest=[]
    for r in host['commands']:manifest.append({'layer':'HOST','id':r['id'],'argv':r['argv'],'identity':r['identity'],
        'boot_id':None,'start':r['start_utc'],'end':r['end_utc'],'exit_code':r['exit_code'],
        'stdout':r['stdout_raw'],'stderr':r['stderr_raw'],'stdout_sha256':r['stdout_sha256'],'stderr_sha256':r['stderr_sha256']})
    h09=read(E/'OFFLINE_ARCHIVE_LIST_RESULT.json')
    manifest.append({'layer':'HOST_OFFLINE_PARTIAL','id':'H09','argv':h09['argv'],'identity':h09['identity'],'boot_id':None,
        'start':h09['start_utc'],'end':h09['end_utc'],'exit_code':h09['exit_code'],'stdout':h09['output']['stdout']['path'],
        'stderr':h09['output']['stderr']['path'],'stdout_sha256':h09['output']['stdout']['sha256'],
        'stderr_sha256':h09['output']['stderr']['sha256'],'partial':True,'limit':h09['limit']})
    for r in offline+post:manifest.append({'layer':'HOST_OFFLINE' if r in offline else 'HOST_POST','id':r['id'],'argv':r['argv'],
        'identity':r['identity'],'boot_id':None,'start':r['start_utc'],'end':r['end_utc'],'exit_code':r['exit_code'],
        'stdout':r['streams']['stdout']['path'],'stderr':r['streams']['stderr']['path'],
        'stdout_sha256':r['streams']['stdout']['sha256'],'stderr_sha256':r['streams']['stderr']['sha256']})
    for r in commands:manifest.append({'layer':'GUEST','id':r['id'],'argv':r['argv'],'identity':r['identity'],'boot_id':r['boot_id'],
        'start_ns':r['start_utc_ns'],'end_ns':r['end_utc_ns'],'exit_code':r['exit_code'],'stdout':r['stdout_raw'],
        'stderr':r['stderr_raw'],'stdout_sha256':r['stdout_sha256'],'stderr_sha256':r['stderr_sha256']})
    manifest.append({'layer':'SINGLE_START_OUTER','id':'WSL_SINGLE_SESSION','argv':guest['argv'],
        'identity':host['identity'],'boot_id':guest['boot_ids'][0],'start':guest['start_utc'],'end':guest['end_utc'],
        'exit_code':guest['exit_code'],'stdout':guest['stdout']['path'],'stderr':guest['stderr']['path'],
        'stdout_sha256':guest['stdout']['sha256'],'stderr_sha256':guest['stderr']['sha256']})
    save('READONLY_COMMAND_MANIFEST.json',{'commands':manifest,'host_read_queries':27,'guest_commands':21,
        'single_start_outer_calls':1,'all_registered_command_invocations':len(manifest),
        'preliminary_tool_discovery':'earlier app tool outputs f3e863/9085af were preliminary inventory observations; current H06 and actual tool hash are authoritative',
        'API_records':['DISTRO_IDENTITY.json','HOST_VHD_ALLOCATION.json','HOST_WSL_CONFIG_REFERENCE.json','GUEST_SESSION_RECORDS.json']})
    (E/'BOOT_ID.txt').write_text(guest['boot_ids'][0]+'\n',encoding='ascii')
    save('RUNTIME_IDENTITY.json',witness['identity'])

    report('READ1_AUTHORIZATION_AND_LOCK.md','专项授权、启动门与单会话锁',[
        '**PROVED：已按专项授权启动正确Ubuntu-24.04一次，查询完整结束。** 启动前身份注册GUID/版本/路径与上轮一致，'
        '当前镜像的启动配置通过定向只读预检。'+ev('AUTHORIZATION_SCOPE.json')+' '+ev('STARTUP_GATE.json'),
        '最初PATH工具探测不足，后续完整清单发现现有7-Zip25.01。该工具直接只读解析VHDX/Ext，不附加、不挂载、不安装。'
        '首轮大目录输出触及2MiB上限，原始前缀及exit1保留；后续完整定向查询用于配置结论。',
        '当前wsl.conf为systemd=true/default=root，无boot.command。vendor默认target链接为graphical.target；'
        '190项启动范围目录记录中没有DCL wants/requires链接；当前单位定义的Wants/Requires/BindsTo/OnFailure/OnSuccess未指向DCL。'
        '遗留dclr6lc01.service为static、无Install、Restart=no；所读cron/SysV/cloud hooks未引用DCL入口。'
        '这一结论限定为当前镜像及受信标准OS启动机制，未声称对任意恶意OS的完整性证明。',
        '10项动态加载器/libc/libm/Python与loader配置原件离线及客体摘要一致；42份客体DCL源码与冻结manifest一致。'
        '单次启动claim在调用前独占写入，禁止重试。真实命令为WSL指定Ubuntu-24.04/root并从stdin运行-B只读查询，未使用DCL启动入口。'+
        ev('SINGLE_START_CLAIM.json')+' '+ev('OFFLINE_RUNTIME_HASH_CHECK.json'),
        '同一boot内共21条Linux命令，无早停、无DCL自动服务/进程。收尾后宿主列表显示Stopped；本轮未执行shutdown、terminate distro或重启。'
        '该状态仅为查询后观察，具体自动终止机制未测量。'+ev('GUEST_SESSION_EXIT.json')+' '+ev('POST_HOST_OBSERVATION.json'),
        '完整命令argv、身份、UTC/纳秒时间、boot_id、原始流/长度/退出码/SHA均在清单及raw载体中；宿主记录boot_id为不可适用，客体均为同一UUID。'+
        ev('READONLY_COMMAND_MANIFEST.json')])

    report('READ1_HOST_VOLUME_RESULTS.md','宿主VHDX与物理卷结果',[
        '**PROVED：VHDX为动态扩展类型。PARTIAL：已分配宿主字节已取得，未来保留能力仍缺。** '+ev('HOST_VHD_ALLOCATION.json'),
        table(['字段','本次观测 / 边界'],[
            ('注册VHDX','D:\\WSL\\Ubuntu-24.04\\ext4.vhdx'),('类型','7-Zip报告Method=dynamic、Fixed=-、HasParent=-'),
            ('虚拟容量','1099511627776 bytes（1TiB）'),('启动前宿主长度/AllocationSize','82377179136 / 82377179136 bytes'),
            ('VHDX block/sector','block1048576，logical sector512，physical sector4096'),
            ('宿主卷','D: NTFS，allocation unit4096，disk0 partition2'),
            ('启动前D:空闲快照',allocation['volume']['free_bytes_snapshot']),
            ('配额','接口支持，fsutil query返回错误5/拒绝访问；未提升权限')]),
        'FileStandardInfo采用FILE_READ_ATTRIBUTES＋OPEN_EXISTING，未请求写权限。现有7-Zip解析得到动态/虚拟参数；'
        '文件已分配字节包含VHDX结构和当前数据，无法直接证明每个特定guest inode对应的宿主extent。'+
        ev('OFFLINE_QUERY_REGISTER.json'),
        'host_control和VHDX继续共享D: NTFS及同分区。其他D:消费者仍可消耗动态增长所需空间；guest虚拟空闲块也未成为宿主预留。'
        '本轮所有新raw、输入副本和研究包取得完整SHA；83GB VHDX自身未作全文件摘要。镜像在离线读取时逐次校验size/mtime稳定，授权启动后的正常OS写入另属启动效果。'])

    report('READ1_GUEST_FILESYSTEM_RESULTS.md','客体根文件系统与关键路径',[
        '**PROVED：当前boot的根为/dev/sdd、ext4。** PID1 systemd、UID/GID0、Python3.12.3，内核6.18.33.2-microsoft-standard-WSL2。'+
        ev('RUNTIME_IDENTITY.json')+' '+ev('FILESYSTEM_AND_QUOTA_FINDINGS.json'),
        '根挂载选项：`rw,relatime,discard,errors=remount-ro,data=ordered`。/dev/sdd为本次boot动态名称；长期绑定应使用当前FS/设备generation与原件身份。',
        table(['statvfs字段','根路径采样值'],list(fs['statvfs'].items())),
        table(['路径','device / inode','owner/mode','对应FS'],[(r['path'],str(r['device'])+' / '+str(r['inode']),
            str(r['uid'])+':'+str(r['gid'])+' / '+r['mode'],'ext4 /dev/sdd' if r['device']==2096 else '9p/DrvFS D:') for r in paths['paths']]),
        'RootIPC private、BC.Store boot、out/main日志预定目录和native输入/输出均位于同一ext4。'
        'host_control通过/mnt/d的9p/DrvFS访问D:，具有不同st_dev但共享同一宿主物理分区。'
        '本次C09主日志尚不存在，cursor仍无冻结实现；这些路径按缺席事实记录。',
        'df总量与statvfs总量均为'+str(fs['df_total_bytes'])+' bytes；statvfs空闲为'+str(fs['statvfs_free_bytes'])+
        '，bavail为'+str(fs['statvfs_bavail_bytes'])+' bytes。df可用量较该API采样相差'+str(fs['df_vs_statvfs_available_delta_bytes'])+
        ' bytes。df、API及superblock不同时间点有少量block/inode变化；启动后常规OS活动未冻结，原始查询文件没有改写。',
        'DrvFS的f_files=999、f_ffree=1000000属于该接口报告的合成值，不能推导NTFS保证可用MFT数。'+ev('KEY_PATH_FILESYSTEM_MAP.json')])

    report('READ1_INODE_QUOTA_RESULTS.md','inode、配额与保留块',[
        '**PROVED：ext4当前有大量空闲inode及root保留块。关闭专用供给继续UNRESOLVED。**',
        table(['指标','原始采样'],[
            ('API inode total/free/favail','67108864 / 66617324 / 66617324'),
            ('df inode total/used/free',str(fs['df_inodes'])+' / '+str(fs['df_used_inodes'])+' / '+str(fs['df_free_inodes'])),
            ('SB reserved blocks',fs['reserved_data_blocks']),('block size',fs['superblock_block_size']),
            ('reserved bytes',fs['reserved_data_bytes']),('reserved uid/gid',fs['reserved_uid']+' / '+fs['reserved_gid']),
            ('quota mount flags',fs['quota_mount_flags_seen']),('quota/project SB feature',fs['quota_superblock_feature_seen']),
            ('quota命令','未安装；未安装新工具')]),
        'dumpe2fs -h只读输出记录Reserved block count、owner、inode、journal与FS features。'
        '当前挂载未见usrquota/grpquota/prjquota，superblock未见quota/project feature；逐用户kernel quota报告未取得，保持PARTIAL。'
        'guest查询没有权限绕过；宿主配额读取被拒绝单独保留。'+ev('FILESYSTEM_AND_QUOTA_FINDINGS.json'),
        '13421772个保留块合54975578112字节，它们由uid0/gid0使用。其他Root记录及同Root主日志可以与关闭争用该通用供给；'
        '该计数未提供B1排他底线，也没有为STOP新inode或目录/journal操作预留专用对象。',
        'ext4的内部保留inode/journal对象与应用可分配的新inode是不同职责。当前未取得专门的B1 inode/metadata供给凭据。'
        '动态VHDX的guest块计数还依赖宿主真实分配，不能由root reserved counter推导未来D:空间保证。'])

    report('READ1_PREALLOCATION_RESULTS.md','既有对象与实际块分配',[
        '**PREALLOCATED_CLOSE_OBJECT_NOT_FOUND。** 该结论限定为冻结关闭实现会使用的路径及当前相关reservation/quota/staging/lock对象，未扫描无关全系统。'+
        ev('PRECREATED_OBJECT_ASSESSMENT.json'),
        table(['对象','存在','size / allocated bytes','inode'],[(r['path'],r['exists'],
            str(r.get('bytes'))+' / '+str(r.get('allocated_bytes')),r.get('inode')) for r in objects['objects']]),
        '原budget、CLOSED、STOP_ARMED和activation有实际块分配迹象；它们需要保留原职责和字节。'
        'c09_lifecycle.lock与activation.lock数据块0，但已经占有inode。它们无法按现有RootIPC106逻辑充当新的.publish对象。'
        'STOP_REQUEST和当前C09事件文件缺席；未发现被冻结publisher消费的专用关闭预分配池。',
        'Python暴露posix_fallocate接口，但本轮未调用它，也未执行truncate、dd或任何分配测试。'
        '当前guest st_blocks和VHDX AllocationSize分别证明其各层已分配情况；两者之间的特定extent映射、排他保持、COW/回收与持久化保障仍待provider合同。',
        '通用ext4保留块登记为PHYSICAL_RESERVE_CANDIDATE_ONLY。累计预付266752 bytes仍按原计量解释，未转换为关闭保留容量。'])

    report('READ1_PHYSICAL_PROVIDER_ASSESSMENT.md','物理provider资格与路线B',[
        '**PROVIDER_NOT_QUALIFIED；合格物理provider0。唯一路线B：TCB_REQUIRES_ADDITIONAL_PROVIDER。** '+ev('PROVIDER_QUALIFICATION.json'),
        table(['资格要求','状态','证据与缺口'],[(r['criterion'],r['status'],r['evidence']) for r in qualification['physical_criteria']]),
        '本次真实ext4、通用root reserve、现存allocated对象和宿主动态VHDX已取得证据；'
        '普通Root日志与其他D:消费者的排除、close inode/metadata/暂存峰值及宿主backing承诺尚缺。'
        '因此STOP_REQUEST首次新inode反例仍未被排除，未将只读查询当成ENOSPC保障验证。',
        '最小新增职责为：保护实际data/inode/目录/journal/COW/temp供给，并排除普通writer；'
        '由独立存活主体绑定Receiver真实退出并持久留存。可审复用Root、systemd和host，新增常驻主体尚未选定；本轮无部署。',
        'B_reserve/B_B1-close继续null，缺定量wire/witness/index、实际排他底线与metadata成本。'
        '当前用户仍允许新TCB合同审议，未选择拒绝新责任，因此本轮保持路线B，不擅自宣告整个B1项目终止。'+
        link(OUT/'proposals/B1_TCB_REVIEW_DRAFT.json'),
        '成熟G的预分配WAL/受保护区域/外部observer和持久收据继续覆盖候选，严格分离实例0，机制实现门关闭。'])

    report('READ1_SYSTEMD_OBSERVER_RESULTS.md','systemd真实观察与当前单位',[
        '**PROVED：PID1为systemd255.4-1ubuntu8.18。当前Receiver具体退出状态UNRESOLVED。**',
        table(['unit','Load/Active/Sub','InvocationID / PID / Code / Status','cgroup/limit'],[
            (r.get('Id'),r.get('LoadState','')+'/'+r.get('ActiveState','')+'/'+r.get('SubState',''),
             str(r.get('InvocationID'))+' / '+str(r.get('ExecMainPID'))+' / '+str(r.get('ExecMainCode'))+' / '+str(r.get('ExecMainStatus')),
             str(r.get('ControlGroup'))+'；TasksMax='+str(r.get('TasksMax'))+'；LimitAS='+str(r.get('LimitAS'))+'；Timeout='+str(r.get('TimeoutStopUSec')))
            for r in witness['units']]),
        '13个DCL unit files均为static，初始活动单位列表和/proc定向检查均未发现DCL业务。'
        'STOP服务本次LoadState=not-found、InvocationID空、MainPID0。其Result=success和ExecMainCode/Status0是缺失单位的默认属性，'
        '**无法证明Receiver退出0或取得任何本次Receiver退出事件**。'+ev('SYSTEMD_AND_WITNESS_ASSESSMENT.json'),
        '冻结启动argv为Type=exec、直接运行guard external-stop，因此在将来真实创建该单位且保持主进程绑定时，'
        'systemd主进程状态可覆盖Receiver。若改成wrapper/子进程结构，应重新证明MainPID对应关系；本轮没有运行此服务验证。',
        'payload slice当前inactive且cgroup目录缺席，仅为当前观察。Root/coordinator/Receiver在该payload slice之外，'
        '组空无法提供这些角色的完整退出码或父级waitpid。'])

    report('READ1_EXIT_WITNESS_RESULTS.md','退出事实、精确状态与持久留存',[
        '**WITNESS_OBSERVATION_ONLY；独立持久退出provider=PROVIDER_NOT_QUALIFIED。** '+ev('SYSTEMD_AND_WITNESS_ASSESSMENT.json'),
        table(['主体','可取得的事实','持久化/身份限制'],[
            ('真实父coordinator','Launcher子进程raw waitpid和derived code','真实亲子和文件发布成功；它并非Receiver的自动父级'),
            ('Receiver','目标pidfd退出、root角色/组的范围事实','自身退出后的事实需其他存活主体保存，self-tail不能预先证明'),
            ('systemd','真实service主PID/InvocationID/Code/Status/Result','本次STOP缺席；GC/reset/reboot前需受保护提交'),
            ('Windows host','发行版/WSL客户端及可访问VM管理观察','无法直接推导Receiver原始waitpid；本次日志匹配缺失或权限被拒'),
            ('后层admin','已有原件、/proc范围缺席与当前组空','无法恢复丢失亲子状态；当前存储仍同D:')]),
        'host EventLog服务已运行；查询三个WSL/Hyper-V通道模式，前两者未匹配日志，Hyper-V-Compute元数据权限不足。'
        '未启用日志、未启动服务、未提权。WSL客户端exit0只说明只读查询进程返回；后续发行版Stopped也无法替代Receiver精确状态。',
        '身份、进程已退出、精确退出状态、单位结果、组空、记录已持久化六轴独立。'
        '父waitpid未保存即丢失时，raw status、具体code及预期23/native就绪仍UNKNOWN。'
        '新的pidfd/组空可证明其各自的现时事实，不能补造原始状态。',
        '需新增独立Receiver留存责任，指定存活observer、boot/PID/start/InvocationID、提交期限、受保障通道及故障结果。'
        '观察通道与主日志同VHDX或同D:时，各层共同风险须明确；本轮没有取得独立故障域的合格收据provider。'])

    report('READ1_FAILURE_DOMAIN_MATRIX.md','持久化故障域矩阵',[
        table(['失败场景','已知事实','保留边界'],[(r['failure'],r['facts'],r['retention']) for r in read(E/'FAILURE_DOMAIN_MATRIX.json')['rows']]),
        '只读观察支持“当前可用资源/当前allocated字节”；对未来ENOSPC/EIO、Root死亡、GC或宿主断电仍采用显式故障模型。'
        '新工作拒绝、实际停止、退出确认、关闭记录持久化、native seal、行政封存分别裁决。',
        '本轮未执行这些故障。源代码中在RootIPC/BC持久失败后仍可尝试停止，但跨进程共享STOP与完整证据能否保存继续依实际结果，缺失轴保持UNKNOWN。'
        '宿主D:的共同供给风险未由不同guest st_dev排除。'])

    report('READ1_RESOURCE_COST.md','查询成本与新TCB成本边界',[
        '**本轮成本为只读查询，不属于DCL模型访问或正式资格实验。** '+ev('QUERY_RESOURCE_COST.json'),
        table(['计量','实际值 / 口径'],[
            ('启动/客体会话','1 / 1；guest external命令21'),('WSL客户端墙钟',cost['single_WSL_client_seconds']),
            ('guest collector自身墙钟',cost['guest_collector_seconds']),('collector峰值RSS KiB',cost['self_peak_RSS_KiB']),
            ('最大单child RSS KiB',cost['maximum_child_RSS_KiB']),('完整进程树聚合RSS','null；未测得'),
            ('结束FD数',cost['FD_count_end']),('查询进程自身AS/CPU限额','256MiB / 40 CPU秒；每进程口径，非完整模型资源资格'),
            ('新DCL预算/访问','未创建 / 0'),('新provider资源增量','null')]),
        '27条完整宿主只读命令（包括离线工具和后观察）、1个WSL外层会话及21条内层命令共49次登记调用。'
        '各命令和API有独立时间与raw摘要；离线H09的输出上限终止只针对本任务的查询进程，未对DCL注入故障。',
        '既有全批1000000访问、校准100000、1800秒、软300秒、启动前TCB120秒、单进程AS1GiB及payload父slice TasksMax4保持。'
        '本次临时查询限制不授予FORMAL_ONLY_RESOURCE_GATE，也不代表完整树硬界已验证。',
        '新TCB供给和见证主体的CPU/内存/任务/FD/inode/metadata/IO/fsync/停止时间仍需独立量化，外部主体不按零成本处理。'])

    report('FORMAL_ONLY_RESOURCE_CONTRACT.md','独立有限模型资源合同待批稿',[
        '**FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL，限合同政策与资格方案审议。实际执行准入继续BLOCKED。** '
        'SHA-256 `'+b['formal']['sha256']+'`。所有批准/生效字段false。'+link(OUT/'proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json'),
        '核心F1应用/oracle模型与F4 DP/direct policy解释器可在独立类别中检查；真实C09/MR、物理关闭、密码学与PBFT实现、原生秘密流及完整部署精化不在其结论内。'
        '原run_batch/guard正式入口和资源门保持，新的适配和结果存储必须另审，不能修改原门或把新类别结果填入原PASS。',
        table(['拟政策上限','值'],list(formal['policy_caps'].items())),
        '这些数字是新合同的硬上限请求，未作为实测工作集或已配置事实。内核memory.max/swap/pids/CPU速率、单worker RLIMIT_AS/CPU/NOFILE须在语义代码首指令前施加并读回。'
        '一个worker单线程、不fork、不自动重启，避免重置CPU/访问预算；独立监督者的CPU/内存/FD和kill/reap最坏时延需独立资格验证。',
        '总窗口1800秒，工作1740秒截止以留收尾；总1000000访问含资格、baseline、mutant、输入校验、DP缓存访问、参考和重放，资格100000属于其中。'
        '达到资源、seq或域界保留INCONCLUSIVE_LIMIT/INCONCLUSIVE_DOMAIN；不通过缩域、退款或重启得到PASS。',
        '输入16MiB、原始结果64MiB、元数据4MiB、ZIP64MiB、暂存64MiB，总文件字节政策包络212MiB。'
        '这是编码/文件负载上限；实际FS allocation/metadata和物理保障另计，formal_physical_storage_guarantee=null。'
        '256文件上限属于新类别自身合同，原行政256/native257守卫原字节保持。',
        '输出采用有界append/每job一次保存，反例保持完整raw/参数/trace/重放，不截断后报告通过。任何写、flush、hash、CRC或完整集合验证失败只给INCONCLUSIVE/UNKNOWN，'
        '成功结论以真实持久证据可验证为前提。该条件性结果留存语义未承诺任意故障下必能保存，B1的关闭可用性义务仍独立。',
        '执行前仍需新adapter精确hash及函数体一致性审查、具体输入实例bytes/hash、完整树硬界、监督成本和收尾时延证据、受限输出/FD验证及专项执行许可。'
        '当前这些动态/实现项未取得，FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED，F1/F4运行0。'])

    report('FORMAL_ONLY_ADMISSION_REQUEST.md','独立形式化资格与执行准入申请',[
        '**申请审议独立合同与资格准备；本轮未请求自动执行、未形成实际执行许可。** '+ev('FORMAL_MODEL_INPUT_LOCK.json'),
        '精确锁定6份原模型/监视器/参考/夹具/driver源码及函数体摘要，当前guest源码已匹配。'
        'F1为15jobs（6 baseline、9mutant）与72行KEY谓词；F4为13夹具＋G64，h0/1/2、m0…20，10对mutant。'
        'G64四费用0/10、替代5/15和visible布尔的生成定义已锁。',
        '当前锁状态为RECIPE_AND_SOURCE_EXACT；具体JSON实例尚未生成，instance_input_hashes=null。'
        '未来按冻结定义产生、逐项对齐、保存准确bytes/hash后，才能进入模型指令。本轮未调用模型或夹具函数，未伪造输入实例摘要。'
        '旧纸面25/125坏身份等更广域未被这套任务表自动覆盖，有限结果只授予实际完成编码范围。',
        'F1监视器与转换守卫分开，edge replay仍用同一关系，不能登记为独立第二模型。'
        'F4采用另一套直接策略/轨迹语义验证DP与压缩，h≤2的策略表才是本次精确域。随机seed=null，所有预期和变异标签与真正结果分开。',
        '新adapter负责import/I/O/单调计量，原guard与compare存在固定namespace耦合，不能随意copy后直接调用旧driver。'
        '生产路径须只读、无真实provider/network/DCL服务动作；新命名空间、监督和输出存储的版本必须单独审议。',
        '三个决定彼此分开：FORMAL_ONLY_CONTRACT_APPROVAL、FORMAL_ONLY_INFRASTRUCTURE_PREPARATION、FORMAL_ONLY_EXECUTION_AUTHORIZATION。'
        '用户本次只批准READ1启动/查询和提案准备，这三项尚未授予。完成隔离资格后才提交精确执行锁；当前不创建T0/新账。',
        '新结果只进入FORMAL_ONLY_RESULTS/PASS_FORMAL_ONLY。RESOURCE_GATE_PASS、真实C09、B1物理保留、MR生效与完整部署安全继续由原独立门负责。'])

    answers=read(E/'FINAL_TWENTY_ANSWERS.json')['answers']
    labels=['正确发行版启动','根FS类型','关键路径FS','可用block/inode','用户/组/项目quota','FS保留块','预建关闭对象','实际块分配',
        'VHDX类型','宿主物理分配','独立D:存储','systemd退出事实','Receiver精确状态','退出后持久责任','丢失waitpid的UNKNOWN',
        '物理provider资格','见证provider资格','B_reserve数值','新增TCB必要性','独立形式化合同']
    report('READ1_FINAL_DECISION.md','原生只读核验最终裁决',[
        '**主路线B：TCB_REQUIRES_ADDITIONAL_PROVIDER。物理和持久见证provider均为PROVIDER_NOT_QUALIFIED，B1阻断保持。** '
        '**独立路线D：FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL，仅限合同/资格方案审议，执行门未通过。** '+ev('FINAL_MACHINE_DECISION.json'),
        '本轮成功完成一次Ubuntu-24.04启动、同boot内21条只读命令及host/离线取证。'
        '当前ext4根/dev/sdd、RootIPC/BC/out共device2096；root保留54975578112字节，现存账本有块分配；'
        '动态VHDX虚拟1TiB，启动前宿主已分配82377179136字节。root reserve共享、close inode/metadata/排他和宿主增长floor仍无充分保证。',
        'STOP单位当前not-found，默认零ExecMain不构成Receiver退出0。当前没有启动Receiver或新DCL业务；'
        '父waitpid、单位状态、pidfd、组空及durability保持独立事实。B_reserve/B_B1-close与独立留存provider继续null。',
        table(['序号','验收问题','状态','答复'],[(r['number'],labels[r['number']-1],r['status'],r['answer']) for r in answers]),
        '13份必需报告、20答复、命令/raw/boot/身份/FS/object/systemd/host卷资料、精确模型recipe锁与两个待批合同已形成。'
        '所有执行授权与合同生效标志分开；原MR14、容量合同和256/257守卫保持。',
        '11063份旧文件（用户指定10898＋上阶段165，含9867历史＋1196交付）及64冻结源/输入纳入最终逐件摘要核验；'
        '原4导航字节后缀完整保留。guest10运行时原件与42源码摘要匹配。源码、软件包、loader、系统配置、DCL服务动作、分配测试、'
        '故障注入、F1/F4、新T0/预算账均为0。'+ev('DELIVERY_CHECK.json'),
        '收尾宿主观察Stopped，本轮主动关闭/重启WSL0。授权的正常OS启动可能写入其运行状态，未将整个VHDX宣称为逐字节不变。'
        '后续停止重复平台/源码审计，等待实际provider保证或明确的TCB/独立形式化合同决定；不会自动部署或运行模型。'])

    report('NEXT_ACTION.md','后续独立决定',[
        '本轮READ1已执行并结束，单次启动授权已消耗，后续平台查询不自动重启。',
        'B1继续审议两项新TCB责任：保护close data/inode/metadata/temp及宿主backing；独立Receiver真实退出收据留存。'
        '实际provider、容量、wire/witness/index及资源仍需具体证明，当前仅有'+link(OUT/'proposals/B1_TCB_REVIEW_DRAFT.json')+'待批。',
        '可单独审议'+link(OUT/'FORMAL_ONLY_RESOURCE_CONTRACT.md')+'的政策与资格准备；随后在精确adapter/输入实例、完整树限制及监督/输出验收后，另审执行锁。'
        '当前模型执行许可和资源门均未取得，F1/F4不自动运行。'])
    names=['READ1_AUTHORIZATION_AND_LOCK.md','READ1_HOST_VOLUME_RESULTS.md','READ1_GUEST_FILESYSTEM_RESULTS.md','READ1_INODE_QUOTA_RESULTS.md',
        'READ1_PREALLOCATION_RESULTS.md','READ1_PHYSICAL_PROVIDER_ASSESSMENT.md','READ1_SYSTEMD_OBSERVER_RESULTS.md','READ1_EXIT_WITNESS_RESULTS.md',
        'READ1_FAILURE_DOMAIN_MATRIX.md','READ1_RESOURCE_COST.md','FORMAL_ONLY_RESOURCE_CONTRACT.md','FORMAL_ONLY_ADMISSION_REQUEST.md','READ1_FINAL_DECISION.md']
    artifacts=['AUTHORIZATION_SCOPE.json','INITIAL_CHECK.json','FROZEN_SOURCE_LOCK.json','PREVIOUS_ARCHIVE_RECHECK.json','PRIOR_INPUT_COPY_LOCK.json',
        'DISTRO_IDENTITY.json','HOST_PREFLIGHT_RESULTS.json','HOST_VHD_ALLOCATION.json','OFFLINE_ARCHIVE_LIST_RESULT.json','OFFLINE_QUERY_REGISTER.json',
        'STARTUP_OFFLINE_CATALOG.json','OFFLINE_RUNTIME_HASH_CHECK.json','STARTUP_GATE.json','SINGLE_START_CLAIM.json',
        'GUEST_SESSION_EXIT.json','GUEST_SESSION_RECORDS.json','GUEST_COMMAND_REGISTER.json','READONLY_COMMAND_MANIFEST.json',
        'POST_HOST_OBSERVATION.json','FILESYSTEM_AND_QUOTA_FINDINGS.json','KEY_PATH_FILESYSTEM_MAP.json','PRECREATED_OBJECT_ASSESSMENT.json',
        'SYSTEMD_AND_WITNESS_ASSESSMENT.json','PROVIDER_QUALIFICATION.json','FAILURE_DOMAIN_MATRIX.json','QUERY_RESOURCE_COST.json',
        'FORMAL_MODEL_INPUT_LOCK.json','CONTRACT_BINDINGS.json','FINAL_TWENTY_ANSWERS.json','FINAL_MACHINE_DECISION.json','ADMIN_NOTES.json','DELIVERY_CHECK.json']
    report('EVIDENCE_INDEX.md','READ1证据索引',[
        '主路线B：TCB_REQUIRES_ADDITIONAL_PROVIDER；D合同准备可审议，执行未准入。',
        '\n'.join('- '+link(OUT/n) for n in names+['NEXT_ACTION.md']),
        '\n'.join('- '+ev(n) for n in artifacts),
        link(OUT/'proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json')+' · '+link(OUT/'proposals/B1_TCB_REVIEW_DRAFT.json')])
    save('REPORT_LIST.json',{'required_reports':names,'supplementary':['NEXT_ACTION.md','EVIDENCE_INDEX.md'],'count':13,'answers':20})
    print(json.dumps({'reports':13,'answers':20,'registered_commands':len(manifest),'boot_count':1,'guest_commands':21,'model_runs':0}))

if __name__=='__main__':main()
