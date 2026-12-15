"""Write the requested static admission/approval artifacts; no model evaluation."""
from pathlib import Path
import json
from INITIALIZE_ADMISSION import ROOT,PREVIOUS,OUT,E,RUNTIME,read,save

def link(p,label=None):
    p=Path(p);return '['+(label or p.name)+']('+p.as_posix()+')'
def ev(n):return link(E/n)
def src(name,line):return '['+name+':'+str(line)+']('+(RUNTIME/'src'/name).as_posix()+':'+str(line)+')'
def cell(v):
    if v is None:return 'null'
    if isinstance(v,(dict,list)):v=json.dumps(v,ensure_ascii=False,separators=(',',':'))
    return str(v).replace('|','\\|').replace('\n',' ')
def table(headers,rows):return '|'+ '|'.join(headers)+'|\n|'+'|'.join('---' for _ in headers)+'|\n'+''.join('|'+ '|'.join(cell(v) for v in r)+'|\n' for r in rows)
PASSPORT=('DCL-R6-FormalOnly-Admission；FO-Admission/review-1；2026-11-16，Asia/Shanghai。'
    'ANALYZED：冻结源码/AST、现有输入文件发现、条件计量/字节式及政策批准记录。本轮模型/夹具导入与调用、'
    'F1/F4、WSL、平台查询、基础设施实现均为0。')
FOOT=('FO-P1=USER_APPROVED_SCOPE_ONLY；FO-P2=BLOCKED_NOT_EFFECTIVE；FO-P3=PREPARED_NOT_SUBMITTABLE。'
    'FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED；FORMAL_ONLY_STATUS=UNRUN_PERMISSION；PASS_FORMAL_ONLY=[]。'
    'RESOURCE_GATE_PASS=NOT_OBTAINED；F1/F4=UNRUN_RESOURCE_GATE；PASS_BOUNDED=[]；'
    'B1_BLOCKED_BY_CLOSE_RESERVE；B_reserve=null；B_B1-close=null；MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE；'
    'STRICT_SEPARATION_INSTANCES=0；IMPLEMENTATION_GATE=CLOSED。')
def report(name,title,parts):
    (OUT/name).write_text('# '+title+'\n\n## Material Passport\n\n'+PASSPORT+'\n\n'+
        '\n\n'.join(parts)+'\n\n'+FOOT+'\n',encoding='utf-8')

