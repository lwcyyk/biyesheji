"""Generate the requested qualification reports from source-bound data."""
from pathlib import Path
import json
from INITIALIZE_REVIEW import ROOT,PREVIOUS,OUT,E,RUNTIME,read,save

PASSPORT=('DCL-R6-TCB-Qualification；TCBQ/review-1；2026-11-16，Asia/Shanghai。'
    'ANALYZED＋READ_ONLY_HOST_OBSERVED。新增证据来自8条完整只读采集命令、注册KEY_READ和宿主卷API，'
    '另保存1次引导查询观察。本轮Linux exec/发行版启动/DCL业务/故障注入/F1/F4执行均为0。')
FOOT=('RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；'
    'MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；PASS_BOUNDED=[]；'
    'FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；'
    'PASS_FORMAL_ONLY=[]；STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。')

def link(path,label=None):
    p=Path(path);return '['+(label or p.name)+']('+p.as_posix()+')'
def ev(name):return link(E/name)
def src(name,line):return '['+name+':'+str(line)+']('+(RUNTIME/'src'/name).as_posix()+':'+str(line)+')'
def cell(v):
    if v is None:return 'null'
    if isinstance(v,(dict,list)):v=json.dumps(v,ensure_ascii=False,separators=(',',':'))
    return str(v).replace('|','\\|').replace('\n',' ')
def table(headers,rows):
    return '|'+ '|'.join(headers)+'|\n|'+'|'.join('---' for _ in headers)+'|\n'+''.join(
        '|'+ '|'.join(cell(v) for v in row)+'|\n' for row in rows)
def report(name,title,parts):
    (OUT/name).write_text('# '+title+'\n\n## Material Passport\n\n'+PASSPORT+'\n\n'+
        '\n\n'.join(parts)+'\n\n'+FOOT+'\n',encoding='utf-8')

