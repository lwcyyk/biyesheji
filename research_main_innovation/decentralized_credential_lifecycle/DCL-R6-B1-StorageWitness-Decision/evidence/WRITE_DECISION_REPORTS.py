"""Write the requested research reports from audited tables, without runtime code."""
import json
from AUDIT_INPUTS import ROOT, PREVIOUS, OUT, E, RUNTIME, read, save, record

PASSPORT = ('## Material Passport\n\nDCL-R6-B1-StorageWitness-Decision；B1-StorageWitness-Decision/review-1；'
    '2026-11-16，Asia/Shanghai。ANALYZED：冻结源码、已保存执行原件、条件代数及合同裁决。'
    '本轮目标模块导入、WSL、动态故障、F1/F4执行均为0。历史观测与当前条件推论分别标注。\n\n')
FOOT = ('\nRESOURCE_GATE_PASS=NOT_OBTAINED；F1=UNRUN_RESOURCE_GATE；F4=UNRUN_RESOURCE_GATE；'
    'MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；STRICT_SEPARATION_INSTANCES=0；'
    'PASS_BOUNDED=[]；IMPLEMENTATION_GATE=CLOSED。\n')

def link(path, label=None):
    path = __import__('pathlib').Path(path)
    return '[' + (label or path.name) + '](' + path.as_posix() + ')'

def ev(name):
    return link(E / name)

def src(name,line):
    return '[' + name + ':' + str(line) + '](' + (RUNTIME / name).as_posix() + ':' + str(line) + ')'

def cell(value):
    if value is None:return 'null'
    if isinstance(value,(dict,list)):value=json.dumps(value,ensure_ascii=False,separators=(',',':'))
    return str(value).replace('|','\\|').replace('\n',' ')

def table(headers, rows):
    return '\n|'+'|'.join(headers)+'|\n|'+'|'.join('---' for _ in headers)+'|\n'+''.join(
        '|'+ '|'.join(cell(v) for v in row)+'|\n' for row in rows)+'\n'

def report(name,title,body):
    (OUT / name).write_text('# '+title+'\n\n'+PASSPORT+body+'\n'+FOOT,encoding='utf-8')