def main():
    binding=read(E/'APPROVAL_OBJECT_BINDINGS.json');source=read(E/'FORMAL_SOURCE_LOCK.json')
    f1=read(E/'F1_JOB_RECIPE_LOCK.json')['jobs'];f4=read(E/'F4_INPUT_RECIPE_LOCK.json')
    props=read(E/'F1_PROPERTY_SCOPE_MATRIX.json');ref=read(E/'F4_REFERENCE_AUDIT.json')
    resource=read(E/'RESOURCE_REQUIREMENT_MATRIX.json');supervisor=read(E/'SUPERVISOR_REUSE_AUDIT.json')
    capacity=read(E/'EVIDENCE_CAPACITY_REVIEW.json');journal=capacity['old_scalar_meter_journal']
    compat=read(E/'COMPATIBILITY_GAP_MATRIX.json');changes=read(E/'INFRASTRUCTURE_CHANGE_REQUEST.json')
    gates=read(E/'FO_GATE_DECISIONS.json')['gates']
    report('FORMAL_ONLY_POLICY_APPROVAL.md','FO-P1政策批准与有限结论边界',[
        '**FO-P1：USER_APPROVED_SCOPE_ONLY。** 本轮任务书明确：“本次批准的政策范围仅限冻结有限模型的独立验证。”'
        '据此将FORMAL_ONLY_BOUNDED_CHECK记录为用户已批准的政策类别，生效范围只包括分类与证明边界。'
        '资源合同、代码、平台批次和执行尚未批准。'+ev('AUTHORIZATION_BINDING.json'),
        '版本FO-Admission/policy-1，SHA-256 `'+binding['FO-P1']['sha256']+'`。'
        'approved/user_approved/effective=true仅对应政策，runtime_enabled=false。原READ1待批对象原字节保持，新记录没有覆盖历史。'+
        link(OUT/'proposals/FO_P1_POLICY_APPROVAL.json'),
        '未来PASS_FORMAL_ONLY须逐项绑定模型hash、真实输入bytes/hash、完整有限搜索范围、实际检查断言、参考解释器、'
        '已批准且资格化的资源合同，以及完整运行/退出/证据原件。当前PASS_FORMAL_ONLY=[]。',
        'F1只可授予实际编码的INV1–INV8子断言，F4只可授予指定h/m/输入域的六项比较性质。'
        '模型业务quota和执行资源visit具有不同计量含义；输入校验一致与有效博弈安全结论也分别标注。',
        table(['独立对象','当前决定','效果'],[
            ('FO-P1政策','用户批准','固定有限模型范围和原生隔离'),('FO-P2资源','未生效/BLOCKED','缺强制字段及真实enforcer资格'),
            ('FO-P3执行','草案不可提交','无真实argv、完整输入锁与执行许可')]),
        '政策通过不能推导原RESOURCE_GATE_PASS、C09成功、B1物理保留、MR原生关闭/跨实例生效、完整部署、无限状态安全或架构原创性。'])

    report('F1_FINITE_MODEL_SCOPE.md','F1真实有限模型、八类断言与输入',[
        '**模型范围PASS_STATIC；输入执行资格BLOCKED。** 当前6个baseline与9个mutant，共15个job配方。'
        '真实运行参数JSON尚未找到，materialized_input_sha256全部null。'+ev('F1_JOB_RECIPE_LOCK.json'),
        table(['job','参数范围','mutant / soft pop界','真实运行输入SHA'],[(r['id'],r['descriptor']['params'],
            r['descriptor']['mutant']+' / '+str(r['descriptor']['soft_pop_limit']),r['materialized_input_sha256']) for r in f1]),
        '状态为每Cfg phase/pending/child/log/biz/objects/ready/activation、Stop/Activate历史、ghost/closed/dedup/exposure、'
        '4个network/right槽及send facts等。初态empty或含一次UNKNOWN发放；配置最多3、任务2、attempt槽4，'
        '实际业务循环只启用a=t*2的首槽。seq最多12，超过设domain_overflow，不能据此授予全域安全。',
        'BFS采用deque，按canonical JSON sort_keys做精确去重，无另行语义压缩。每次pop前budget.visit；生成后继/deepcopy/hash工作另由CPU/内存/墙钟约束。'
        '队列穷尽且未触发domain_overflow才可能PASS_BOUNDED；soft pop耗尽给INCONCLUSIVE_LIMIT，域溢出给INCONCLUSIVE_DOMAIN。'+
        src('f1_check.py',55),
        table(['性质','实际编码断言','输入/枚举/预算与失败证据','限定范围'],[
            (r['id']+' '+r['name'],r['actual_assertion'],r['expected_enumeration']+'；'+r['meter']+'；'+r['failure_evidence'],r['boundary'])
            for r in props['rows']]),
        '各实际标签行号和checker函数hash见机器矩阵。INV1编码为activation/genesis唯一性，未实现独立acceptedHeads前缀关系；'
        '不能将这一名称扩成完整历史/网络PBFT证明。纸面25/125坏身份组合、第二原生依赖slot和真实provider均未自动被15jobs覆盖。'+
        ev('F1_PROPERTY_SCOPE_MATRIX.json'),
        'ghost监视器从历史/独立来源重建责任与费用，不调用转换守卫。反例保存parent/edge链；edge replay仍调用同一M.successors，'
        '其来源应如实登记。BFS最短只限该冻结参数/变异关系；尚未产生任何机器最短反例。'
        '当前PASS摘要不含完整状态/边图证书，完整absence独立复核载体或预算内复核方案仍待明确。'])

    report('F4_REFERENCE_AND_COST_SCOPE.md','F4累计费用与独立参考范围',[
        '**逻辑分离CONDITIONAL_PASS；实际DP/参考/重放执行0。** f4_dp未导入reference，f4_reference未导入DP；'
        'DP使用belief递归/memo，参考独立解释直接策略表和具体微步轨迹。共享的是冻结输入与行政计量。'+ev('F4_REFERENCE_AUDIT.json'),
        '冻结正模型仍用fee=微步费用之和、total=z+fee。只有stagewise_max指定变异使用max(z)+max(fee)，修正保持。'
        '以下是从常量得出的数学关系，未运行求解器：',
        table(['输入','原始定义与条件推导','校准目的'],[
            ('COST1','world0:10+0=10；world1:0+10=10；max cumulative10；直接c15；stagewise误算20','成本精确/完备性偏差，保守高估本身不自动构成不安全发放'),
            ('CE5_FULL','初始z5/mode0后费0，z0/mode1后费10；worst10，阈值5不足','删mode保留z5可能遗漏高后费分支'),
            ('G64','四费用各0/10、替代5/15、visible布尔；2^4×2×2=64','确定性全生成族，未穷举所有有限博弈')]),
        table(['固定夹具','review配方SHA（非运行输入SHA）','实际输入SHA'],[(r['id'],r['review_descriptor_sha256'],r['materialized_input_sha256']) for r in f4['inputs'][:13]]),
        '全部64个G64参数、生成函数hash和其余77项配方记录均可独立重算，source/recipe与实际实例hash分开。'+ev('F4_INPUT_RECIPE_LOCK.json'),
        'h仅为0/1/2，m0…20。参考策略表宽0/1/5，对应最多1/4/1024个策略；h>2无法直接沿用此完备性结论。'
        'DP压缩按完整sid取最大累计z，状态字段缺失的drop_mode/drop_permission保持为独立负例。',
        'Soundness需参考重放策略；Completeness对有效输入逐阈值与参考optimum比较；CostAccuracy检查真实微步与claimed值；'
        'Uniformity按动作/观察历史；Terminal要求Goal/Safe/PostInv/无开放义务；Compression按开/关/参考对比。'
        'EMPTY_POST_INVALID和PARTIAL_POST_INVALID只取得INPUT_VALIDATION_AGREEMENT，不能作为有效博弈安全通过。',
        table(['case','指定变异'],[(r['case_id'],r['mutant']) for r in f4['mutation_pairs']]),
        '参考返回首个发现失败世界/轨迹，mutant_case按h再m首次不一致；这些标签不表示全局最短协议反例。'
        'DP与REF不一致时先保留两边原件，不能默认任一实现正确。'])

    report('FORMAL_ONLY_RESOURCE_ADMISSION.md','FO-P2资源合同静态准入',[
        '**BLOCKED；FO-P2未批准生效，FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED。** '
        'READ1数值只是已冻结的待批政策；本轮未根据政策范围批准推导资源批准。'+link(OUT/'proposals/FO_P2_RESOURCE_CONTRACT_REVIEW.json'),
        table(['资源项目','冻结提案值','必要执行保障','当前资格'],[(r['item'],r['proposal_value'],r['required_enforcement'],r['status']) for r in resource['rows']]),
        '现有Linux原服务采用4GiB cgroup charged memory，与FO提案1GiB完整树不同；AS1GiB是单进程地址空间。'
        'TasksMax4不能独自给出CPU、FD或完整输出界。CPU worker1199/1200与1核速率不能自动覆盖parent/collector/host总成本。',
        '单进程FD64、输出64MiB和总窗口1800虽有提案数字，实际执行点、所有后继/辅助进程与收尾需先绑定。'
        '实际kill/reap时延、父/collector CPU/AS/FD、stdout/stderr明确限额、single record profile和aggregate output provider仍为null。',
        '访问定义与预算扣费位置已源审，N+1须在语义工作前拒绝；损坏或模糊计数烧掉已扣前缀，关闭后不重置、不退款、不重发。'
        '未来资格、baseline、参考、变异、输入验证、缓存访问、重放及失败均共享同一总预算。'+ev('VISIT_ACCOUNTING_REVIEW.json'),
        '生成后继、JSON/hash、证据拷贝、锁/manager等待等不由visit数字自动计费成相同操作，应由独立CPU/内存/墙钟与I/O边界覆盖。'
        '本轮未创建计量器、资源组或账。'+ev('RESOURCE_REQUIREMENT_MATRIX.json')])

    report('FORMAL_ONLY_RESOURCE_SUPERVISOR.md','监督器复用能力与责任分配',[
        '**当前合格完整FO监督器0。** 成熟内核机制可参考，旧运行/代码资格不自动传递。'+ev('SUPERVISOR_REUSE_AUDIT.json'),
        table(['候选','已有能力','实际限制','状态'],[(r['candidate'],r['capability'],r['limitation'],r['status']) for r in supervisor['rows']]),
        'Windows v3/static03的require_strict_bound_adapter无条件抛出拒绝，main亦关闭；Job构造在该门之后。'
        '历史v1/v2内存校准失败，提交峰值与精确聚合RSS口径分开；墙钟/父失效/子树分支未因名字沿用而通过。'+ev('HISTORICAL_RESOURCE_LOCK.json'),
        'Linux guard kernel_admission绑定旧ticket/授权/T0/namespace与cgroup，Budget构造也要求原上下文；'
        'run_batch语义import前强制旧C09/MR/资源门。其能力可作参考，当前原入口保持关闭。'+src('guard.py',289)+' '+src('guard.py',697),
        table(['职责','未来必须具名的可信主体 / 原件'],[
            ('启动','独立launcher，预先限制并读回完整树，源/输入/资源锁一致后只启动一次'),
            ('访问记录与N+1阻断','可信预扣meter，所有语义/参考/验证/重放路径覆盖，损坏拒绝'),
            ('内存/任务/CPU/FD','成熟kernel限制在首语义指令前施加；parent/collector自身有包络'),
            ('超时与真实退出','独立parent/manager，身份绑定kill、waitpid/pidfd及完整树终态，存活/不可回收保留UNKNOWN'),
            ('禁止重启','同批唯一身份、单调关闭状态与消费记录，无自动重开'),
            ('原始输出','限额collector/IO，stdout和stderr均先计量后落盘，所有tmp路径覆盖'),
            ('独立复核','受限oracle按原始输入/哈希/完整范围/trace和资源原件重算，不信模型自报成功')]),
        '12项负向资源规格覆盖N+1、计数损坏、内存、子进程逃逸、FD、双流、写盘、模型崩溃、oracle错误、超时存活和关闭重启。'
        '任一强制违例撤销该次PASS资格；当前规格执行0。'+ev('RESOURCE_VIOLATION_SPEC.json')])

    report('FORMAL_ONLY_SOURCE_AND_INPUT_LOCK.md','源码、逐测试配方与输入执行锁',[
        '**源码锁已精确核验；实际输入执行锁BLOCKED。** '+ev('FORMAL_SOURCE_LOCK.json'),
        table(['实际文件','字节','SHA-256'],[(Path(r['path']).name,r['bytes'],r['sha256']) for r in source['files']]),
        'F1的15个params JSON与F4的77个game JSON，共92份实际运行输入未找到。搜索真实生成文件名、现有research/isolated历史树及READ1证据manifest，结果0。'
        'KEY72元组目前由源码隐式生成，未来仍需绑定其准确输入表示。'+ev('INPUT_FILE_DISCOVERY.json'),
        '每个测试都有真实source SHA、函数体SHA、参数范围和review descriptor SHA；后者是当前评审配方身份。'
        'materialized_input_sha256全部null，避免把新评审JSON的摘要当成旧运行输入摘要。'
        '当前未调用fixtures/generated/initial/successors/DP/REF，亦未生成运行输入。'+ev('F1_JOB_RECIPE_LOCK.json')+' '+ev('F4_INPUT_RECIPE_LOCK.json'),
        '语义源保持RuntimeAdapt-static-1/r1；当前执行锁中的adapter/launcher/meter/output/oracle hashes、真实argv、实例输入锁和资源生效凭据均缺。'
        '历史READ1运行时证据只作为其原boot的来源，当前没有通过新平台查询取得新执行身份。'+ev('EXECUTION_LOCK_DRAFT.json'),
        '下一步获准物化后应保留原配方所有字段和次序，实际编码schema/bytes逐件核对，再保存每个真实输入hash。'
        '不得缩小域、跳过变异或补充新业务假设后沿用原名称授予完整通过。'])

    report('FORMAL_ONLY_EVIDENCE_CONTRACT.md','有限证据保留、输出硬界与容量缺口',[
        '**FORMAL_ONLY_OUTPUT_BOUND_UNRESOLVED；FO-5为BLOCKED。** '+ev('EVIDENCE_CAPACITY_REVIEW.json'),
        table(['必须保留的证据','完整性/计量义务'],[
            ('执行许可、政策/资源批准','三对象独立决定，精确版本和user scope'),
            ('源/输入/运行时/argv','实际文件hash、参数域、Python及必要ABI身份、真实启动命令'),
            ('性质/访问/状态/时间/峰值','区分visited/generated/distinct，所有工作同账，峰值口径及缺测明确'),
            ('变异/oracle/raw反例','预期校准与协议反例分案，完整输入/trace/重放及范围'),
            ('输出hash、退出、最终复核','大小/数量/set/CRC和原件SHA；父/完整树退出独立，失败UNKNOWN')]),
        '冻结driver已知唯一原件为92输入＋104结果（F1 15、KEY1、F4 77、F4 mutant10、summary1）=196路径。'
        '256政策只余60路径给源、runtime、新基础设施、授权/账/双流、失败tmp、manifest/ZIP等；完整准确manifest尚未建立。'
        'summary稳定路径只有1，但完整正常调度最多发布206次；加输入92和其他结果103，语义数据发布尝试上界401，未计账、双流和归档。',
        '旧标量Budget.visit每次走一次_reserve，产生PREPARED和COMMITTED两行journal。在UUID36、固定schema及非负numeric token下，'
        '两行最小编码含LF分别为'+str(journal['PREPARED_line_min'])+'/'+str(journal['COMMITTED_line_min'])+'，'
        'journal增长下界为**367N bytes**。100000次至少36700000，1000000次至少367000000字节；后者已大于212MiB（222298112）总文件政策包络。'
        '这说明旧标量账无法直接获得“完整满额度前缀适配该包络”的证明；未断言冻结模型实际达到N，也没有执行访问。',
        '标量健康payload路径约7次fsync/visit，Root路径9次；不能把Root预付的既有266752累计写量或其122112 journal再次当作新空间。'
        '独立meter须重新定义可审议的持久计费/保留方案并证明不重发，成熟预付方法属于G覆盖，当前未实现。',
        'F1反例状态行数条件界：baseline≤12000，mutant≤8000；总字节还依S_state、event token、params/error等profile。'
        'F4每输入参考策略记录最多1029、threshold最多63，77输入共4851阈值行；单record及raw错误/traceback的最大编码字节尚未实例化。'
        '正常固定进度最多102行、在128ASCII/行profile下≤13056 bytes，这一局部上界未覆盖错误、反例和异常探针。',
        '输入16MiB、raw64MiB、meta4MiB、ZIP64MiB、stage64MiB共212MiB仅为待批文件负载政策。'
        'per-file RLIMIT_FSIZE不能代替aggregate字节；写完再检查ZIP大小无法提供落盘前界。'
        'stdout/stderr、record、collector资源/读取/暂存峰值仍缺明确执行方案。',
        '所有收集须在write前预留并涵盖所有sink；截断/遗漏必要反例后只能INCONCLUSIVE/UNKNOWN，不能PASS。'
        '原行政256/native257守卫不变，新证据类别也不能通过少保存必需事实绕开完整性要求。'])

    report('FORMAL_ONLY_COMPATIBILITY_AUDIT.md','执行适配差异与独立实施许可',[
        '**六类适配缺口已具体化；本轮新增适配/资源监督代码0。** '+ev('COMPATIBILITY_GAP_MATRIX.json'),
        table(['缺口','实际原因','必需修改','语义边界 / 代码许可'],[(r['gap'],r['source_reason'],r['required_change'],
            r['semantic_boundary']+'；需要独立代码许可') for r in compat['rows']]),
        '优先复用原模型函数体与成熟内核机制。现有run_batch必须保留原require_formal_admission；'
        '独立类别不通过伪造一个成功的同名native gate进入旧入口。兼容facade仅能为已批准数学API提供明确依赖，新入口有自己的资格门。',
        '当前driver对F1 limit/domain/coverage gap仍会继续循环，F4 mutation未检出也只在末尾合并gap。'
        '新调度应在意外baseline失败/资源/域/覆盖缺口时停止推进，F1独立复核通过后才进入F4；预期mutant反例验证成功属于校准成功。'
        '这是调度与证据契约差异，不改变各job的原转换和费用语义。'+ev('ORACLE_AND_FIRST_FAILURE_RULES.json'),
        table(['拟议文件（当前均缺席）','目标函数 / 职责','保持式与回退'],[(r['file'],r['functions']+'；'+r['purpose'],
            '；'.join(r['invariants'])+'；'+r['rollback']) for r in changes['files']]),
        '八文件位于独立PROPOSED目录，现SHA均null，created_now=false。新增launcher、meter、IO、oracle和负向测试各有独立实施许可入口。'
        '测试包含12资源边界、语义函数体hash一致、input/输出namespace、native门隔离及首失败stage barrier。'
        '资源增量保持null，版本manifest/精确锁和回退保留失败义务已定义。'+ev('INFRASTRUCTURE_CHANGE_REQUEST.json'),
        '本轮任务书明确“本轮禁止直接写入新的执行适配或资源监督代码”，当前据此只完成reviewable差异申请。'+ev('TASK_REQUEST.txt')])

    report('FORMAL_ONLY_SECURITY_BOUNDARIES.md','有限结论、故障责任与B1工程冻结',[
        'FO-P1批准只激活政策分类。只有实际完整域、独立oracle/校准、合规资源、原始反例和退出/容量证据齐全，才可授予限定PASS_FORMAL_ONLY。'
        '当前各PASS集合仍为空。',
        '原生资源校准、B1物理供给、真实C09/MR、MR跨实例、完整部署与架构原创性各自保留原门。'
        'B1工程路线冻结，不新做source/platform扫描；TCB_REQUIRES_ADDITIONAL_PROVIDER、B_reserve/B_B1-close=null及未资格化Receiver留存provider保持。'+
        ev('B1_DEPENDENCY_FREEZE.json'),
        '模型可信代码也可能崩溃、超限或产生不完整原件。父观察者应独立确认整个预定树退出，预算损坏/输出缺失/超时后存活分别保留失败与UNKNOWN。'
        '模型自报exit0不能代替这些原件。',
        'F1辅助提交oracle、假签名/旧钥谓词与实际密码学、DCL业务quota与运行visit、F4固定h域与无限策略均分开。'
        '已发放旧right的迟到结果继续属于原编码允许行为，不能临时禁止它来取得INV3通过。',
        '成熟资源监督、预扣、bounded IO、独立解释器作为最强通用G比较对象；本轮没有新候选架构或严格优势实例。'
        'STRICT_SEPARATION_INSTANCES=0，IMPLEMENTATION_GATE=CLOSED，D1/D2修改0。'])

    report('FORMAL_ONLY_EXECUTION_AUTHORIZATION.md','FO-P3正式执行许可准备记录',[
        '**PREPARED_NOT_SUBMITTABLE。** 当前无法提交可直接批准运行的完整申请；实际argv、launcher hash、输入实例锁、执行身份和资源生效凭据均null。'+
        link(OUT/'proposals/FO_P3_EXECUTION_AUTHORIZATION_DRAFT.json'),
        '已准备的来源是本轮9文件source lock、15个F1配方、77个F4配方、9/10项变异、KEY域及资源/证据/首失败规格。'
        '真实输入与adapter/collector/资格尚缺，禁止把proposed路径写成当前可执行命令。'+ev('EXECUTION_LOCK_DRAFT.json'),
        '未来顺序：准确source/input/runtime/hash核验→资源监督与输出硬界资格→独立批次身份/账→F1及必要mutant/replay→'
        '独立F1复核与剩余预算审查→F4 DP/REF/压缩与必要mutant→完整停止/原件与独立终检。'
        '不省略有限域、不放宽预算、不用零mutation命中代表覆盖。',
        'unexpected baseline CE先保存完整轨迹并在原预算内重放后停止；resource/domain/counter/output/oracle错误和覆盖缺口停止阶段推进。'
        '被指定的mutant反例经验证可作为校准成功继续；合法输入不可行、非法输入一致拒绝、协议缺陷分开。',
        '执行批准需另行明确FO-P3并绑定所有真实文件/argv/资源/证据，当前FO-P1和本轮静态授权都无法代替它。'
        '模型执行0，WSL0，新验证实例/T0/预算0。'])

    report('FORMAL_ONLY_APPROVAL_CHECKLIST.md','三对象决定、FO-1至FO-7与最小下一步',[
        table(['审批对象','本轮状态','批准/生效边界'],[
            ('FO-P1','USER_APPROVED_SCOPE_ONLY','approved/effective=true仅为政策，runtime_enabled=false'),
            ('FO-P2','BLOCKED_NOT_EFFECTIVE','资源批准/生效false，user_decision=null'),
            ('FO-P3','PREPARED_NOT_SUBMITTABLE','执行批准/生效false，actual_argv=null')]),
        table(['门','状态','依据'],[(r['id'],r['status'],r['reason']) for r in gates]),
        '最小新增动作应先审八文件的基础设施实施与纯输入物化许可，明确不变语义、byte/profile、完整树限制和预算/IO/监督资源。'
        '代码形成后单独锁hash、做静态/负向资格及oracle覆盖审查；任何需要机器资格实验或模型执行的步骤仍需新授权。',
        '当前强制null及缺实例阻断正式准入，停止相同证据的反复复核。仅在出现获准候选代码、实际输入bytes、明确资源字段或新的资格证据后重开。'
        'B1与原完整资源门保持冻结。'+ev('FO_GATE_DECISIONS.json')])

    answers=read(E/'FINAL_TWENTY_ANSWERS.json')['answers']
    labels=['政策批准','F1输入和INV','F4独立性','COST1/CE5/G64冻结','有限模型结论','原生依赖','可复用监督器',
        '访问可靠计量','强制资源上限','输出数量/字节','首次失败停止','适配必要性','独立代码许可','执行锁完整性',
        'oracle范围','资源资格可取得','正式运行申请','B1/原生门隔离','严格分离实例','下一精确动作']
    report('FINAL_DECISION.md','独立有限验证政策与执行准入最终裁决',[
        '**FO-P1政策已按用户明确授权记录；正式执行准入FORMAL_ONLY_ADMISSION_BLOCKED。** '
        'FO-P2资源未生效，FO-P3为PREPARED_NOT_SUBMITTABLE。当前FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED、'
        'FORMAL_ONLY_STATUS=UNRUN_PERMISSION、PASS_FORMAL_ONLY=[]。'+ev('FINAL_MACHINE_DECISION.json'),
        '本轮锁定9份相关源码、15个F1配方、77个F4配方及其真实source/函数/descriptor摘要，92份实际运行输入JSON缺席。'
        'COST1正模型仍按z+fee累计；分段最大只在mutant，CE5_FULL与G64范围/参考h≤2按真实编码冻结。'
        'F1的INV1等名称已限定到当前实际monitor，未扩大到全部论文/原生域。',
        '主要新准入缺口：无合格完整FO监督器；强制父/collector/流/停止字段未定；旧driver不满足所有首失败阶段屏障；'
        '完整lossless输出byte/profile和物理路径集合未闭合。旧标量journal下界367N，若保留满百万访问前缀，'
        '仅journal就超过拟议212MiB总包络；这属于编码兼容性下界，没有运行模型或断言该模型达到百万访问。',
        table(['门','状态'],[(r['id'],r['status']) for r in gates]),
        table(['序号','验收问题','状态','答复'],[(r['number'],labels[r['number']-1],r['status'],r['answer']) for r in answers]),
        '三项独立对象、八个PROPOSED_ABSENT基础设施文件/函数/保持式/测试/回退、12项资源负向规格以及独立oracle/首失败责任已形成。'
        '本轮未新增adapter/supervisor/model代码，未物化实际模型输入，未运行任何模型/参考/重放/WSL/平台查询。',
        '11329份旧文件（用户指定11063＋READ1新增266，含9867历史＋1462交付）、64冻结源/输入及原4导航字节后缀纳入交付核验。'
        '原6模型/参考/夹具/driver及D1/D2、预算、native/256257、B1与MR状态保持；本轮新增的真实批准仅为FO-P1政策。'+ev('DELIVERY_CHECK.json'),
        '当前静态审查完成后停止。下一步只审精确基础设施准备/实现和输入物化许可，之后才能形成可执行资源资格和FO-P3申请。'+
        link(OUT/'FORMAL_ONLY_COMPATIBILITY_AUDIT.md')+' '+link(OUT/'FORMAL_ONLY_APPROVAL_CHECKLIST.md')])
    report('NEXT_ACTION.md','精确后续动作与停止重复审查',[
        'FO-P1政策已记录，不重复申请同一政策。资源与执行尚缺批准和资格。',
        '先审独立基础设施目录的八个文件及其函数/保持式/12项负向规格、准确IO与预算/收尾合同；'
        '当前禁止代码实施的边界来自本轮任务书。获准后才能物化92个实际输入并锁其真正SHA。'+ev('INFRASTRUCTURE_CHANGE_REQUEST.json'),
        '补齐stdout/stderr与record/父/collector/kill-reap参数，解决旧标量journal367N与留存包络的兼容性，'
        '取得完整树和有界证据方案，再单独申请资格实验与F1→F4执行。当前不创建批次、T0或预算。',
        'B1工程与原完整资源门冻结，不继续相同源码/平台扫描。无新输入/授权时停止本轮范围的重复审查。'])
    reports=['FORMAL_ONLY_POLICY_APPROVAL.md','F1_FINITE_MODEL_SCOPE.md','F4_REFERENCE_AND_COST_SCOPE.md',
        'FORMAL_ONLY_RESOURCE_ADMISSION.md','FORMAL_ONLY_RESOURCE_SUPERVISOR.md','FORMAL_ONLY_SOURCE_AND_INPUT_LOCK.md',
        'FORMAL_ONLY_EVIDENCE_CONTRACT.md','FORMAL_ONLY_COMPATIBILITY_AUDIT.md','FORMAL_ONLY_SECURITY_BOUNDARIES.md',
        'FORMAL_ONLY_EXECUTION_AUTHORIZATION.md','FORMAL_ONLY_APPROVAL_CHECKLIST.md','FINAL_DECISION.md']
    evidence=['AUTHORIZATION_BINDING.json','INITIAL_CHECK.json','FROZEN_SOURCE_LOCK.json','PREVIOUS_ARCHIVE_RECHECK.json',
        'PRIOR_INPUT_COPY_LOCK.json','FORMAL_SOURCE_LOCK.json','HISTORICAL_RESOURCE_LOCK.json','FO_CURRENT_SOURCE_EXCERPTS.json',
        'F1_JOB_RECIPE_LOCK.json','F4_INPUT_RECIPE_LOCK.json','INPUT_FILE_DISCOVERY.json','F1_PROPERTY_SCOPE_MATRIX.json',
        'F4_REFERENCE_AUDIT.json','SUPERVISOR_REUSE_AUDIT.json','RESOURCE_REQUIREMENT_MATRIX.json','VISIT_ACCOUNTING_REVIEW.json',
        'RESOURCE_VIOLATION_SPEC.json','EVIDENCE_CAPACITY_REVIEW.json','COMPATIBILITY_GAP_MATRIX.json',
        'INFRASTRUCTURE_CHANGE_REQUEST.json','ORACLE_AND_FIRST_FAILURE_RULES.json','EXECUTION_LOCK_DRAFT.json',
        'FO_GATE_DECISIONS.json','APPROVAL_OBJECT_BINDINGS.json','B1_DEPENDENCY_FREEZE.json','FINAL_TWENTY_ANSWERS.json',
        'FINAL_MACHINE_DECISION.json','GENERAL_G_COMPARISON.json','DELIVERABLE_REVIEW.json','DELIVERY_CHECK.json']
    report('EVIDENCE_INDEX.md','独立验证准入证据索引',[
        'FO-P1政策已批准；FO-P2和FO-P3仍受阻，F1/F4执行0。',
        '\n'.join('- '+link(OUT/n) for n in reports+['NEXT_ACTION.md']),
        '\n'.join('- '+ev(n) for n in evidence),
        '\n'.join('- '+link(OUT/'proposals'/n) for n in ('FO_P1_POLICY_APPROVAL.json','FO_P2_RESOURCE_CONTRACT_REVIEW.json','FO_P3_EXECUTION_AUTHORIZATION_DRAFT.json'))])
    save('REPORT_LIST.json',{'required_reports':reports,'supplementary':['NEXT_ACTION.md','EVIDENCE_INDEX.md'],'count':12,'answers':20})
    print(json.dumps({'reports':12,'answers':20,'policy':'USER_APPROVED_SCOPE_ONLY','admission':'BLOCKED','models':0}))

if __name__=='__main__':main()