def main():
    native=read(E/'NEW_PLATFORM_FACTS.json');raw=read(E/'READ_ONLY_PLATFORM_RESULTS.json')
    providers=read(E/'PROVIDER_QUALIFICATION.json');stop=read(E/'STOP_FIRST_INODE_CONDITIONS.json')
    witness=read(E/'WITNESS_QUALIFICATION.json');resources=read(E/'RESOURCE_AND_CAPACITY_DELTA.json')
    formal=read(OUT/'proposals/FORMAL_ONLY_CONTRACT_DRAFT.json');counts=read(E/'FORMAL_STATIC_SCOPE_AND_COUNTS.json')
    contract=read(OUT/'proposals/B1_TCB_CONTRACT_DRAFT.json');binding=read(E/'CONTRACT_BINDINGS.json')
    probe=read(E/'CONTROLLED_NATIVE_PROBE_SPEC.json');request=read(E/'NEXT_READ_ONLY_QUERY_REQUEST.json')
    decision=read(E/'FINAL_MACHINE_DECISION.json')
    report('NEW_NATIVE_EVIDENCE.md','新增平台证据与严格只读边界',[
        '**新增真实宿主平台证据已取得；新增provider资格证据为NO_NEW_PROVIDER_EVIDENCE。** '
        '本报告文件名沿用交付要求，实际观察层级明确为Windows宿主，Linux boot_id=null。'+ev('NEW_PLATFORM_FACTS.json'),
        '当前身份为小豆子\\a1887，SID以原始采集记录为准，IsElevated=false。Windows启动时间由CIM取得。'
        '引导查询发现无运行WSL发行版，完整采集再次确认Ubuntu-24.04为Stopped。'
        '本轮避免执行会自动启动它的WSL --exec；也未挂载VHDX或进行空间/创建inode探测。',
        table(['ID','目标 / 退出码','时间与原始输出'],[(r['id'],r['target']+'；exit='+str(r['exit_code']),
            r['start_utc']+' → '+r['end_utc']+'；'+link(r['stdout_raw'],'stdout')+' / '+link(r['stderr_raw'],'stderr')) for r in raw['records']]),
        '每条完整采集记录包含准确argv、Windows身份、Linux boot_id=null、起止UTC、退出码、原始字节、长度及SHA-256。'
        'PowerShell只读CIM和原生WSL元数据接口均有原输出；宿主API/注册查询以调用身份、目标、观察时间和返回结构另行保存。'
        '引导查询只有工具观察与前置UTC，缺独立原始流及结束UTC，因此单独降级保存，不补造时间。'+
        ev('READ_ONLY_PLATFORM_RESULTS.json')+' '+ev('BOOTSTRAP_PLATFORM_OBSERVATION.json'),
        table(['新增事实','原始依据','资格边界'],[
            ('Ubuntu-24.04注册为WSL2；当前Stopped','H03/H04、HKCU Lxss KEY_READ','Linux当前boot/挂载/systemd未观测'),
            ('VHDX实际路径D:\\WSL\\Ubuntu-24.04\\ext4.vhdx，文件长度82377179136','注册BasePath/VhdFileName＋只读stat','名称ext4.vhdx与长度均未证明guest FS类型或未来物理容量'),
            ('VHD文件sparse属性false；宿主NTFS支持sparse接口','宿主文件属性与卷API','未实例化VHD内部稀疏/动态增长/COW与可回收条件'),
            ('host_control与VHD共用D:；disk0 partition2','宿主目标路径＋H07 CIM关联','当前没有取得独立物理故障域'),
            ('D: NTFS分配单位4096；支持配额接口','GetVolumeInformationW/GetDiskFreeSpaceW','guest分配单位/配额及保留floor仍null'),
            ('配额查询exit1，错误5拒绝访问','H_QUOTA_D原始输出','配额启用/项目排他/保留状态未知；未提升权限')]),
        'WSL --version报告2.7.14.0及已安装内核6.18.33.2-2；它们属于软件接口版本，当前Linux运行时身份仍缺席。'
        '可用clusters为一次容量快照，既有消费者仍可能使用它，保护floor尚未取得。'+
        ev('HOST_WSL_REGISTRATION.json')+' '+ev('HOST_TARGET_PATHS.json')+' '+ev('HOST_FILESYSTEM_METADATA.json'),
        '采集器在所有证据写入后，最终控制台打印遇到GBK编码错误；原始输出未受影响。'
        '已从原始字节校正展示解码，重执行平台命令0。'+ev('PLATFORM_COLLECTION_NOTES.json')])

    report('TCB_PROVIDER_QUALIFICATION.md','TCB提供者资格裁决',[
        '**TCB_PROVIDER_NOT_IDENTIFIED。** 既有7类存储候选和6类观察主体直接复用；本轮仅引入宿主实测信息，'
        '未再次枚举36类生产者或204调用点。'+ev('PROVIDER_QUALIFICATION.json'),
        table(['方案','既有能力','待证明责任','当前资格'],[(p['id']+' '+p['actor'],p['capability'],p['missing'],p['status']) for p in providers['plans']]),
        '当前真实组件包括注册发行版及VHDX、NTFS宿主卷、冻结RootIPC/BC、systemd接口调用者和host entry。'
        '能够承诺必要关闭data/inode/metadata底线的实际provider尚未选定；独立Receiver退出持久保留provider也为null。'
        '组件存在、接口支持、配额最大值与物理最小供给各有独立证明责任。',
        '本轮主裁决沿用路线B合同责任，B1_BLOCKED_BY_CLOSE_RESERVE保持。当前缺少实际provider证书和可执行隔离实验条件，'
        '因此尚未取得TCB_PROVIDER_CANDIDATE_ONLY或TCB_CONTRACT_READY_FOR_APPROVAL。有限原则稿可审议，生效条件仍未满足。',
        '同一冻结源码的重复审查到此停止。最少新输入为：受控启动后Linux只读元数据、真实保留/排他提供者凭据、'
        '身份绑定退出收据的留存责任，以及新增TCB资源与权限选择。'+ev('NEXT_READ_ONLY_QUERY_REQUEST.json')])

    report('PHYSICAL_RESERVE_CAPABILITY.md','物理保留能力与首次inode安全条件',[
        '**当前首次STOP_REQUEST新inode的可用性仍为BLOCKED。** 本轮沿用既有反例，只审查提供者必须满足的条件。'
        'RootIPC在105–106行仍为`.publish.<pid>.<32hex>`创建新inode；现有旧文件长度或空锁无法直接供它使用。'+
        src('root_ipc.py',105)+' '+ev('STOP_FIRST_INODE_CONDITIONS.json'),
        table(['候选','消除首次inode反例的精确条件','原子/持久语义与失效条件'],[
            (s['id']+' '+s['candidate'],s['first_inode_condition'],s['atomicity']+'；'+s['risks']) for s in stop['candidates']]),
        'S1必须在故障前准备、同步且保护真实对象；若改用固定槽，需要证明崩溃提交、旧/新generation、覆盖与重放安全。'
        '当前随机tmp发布器与native原件格式的兼容仍需独立审议。S2在允许普通消费者耗尽空间时，'
        '仍应给该发布者保有可分配inode、目录/journal及数据底线；对于它真正已无可分配inode的状态，新建操作继续可能失败。'
        'S3的备用存储可保存其承担的真实事实，但共享STOP的执行语义与原native输入要求仍需分别满足。',
        table(['候选 / 输入','允许的有条件保证','当前关闭与封存裁决'],[
            (c['candidate']+' / '+c['input'],c['allowed_guarantee'],c['durable_close']+'；'+c['native_seal']+'；'+c['admin_archive'])
            for c in stop['input_matrix']]),
        '每个输入的机器行还分别记录新工作拒绝、实际停止与退出确认。Root失效时依赖存活的被授权观察/停止主体；'
        'EIO、provider失效或缺失原始退出状态时，受影响事实保留UNKNOWN。实际回收成功也需独立原件。',
        '沿用18项最小事实及E域59生产尝试/23稳定路径/47暂存创建条件粗界。'
        '编码core并集≤67983+144T+14B+16E+16ΣV，健康串行9路径≤7419+2ΣV；两者适用域分别保持。'
        'B_reserve=B_mandatory+B_staging+B_metadata+B_witness，物理单位与原件/索引/witness按互斥归属计量。'
        '锁inode、目录项、rename、journal/COW、旧新重叠和provider内部成本仍需证明。'+
        link(PREVIOUS/'B1_MINIMUM_WIRE_AND_METADATA_BOUND.md'),
        'host4096分配单位只描述D: NTFS；guest allocation unit与inode/metadata仍为null。'
        '266752是累计预付写量，其中122112 journal与512行已经包含；它未变成可用关闭保留。'
        '完整冻结域212尝试与正常handoff载体继续按原作用域处理，未据E域缩减其他失败责任。'])

    report('INDEPENDENT_EXIT_WITNESS_CAPABILITY.md','独立退出见证能力与留存资格',[
        '**观察能力可条件复用，持久见证provider尚未资格化。** 当前Linux未启动，系统单位和Receiver的实际运行属性本轮未读取。'+
        ev('WITNESS_QUALIFICATION.json'),
        table(['必需事实','观察提供者 / 原始接口','输入与绑定','保存与缺失边界'],[
            (r['fact'],r['observation_provider']+'；'+r['raw_interface'],r['input_and_binding'],
             'persistent_provider=null；'+r['GC_restart_loss']+'；缺失='+r['on_missing']) for r in witness['facts']]),
        'Receiver身份在故障前应绑定boot/PID/starttime以及STOP unit的InvocationID/main identity。'
        '其实际退出由存活pidfd持有者或manager观察；精确Code/Status只能由有权取得该状态的真实来源提供。'
        '观察者与被观察进程失效分离，另需保证观察结果在GC、reset、重启或外层故障前提交到受保护存储。',
        '当前coordinator的真实waitpid只覆盖其Launcher子进程；Receiver属于STOP服务。'
        'payload cgroup清空只覆盖相应子树，Root/coordinator与Receiver在该slice之外。'
        '原terminal reader仍要求其原waitpid文件和身份一致，外部pidfd或单位终态无法自动替代这一原件。'+
        src('guard.py',1225)+' '+src('terminal_evidence.py',129),
        'Windows host可等待WSL客户端；当前host_control与VHD同D:分区，既无精确Receiver waitpid来源，也无独立容量保证。'
        '发行版Stopped是当前宿主管理状态，保持与历史Receiver具体退出状态的区别。'
        'host端后层归档可以引用已保留事实；丢失的亲子状态无法在事后补造。',
        '最终TCB需指名一个可存活、获调度且有权限的观察/保留路径直到提交完成。'
        '若这个信任前提失效，进程退出、精确状态、组空、记录持久化、native和admin分别保留UNKNOWN。'
        '当前不增加观察者链、daemon或权限。'])

    report('TCB_RESOURCE_AND_TRUST_DELTA.md','资源、容量与信任增量',[
        '**新增机制实际成本尚未实例化；外部TCB成本不按零计。** '+ev('RESOURCE_AND_CAPACITY_DELTA.json'),
        table(['原资源合同','原值'],list(resources['inherited_caps'].items())),
        '本轮实际工作为8条完整只读命令，另有1次引导查询、注册读取和宿主卷API。'
        '8条命令记录墙钟合计'+format(native['query_elapsed_seconds_sum'],'.6f')+'秒、stdout/stderr原始字节合计'+
        str(native['query_raw_bytes'])+'；该计量未包含全部行政工作或全部API时长。CPU/内存/FD峰值未采集，保持null。',
        table(['待选TCB成本','当前值 / 责任'],[
            ('新权限、进程/服务数量及生命周期','null；可复用既有主体但扩责仍需审批'),
            ('CPU/内存/FD/IO/fsync/syscall/停止时延','null；需全流程和外部监督开销包络'),
            ('持久对象/inode/data/metadata/temp/witness/index','null；现有条件路径/编码式不足以实例化物理pool'),
            ('故障域','已证VHD与host_control共D:分区；新独立域证书null'),
            ('实际机制部署/新增服务','0 / 0；原资源合同与现有账保持')]),
        '新增主体位于payload slice内时，应把线程、helper及子进程计入TasksMax4；放在外部时需给出独立CPU/AS/任务/FD/I/O/时延包络。'
        '原AS4-PAYLOAD/1条件不自动覆盖外层provider或host。',
        '物理存储责任要求保护data/inode/metadata/暂存并排除普通写入侵占；退出责任要求观察者在目标死亡后仍存活并持久提交。'
        '这两项扩责可审议复用Root、systemd和host，当前尚未给出可生效的具体实现/部署。'
        '新增TCB所有null继续保留，未用猜测数字填充。'])

    report('B1_TCB_CONTRACT_APPROVAL.md','B1最小TCB合同审批文本',[
        '**原则稿可审议；provider资格及完整生效条件仍为BLOCKED。** 当前TCB_PROVIDER_NOT_IDENTIFIED。'
        '合同版本TCBQ/review-1，SHA-256 `'+binding['TCB']['sha256']+'`。'+link(OUT/'proposals/B1_TCB_CONTRACT_DRAFT.json'),
        table(['序号','合同字段','当前值 / 责任'],[(c['number'],c['field'],c['value']) for c in contract['clauses']]),
        '条件性责任分工优先考虑：Root/BC承担经过资格化的物理供给责任，systemd或真实协调者承担合法退出观察，'
        'host承担已明确来源事实的传输/留存。当前实际物理保障者和持久见证者均为null；原Root发布能力与NTFS卷存在未被升级为资格通过。',
        '六项决定逐项独立：TCB原则责任、具体provider资格、源码实现、系统部署、原生动态故障测试、完整资源链运行。'
        '原容量/MR/源码/完整链四类许可继续分别待批。另设FORMAL_ONLY_EXECUTION_AUTHORIZATION，专用于独立有限模型类别。'
        '这些决定均为user_decision=null，所有approved/user_approved/effective/runtime_enabled=false。'+
        link(OUT/'proposals/INDEPENDENT_APPROVALS_DRAFT.json'),
        '当前仅建议审议责任、故障模型、UNKNOWN边界和后续取证范围。provider/容量/profile/资源等null条款保持inactive；'
        '精确来源/版本/命令、角色权限、隔离环境、保留收据和明确用户决定全部具备后才可另审生效。',
        '旧MR14条保持原hash与PROPOSED_NOT_EFFECTIVE；主256/263/345148仍待批；行政256/native257守卫、'
        'T0/预算核心和完整原生资格要求保持。当前0源码变更、0部署、0故障注入。'])

    report('CONTROLLED_NATIVE_PROBE_REQUEST.md','一次受控原生资格验证的条件准备',[
        '**PREPARED_CONDITIONAL_NOT_SUBMITTED。** 本轮只形成申请准备。TCB合同尚未明确批准，provider未选定，'
        '隔离容量/时限/外部reaper和证据保留仍为null，因此尚无可执行原生故障实验。'+ev('CONTROLLED_NATIVE_PROBE_SPEC.json'),
        table(['后续场景','必须取得的真实证据'],[
            ('正常与main额度耗尽','真实最后raw/cursor、固定异常吸收及普通新工作拒绝'),
            ('STOP_REQUEST首次发布','新/预留对象的身份、data/inode/目录barrier和durability原件'),
            ('零inode、data/metadata ENOSPC','仅在可销毁隔离后端施加有界压力，记录provider保护是否有效'),
            ('受控EIO与Root死亡','停止执行、退出确认、持久结果和UNKNOWN各轴独立'),
            ('Receiver实际退出','外部身份绑定观察、精确可取得状态及受保护收据'),
            ('native/admin与清理','分轴裁决，不由部分文件或子进程返回推定完成')]),
        '任何故障实验都需新批准的可销毁环境、严格资源/磁盘/inode峰值、最大时长及外部停止/回收能力。'
        '真实用户数据、无关单位和当前旧batch14账均排除。当前故障命令、harness/oracle机制代码、新服务与实验实例创建均为0。',
        '前提顺序为：TCB原则与真实provider/定量合同批准→确切源码/部署授权和版本锁→独立资源/清理准备→'
        '专项原生故障测试授权。达到这些前提后才可提交可执行的一次申请；其结果也分别用于provider资格与B1准入，不自动授予完整链。',
        '下一项更小的可审议动作是TCBQ-READ-1：若发行版仍Stopped，明确授权受控启动Ubuntu-24.04后，只读取实际Linux能力。'
        '建议Linux查询总墙钟≤60秒、最多10条，每条≤5秒；这些是待批政策上限。'+ev('NEXT_READ_ONLY_QUERY_REQUEST.json'),
        table(['只读命令提案','目标'],[(q,'已有目标元数据；不调用DCL入口') for q in request['queries_after_approved_start']]),
        '该动作只补充mount/statfs/quota/inode/manager可观察性，无法单独证明任意未来ENOSPC/EIO下的成功。'
        '当前host配额查询权限不足可由操作者提供受信只读导出或另行授权相应查询；本轮无自动提权。'])

    report('FORMAL_ONLY_VERIFICATION_PROPOSAL.md','F1/F4独立形式化验证可行性提案',[
        '**有条件可另立FORMAL_ONLY_BOUNDED_CHECK；当前UNRUN_PERMISSION。** 本轮只读源码/AST和代数分析，模型导入、夹具生成、求解、参考枚举及重放均为0。'
        '提案SHA-256 `'+binding['formal_only']['sha256']+'`。'+link(OUT/'proposals/FORMAL_ONLY_CONTRACT_DRAFT.json'),
        'F1的f1_model/f1_check检查有限应用状态、静态每Cfg提交oracle及独立ghost/历史监视器；F4的DP与参考解释器针对有限数据、策略和累计费用。'
        '这些核心计算未查询真实C09/MR。其原生网络、内核停进程、PBFT实现、秘密流、物理存储与故障精化前提仍为ABSTRACTION_GAP。',
        '原run_batch在模型语义import之前调用require_formal_admission；guard513–544要求原FORMAL ticket、完整C00–C12/范围/账、真实C09、MR和startup门。'
        '当前入口保持原样。独立类别必须使用经单独批准的新命名空间、资源资格、结果载体和适配器；本轮未绕过或调用原入口。'+
        src('run_batch.py',4)+' '+src('guard.py',513),
        '直接复用还存在依赖耦合：f1_check导入guard.LimitReached；compare导入guard.ROOT/write/digest；guard含Unix模块及严格batch14路径身份。'
        '复制到另一个目录无法自行满足N.load的固定路径。未来可审最小import/I/O/计量适配，保持原关系、监视器、DP、参考及夹具函数体字节绑定。'
        '新适配器及其一致性审查hash当前null，原64源/输入保持原字节。'+ev('FORMAL_SOURCE_DEPENDENCIES.json'),
        table(['冻结任务范围','静态计数 / 适用条件'],[
            ('F1','15 jobs：6 baseline＋9 mutant；soft pop≤144000，replay另≤144000，认证谓词表72行'),
            ('F4','13夹具＋G64=77输入；h0/1/2，m0…20，baseline DP调用≤9702，参考solve231'),
            ('F4变异','10对，DP调用≤630，参考solve≤30；短路只减少该上界'),
            ('直接策略表','动作4/观察标签4，h0/1/2分别最多1/4/1024策略；参考保证只适用这三个h'),
            ('输入验证预付','≤10593次入口×每输入≤6state，条件预付≤63558访问；其他访问仍另计'),
            ('完整可行性','全scope能否在1百万访问、既定内存与1800秒完成尚未证明')]),
        '上述范围绑定当前编码任务表。旧纸面规格中的坏身份25/125组合等域未由这15个job自动穷举；'
        '72行KEY表也只检查认证谓词。后续只能对实际声明并完成的编码范围授予有限结果。',
        '可单独申请的小范围为COST1 baseline与stagewise_max变异。对最多6state、2初始项、每动作/状态≤2segment，3个非STOP动作、4观察及h≤2：'
        'DP win调用按h的粗界为1、13、157；参考树访问粗界为2、6、14。连同6-state验证预付及策略重放，baseline上界23242，'
        '变异对上界18811，总访问条件粗界42053。该计算未执行求解，也未证明实际heap/I/O/墙钟；结果仍需真正独立参考。'+
        ev('FORMAL_STATIC_SCOPE_AND_COUNTS.json'),
        table(['拟独立资源政策','生效前提'],[(key,value) for key,value in formal['hard_limits_proposed'].items()]),
        '上述数字为新类别待批上限；实际provider/监督器资格尚缺。单进程AS1GiB、worker树memory1GiB、tasks4和CPU速率≤1核需在首条模型指令前由合格内核机制施加。'
        'cpu.max的速率约束另有CPU总时长及终止延迟证明责任，CPU_total_seconds仍null；RLIMIT_AS也不能替代进程树总量。'
        '宿主/监督者必须有自己的成本和期限。旧失败监督器不会因新类别名称自动获得资格。',
        'baseline、mutant、参考、输入验证、重放和失败共同消耗一个新类别的单调预算，重启/重跑不自动重置。'
        '这里的新账只是未来专项授权提案，当前未创建；它无法修改或返还旧batch账。硬内存/CPU/任务/墙钟界、超限停止/回收和输出证据需独立验收。',
        '授予范围仅为完整指定有限job/输入的FORMAL_ONLY结果。F1监视器独立于转换守卫，但重放使用同一关系；'
        'F4 DP与direct policy/trace解释器逻辑分离，生成数据和harness来源仍共享。h>2、原生行为、真实故障、部署安全或架构原创性均需另证。'
        '达到资源/seq域界须记INCONCLUSIVE_LIMIT/INCONCLUSIVE_DOMAIN；变异未命中记覆盖缺口。',
        '新结果只进入FORMAL_ONLY_RESULTS / PASS_FORMAL_ONLY，当前为空。原RESOURCE_GATE_PASS=NOT_OBTAINED、F1/F4=UNRUN_RESOURCE_GATE及PASS_BOUNDED=[]继续。'
        '新类别资源门和执行授权需明确批准，当前FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；缺失可执行隔离条件时也继续UNRUN。'])

    answers=read(E/'FINAL_SIXTEEN_ANSWERS.json')['answers']
    labels=['新增真实平台证据','FS物理保留能力','首次inode保证','现有主体复用','物理空间责任者','持久退出责任者',
        '故障域独立性','额外权限/进程','实际资源成本','B_reserve数值','剩余null','严格分离','缺失审批','B1阻断','独立F1/F4路线','下一具体动作']
    report('FINAL_DECISION.md','TCB资格与独立验证最终裁决',[
        '**TCB_PROVIDER_NOT_IDENTIFIED；B1_BLOCKED_BY_CLOSE_RESERVE。** 本轮新增真实宿主元数据，provider资格证据保持NO_NEW_PROVIDER_EVIDENCE，'
        '合格物理provider为0，B_reserve/B_B1-close和Receiver独立退出留存provider继续null。'+ev('FINAL_MACHINE_DECISION.json'),
        '新事实：Ubuntu-24.04为Stopped；VHDX与host_control共D: NTFS、disk0 partition2。D:分配单位4096，支持配额接口；'
        '配额状态读取被拒绝。Linux目标FS、inode、quota、预分配与manager当前事实未取得。当前宿主路径未提供独立物理域或受保护关闭底线。',
        '因此原首次STOP_REQUEST新inode反例仍未排除。复用现有Root/manager/host的能力只形成18条待批责任合同，'
        '原生故障实验保持条件准备、尚未提交可执行申请；下一最小取证动作为TCBQ-READ-1受控启动后的只读查询，需明确改变运行状态的授权。',
        '独立形式化路线可另审FORMAL_ONLY_BOUNDED_CHECK。原入口完整资源门保持，核心模型仅按冻结抽象检查；'
        '新的import/I/O/计量适配、资源监督及输出保留尚未资格化。当前形式化执行0，独立类别许可及资源门也均未取得。',
        table(['序号','验收问题','状态','答复'],[(a['number'],labels[a['number']-1],a['status'],a['answer']) for a in answers]),
        '本轮9份必需报告、16项答复、18条TCB合同、6项见证事实、3候选×6输入条件、独立原生准备和形式化提案完成。'
        '继承COVERED_BY_G与严格分离实例0；候选机制实现0。只读宿主命令不计作DCL动态实验，全部原始记录及权限失败保持。',
        '用户指定10750份旧文件加上上一轮148份交付，共10898份旧文件（9867历史＋1031历次交付）及64冻结源/输入纳入最终逐件摘要核验；'
        '4导航原字节后缀保留。新发行版启动、Linux exec、DCL业务、故障注入、F1/F4、新T0/预算/源码/服务/配置修改均为0。'+ev('DELIVERY_CHECK.json'),
        '同冻结材料重复provider审查到此停止。重开需要真实Linux/provider/见证新证据或明确用户信任与执行决定；'
        '完整容量、原256/257与MR/原生资源链资格继续由独立门负责。'])
    report('NEXT_ACTION.md','下一步取证与审批分界',[
        '**当前停止provider重复审查；B1与两种执行类别均保持未准入。**',
        '第一项可具体审议的动作是TCBQ-READ-1：受控启动Ubuntu-24.04后只读取得Linux挂载/FS/inode/配额能力和现存单位属性。'
        '本轮没有执行这个状态变更。读取到环境参数后，仍须实际provider保护与独立退出留存凭据，才能审议物理合同生效。'+ev('NEXT_READ_ONLY_QUERY_REQUEST.json'),
        '原生故障申请仅为条件准备，依赖定量TCB合同、具体provider、隔离空间/资源、确切版本和单独部署/故障测试授权。'
        '若用户选择维持旧TCB职责上限，应依明确决定终止当前B1直接实施路线。'+link(OUT/'CONTROLLED_NATIVE_PROBE_REQUEST.md'),
        'FORMAL_ONLY可独立审议新类别、适配/监督资格及执行许可；其有限结果无法填入原完整资源门PASS。'
        '当前先审提案，无求解、无新账、无自动启动。'+link(OUT/'FORMAL_ONLY_VERIFICATION_PROPOSAL.md')])
    names=['NEW_NATIVE_EVIDENCE.md','TCB_PROVIDER_QUALIFICATION.md','PHYSICAL_RESERVE_CAPABILITY.md',
        'INDEPENDENT_EXIT_WITNESS_CAPABILITY.md','TCB_RESOURCE_AND_TRUST_DELTA.md','B1_TCB_CONTRACT_APPROVAL.md',
        'CONTROLLED_NATIVE_PROBE_REQUEST.md','FORMAL_ONLY_VERIFICATION_PROPOSAL.md','FINAL_DECISION.md']
    artifacts=['INITIAL_CHECK.json','FROZEN_SOURCE_LOCK.json','PREVIOUS_ARCHIVE_RECHECK.json','PRIOR_INPUT_COPY_LOCK.json',
        'BOOTSTRAP_PLATFORM_OBSERVATION.json','READ_ONLY_PLATFORM_RESULTS.json','HOST_WSL_REGISTRATION.json',
        'HOST_TARGET_PATHS.json','HOST_FILESYSTEM_METADATA.json','NEW_PLATFORM_FACTS.json','PROVIDER_QUALIFICATION.json',
        'STOP_FIRST_INODE_CONDITIONS.json','WITNESS_QUALIFICATION.json','RESOURCE_AND_CAPACITY_DELTA.json',
        'FORMAL_SOURCE_DEPENDENCIES.json','FORMAL_STATIC_SCOPE_AND_COUNTS.json','NEXT_READ_ONLY_QUERY_REQUEST.json',
        'CONTROLLED_NATIVE_PROBE_SPEC.json','CONTRACT_BINDINGS.json','FINAL_SIXTEEN_ANSWERS.json','FINAL_MACHINE_DECISION.json','DELIVERY_CHECK.json']
    report('EVIDENCE_INDEX.md','TCB资格研究证据索引',[
        '本轮TCB_PROVIDER_NOT_IDENTIFIED；新增宿主证据已归档，新增provider资格NO_NEW_PROVIDER_EVIDENCE。',
        '\n'.join('- '+link(OUT/name) for name in names+['NEXT_ACTION.md']),
        '\n'.join('- '+ev(name) for name in artifacts),
        '\n'.join('- '+link(OUT/'proposals'/name) for name in ('B1_TCB_CONTRACT_DRAFT.json','FORMAL_ONLY_CONTRACT_DRAFT.json','INDEPENDENT_APPROVALS_DRAFT.json'))])
    save('REPORT_LIST.json',{'required_reports':names,'supplementary':['NEXT_ACTION.md','EVIDENCE_INDEX.md'],'count':9,'answers':16})
    print(json.dumps({'reports':9,'navigation_reports':2,'answers':16,'qualification':'TCB_PROVIDER_NOT_IDENTIFIED','model_runs':0}))

if __name__=='__main__':main()
