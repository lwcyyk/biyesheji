"""Source-bound research tables and conditional algebra; no target execution."""
from pathlib import Path
from AUDIT_INPUTS import ROOT, PREVIOUS, OUT, E, RUNTIME, read, sha, record, save, copy


def main():
    assert read(E / 'INITIAL_CHECK.json')['all_prior_unchanged'] == 10750
    reports = ['FINAL_DECISION.md','B1_MINIMAL_CLOSE_RESERVE_CONTRACT.md','B1_PHYSICAL_RESERVE_AUDIT.md',
        'B1_FAILURE_RESPONSIBILITY.md','B1_CLOSE_BYTE_BOUND_PROOF.md','B1_CLOSE_RECORD_COUNT_PROOF.md',
        'B1_MAIN_AND_CLOSE_QUOTA_SEPARATION.md','B1_IMPLEMENTATION_ADMISSION_REQUEST.md']
    inputs = [(PREVIOUS, name) for name in reports]
    inputs += [(ROOT / 'DCL-R6-B1-ApprovalGate','FINAL_DECISION.md'),
               (ROOT / 'DCL-R6-ResidualBounds-Decision','FINAL_DECISION.md')]
    inputs += [(PREVIOUS, 'evidence/' + name) for name in (
        'MINIMAL_STORAGE_COUNTEREXAMPLE.json','B1_CLOSE_REQUIRED_EVIDENCE.json','B1_CLOSE_BYTE_ALGEBRA.json',
        'SCOPED_CLOSE_COUNT_PROOF.json','NORMAL_HANDOFF_BYTE_MODEL.json','PREPAY_AND_CLOSE_PARTITION.json',
        'CONTRACT_BINDING.json','PREVIOUS_APPROVAL_BINDINGS.json','DELIVERY_CHECK.json')]
    inputs += [(PREVIOUS, 'proposals/B1_MINIMAL_CLOSE_RESERVE_DRAFT.json'),
        (ROOT / 'DCL-R6-TR-A2', 'evidence/STARTUP_NATIVE_AUDIT.json'),
        (ROOT / 'DCL-R6-TR-A2', 'evidence/ENVIRONMENT_AUDIT.json'),
        (ROOT / 'DCL-R6-FullChain-B', 'FULLCHAIN_FINAL_DECISION.md'),
        (ROOT / 'DCL-R6-B1-ApprovalGate', 'evidence/FUTURE_FILE_SLOTS.json')]
    copied = []
    for base, relative in inputs:
        source = base / relative
        destination = E / 'PRIOR_INPUT_COPIES' / base.name / relative
        copy(source, destination)
        assert sha(source) == sha(destination)
        copied.append({'original': record(source), 'copy': str(destination)})
    save('PRIOR_INPUT_COPY_LOCK.json', {'priority_reports':10,'files':copied})
    intervals = {
        'src/root_ipc.py':[(21,48),(71,129),(132,155)],
        'src/boot_continuity.py':[(65,110),(282,308)],
        'src/manager_recovery.py':[(32,49),(251,264),(266,430),(493,507)],
        'src/guard.py':[(99,164),(536,546),(742,824),(993,1009),(1055,1071),(1160,1281)],
        'src/c09_handoff.py':[(36,53),(252,295)],
        'src/startup_lifecycle.py':[(327,367),(386,410),(412,486)],
        'src/terminal_evidence.py':[(122,141),(175,183)],
        'host/windows_entry.py':[(35,60)],'host/startup_finalize.py':[(52,96)]}
    excerpts = {}
    for relative, spans in intervals.items():
        lines = (RUNTIME / relative).read_text(encoding='utf-8-sig').splitlines()
        excerpts[relative] = {'source':record(RUNTIME / relative), 'ranges':[
            {'start':a,'end':b,'lines':[{'line':i,'text':lines[i-1]} for i in range(a,b+1)]} for a,b in spans]}
    save('CURRENT_SOURCE_EXCERPTS.json', {'scope':'nine storage/exit/retention modules only; no expanded producer census', 'files':excerpts})
    physical_tokens = ('fallocate','posix_fallocate','ftruncate','statvfs','disk_usage')
    matches = []
    for relative in ('src/root_ipc.py','src/boot_continuity.py','src/manager_recovery.py','src/guard.py','src/c09_handoff.py'):
        for number,line in enumerate((RUNTIME / relative).read_text(encoding='utf-8-sig').splitlines(),1):
            for token in physical_tokens:
                if token in line:matches.append({'file':relative,'line':number,'token':token,'text':line})
    lock = read(RUNTIME / 'inputs/execution_lock.json')
    historical = read(ROOT / 'DCL-R6-TR-A2/evidence/STARTUP_NATIVE_AUDIT.json')
    env = read(ROOT / 'DCL-R6-TR-A2/evidence/ENVIRONMENT_AUDIT.json')
    save('DEPLOYMENT_AND_HISTORY_FACTS.json', {
        'version': 'RuntimeAdapt-static-1/r1', 'allocation_calls_in_five_close_modules':matches,
        'preparation_commands':lock['preparation_commands'], 'external_stop_command':lock['external_stop_command'],
        'coordinator_process_contract':lock['coordinator_process_contract'],
        'slice_source':record(RUNTIME / 'inputs/dclr6batch14.slice'),
        'slice_text':(RUNTIME / 'inputs/dclr6batch14.slice').read_text(),
        'runtime_live_queries':0,'filesystem_type':None,'mount_options':None,'VHD_host_domain':None,
        'historical_TR_A2':{key:historical[key] for key in ('batch_id','source_revision','observation_boot_id',
            'role_processes','payload_pids','parent_cgroup_exists','process_cleanup_status','native_seal_status',
            'administrative_export_status','internal_cleanup_status','T0','R')},
        'historical_systemd_version':env['systemd']['stdout'].strip(),
        'history_scope':'healthy retained post-exit snapshot; no B1 exhaustion or storage fault/provider certification'})

    obligation = {
        'name':'B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION',
        'status':'COUNTEREXAMPLE_REMAINS_SOURCE_BOUND', 'native_fault_executions':0,
        'scope':'proposed B1 last-PENDING/cursor/exhaustion and existing guard808/817 exception chain',
        'concrete_instance':{'PENDING_used':256,'main_and_cursor_durable':True,'STOP_absent':True,
            'directories_already_exist':True,'close_logical_credits':'positive hypothetical',
            'initial_free_usable_inodes':1,'outside_writer_inode_consumption':1,'remaining_usable_inodes':0,
            'medium_corruption_required':False,'current_filesystem_profile_measured':False},
        'first_unprotected_target':'/var/lib/dcl-r6/batch14/out/STOP_REQUEST.json',
        'first_extra_allocation':'/var/lib/dcl-r6/batch14/inputs/root_private/.publish.<ReceiverPID>.<32hex>',
        'first_syscall':'root_ipc.publish106 os.open O_CREAT|O_EXCL',
        'call_chain':['guard800 exception after H unwind','guard808 M.abort','MR328 request_stop',
            'guard546 write','guard140-143 atomic','RootIPC105-106 fresh staging create'],
        'physical_resources':['new inode','private directory entry/metadata','new file data extents',
            'file sync metadata','rename destination metadata','both directory durability barriers'],
        'earliest_failure':'ENOSPC at new staging create in the zero-free-inode instance',
        'other_failure_points':'full write113, file sync115, replace118 and directory sync121/122 under corresponding backend conditions',
        'directory_creation_required_for_this_first_call':False,
        'overwrite_existing_file_used':False,
        'preexisting_target_not_supply':'publish always creates a fresh staging inode, including replacement',
        'later_allocations':['BC boot mkdir if absent72','mr_close.lock MR35 if absent',
            'first exclusive BC94','BC replacements100','CLOSED RootIPC106','attempt log MR395'],
        'current_independent_durable_exit_provider':None,
        'post_failure':'local HALTED and cleanup attempts remain possible; shared cancellation, role exits, native/admin durable evidence separately UNKNOWN',
        'necessary_provider_predicate':'pre-admission identity-bound protected data+inode+metadata+temporary floor, writer exclusion, surviving observer and durable receipt before release',
        'logical_limit_increase_solves_this':False}
    save('B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION.json',obligation)

    providers = []
    def provider(key,name,owner,domain,length,data,metadata,durability,authority,evidence,failures):
        providers.append({'id':key,'provider':name,'owner':owner,'storage_domain':domain,
            'capacity':None,'reservation_time':None,'write_authority':authority,
            'logical_quota':'B1_CLOSE_NOT_ESTABLISHED','file_length':length,
            'physical_data_guarantee':data,'metadata_guarantee':metadata,
            'isolation':'no certified close floor/exclusion','durability':durability,
            'metadata_cost':None,'failure_modes':failures,'evidence':evidence,'qualified_for_B1':False})
    provider('P01','RootIPC/1','Root publisher; STOP destination999:989/0600',
        'private/out same st_dev; actual mount/device map unqueried','new temp per publication',
        'NOT_OBTAINED','NOT_OBTAINED','full write, file fsync, rename, directory fsync conditional on success',
        'Root-only helper; out later writable by payload owner','root_ipc71-129',
        'ENOSPC/EIO may leave private temp or changed but durability-unconfirmed destination')
    provider('P02','BC.Store','Root0:0/0600 under boot0700','boot under same RootIPC private filesystem',
        'existing JSON only; replacement creates new inode','NOT_OBTAINED','NOT_OBTAINED',
        'exclusive/create or new .bc; file and directory sync if completed','Root only',
        'boot_continuity65-109','mkdir/lock/create/write/rename/fsync can fail; no independent backend')
    provider('P03','existing ledger/lock/identity files and sealed memfd','existing authorized owners',
        'batch filesystem for files; volatile memory for memfd','visits.bin24; intent final<=279 conditional; locks may be empty',
        'only actual retained bytes; reusable close floor NOT_OBTAINED','NOT_OBTAINED',
        'historical complete prefix only; sealed memfd is not crash-persistent',
        'budget/capability semantics prohibit repurposing','guard547 onward; BC295-300; inherited prepay partition',
        'truncate/overwrite can destroy budget/identity; current close still needs new temp')
    provider('P04','dedicated bounded physical region','unassigned','unassigned device/FS/host domain',
        'no deployment certificate in frozen inputs','NOT_OBTAINED','NOT_OBTAINED',
        'conditional engineering option only','unassigned','execution_lock preparation has install directories only',
        'directory creation or quota maximum supplies no minimum; backend/COW/host overcommit remains a dependency')
    provider('P05','systemd manager and logging subsystem','system manager; logger retention owner unbound',
        'manager RAM; persistent journal storage/mount/quota unbound','unit state can exist transiently',
        'NOT_OBTAINED','NOT_OBTAINED','manager observation is not a committed durable receipt',
        'existing privileged manager query; retention writer unbound','MR16-17/82 onward; guard1006; external_stop_command',
        'unit GC/reboot/restart/reset or shared ENOSPC can lose state; journal receipt not guaranteed')
    provider('P06','Windows host control evidence','existing host process/operator',
        'host_control on D:; relation to WSL backing disk unproven','files created only as calls reach writes',
        'NOT_OBTAINED','NOT_OBTAINED','current write_text/streams/archive; physical floor and fsync contract unbound',
        'existing host process','host/windows_entry35-58; startup_finalize52-96',
        'host death/full disk or WSL audit failure; client exit cannot certify each Linux role')
    provider('P07','other approved storage provider','unassigned','unassigned','not evidenced',
        'NOT_OBTAINED','NOT_OBTAINED','not evidenced','unassigned','64-file source/input lock and current binding set',
        'actual existence, permission and protected capacity require new evidence; no global absence claim')
    save('PHYSICAL_PROVIDER_INVENTORY.json',{'candidates':providers,'qualified_count':0,
        'scope':'frozen deployment and supplied retained evidence only','live_provider_qualification':False})

    # Preserve all18 facts while mapping shared physical carriers exactly once.
    old = read(PREVIOUS / 'evidence/B1_CLOSE_REQUIRED_EVIDENCE.json')['items']
    additions = {
        'RE01':('existing identity originals','retain','existing binding schema','none','retain metadata','bound observer identity'),
        'RE02':('existing main and proposed cursor','already committed in instance','main345148; cursor profile inherited','cursor staging outside post-exhaustion core','pin originals','quota producer is not an own-exit observer'),
        'RE03':('first_failure one stable path','up to6 exclusive attempts; one stable original','25092+T+B','none','new inode/dir and file+dir fsync','actor cause only'),
        'RE04':('STOP_REQUEST one stable path','up to6 publishes','194','RootIPC','private/out rename','shared stop rather than exit'),
        'RE05':('alias mr_close_state RE12','up to6 intermediate replacements','237','BC','old/new overlap','no separate retained history'),
        'RE06':('CLOSED1 plus stop_event up to8','within8 primary and6 fallback attempts','194 per marker','RootIPC','new/staged inodes and directory entries','terminal intent only'),
        'RE07':('stop_result up to8','new per arrived stop result','1151+E+sumV','RootIPC','file+two directory barriers','resource/group facts'),
        'RE08':('embedded MR state and attempts','no extra dedicated physical copy','included997+11T+B and998+11T+B','via RE12','via RE12','pidfd facts for child/owner; own exit excluded'),
        'RE09':('new independent receipt provider','new; count/profile null',None,'provider-dependent','provider-dependent','Receiver own exit requires survivor'),
        'RE10':('waitpid one stable path','up to1 in E','1223 normal or565 fallback','RootIPC','new inode/dir/file barriers','direct parent exact raw status; pidfd only exit fact'),
        'RE11':('three retained original ledgers; embedded hash/size','no close ledger debit','embedded B; original sizes separately pinned','none for reference itself','pin original integrity','ambiguous ledger remains UNKNOWN'),
        'RE12':('mr_close_attempts1 plus mr_close_state1','up to6 appended rows and6 final replacements','6*(998+11T+B)+(997+11T+B)','append plus BC','append first-create dir durability; temp replacement overlap','caller_exit_pending stays true'),
        'RE13':('locks and directories','existing or create-on-demand','0 lock data bytes','not applicable','nonzero inode/dir/journal cost null','not an exit source'),
        'RE14':('four actual normal-path carriers','six publications in normal domain','7098+3sumV stable;11189+4sumV generated','RootIPC/state methods','separate normal-path footprint','retain commit/ACK/real parent witness'),
        'RE15':('existing native prerequisite originals','retain references','profile/retained footprint null','none newly forced','pin originals; no forced archive copies','missing waitpid not reconstructible'),
        'RE16':('later native outputs','later separately budgeted','later capacity null','later profile','later profile','conditional on actual readiness'),
        'RE17':('minimal reference index','new profile/count null',None,'provider-dependent','provider-dependent','references already captured facts'),
        'RE18':('optional quota summary','0 unless adopted, then<=1','334 conditional','selected writer-dependent','count actual inode/staging if selected','supplemental duplicate only')}
    requirements=[]
    for item in old:
        carrier,write,countbytes,stage,meta,witness=additions[item['id']]
        requirements.append({**item,'physical_carrier_partition':carrier,'new_write':write,
            'max_encoding_or_formula':countbytes,'staging':stage,'metadata_requirement':meta,
            'independent_exit_requirement':witness,'existing_copy_is_capacity_supply':False})
    save('EVIDENCE_REQUIREMENTS_18.json',{'items':requirements,'shared_carrier_rule':'RE05 aliases RE12; RE08/RE11 budget maps embedded; main and native references are retained originals',
        'mandatory_safety_capture_before_admin':True,'all4450_in_close_pool':False})

    algebra = {
        'scope_E':read(PREVIOUS / 'evidence/SCOPED_CLOSE_COUNT_PROOF.json')['whole_incident_E'],
        'physical_formula':'B_reserve=B_mandatory+B_staging+B_metadata+B_witness',
        'unit':'physical provider allocation bytes; encoded bounds are a separate layer',
        'mandatory_encoded_core':{'constant':44708,'T':78,'B':8,'E':8,'sumV':8},
        'temporary_encoded_core':{'constant':23275,'T':66,'B':6,'E':8,'sumV':8},
        'union_encoded_core':{'constant':67983,'T':144,'B':14,'E':16,'sumV':16},
        'generated_core':{'constant':179815,'T':138,'B':18,'E':8,'sumV':8},
        'physical_object_partition':'At prefix t, stable mandatory inode/generation set U(t) and nonpublished/orphan staging set F(t) are disjoint; a renamed inode moves from F to U. Each original is charged once. Marginal maxima give a conservative envelope, not simultaneous exact footprint.',
        'allocation_formula':'for each domain d: sum_{o in U_d union F_d} ceil(encoded_size(o)/a_d)*a_d + inode/directory/journal/COW/flush overhead certified by provider',
        'retained_baseline':'main, cursor, identities, budget and native originals are protected pre-existing footprint P_existing, not additional close copies; provider total capacity must cover P_existing+B_reserve plus bounded ordinary work',
        'extra_new_objects':'selected optional summary + bounded index + any unaccounted binding carriers, with disjoint responsibility; schema/count currently uninstantiated',
        'witness_inclusion_rule':'independent witness receipt and its own staging/metadata counted within B_witness only; shared index is assigned once',
        'healthy_serial_receiver_stable':{'constant':7419,'sumV':2,'paths':9,
            'derivation':'3*183+941+260+1119+2*1120+2*1155',
            'assumptions':'fresh empty attempt file; Receiver first failure wins; two primary cleanups persist; no parent interleaving'},
        'healthy_serial_generated':{'constant':9272,'sumV':2,'writes':14,'fsync_calls':31},
        'normal_stable':{'constant':7098,'sumV':3,'paths':4},
        'normal_generated':{'constant':11189,'sumV':4,'writes':6},
        'branch_rule':'E and normal are exclusive in declared initial incident; max pooling needs an explicit lifetime/reclaim proof. Other B1 faults retain full-scope obligations, not E-only admission.',
        'full_frozen_scope':{'production_attempts':212,'stable_paths':54,'H':52,'A':16,'S':23,'Q':7,'W':2},
        'main_pending_encoded_bound':345148,'main_bound_effective':False,
        'prepay_cumulative_writes':266752,'journal_part_within_prepay':122112,'journal_rows':512,'prepay_fsync':2304,
        'prepay_partition':[122112,142592,2048],'prepay_is_reserved_capacity':False,
        'symbols':read(PREVIOUS / 'evidence/B1_CLOSE_BYTE_ALGEBRA.json')['symbols'],
        'B_mandatory':None,'B_staging':None,'B_metadata':None,'B_witness':None,'B_reserve':None,
        'allocation_unit_by_domain':None,'metadata_bounds':None,'physical_provider':None,
        'minimal_null_blockers':['T/E/V wire profile','witness/index schema and count',
            'actual allocation units and inode/directory/journal/COW/temporary costs',
            'protected floor/exclusion and persistent receipt certificate'],
        'numeric_total_instantiated':False}
    save('MINIMUM_WIRE_AND_METADATA_ALGEBRA.json',algebra)

    witnesses = [
        ('W01','Launcher / Root scheduler child','direct coordinator parent','guard1200/1225 and1252/1255',
            'child PID/start_ticks/boot plus coordinator; raw_wait_status and derived exit_code',
            'parent survives and reaps before loss; publish succeeds','same batch RootIPC ENOSPC domain',
            'parent loss can permanently lose exact23; Receiver pidfd retains only exit fact'),
        ('W02','Root coordinator / owner','Receiver plus Windows WSL client chain','MR251-263/291-313; windows_entry40-46',
            'Receiver kernel identity/pidfd observation; host exact WSL client status only',
            'Receiver alive; host wait bound to client; exact Root status needs proved forwarding/parent chain',
            'Receiver uses same batch store; host D: independence null',
            'WSL client return is not per-role raw waitpid; Root death cannot self-persist final fact'),
        ('W03','Receiver external-stop','systemd manager; coordinator liveness; later admin','guard1059-1069; MR493-497; startup386-410',
            'STOP_ARMED identity; systemd main exit fields if available; later role absence',
            'bind STOP unit InvocationID/main identity before loss; retain outcome before GC/reboot',
            'manager RAM not durable; current retention channel unqualified',
            'current dedicated guaranteed durable self-exit receipt is null'),
        ('W04','external Windows Controller and payload Controller','host parent/OS for host; systemd for payload service','windows_entry40-46; guard742-744',
            'host only records its child WSL client; payload service main is separate from Launcher',
            'explicit supervisor for host death if exact host outcome is required; service identity binding',
            'host storage/parent contract null; payload same Linux manager domain',
            'no infinite observer chain; loss of the outer trusted observer is explicit UNKNOWN'),
        ('W05','systemd unit stopped','existing system manager','MR16-17/200-204; guard1006',
            'unit/InvocationID/ExecMainPID/Code/Status/Result/timestamps and current state',
            'query while retained; bind instance; durable export on protected channel',
            'RAM state and logging retention have distinct unproved failure domains',
            'inactive/failed alone lacks exact identity and retained raw exit record'),
        ('W06','payload cgroup empty','Root/Receiver/manager; later admin','guard746-748 and startup410',
            'populated0 or group absent for named payload subtree/generation',
            'correct generation, migration controls, trusted kernel and live observation',
            'snapshot receipt uses current storage','Root and Receiver are outside this slice; no individual status or waitpid follows'),
        ('W07','parent waitpid','actual direct parent or explicitly qualified reaper','guard1198-1259; terminal122-141',
            'child-specific raw status/exit_code and identities',
            'correct waitable child relation; native parser requires original dedicated file',
            'same RootIPC publication failure domain','arbitrary non-parent pidfd holder cannot recover original parent wait status'),
        ('W08','pidfd exit readiness','surviving permitted pidfd holder','guard795-800; MR301-313',
            'identity-bound process/thread-group exit indication',
            'handle acquired before identity loss; kernel permission; observer survives and exports',
            'kernel observation volatile until independently committed',
            'readiness alone has no exact exit_code, raw wait status, native success or durable receipt')]
    witness_rows=[]
    for key,target,observer,source,facts,conditions,domain,limits in witnesses:
        witness_rows.append(dict(zip(('id','subject','existing_observer','source','fact_available','conditions','retention_domain','limits'),
                                    (key,target,observer,source,facts,conditions,domain,limits))))
    save('INDEPENDENT_EXIT_WITNESS_MATRIX.json',{'rows':witness_rows,
        'guaranteed_independent_durable_Receiver_provider':None,
        'observation_capability_exists':True,'durable_retention_qualified':False,
        'six_fact_axes':['process_exited','exact_status','process_identity','unit_final_state','group_empty','persisted_observation'],
        'native_reader_accepts_external_substitute_now':False,
        'finite_trust_boundary':'At least one named observer+retention provider survives, is scheduled and is authorized until receipt commit. If this TCB assumption fails, preserve UNKNOWN; no recursive self-certification.'})

    observers=[
        {'id':'O01','actor':'direct coordinator','survives':'child death yes; own death no','permission':'waitpid own child; Root pidfd signal','facts':'exact child waitpid','identity':'registry+boot+pid/start', 'durability':'RootIPC required','ENOSPC_independent':False,'TasksMax':'outside payload slice by frozen contract','new_trust':'existing role; extra retention duty unapproved'},
        {'id':'O02','actor':'Receiver Root STOP service','survives':'coordinator/child death conditional; own death no','permission':'Root manager/pidfd','facts':'owner/child exit+payload stop','identity':'STOP_ARMED and registry','durability':'BC/RootIPC','ENOSPC_independent':False,'TasksMax':'separate STOP service; outside payload slice','new_trust':'existing role; own postmortem needs other observer'},
        {'id':'O03','actor':'systemd manager','survives':'service death while manager alive','permission':'manager child/service status and stop','facts':'main service outcome; not arbitrary scheduler parent raw status','identity':'unit+InvocationID/main PID + boot','durability':'RAM until qualified export; journal retention unbound','ENOSPC_independent':None,'TasksMax':'system TCB outside payload slice; query/process costs nonzero','new_trust':'existing component; added retention/SLA responsibility needs contract'},
        {'id':'O04','actor':'Windows host process','survives':'Linux role death while host/OS alive','permission':'wait WSL client; extra Linux query requires authorized root WSL channel','facts':'client outcome; later Linux audits conditional','identity':'host PID and source/input bindings; Linux role proof separate','durability':'unreserved D: writes','ENOSPC_independent':None,'TasksMax':'outside Linux payload slice; host budget separate','new_trust':'existing actor; stream/flush/provider duty needs contract'},
        {'id':'O05','actor':'post-exit Linux admin','survives':'spawned only after active client return and host still works','permission':'Root read-only /proc/cgroup originals','facts':'quiescence and existing native archive; no retrospective exact waitpid','identity':'source/hash/boot/persisted roles','durability':'later raw export and host archive','ENOSPC_independent':False,'TasksMax':'outside payload slice; alarm30/AS1GiB not total host wall proof','new_trust':'existing later audit cannot be sole safety capture'},
        {'id':'O06','actor':'new guardian or independent store','survives':'only under separately approved fault-domain contract','permission':None,'facts':'exact subject list/schema to be selected','identity':'pre-bound kernel or manager identity','durability':None,'ENOSPC_independent':None,'TasksMax':'placement and total tasks/threads must be explicit','new_trust':'UNDEPLOYED; privileges/lifecycle/resource authority absent'}]
    save('OBSERVER_CAPABILITIES.json',{'rows':observers,'new_observer_started':False})

    axes=('new_work','budget','STOP_REQUEST','role_exit','cgroup_empty','mandatory_evidence','native_seal','admin_archive','internal_state')
    faults=[
        ('FM-1','main quota exhausted; close storage available',[
            'local proposed quota rejects; global denial conditional on valid shared terminal marker',
            'preserve original debits; incomplete ledger => UNKNOWN',
            'persists if RootIPC and barriers succeed','conditional on surviving actors/kernel/manager/window',
            'must observe separately','conditional on complete scope and observer/wire/provider contract',
            'requires original waitpid/readiness and separate capacity','requires later quiescence and independent admin capacity','CONFIRMED only with all actual source evidence; otherwise UNKNOWN']),
        ('FM-2','main quota exhausted; shared FS ENOSPC',[
            'local exception stops this loop; other actors rely on surviving stop source/checkpoints/deadline',
            'no refund/reset; readable retained prefix only','fresh .publish may fail before shared marker exists',
            'kernel/manager cleanup can still be attempted; guarantee absent','separate live observation, persistence unproved',
            'COUNTEREXAMPLE for current guarantee','UNRESOLVED/FAILED','UNRESOLVED or later partial','UNKNOWN for missing axes']),
        ('FM-3','Root child or coordinator dies during close',[
            'surviving Receiver supervision/parent liveness path may cancel; no arbitrary global halt promise',
            'retained prefix; ambiguous journal UNKNOWN','surviving Root actor plus available store required',
            'Receiver+manager may stop; direct parent loss may lose exact child status',
            'payload group separate from Root roles','requires surviving independent observer and protected store',
            'missing required parent waitpid blocks current reader','later audit may show quiescence, not lost exact status','UNKNOWN unless all source facts survive']),
        ('FM-4','close write or fsync EIO',[
            'local halted; global state follows actual readable markers','no refund/reset; torn writes remain UNKNOWN',
            'may be visible without confirmed durability','attempt stopping independently of persistence',
            'kernel fact separate from durable receipt','no universal persistence promise under EIO',
            'UNRESOLVED/FAILED','UNRESOLVED/FAILED or conditional independent export','UNKNOWN for affected axes']),
        ('FM-5','Receiver itself exits',[
            'coordinator guard_liveness can reject when no terminal marker; manager state alone grants no work',
            'original ledger unchanged by observation','existing marker may persist; missing marker needs other live Root',
            'systemd may observe Receiver; protected durable receipt currently absent',
            'empty payload says nothing about Receiver exact status','own-exit receipt requires another actor after actual exit',
            'external self-tail cannot certify own later exit; existing native predicates remain separate',
            'later admin may establish scoped absence','caller_exit_pending persists until independently evidenced']),
        ('FM-6','storage provider fails',[
            'fail admission/stop when observed; global behavior depends on surviving paths',
            'retain old prefix where readable; failure => UNKNOWN','affected provider may lose shared cancellation',
            'surviving kernel/manager actions conditional','observation may exist without persistence',
            'only separately surviving fault domain can preserve; current independent provider null',
            'UNRESOLVED/FAILED','UNRESOLVED/FAILED','UNKNOWN']),
        ('FM-7','stop action and sealing both fail',[
            'local refusal; global refusal requires actual shared state or surviving enforcer',
            'never regrant/refund; unreadable state UNKNOWN','may be absent/unconfirmed',
            'may still run; no CLEANUP_CONFIRMED','UNKNOWN without new real observation',
            'preserve only already committed raw/partial bytes','FAILED/UNRESOLVED','FAILED/UNRESOLVED','UNKNOWN; no resource pass'])]
    save('FAILURE_DOMAIN_MATRIX.json',{'namespace':'FM-1..FM-7 scenario labels; distinct from unrun formal F1/F4 properties',
        'premise':'proposed B1 exhaustion exception; no implementation/test here',
        'rows':[{'id':key,'scenario':name,**dict(zip(axes,values))} for key,name,values in faults],
        'minimum_guarantee':'local denial where executing and budget non-regrant under retained ledger; evidence completeness only within named surviving observer+storage model',
        'universal_persistence_under_arbitrary_physical_failure':False,
        'failure_domains':['payload slice','Root coordinator/child','Receiver STOP service','kernel/systemd',
            'batch filesystem','Windows host/control volume','WSL backing device/host power'],
        'domain_independence_certificate':None,'dynamic_scenarios_executed':0})

    caps={'total_visits':1000000,'calibration_visits':100000,'total_wall_seconds':1800,
          'calibration_soft_seconds':300,'pre_TCB_seconds':120,'per_process_RLIMIT_AS':1073741824,'payload_parent_TasksMax':4}
    options=[
        {'id':'K0','name':'retain present RootIPC/BC and rely on later admin','qualified_now':False,
         'reason':'zero-inode counterexample and no guaranteed Receiver self-exit retention','TCB_delta':'none; current obligation unmet','status':'REJECT_FOR_DIRECT_ADMISSION'},
        {'id':'K1','name':'bounded preallocated WAL/slots with reuse of existing observer components',
         'qualified_now':False,'TCB_delta':'new storage/exclusion and durable witness responsibilities; new processes can be0 only after exact mapping',
         'requirements':'precreated allocated data/metadata, bounded field formats, immutable originals/projection and independent final receipt',
         'compatibility':'current RootIPC always creates temp; current native parser requires original waitpid and paths. Adapter/source/collector changes exceed original two-file assumption and need new exact scope',
         'status':'CONTRACT_OPTION_ONLY'},
        {'id':'K2','name':'dedicated protected capacity preserving existing publication interface',
         'qualified_now':False,'TCB_delta':'provider enforces data+inode+metadata floor and ordinary/external writer exclusion; observer retention added',
         'requirements':'all target/staging domains mapped; RootIPC same-st_dev preserved; backend and VHD/host capacity proof; ordinary workload ceilings',
         'compatibility':'quota upper bound or separate directory alone is insufficient; deployment/device/mount authority and new contract required',
         'status':'CONTRACT_OPTION_ONLY'},
        {'id':'K3','name':'independent guardian/store for postmortem receipt',
         'qualified_now':False,'TCB_delta':'explicit added observer/retention principal or extended existing manager/host duty',
         'requirements':'bounded target list, pidfd or instance-bound manager evidence; exact parent status only where legitimately sourced; protected durable receipt',
         'compatibility':'new receipt does not replace existing waitpid/native policy without separately reviewed semantic change',
         'status':'CONTRACT_OPTION_ONLY'}]
    save('STORAGE_AND_TCB_OPTIONS.json',{'options':options,'selected_route':'B',
        'selection_level':'contract duties only; no backend/implementation selected','new_TCB_duties':[
            'protected physical allocation and durable publication','independent observation plus retained postmortem receipt'],
        'new_executable_components_required_minimum':0,'new_executable_components_actual':None,
        'minimum0_condition':'existing systemd/host actors can carry added duties only with new provider/retention/resource contract; no zero-cost claim'})
    save('RESOURCE_IMPACT_MODEL.json',{'inherited_caps':caps,'caps_changed':False,
        'new_TCB_placement':'outside payload slice or inside with explicit total task proof; both require their own bounded resource envelope',
        'payload_capacity_rule':'n_existing_payload_tasks+n_new_payload_tasks<=4 including threads/helpers/children',
        'outside_payload_rule':'outside placement supplies no coverage under TasksMax4 and no free memory/CPU/IO/time',
        'delta_processes':None,'delta_memory':None,'delta_FD':None,'delta_IO_bytes':None,
        'delta_fsync':None,'delta_syscalls':None,'delta_wall_seconds':None,
        'witness_count':None,'witness_single_bytes':None,'provider_wait_bound':None,
        'persistence_lower_obligation':'each newly durable outcome requires actual record bytes and completion barrier under chosen backend; not auto0',
        'AS4_PAYLOAD_effect':'original per-payload conditional contract retained; added trusted components require a separate auditable envelope, no total-system claim',
        'activation_requirements':'all deltas and backend/observer lifecycle/permissions/failure independence instantiated and separately approved',
        'current_allocations':0,'new_tasks_started':0})

    common_input={'family':'I(n,a,r): full main and durable cursor, other permitted writer exhausts remaining allocatable space, Root owner dies before waitpid publication, Receiver exits, at least one qualified observer/store survives',
        'instance':'n=256; free usable inode1 then outsider consumes1; STOP absent; Root may die before raw waitpid publication; separate surviving observer requested to retain only legitimately observed minimum facts',
        'metrics':['guaranteed durable necessary bytes','protected physical capacity','trusted principals/duties',
                   'new resident processes','durable publication/barrier count','independent failure domains','worst close work'],
        'strong_G':'standard bounded preallocated WAL or dedicated protected region + identity-bound pidfd/direct-parent/manager observer + durable idempotent receipt under the same backend and failure assumptions'}
    separation=[]
    for option in options[1:]:
        separation.append({'candidate':option['id'],**common_input,
            'matching_G_construction':'instantiate G with the identical provider, allocation/exclusion, observer identity/lifecycle, receipt fields and barriers; same captured bytes/space/principals/domains/work',
            'predicted_strict_gap':0,'G_must_pay_higher_instance':None,'strict_instances':0,
            'verdict':'COVERED_BY_G','mechanism_implementation_authorized':False})
    save('BASELINE_G_AND_SEPARATION.json',{'statements':separation,
        'strong_baseline_composition_allowed':True,'comparison_is_conditional_construction_not_performance_measurement':True,
        'originality':'COVERED_BY_G','STRICT_SEPARATION_INSTANCES':0,'IMPLEMENTATION_GATE':'CLOSED',
        'falsification':'a future strict claim must exhibit one concrete same-guarantee input where every admissible strongest G pays strictly more on an explicitly chosen metric; none supplied'})

    clauses=[
        ('scope','one declared E incident plus separately stated normal branch; other B1 faults keep full frozen obligations'),
        ('physical_obligation','protect exact required data/inode/metadata/staging from approved ordinary/concurrent writers before first observation'),
        ('provider_identity',None),('backend_domain_certificate',None),('mandatory_wire_profile',None),
        ('physical_reserve_bytes',None),('metadata_and_inode_floor',None),
        ('exclusion_and_reclaim','no hole-punch/truncate/reflink/COW/reclaim/ordinary spending that invalidates the protected floor; selected backend certificate required'),
        ('current_interface','RootIPC same-st_dev and actual original schemas retained until a separately authorized exact change'),
        ('logical_quota','256/263/345148 remain pending; logical reserve and physical guarantee are independent'),
        ('observer_roles','reuse existing actors only after exact binding; dedicated guardian needs independent trust/resource scope'),
        ('identity','batch/source/boot, PID/start_ticks, pre-held pidfd or unit InvocationID/main identity, receipt generation'),
        ('exit_fact_types','separate exit, exact status, identity, unit outcome, group empty and durable receipt; native exact waitpid remains original prerequisite'),
        ('Receiver_postmortem','named surviving observer captures actual Receiver exit and commits before release; provider currently null'),
        ('retained_originals','identity/main/cursor/budget/native inputs pinned once; no replacement of missing raw proof with index'),
        ('ordering','qualify floor+observer, reserve once, last raw/cursor sync, H unwind, finite close, independent exit capture, commit, then optional later archive'),
        ('fault_model','ordinary shared-space pressure covered only by provider certificate; arbitrary EIO/provider+observer loss preserves UNKNOWN'),
        ('budget_and_time','no refund/regrant/reset/new T0; inherited caps retained; extra TCB envelope quantitative and nonzero unless proved'),
        ('resource_deltas',None),('retention_lifetime',None),
        ('normal_branch','successful handoff retains its actual four carriers and raw parent status; no automatic terminal batch close'),
        ('independent_validation','future separately authorized normal/ENOSPC/EIO/death/GC/identity-reuse/receipt-torn tests and raw oracle; execution0 now'),
        ('approvals','capacity/TCB assumptions, MR, source implementation, full dynamic each separate; no permissions granted by this draft'),
        ('originality','COVERED_BY_G; strict separation0; no candidate implementation'),
        ('version','RuntimeAdapt-static-1/r1 source lock and new draft exact hash binding; live provider receipt/approval null')]
    proposal={'schema':'DCL-B1-STORAGE-WITNESS-CONTRACT/1-DRAFT','version':'B1-StorageWitness-Decision/review-1',
        'route':'B','verdict':'B1_REQUIRES_NEW_TCB_CONTRACT','status':'PRINCIPLES_REVIEWABLE_NUMERIC_ACTIVATION_BLOCKED',
        'approved':False,'user_approved':False,'effective':False,'runtime_enabled':False,'user_decision':None,
        'B_reserve':None,'B_B1_close':None,'qualified_storage_provider':None,'qualified_Receiver_exit_provider':None,
        'clauses':[{'id':f'SW-{i:02}','field':key,'value':value} for i,(key,value) in enumerate(clauses,1)],
        'source_change_authorized':False,'dynamic_authorized':False,'new_service_authorized':False,
        'no_repeat_on_same_frozen_evidence':True,'reopen_triggers':['new actual provider capacity/exclusion certificate',
            'new identity-bound independent receipt and retention evidence','new quantitative wire/resource contract',
            'explicit user trust-scope decision with concrete selected backend/observer']}
    path=OUT / 'proposals/B1_STORAGE_WITNESS_CONTRACT_DRAFT.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(__import__('json').dumps(proposal,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    permissions={'schema':'DCL-B1SW-FOUR-PERMISSION-REVIEW/1-DRAFT','approved':False,'user_approved':False,
        'effective':False,'runtime_enabled':False,'user_decision':None,
        'decisions':[{'id':key,'user_decision':None,'effective':False} for key in (
            'CAPACITY_CONTRACT_APPROVAL','MR_CROSS_INSTANCE_APPROVAL','NATIVE_IMPLEMENTATION_AUTHORIZATION','FULLCHAIN_DYNAMIC_AUTHORIZATION')],
        'reviewable_now':['scope/18-fact partition','standard protected-floor and surviving-observer duties','UNKNOWN boundaries','separate quantified TCB envelope requirement'],
        'reserved_until_proved':['backend/provider identity and physical bytes','wire/metadata/inode/witness/index numbers','actual retention independence and resource/time SLA'],
        'decline_for_now':['activate incomplete contract','source patch or service/permission deployment','dynamic fault/F1/F4 runs'],
        'main_quota_and_MR_states':'prior drafts unchanged and PROPOSED_NOT_EFFECTIVE'}
    p=OUT / 'proposals/FOUR_PERMISSION_DECISIONS_DRAFT.json'
    p.write_text(__import__('json').dumps(permissions,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    save('CONTRACT_BINDING.json',{'new_storage_witness':record(path),'four_permissions':record(p),
        'prior_minimal_close':record(PREVIOUS / 'proposals/B1_MINIMAL_CLOSE_RESERVE_DRAFT.json'),
        'prior_bindings':read(PREVIOUS / 'evidence/CONTRACT_BINDING.json')})
    decision={'route':'B','verdict':'B1_REQUIRES_NEW_TCB_CONTRACT',
        'current_provider_count_qualified':0,'current_own_exit_retention_provider':None,
        'counterexample':'REMAINS_SOURCE_BOUND_NOT_NATIVE_OBSERVED','B1_admission':'B1_BLOCKED_BY_CLOSE_RESERVE',
        'route_A':'NOT_SATISFIED_NO_QUALIFIED_PROVIDER','route_C':'not selected: explicit finite standard TCB duties can be reviewed within the authorized contract scope; current direct implementation still suspended',
        'route_B_basis':'two finite duties are precisely reviewable: physical protected floor and independent durable exit receipt; numerical/actual provider admission remains blocked',
        'new_TCB_meaning':'new guarantees/trust responsibilities, possibly assigned to existing components; no mandatory new daemon inferred',
        'direct_implementation':'SUSPENDED_PENDING_NEW_TCB_CONTRACT_AND_ALL_INDEPENDENT_GATES',
        'same_evidence_reaudit':'STOP_AFTER_DELIVERY_UNTIL_MATERIAL_REOPEN_TRIGGER',
        'B_reserve':None,'B_B1_close':None,'full_capacity':'CAPACITY_CONTRACT_NOT_READY',
        'RESOURCE_GATE_PASS':'NOT_OBTAINED','F1':'UNRUN_RESOURCE_GATE','F4':'UNRUN_RESOURCE_GATE',
        'MR_CROSS_INSTANCE_ADMISSION':'PROPOSED_NOT_EFFECTIVE','STRICT_SEPARATION_INSTANCES':0,
        'PASS_BOUNDED':[],'IMPLEMENTATION_GATE':'CLOSED','new_runtime_instances':0,'T0':None,'deadline':None,'R':None,
        'source_edits':0,'runtime_imports':0,'WSL_calls':0,'dynamic_tests':0,'fault_injections':0,'F1_runs':0,'F4_runs':0}
    save('PROVIDER_ROUTE_DECISION.json',decision)
    answers=[
        ('COUNTEREXAMPLE','仍成立于明确的零可用inode输入；静态源码轨迹，本轮原生故障执行0。'),
        ('PROVED','STOP_REQUEST首次发布先在root_private创建.publish.<ReceiverPID>.<32hex>；RootIPC106的新inode/目录metadata首先缺保障。'),
        ('BLOCKED','现有RootIPC/BC/预存文件/manager/host具有部分能力；当前合格物理提供者0，实际provider=null。'),
        ('UNRESOLVED','完整数据、inode、目录/rename、journal/COW/flush及host backing容量凭据缺席，数值均null。'),
        ('COUNTEREXAMPLE','现有close物理底线未保护，普通/外部共享写入可耗尽所需资源；主逻辑limit仅限制它自己的事件。'),
        ('PARTIAL','E核心稳定和staging条件式闭合，新增健康串行9路径稳定式7419+2ΣV；T/E/V、索引/见证和物理项仍null。'),
        ('PARTIAL','真实父协调者、Receiver、systemd和host具备不同观察能力；持续独立Receiver退出留存通道仍null。'),
        ('CONDITIONAL_PROVED','Launcher/Root死亡时存活Receiver与kernel/systemd尝试停止；父waitpid丢失后的精确状态继续UNKNOWN。'),
        ('PARTIAL','systemd管理STOP服务、coordinator检查其存活、admin后审角色缺席；均欠当前B1独立受保留的postmortem receipt。'),
        ('PROVED','已逐轴区分exit、raw code/status、PID/start/boot、unit InvocationID、payload组空和持久化；当前缺项继续UNKNOWN。'),
        ('CONDITIONAL_PROVED','ENOSPC破坏共享发布；EIO破坏持久确认；Root死亡需存活外部执行/观察主体。停止、回收、保存与封存各有独立结果。'),
        ('PROVED','需要新增物理保留与独立退出留存的TCB合同责任；既有主体可复用的方案须另证，新增常驻进程数量尚未选定。'),
        ('UNRESOLVED','新增权限/生命周期/身份/故障域责任明确；CPU/AS/任务/FD/IO/fsync/syscall/time各Δ待量化，费用不能默认0。'),
        ('CONDITIONAL_PROVED','同一backend和故障模型下，预分配WAL/受保护区域+标准observer/receipt的强G可逐项匹配候选保证与资源。'),
        ('PROVED','严格分离实例0，预测严格差距0，全部候选COVERED_BY_G，机制实现门CLOSED。'),
        ('BLOCKED','当前阻断维持B1_BLOCKED_BY_CLOSE_RESERVE；路线B决定没有授予实际provider资格或源码许可。'),
        ('PARTIAL','可提交scope、保留/见证职责和UNKNOWN边界的有限原则合同；所有含null的容量/部署/运行条款生效仍受阻。'),
        ('PROVED','建议审议有限工程原则；保留provider及全部数字；当前拒绝缺证生效、源码/服务/权限部署和动态执行；四类实际决定仍null。'),
        ('PROVED','停止原两文件直接实施与同冻结证据重复审查；选择路线B的合同准备，终止全部B1仅在用户拒绝新增TCB或新证证明不相容时另行决策。'),
        ('BLOCKED','还需完整容量修订及256/257矛盾处置、当批版本/运行时/启动/MR/资源资格证据、300/1800时间与完整资源界、独立源码及动态许可；F1/F4保持未运行。')]
    save('FINAL_TWENTY_ANSWERS.json',{'answers':[{'number':i,'status':status,'answer':answer} for i,(status,answer) in enumerate(answers,1)]})
    print(__import__('json').dumps({'derived':'SOURCE_BOUND_ONLY','providers':7,'qualified':0,'evidence_items':18,
        'witness_rows':8,'observers':6,'faults':7,'candidate_statements':3,'contract_clauses':25,'route':'B','source_runs':0}))


if __name__ == '__main__':
    main()