def main():
    obligation=read(E/'B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION.json')
    inventory=read(E/'PHYSICAL_PROVIDER_INVENTORY.json')
    requirements=read(E/'EVIDENCE_REQUIREMENTS_18.json')
    bounds=read(E/'MINIMUM_WIRE_AND_METADATA_ALGEBRA.json')
    witnesses=read(E/'INDEPENDENT_EXIT_WITNESS_MATRIX.json')
    observers=read(E/'OBSERVER_CAPABILITIES.json')
    faults=read(E/'FAILURE_DOMAIN_MATRIX.json')
    options=read(E/'STORAGE_AND_TCB_OPTIONS.json')
    separation=read(E/'BASELINE_G_AND_SEPARATION.json')
    resource=read(E/'RESOURCE_IMPACT_MODEL.json')
    proposal=read(OUT/'proposals/B1_STORAGE_WITNESS_CONTRACT_DRAFT.json')
    binding=read(E/'CONTRACT_BINDING.json')
    historical=read(E/'DEPLOYMENT_AND_HISTORY_FACTS.json')

    # Concise primary-source notes support API semantics only, never deployment qualification.
    references=[
        ('N1','fallocate(2)','https://man7.org/linux/man-pages/man2/fallocate.2.html',
         '成功的范围预分配可保障该范围后续写入的容量；新临时inode、其他目录及后端前提仍需各自证明。'),
        ('N2','fsync(2)','https://man7.org/linux/man-pages/man2/fsync.2.html',
         '文件与目录持久化需分别考虑；同步可报告EIO或ENOSPC。'),
        ('N3','pidfd_open(2)','https://man7.org/linux/man-pages/man2/pidfd_open.2.html',
         '可读就绪支持退出观察；对子进程的waitid另有亲子条件，普通非父观察者无法据此取得原waitpid状态。'),
        ('N4','wait(2)','https://man7.org/linux/man-pages/man2/wait.2.html',
         'wait/waitpid取得调用者相应子进程的状态；需保持真实亲子与可等待关系。'),
        ('N5','cgroup v2','https://docs.kernel.org/admin-guide/cgroup-v2.html',
         'populated描述相应子树是否有活进程，观察范围随实际组层级确定。'),
        ('N6','systemd D-Bus','https://www.freedesktop.org/software/systemd/man/latest/org.freedesktop.systemd1.html',
         'ExecMain字段提供管理器已知的服务主进程信息；持久收据需额外来源和实例绑定。'),
        ('N7','systemd.unit','https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html',
         '单位被卸载后内存中的执行结果会丢失；日志子系统的保留另需合同。'),
        ('N8','truncate(2)','https://man7.org/linux/man-pages/man2/ftruncate.2.html',
         '改变逻辑长度的接口语义应与物理范围预分配的能力分开核验。'),
        ('N9','ext4','https://docs.kernel.org/admin-guide/ext4.html',
         'ext4具有delalloc配置；本轮Linux实际挂载类型与选项保持未知。')]
    save('PRIMARY_REFERENCE_REGISTER.json',{'retrieved_client_date':'2026-11-16','sources':[
        {'id':key,'title':title,'url':url,'verified_scope':'authoritative API documentation; ANALYZED, not USER_ATTESTED_READ',
         'deployment_proof':False,'note':note} for key,title,url,note in references],
        'local_systemd_historical_version':'255.4-1ubuntu8.18',
        'online_systemd_documentation_version':'262 latest; only common properties already named in frozen source used',
        'live_runtime_requalification':False})
    (E/'PRIMARY_REFERENCE_NOTES.md').write_text('# 主文档核验边界\n\n'+
        '以下原始文档用于接口语义核验，当前部署资格只由本地证据决定。在线systemd文档标示262，'
        'TR-A2保存版本255.4-1ubuntu8.18；本轮引用冻结源码已经使用的通用属性，未据新版本API扩大能力。\n'+
        table(['编号','原始文档','本轮使用的窄结论'],[(key,f'[{title}]({url})',note) for key,title,url,note in references])+
        '\nLinux文件系统、mount选项、VHD宿主卷映射和持久日志配置本轮均未查询。\n',encoding='utf-8')

    report('B1_STORAGE_COUNTEREXAMPLE_REVIEW.md','最小存储反例复核与物理义务',
        '**COUNTEREXAMPLE。** 现有ENOSPC反例仍成立于明确的条件存储输入。本轮原生执行0，'
        + '该轨迹针对“配额耗尽后必要停止信息必可保存”的候选承诺。'+ev('B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION.json')+'\n\n'
        + '选取E域初始C09：第256条PENDING及cursor完成状态已同步，STOP/CLOSED均缺席，H已退出，'
        + 'Receiver仍能运行。假设此时backend尚有1个可供该Root发布者分配的inode；另一个允许的共享卷写入者创建文件后，'
        + '可用inode变为0。该模型输入无需介质损坏，尚未被认定为实际WSL挂载的观测事实。\n\n'
        + '首条额外分配链为guard808→M.abort328→request_stop546→atomic140–143→RootIPC105–106。'
        + '目标是`/var/lib/dcl-r6/batch14/out/STOP_REQUEST.json`；发布前先创建'
        + '`/var/lib/dcl-r6/batch14/inputs/root_private/.publish.<ReceiverPID>.<32hex>`。'
        + '新inode及private目录项在open(O_CREAT|O_EXCL)时首先需要容量，因此这个输入可在数据write之前返回ENOSPC。'
        + src('src/root_ipc.py',105)+' '+src('src/manager_recovery.py',326)+'\n\n'
        + '本轨迹已有目录；这次首次发布无需创建目录。若inode尚可创建，后续数据块、文件metadata、rename目的目录项、'
        + 'journal/COW及两个目录同步仍各需backend保障。BC.Store后续还可能创建boot目录、mr_close.lock、'
        + 'exclusive first文件和新的.bc暂存对象。首错文件有独立创建方式，不能把所有关闭文件都称为staging。\n\n'
        + '当前发布器对既有目标也先创建新临时inode，未执行原文件的就地覆盖。visits.bin、intent、身份/锁文件和'
        + 'sealed memfd各有原职责：预算证据保持原字节；memfd只承担活进程能力绑定。它们未提供可挪用的物理关闭池。'
        + 'Root目录权限保护路径访问；同卷其他日志、普通写者和宿主存储压力仍可影响未保护容量。\n\n'
        + '**B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION：** 在首个普通观察前，受信provider应为所有必需载体与实际发布操作'
        + '绑定可用data/inode/目录/journal/COW/临时峰值底线，排除已批准普通写入和其他共享消费者对底线的侵占，'
        + '并绑定存活观察者把真实退出事实提交到受保障通道。逻辑额度只约束使用次数，其数值增加无法排除本物理轨迹。\n\n'
        + '失败后M.abort的进程内HALTED可保持，停止/kill与角色回收仍可尝试。共享STOP、实际各角色退出、精确退出状态、'
        + '持久原件和native/admin完成分别依证据裁决；后层归档无法补造丢失的父级状态。'
        +ev('INDEPENDENT_EXIT_WITNESS_MATRIX.json'))

    report('B1_PHYSICAL_PROVIDER_INVENTORY.md','实际物理存储提供者盘点',
        '**本轮审查集合内合格provider为0。** 这是冻结部署及已保存证据的结论；当前Linux活动挂载状态保持未查询。'
        +ev('PHYSICAL_PROVIDER_INVENTORY.json')+'\n'+
        table(['ID / provider','owner / write authority','故障域 / 隔离','capacity / reservation / metadata','持久与失败'],[
            (p['id']+' '+p['provider'],p['owner']+'；'+p['write_authority'],p['storage_domain']+'；'+p['isolation'],
             '均null；'+p['physical_data_guarantee']+'/'+p['metadata_guarantee'],p['durability']+'；'+p['failure_modes'])
            for p in inventory['candidates']])+
        '四项能力分别核验：逻辑close额度尚未建立；某些历史文件已有长度和字节；覆盖所有后续关闭操作的物理数据底线尚缺；'
        + '新增inode、rename和持久metadata底线也尚缺。已有文件长度或一个空锁文件只证明该对象当时存在。\n\n'
        + 'RootIPC保证private/out同st_dev，Root安全目录、owner/mode/no-link/ACL及发布顺序。STOP最终owner为999:989/0600，'
        + 'out为999所有；发布者的Root权限与目标后续访问权限均按现有policy理解，独立容量排他仍需provider证明。'
        + 'BC.Store boot位于相同private命名空间，无法由目录私有性推得另一物理故障域。'
        +src('src/root_ipc.py',30)+' '+src('src/root_ipc.py',80)+' '+src('src/boot_continuity.py',65)+'\n\n'
        + '冻结preparation_commands创建目录、安装slice并核验systemd配置，未包含关闭pool的分配或保留凭据。'
        + '对五个相关模块的限定搜索未见fallocate/posix_fallocate/ftruncate/statvfs/disk_usage调用。'
        + '这些局部结果支持“当前保障未取得”；它们没有构成对整台计算机全部存储的排他性调查。'
        +ev('DEPLOYMENT_AND_HISTORY_FACTS.json')+'\n\n'
        + 'systemd有真实观察能力，但RAM单位状态与日志持久保留各有生命周期；Windows控制目录有真实写入路径，'
        + '但D:与WSL后端的物理关联、保留及flush保证尚无证书。命名空间分开也可能共享底层盘、电源或宿主可分配容量。'
        +link(E/'PRIMARY_REFERENCE_NOTES.md'))

    report('B1_PHYSICAL_RESERVE_REQUIREMENTS.md','18项事实与最小物理保留需求',
        '**PARTIAL，B_reserve=null。** 保留上一轮18项事实，按真实carrier去重；其中包含正常handoff、后层输入引用和可选补充项。'
        + 'B1关闭池优先保障必要安全事实，完整4450原件集合继续由后层容量合同负责。'
        +ev('EVIDENCE_REQUIREMENTS_18.json')+'\n'+
        table(['项 / 必要性','原件与新增写入','次数 / 最大编码','staging / metadata','外部来源 / 丢失结果'],[
            (r['id']+' '+r['fact'],r['physical_carrier_partition']+'；'+r['new_write'],
             r['repeat_rule']+'；'+cell(r['max_encoding_or_formula']),r['staging']+'；'+r['metadata_requirement'],
             r['independent_exit_requirement']+'；'+r['on_loss']) for r in requirements['items']])+
        '每项原有persistence、producer、when、main_log、独立来源和必要性字段均保存在机器清单。'
        + 'RE01/02/11/15保留可信原件并固定引用；既有main、cursor、budget及native输入占用需持续保护，'
        + '它们进入provider的既有保护占用P_existing，本轮无需再次复制到关闭池。\n\n'
        + 'RE05的ABORTING与RE12最终状态共用mr_close_state路径；RE08角色事实与RE11预算摘要嵌在RE12中。'
        + 'mr_close_attempts多行仍为一个文件；原journal的512行也只有其原文件。RE09外部postmortem见证与RE17最小索引'
        + '当前profile=null，分别分配一次归属；可共用承载者时需要明确字段/原件映射。RE18只有被后续选定才计入334字节及实际staging。\n\n'
        + '零字节锁文件仍需要inode/目录资源。attempt文件首次O_CREAT后只有文件fsync；其后BC.put成功的同目录barrier'
        + '可完成相应目录同步，若在此之前失败，首次目录项的耐久仍需单独审查。first exclusive写入失败可遗留部分原件；'
        + '后续读取失败继续UNKNOWN，不能将路径存在自动算作完整首错。'
        +src('src/manager_recovery.py',394)+' '+src('src/boot_continuity.py',93))

    report('B1_MINIMUM_WIRE_AND_METADATA_BOUND.md','最小wire、暂存与物理metadata边界',
        '**PARTIAL。** 当前字节推导为条件上界，物理总量继续null。'
        +ev('MINIMUM_WIRE_AND_METADATA_ALGEBRA.json')+'\n\n'
        + '\\[B_{reserve}=B_{mandatory}+B_{staging}+B_{metadata}+B_{witness}.\\]\n\n'
        + '四项均采用所选provider实际分配字节。对每个域d，数据项先按真实分配单位a_d计算'
        + '`Σ ceil(encoded_size/a_d)×a_d`；inode、目录/rename、FS journal、COW、barrier及backend临时成本归metadata。'
        + '独立witness的自身暂存和metadata统一归B_witness，主关闭区不重复记账。\n\n'
        + '在前缀t，U(t)为当前必需稳定inode/generation，F(t)为尚未发布或失败遗留的暂存inode/generation。'
        + '两个集合互斥，rename时对象由F移入U；每个真实物理对象一次计量。下面稳定/暂存类极值的相加是保守包络，'
        + '各极大值可以互斥；它没有声称全部路径会同时存在。临时创建尝试上界同时覆盖未完成暂存，不能只按最终文件数留空间。\n\n'
        + '\\[D_{stable,E}\\le44708+78T+8B+8E+8\\Sigma V_j.\\]\n'
        + '\\[D_{staging,E}\\le23275+66T+6B+8E+8\\Sigma V_j.\\]\n'
        + '\\[D_{union,E}\\le67983+144T+14B+16E+16\\Sigma V_j.\\]\n\n'
        + '以上是编码数据；stable核心最多23路径、暂存创建最多47尝试，路径类并集粗界70。'
        + '累计生成量另为179815+138T+18B+8E+8ΣV，至多59生产尝试；它对应写入工作量。'
        + 'E域前提为新鲜初始C09、Sender已退出、无VERIFIED/恢复、有限actor无重启、拟异常吸收及H=0。'
        + '完整冻结域212尝试/54稳定路径及H52/A16/S23/Q7/W2继续保留原域；其他B1失败不能仅用E域准入。\n\n'
        + '健康串行Receiver示例可进一步给出9稳定路径：STOP/CLOSED/stop_event各≤183，first≤941，delegate≤260，'
        + 'final state≤1119，attempt两行各≤1120，两个stop_result各≤1155+ΣV。求和为'
        + '**7419+2ΣV编码字节**。其前提是first归Receiver、attempt原来为空、两次primary cleanup成功、父进程未插写。'
        + '14次数据发布的累计量为9272+2ΣV，31次helper fsync。该健康例未覆盖ENOSPC/EIO。\n\n'
        + '正常VERIFIED/RESUMED分支另有4载体，稳定7098+3ΣV、6发布累计11189+4ΣV。'
        + '同一声明初始事件中normal与E互斥；采用共享池max方式还须证明生命周期、保留和回收顺序，'
        + '后续恢复或其他故障也可能扩大保护集合。\n\n'
        + 'T为异常类名JSON token；B为三份原预算hash/size或UNKNOWN/type映射；E来自close-marker/锁发布try的repr；'
        + 'ΣV为12个kernel文本token。R是带引号reason token，R_budget归更宽冻结域。'
        + '当前B≤69+3max(106,29+T)，健康B≤387；ABORTING237、delegate260、waitpid1223/565及marker144+R沿用其原codec/ABI条件。\n\n'
        + 'main345148是待批主流，既有身份/cursor/budget/native原件是P_existing保护占用。'
        + '266752=122112 journal增长+142592 intent累计替换+2048 counter覆盖写；512行及122112已包含其中。'
        + 'intent最终≤279、counter原件24字节，累计写量无法充当额外可用磁盘容量；Root健康2304 fsync仅覆盖256次预付事务。\n\n'
        + 'B_mandatory、B_staging、B_metadata、B_witness和B_reserve均保持null。最小缺口是T/E/V完整wire profile、'
        + 'witness/index有界schema与次数、真实allocation/inode/目录/journal/COW参数及不可侵占凭据。'
        + '延迟分配、文件长度、物理分配和持久化分别核验；预分配一个旧文件的范围无法自动覆盖新发布inode。'
        +link(E/'PRIMARY_REFERENCE_NOTES.md'))

    report('B1_INDEPENDENT_EXIT_WITNESS.md','独立退出观察、精确状态与留存责任',
        '**PARTIAL：现有观察主体存在，保证Receiver自身退出持久留存的provider仍为null。** '
        +ev('INDEPENDENT_EXIT_WITNESS_MATRIX.json')+'\n'+
        table(['对象','实际观察者 / 源码','可取得事实','成立前提','保留域 / 限制'],[
            (w['id']+' '+w['subject'],w['existing_observer']+'；'+w['source'],w['fact_available'],w['conditions'],
             w['retention_domain']+'；'+w['limits']) for w in witnesses['rows']])+
        '本轮始终区分六个轴：进程已退出、具体退出状态、进程身份、单位最终状态、组空、观察已持久保存。'
        + 'coordinator真实waitpid只覆盖它fork的Launcher scheduler子进程。C09期望23来自该亲子原件；'
        + 'systemd的C09 payload服务是另一主进程，其ExecMainStatus无法直接代替Launcher的23。'
        +src('src/guard.py',1171)+' '+src('src/guard.py',1225)+'\n\n'
        + 'Receiver由`dclr6batch14-stop.service`承载，Type=exec/Restart=no/User=root。systemd是实际存在的观察者；'
        + '当前普通sealer只等inactive/failed，未把Receiver的InvocationID/main identity/精确结果提交成独立受保护收据。'
        + 'coordinator的guard_liveness检查STOP_ARMED身份对应进程是否仍存活；它提供丢失检测，持久结果另需通道。'
        +src('src/guard.py',1059)+' '+src('src/guard.py',1006)+' '+src('src/manager_recovery.py',493)+'\n\n'
        + 'Root owner死亡时，存活Receiver在supervision/异常链中尝试停止payload及其他Root角色。'
        + 'Receiver退出时systemd可取得服务主进程结果，仍须在GC、重启、重置或故障前被实例绑定地保存。'
        + 'Root父级先死，未保存的原始child waitpid可能永久缺失。普通非父pidfd观察者只可证明退出事实，'
        + 'native reader当前仍要求原始waitpid文件及一致身份；允许外部替代须另作明确语义审批。'
        +src('src/terminal_evidence.py',129)+'\n\n'
        + 'Controller分别指Linux payload Controller和Windows host Controller。前者由相应systemd服务管理；'
        + '后者当前只等待自己的WSL客户端并记录client PID/code。host本身死亡后的精确状态来源尚未绑定；'
        + 'Linux各角色和WSL客户端的退出状态保持各自身份，额外转发关系需要实际证据。\n\n'
        + '后层admin扫描/proc和已保存身份，读取payload组是否缺席；它可提供该观察时刻的范围化清场事实。'
        + '它无法倒推出丢失的父级状态或保证此前每时刻的身份。历史TR-A2的admin角色/UID999为空、组缺席、'
        + 'native完成且internal UNKNOWN如实保留。这次健康记录没有覆盖B1耗尽、ENOSPC或Root死亡。'
        +link(ROOT/'DCL-R6-TR-A2/evidence/STARTUP_NATIVE_AUDIT.json')+'\n\n'
        + '有限TCB截断条件：至少一个指名且身份绑定的外层观察者及其保留provider存活、获调度并具有权限直到收据提交。'
        + '该TCB自身失效时保留UNKNOWN。为每个观察者再无限增设观察者无法闭合协议；被授权模型应明确最终信任边界。\n'+
        table(['观察主体','是否跨被观察者死亡存活 / 权限','身份 / 保存','TasksMax与新增责任'],[
            (o['actor'],o['survives']+'；'+cell(o['permission']),o['identity']+'；'+cell(o['durability']),
             o['TasksMax']+'；'+o['new_trust']) for o in observers['rows']])+
        ev('OBSERVER_CAPABILITIES.json'))

    report('B1_FAILURE_DOMAIN_ANALYSIS.md','七类故障与最小保证边界',
        '本报告用FM-1…FM-7标注任务书的七个场景，避免与尚未执行的形式化性质F1/F4混淆。'
        + '矩阵讨论拟B1耗尽异常与现有关闭接口的组合；当前quota实现尚未生效。'
        +ev('FAILURE_DOMAIN_MATRIX.json')+'\n'+
        table(['场景','新工作 / 预算','共享STOP / 角色 / 组空','必要证据 / native / admin','内部状态'],[
            (f['id']+' '+f['scenario'],f['new_work']+'；'+f['budget'],f['STOP_REQUEST']+'；'+f['role_exit']+'；'+f['cgroup_empty'],
             f['mandatory_evidence']+'；'+f['native_seal']+'；'+f['admin_archive'],f['internal_state']) for f in faults['rows']])+
        '执行停止、内核回收、共享取消、原始证据持久化、native seal与行政封存是独立结果。'
        + 'M.abort设置本地HALTED并捕获若干持久失败后继续尝试cleanup；另一进程仍需可见marker、存活监督者或原有期限。'
        + '因此共享存储失效后，本地拒绝不能直接升级为所有角色已停止。预算保持指保留真实已扣前缀且不退款/重置；'
        + '不可读或撕裂的ledger继续UNKNOWN。\n\n'
        + '对健康介质上的普通共享空间压力，受保护物理底线合同可以给出有条件保存承诺。'
        + '当provider发生EIO或observer和provider同时失效，证据完整性承诺降为“仅承认已成功提交且可独立验证的事实”。'
        + '实际停止也失败时，角色可能继续存活，cleanup与RESOURCE_GATE_PASS均无授予依据。\n\n'
        + '故障域分为payload slice、Root父子、Receiver服务、kernel/systemd、batch文件系统、Windows host/control及'
        + 'WSL后端/宿主电源。不同进程或路径可共同依赖一台VM、磁盘或电源；当前故障独立性证书=null。'
        + '独立存储能覆盖哪些故障必须逐项声明，任意EIO下全量保存的承诺超出本轮可证明范围。')

    report('B1_STORAGE_AND_TCB_OPTIONS.md','标准存储与见证方案及TCB成本',
        '**仅形成工程合同选项；实际backend、provider和新增进程数量保持未选定。** '
        +ev('STORAGE_AND_TCB_OPTIONS.json')+'\n'+
        table(['选项','新增TCB责任','能力/兼容边界','当前状态'],[
            (o['id']+' '+o['name'],o['TCB_delta'],o.get('requirements',o.get('reason',''))+'；'+o.get('compatibility',''),o['status'])
            for o in options['options']])+
        '最小新增的是两项可信责任：物理可用性及排他保留；独立退出事实的可信观察与持久留存。'
        + '现有systemd/host可以承担其中部分责任，因此新增常驻进程数量的工程下界可为0；'
        + '新增职责的CPU、内存、FD、I/O、barrier、持久字节和故障依赖仍需实际核算。当前没有新增daemon或权限。\n\n'
        + 'K1采用成熟有界WAL/预建槽位，需真实分配、禁止释放/打洞及审查COW/薄置备与宿主容量；'
        + '其就地槽位协议与现有随机tmp发布格式存在接口差异。K2尝试保持原发布器，provider必须额外保证每次新inode、'
        + '目录/rename和同步所需资源，并隔离普通消费者。目录配额最大值只给使用上限，能否形成可用底线依赖更强的供给/排他合同。\n\n'
        + 'K3覆盖Receiver和Root自身死亡后的见证留存，须在实际观察对象失效前绑定身份，并在记录提交前保持观察者生命周期。'
        + '它可用既有manager/host，也可另选guardian；新增组件/权限/服务均需新信任范围、精确文件diff和独立授权。'
        + '物理保障与观察职责可以由同一实体承载，但其共因故障须写入模型。\n\n'
        + '当前B1原两文件维护范围无法自动覆盖新allocator、RootIPC接口、部署/mount、observer协议及native原件替代。'
        + '若后续需要这些改动，必须重新给出具体范围与来源绑定；本轮RootIPC、C09、Guard、预算和seal/finalizer保持原字节。\n\n'
        + '原资源合同继续：全批访问≤1000000、校准≤100000、墙钟≤1800秒、校准软300秒、启动前TCB120秒、'
        + '单进程RLIMIT_AS≤1GiB、payload父slice TasksMax=4。原coordinator父子及STOP服务在payload slice之外；'
        + '它们的既有/新增资源都需各自包络，TasksMax4只覆盖该slice。新增主体放入slice时应计线程、helper和子进程；'
        + '放在外部时应显式增加独立包络，原AS4-PAYLOAD/1条件保持。'
        +ev('RESOURCE_IMPACT_MODEL.json')+'\n\n'
        + '当前Δprocess/memory/FD/IO/fsync/syscall/time及storage wait界均为null。31次helper fsync只适用既有健康Receiver示例，'
        + '2304次只适用既有预付事务；两者均未包含新provider的全部成本。')

    report('B1_BASELINE_G_AND_SEPARATION.md','强通用基线与可证伪分离审查',
        '**COVERED_BY_G；预测严格差距0；STRICT_SEPARATION_INSTANCES=0。** '
        +ev('BASELINE_G_AND_SEPARATION.json')+'\n\n'
        + '输入族I(n,a,r)：主日志达上限，main/cursor已耐久，外部允许写者消耗共享FS剩余可分配资源，'
        + 'C09进入异常，Root owner在waitpid保存前失效，Receiver随后退出；要求存活observer/provider保存其合法取得的最低事实。'
        + '具体实例取n=256、可用inode初值1，外部写者消耗该1个inode，STOP此前缺席。该实例复现现有物理缺口；'
        + 'Root在waitpid前失效时，精确子进程code可保持UNKNOWN，任何候选都需尊重来源边界。\n\n'
        + '共同故障模型明确保留一个正确且存活、获调度的可信观察与存储路径。度量向量为：可保证原始必要字节、'
        + '保护物理容量、可信主体/职责、新常驻进程数、持久提交/屏障次数、独立故障域和最坏关闭工作。'
        + '物理字节与代码复杂度等指标分别比较，避免通过额外TCB换取可用性后遗漏信任成本。\n\n'
        + '最强通用G允许成熟方法的标准组合：有界预分配WAL/固定槽、受保护独立物理区、受信独立日志存储、'
        + '身份绑定的父级waitpid/pidfd/manager观察、幂等关闭和标准持久化收据。比较双方使用相同backend、权限、'
        + '故障假设、原件完整性与生存TCB要求。\n'+
        table(['候选','具体G构造','预测严格差距','迫使G更贵的具体实例'],[
            (s['candidate'],s['matching_G_construction'],s['predicted_strict_gap'],s['G_must_pay_higher_instance'])
            for s in separation['statements']])+
        '构造理由：把候选选用的同一provider、分配/exclusion、observer、字段和barrier交给G，即得同保证、同物理容量、'
        + '同可信主体和同提交次数的一个标准实例。该匹配构造足以反驳当前的严格优势主张；它没有声称最优实现或实测性能。'
        + 'K0的失败只能说明未配置保障的现有组合有缺口，无法证明成熟G必须付更高代价。\n\n'
        + '未来可证伪门：先指定单一或明确偏序指标，再给出同保证、同假设、同完整原件要求下，任意允许的最强G都付更高必要代价'
        + '的具体实例及证据。当前这一实例缺席。工程合同草案可以继续审议，候选机制实现门维持CLOSED；本轮实现代码0。')

    report('B1_PROVIDER_DECISION.md','唯一技术路线裁决',
        '**路线B：B1_REQUIRES_NEW_TCB_CONTRACT。** 当前B1实施仍为B1_BLOCKED_BY_CLOSE_RESERVE。'
        +ev('PROVIDER_ROUTE_DECISION.json')+'\n\n'
        + '路线A的实际provider、容量、metadata、隔离和Receiver退出留存条件尚未满足。'
        + '本轮选定的路线B只确认需要新增两项有限可信责任，并给出可逐项审议的边界：'
        + '受保护物理可用性，以及存活独立observer对合法退出事实的持久留存。'
        + '现有manager/host可复用的能力有源码和历史根据；新容量/责任合同必须补充证书和数字。\n\n'
        + '本轮没有选路线C作为整个B1项目的终止结论，因为授权范围允许标准TCB合同准备，'
        + '两项职责已有明确的输入、对象、权限、故障、生命周期和资源审议边界。'
        + '实际合格provider为0及所有容量null仍如实保留；路线B只开放合同审议，当前部署没有可执行的安全准入。\n\n'
        + '原两文件直接维护路线停止推进。任何K1/K2/K3都需将backend/observer选择、保护floor和留存证据实例化，'
        + '核算TCB资源并审议源/部署接口；当前禁止由此推定新daemon、目录配额、mount、权限或存储组件授权。'
        + '如果用户选择保持原TCB职责上限，或后续证明该新合同与允许模型不相容，应据新决定转为正式终止该实施路线。\n\n'
        + '本轮交付后终止同一冻结证据的重复审查。重开只接受实质新输入：真实provider容量/排他凭据、身份绑定独立收据与留存、'
        + '新的定量wire/资源profile，或明确的用户信任范围决定。仅改变阶段名或重排原数学式不构成新的准入依据。\n\n'
        + '无论B1子合同后续如何审议，完整native/admin容量、旧256/257守卫冲突、MR原14条生效、当批资源资格和F1/F4运行'
        + '均继续由原独立门负责。')

    report('B1_MINIMAL_CONTRACT_APPROVAL.md','有限存储与退出见证合同审批稿',
        '**有限原则可审议，数值生效与实施仍为BLOCKED。** 当前四类实际批准均未授予。'
        + '本轮对象仅为新物理保障/退出留存职责、故障模型和独立资源要求的待批合同。\n\n'
        + '合同版本`B1-StorageWitness-Decision/review-1`，SHA-256：`'+binding['new_storage_witness']['sha256']+'`。'
        +link(OUT/'proposals/B1_STORAGE_WITNESS_CONTRACT_DRAFT.json')+'\n'+
        table(['条款','字段','当前值/责任'],[(c['id'],c['field'],c['value']) for c in proposal['clauses']])+
        '建议明确审议scope、18事实归属、物理底线/排他、观察与保留职责、UNKNOWN降级及独立TCB资源义务。'
        + 'provider身份、实际后端/故障域、B_reserve、inode/metadata、wire/witness/index和Δ资源保持待定。'
        + '含null的合同条款保持inactive；任何工程配置都须先有准确版本、owner与批准记录。\n\n'
        + '原四类决定独立：CAPACITY_CONTRACT_APPROVAL可审主quota逻辑及新增TCB职责假设；'
        + 'MR_CROSS_INSTANCE_APPROVAL只对应原14条；NATIVE_IMPLEMENTATION_AUTHORIZATION另行绑定精确实现范围；'
        + 'FULLCHAIN_DYNAMIC_AUTHORIZATION另行绑定具体当批运行。当前主256/263/345148、MR和新增合同均未生效，'
        + '行政256与native257守卫保持原值。'+link(OUT/'proposals/FOUR_PERMISSION_DECISIONS_DRAFT.json')+'\n\n'
        + '原最小关闭合同SHA-256 `'+binding['prior_minimal_close']['sha256']+'`与旧MR规则SHA-256 '
        + '`9c7524d7af3530b27f4c35d4fef92d9f2f3e431633967b555483b0b58085d069`继续精确绑定。'
        + '所有approved/user_approved/effective/runtime_enabled=false，user_decision=null。'
        + '本轮审批材料准备与用户实际作出批准是两个独立事实。\n\n'
        + '后续验收义务只形成规格：普通writer耗尽data/inode/metadata、预分配后COW/回收、Root死亡、Receiver死亡、'
        + '单位GC/identity reuse、short write/fsync EIO、收据torn、provider失效和预算不重发。'
        + '独立oracle应从原raw/内核或manager身份与provider凭据重算；测试执行0，oracle/harness机制实现0。')

    report('NEXT_ACTION.md','下一步与终止条件',
        '**当前动作：完成路线B合同交付后停止直接实施和重复审查。**\n\n'
        + '允许重开输入依赖顺序：先有用户关于新增TCB职责的明确决定，再绑定实际backend与observer，'
        + '补齐18事实carrier/wire profile、可用data/inode/metadata/staging保留及writer排除凭据，'
        + '并证明Receiver退出后的独立提交和留存生命周期。当前仅有原则性合同草案，所有实际user_decision仍null。\n\n'
        + '资源审议必须给出每个新增或扩责主体的placement、权限、生命周期、任务/线程、AS/heap、FD、字节、'
        + 'I/O/fsync/syscall及manager/调度/宿主时延；原120/300/1800秒及访问/TasksMax/AS4条件继续约束。'
        + '本轮provider、B_reserve、witness schema和全部Δ不自动填值。\n\n'
        + '若保持旧TCB责任而拒绝新增合同，则应依据该明确决定终止当前B1直接实施路线。'
        + '若选择标准工程修复，先形成精确源/部署范围、版本锁及独立验证申请；RootIPC/WAL adapter/observer接口'
        + '可能扩大原两文件范围，必须重新审议。创新实现仍受严格分离实例门约束，当前COVERED_BY_G。\n\n'
        + '完整F1/F4准入还需容量合同数值闭合及旧256/257矛盾处理、MR规则正式决定与当批重证、'
        + '资源/时间资格、已授权版本的静态/独立动态验收、独立运行许可。B1新合同的原则批准不会代替这些条件。\n\n'
        + '当前不创建新批次、T0、预算账、运行锁或服务；不调整守卫。'+ev('PROVIDER_ROUTE_DECISION.json')+' '+
        link(OUT/'B1_MINIMAL_CONTRACT_APPROVAL.md'))

    answers=read(E/'FINAL_TWENTY_ANSWERS.json')['answers']
    question_names=['ENOSPC反例','首先缺保障的具体写入','可信物理provider','数据/metadata保证',
        '主日志耗尽close空间','最小字节总界','独立观察主体','Root死亡后的责任','Receiver自身退出',
        'exit/code/group分别证据','ENOSPC/EIO/Root死亡保证','新增TCB必要性','资源与信任成本',
        '最强G覆盖','严格分离实例','实施阻断解除','有限合同审批','批准/拒绝/保留','路线终止','F1/F4独立准入']
    report('FINAL_DECISION.md','存储与退出见证最终决策',
        '**唯一路线B：B1_REQUIRES_NEW_TCB_CONTRACT。当前B1_BLOCKED_BY_CLOSE_RESERVE。** '
        + '所授权的只读审查、最小需求/故障模型、强G比较和有限合同准备完成；当前合格物理provider为0，'
        + 'B_reserve/B_B1-close及独立Receiver退出留存provider均为null。'+ev('PROVIDER_ROUTE_DECISION.json')+'\n\n'
        + 'ENOSPC反例保持为静态source-bound轨迹：main/cursor已完成时，M.abort首先为STOP_REQUEST创建新的'
        + 'private `.publish.<pid>.<32hex>`。零可用inode的具体模型使该open返回ENOSPC；'
        + '后续Root停止尝试与必要证据留存分别裁决。本轮原生故障执行0。\n\n'
        + '现有父协调者、Receiver、systemd与host分别具备waitpid、pidfd、单位状态或WSL客户端观察能力。'
        + '独立于死亡主体的观察能力已找到；覆盖物理压力且在GC/重启前完成持久保存的资格仍缺。'
        + '父waitpid丢失后的精确状态继续UNKNOWN，payload组空只覆盖对应子树，原native reader的waitpid条件保持。\n\n'
        + 'E域保留59次核心生产尝试/23稳定路径/47暂存创建粗界；健康Receiver串行9稳定路径的编码式新增为7419+2ΣV。'
        + 'T/E/V、见证/索引及实际FS分配参数未实例化，编码式无法直接授予物理保留。'
        + '完整冻结域212次与normal分支各按其原适用域处理；266752预付累计写量及其中122112 journal没有重复计量。\n\n'
        + '路线B新增的是物理保留/排他与独立退出留存两项TCB责任，复用现有组件的工程选项可审议，新增资源成本待量化。'
        + '标准有界WAL、保护物理区与外部observer/receipt的强G可在同条件下匹配候选，全部COVERED_BY_G，'
        + '严格分离实例0，候选机制代码0。\n'+
        table(['序号','验收问题','状态','答复'],[(a['number'],question_names[a['number']-1],a['status'],a['answer']) for a in answers])+
        '本轮交付12份报告、18项证据映射、7候选provider、8类退出对象、6类observer、7类故障场景、'
        + '3项候选分离审查、25条合同与20项答复。四类批准保持缺席，原256/257及MR14条绑定不变。'
        + '新增合同和用户决定均为inactive草案。\n\n'
        + '10750份旧文件（9867历史+883此前交付）、64运行源/输入和4导航旧字节后缀纳入逐件交付核验。'
        + '源码/机制/补丁/服务/权限改动0，WSL/动态/故障注入/F1/F4执行0，新批次/T0/预算账0。'
        + '主机研究证据ZIP只承担行政研究交付，独立于runtime native/admin seal。'+ev('DELIVERY_CHECK.json')+'\n\n'
        + '交付后停止相同冻结证据的重复审查，等待实际provider、独立收据/留存、定量profile或明确用户信任范围的新输入。'
        +link(OUT/'NEXT_ACTION.md')+' '+link(OUT/'EVIDENCE_INDEX.md'))

    names=['B1_STORAGE_COUNTEREXAMPLE_REVIEW.md','B1_PHYSICAL_PROVIDER_INVENTORY.md',
        'B1_PHYSICAL_RESERVE_REQUIREMENTS.md','B1_MINIMUM_WIRE_AND_METADATA_BOUND.md','B1_INDEPENDENT_EXIT_WITNESS.md',
        'B1_FAILURE_DOMAIN_ANALYSIS.md','B1_STORAGE_AND_TCB_OPTIONS.md','B1_BASELINE_G_AND_SEPARATION.md',
        'B1_PROVIDER_DECISION.md','B1_MINIMAL_CONTRACT_APPROVAL.md','NEXT_ACTION.md','FINAL_DECISION.md']
    artifacts=['INITIAL_CHECK.json','FROZEN_SOURCE_LOCK.json','PREVIOUS_ARCHIVE_RECHECK.json','PRIOR_INPUT_COPY_LOCK.json',
        'CURRENT_SOURCE_EXCERPTS.json','DEPLOYMENT_AND_HISTORY_FACTS.json','B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION.json',
        'PHYSICAL_PROVIDER_INVENTORY.json','EVIDENCE_REQUIREMENTS_18.json','MINIMUM_WIRE_AND_METADATA_ALGEBRA.json',
        'INDEPENDENT_EXIT_WITNESS_MATRIX.json','OBSERVER_CAPABILITIES.json','FAILURE_DOMAIN_MATRIX.json',
        'STORAGE_AND_TCB_OPTIONS.json','RESOURCE_IMPACT_MODEL.json','BASELINE_G_AND_SEPARATION.json',
        'PROVIDER_ROUTE_DECISION.json','CONTRACT_BINDING.json','PRIMARY_REFERENCE_REGISTER.json','FINAL_TWENTY_ANSWERS.json',
        'DELIVERY_CHECK.json']
    report('EVIDENCE_INDEX.md','研究证据索引',
        '当前唯一路线B：B1_REQUIRES_NEW_TCB_CONTRACT；B1_BLOCKED_BY_CLOSE_RESERVE。\n\n'+
        '\n'.join('- '+link(OUT/name) for name in names)+'\n\n机器证据与合同\n\n'+
        '\n'.join('- '+ev(name) for name in artifacts)+'\n\n'+
        link(OUT/'proposals/B1_STORAGE_WITNESS_CONTRACT_DRAFT.json')+' · '+
        link(OUT/'proposals/FOUR_PERMISSION_DECISIONS_DRAFT.json')+' · '+link(E/'PRIMARY_REFERENCE_NOTES.md'))
    save('REPORT_LIST.json',{'required_reports':names,'index':'EVIDENCE_INDEX.md','count':12})
    print(json.dumps({'reports':12,'index':1,'answers':20,'route':'B','runtime_runs':0}))


if __name__=='__main__':
    main()
