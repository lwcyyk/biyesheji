"""Ephemeral read-only platform collector, supplied to Python on stdin.

No DCL imports, filesystem writes, service actions, allocation tests or models.
READ1_EXPECTED is injected by the host as immutable input data before this file.
"""
import base64
import hashlib
import json
import os
import resource
import signal
import stat
import subprocess
import sys
import time

resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456))
resource.setrlimit(resource.RLIMIT_CPU,(40,40))
signal.alarm(100)
started=time.monotonic();sequence=0;command_count=0

def ro(path,cap=4194304):
    flags=os.O_RDONLY|os.O_CLOEXEC|getattr(os,'O_NOATIME',0)
    fd=os.open(path,flags)
    try:
        chunks=[];size=0
        while True:
            block=os.read(fd,min(65536,cap-size+1))
            if not block:break
            size+=len(block)
            if size>cap:raise ValueError('READ_ONLY_FILE_CAP')
            chunks.append(block)
        return b''.join(chunks)
    finally:os.close(fd)

BOOT=ro('/proc/sys/kernel/random/boot_id',128).decode().strip()
IDENTITY={'uid':os.getuid(),'euid':os.geteuid(),'gid':os.getgid(),'groups':os.getgroups(),
    'pid':os.getpid(),'ppid':os.getppid(),'boot_id':BOOT,'exe':os.readlink('/proc/self/exe'),
    'kernel':os.uname().release,'python':sys.version,'PID1':ro('/proc/1/comm',128).decode().strip()}

def emit(kind,data):
    global sequence
    sequence+=1
    print(json.dumps({'sequence':sequence,'kind':kind,'identity':IDENTITY,'boot_id':BOOT,
        'utc_ns':time.time_ns(),'boottime':time.clock_gettime(time.CLOCK_BOOTTIME),'data':data},
        ensure_ascii=True,separators=(',',':')),flush=True)

def command(argv,purpose,timeout=4):
    global command_count
    command_count+=1
    if command_count>40 or time.monotonic()-started>=90:raise RuntimeError('QUERY_WINDOW_LIMIT')
    before=time.time_ns();tick=time.monotonic();error=None
    try:
        p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
            timeout=min(timeout,max(.1,90-(time.monotonic()-started))))
        out,err,code=p.stdout,p.stderr,p.returncode
    except subprocess.TimeoutExpired as exc:out,err,code,error=exc.stdout or b'',exc.stderr or b'',None,'QUERY_TIMEOUT'
    except OSError as exc:out,err,code,error=b'',str(exc).encode(),None,type(exc).__name__
    if len(out)+len(err)>1048576:raise RuntimeError('QUERY_OUTPUT_CAP')
    after_boot=ro('/proc/sys/kernel/random/boot_id',128).decode().strip()
    row={'argv':argv,'purpose':purpose,'start_utc_ns':before,'end_utc_ns':time.time_ns(),
        'elapsed_seconds':time.monotonic()-tick,'boot_id_start':BOOT,'boot_id_end':after_boot,
        'exit_code':code,'error':error,'stdout_b64':base64.b64encode(out).decode(),
        'stderr_b64':base64.b64encode(err).decode(),'stdout_sha256':hashlib.sha256(out).hexdigest(),
        'stderr_sha256':hashlib.sha256(err).hexdigest(),'stdout_bytes':len(out),'stderr_bytes':len(err)}
    emit('COMMAND',row)
    if after_boot!=BOOT:raise RuntimeError('BOOT_ID_CHANGED')
    return code,out,err

def path_info(path):
    try:
        s=os.lstat(path);v=os.statvfs(path)
        return {'path':path,'exists':True,'uid':s.st_uid,'gid':s.st_gid,'mode':oct(stat.S_IMODE(s.st_mode)),
            'device':s.st_dev,'inode':s.st_ino,'bytes':s.st_size,'blocks512':s.st_blocks,
            'allocated_bytes':s.st_blocks*512,'nlink':s.st_nlink,'regular':stat.S_ISREG(s.st_mode),
            'directory':stat.S_ISDIR(s.st_mode),'symlink':stat.S_ISLNK(s.st_mode),
            'statvfs':{name:getattr(v,name) for name in ('f_blocks','f_bfree','f_bavail','f_frsize','f_files','f_ffree','f_favail','f_flag','f_bsize')},
            'sample_ns':time.time_ns()}
    except FileNotFoundError:return {'path':path,'exists':False,'sample_ns':time.time_ns()}

def execute():
    emit('IDENTITY',IDENTITY)
    code,out,err=command(['/usr/bin/systemctl','list-units','--all','--no-pager','--no-legend','dclr6*'],
        'First check: any unexpected DCL service running')
    if code!=0:raise RuntimeError('DCL_SERVICE_STATE_UNRESOLVED')
    active=[]
    for line in out.decode(errors='replace').splitlines():
        fields=line.replace('●','').split()
        if len(fields)>=4 and fields[0].endswith('.service') and fields[2] in ('active','activating','reloading','deactivating'):
            active.append(fields[:4])
    processes=[]
    for name in sorted(os.listdir('/proc')):
        if not name.isdigit():continue
        try:
            raw=ro('/proc/'+name+'/cmdline',65536)
            if b'/var/lib/dcl-r6/' in raw and any(token in raw for token in (b'guard.py',b'run_batch.py',b'boot_continuity.py')):
                processes.append({'pid':int(name),'cmdline_b64':base64.b64encode(raw).decode()})
        except (FileNotFoundError,ProcessLookupError):pass
    emit('DCL_STARTUP_CHECK',{'active_DCL_services':active,'DCL_processes':processes})
    if active or processes:raise RuntimeError('UNEXPECTED_DCL_AUTOSTART')
    checked=[]
    for item in READ1_EXPECTED['runtime_files']:
        raw=ro(item['path'],16777216);actual=hashlib.sha256(raw).hexdigest()
        checked.append({'path':item['path'],'expected_sha256':item['sha256'],'actual_sha256':actual,'bytes':len(raw),'match':actual==item['sha256']})
        if actual!=item['sha256']:
            emit('RUNTIME_HASHES',{'checks':checked});raise RuntimeError('RUNTIME_DIGEST_MISMATCH')
    emit('RUNTIME_HASHES',{'checks':checked})
    source_checks=[]
    for rel,expected in READ1_EXPECTED['source_hashes'].items():
        path='/var/lib/dcl-r6/ra01/src/'+rel;actual=hashlib.sha256(ro(path)).hexdigest()
        source_checks.append({'path':path,'sha256':actual,'match':actual==expected})
        if actual!=expected:
            emit('SOURCE_HASHES',{'checks':source_checks});raise RuntimeError('SOURCE_DIGEST_MISMATCH')
    emit('SOURCE_HASHES',{'checks':source_checks})
    command(['/usr/bin/systemctl','--version'],'systemd version')
    command(['/usr/bin/systemctl','list-unit-files','--no-pager','dclr6*'],'DCL configured unit enable/static state')
    code,root_raw,_=command(['/usr/bin/findmnt','--json','-T','/','-o','TARGET,SOURCE,FSTYPE,OPTIONS'],'root mount identity/options')
    root_mount=json.loads(root_raw)['filesystems'][0] if code==0 else None
    emit('ROOT_MOUNT',root_mount)
    command(['/usr/bin/df','-B1','-T','/'],'root byte capacity snapshot')
    command(['/usr/bin/df','-i','/'],'root inode snapshot')
    command(['/usr/bin/stat','-f','/'],'root filesystem stat')
    command(['/bin/cat','/proc/mounts'],'all current mount types/options')
    command(['/bin/cat','/proc/self/mountinfo'],'kernel mount identities')
    command(['/bin/cat','/proc/filesystems'],'registered filesystem interfaces')
    command(['/usr/bin/lsblk','--json','--bytes','-o','NAME,PATH,TYPE,FSTYPE,SIZE,MOUNTPOINTS,RO,PKNAME'],'guest block mapping')
    root='/var/lib/dcl-r6/batch14'
    paths=['/',root,root+'/inputs',root+'/inputs/root_private',root+'/inputs/root_private/boot',
        root+'/out','/var/lib/dcl-r6/ra01','/mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle/DCL-R6-RuntimeAdapt-Fix/authorization/batch14-r1']
    path_rows=[]
    for path in paths:
        row=path_info(path);path_rows.append(row)
        if row['exists']:command(['/usr/bin/findmnt','--json','-T',path,'-o','TARGET,SOURCE,FSTYPE,OPTIONS'],'actual filesystem for '+path)
    emit('KEY_PATHS',path_rows)
    files=[root+'/out/visits.bin',root+'/out/visits.bin.intent.json',root+'/out/visits.bin.journal.jsonl',
        root+'/out/STOP_REQUEST.json',root+'/inputs/CLOSED.json',root+'/inputs/STOP_ARMED.json',
        root+'/inputs/c09_lifecycle.lock',root+'/inputs/root_private/c09_events.jsonl',
        root+'/inputs/root_private/boot/activation.lock',root+'/inputs/root_private/boot/activation.json',
        root+'/inputs/root_private/boot/mr_close.lock',root+'/inputs/root_private/boot/mr_close_state.json']
    emit('EXISTING_OBJECTS',[path_info(p) for p in files])
    directory_rows=[]
    for path in (root+'/inputs',root+'/inputs/root_private',root+'/inputs/root_private/boot',root+'/out'):
        try:
            names=sorted(os.listdir(path));selected=[name for name in names if name.startswith(('.publish.','.bc.','waitpid_','mr_')) or 'reserv' in name.lower() or 'quota' in name.lower()]
            directory_rows.append({'path':path,'entries':len(names),'selected':[path_info(path+'/'+n) for n in selected[:256]],'selected_truncated':len(selected)>256})
        except FileNotFoundError:directory_rows.append({'path':path,'exists':False})
    emit('RELEVANT_DIRECTORY_OBJECTS',directory_rows)
    if root_mount and root_mount['fstype']=='ext4' and root_mount['source'].startswith('/dev/'):
        device=root_mount['source'].split('[')[0]
        if os.path.isfile('/usr/sbin/dumpe2fs'):command(['/usr/sbin/dumpe2fs','-h',device],'read-only ext4 superblock/reserved block/inode features')
        elif os.path.isfile('/usr/sbin/tune2fs'):command(['/usr/sbin/tune2fs','-l',device],'read-only ext4 superblock information')
        else:emit('TOOL_ABSENT',{'purpose':'ext4 superblock','installation_attempted':False})
    else:emit('SUPERBLOCK_QUERY',{'reason':'selected root filesystem is not supported ext4 target; no modifying fallback'})
    props='Id,LoadState,UnitFileState,InvocationID,ActiveState,SubState,Result,MainPID,ExecMainPID,ExecMainCode,ExecMainStatus,ControlGroup,TasksCurrent,KillMode,TimeoutStopUSec,LimitAS,TasksMax,FragmentPath'
    command(['/usr/bin/systemctl','show','--no-pager','--property='+props,'dclr6batch14-stop.service','dclr6batch14.slice','dclr6lc01.service'],
        'actual known STOP/slice/legacy unit observations, no service actions')
    group='/sys/fs/cgroup/dclr6batch14.slice'
    emit('PAYLOAD_CGROUP',{'path':group,'exists':os.path.isdir(group),
        'events':ro(group+'/cgroup.events',65536).decode() if os.path.isfile(group+'/cgroup.events') else None})
    emit('PREALLOCATION_INTERFACE',{'Python_posix_fallocate_present':hasattr(os,'posix_fallocate'),
        'allocation_interface_called':False,'source_cursor':'proposed B1 cursor has no writer in frozen implementation'})
    quota='/usr/bin/quota'
    if os.path.isfile(quota):
        for uid in ('0','999'):
            code,out,err=command([quota,'-v','-u',uid],'read existing user quota, no sudo')
            if code and any(x in (out+err).lower() for x in (b'permission denied',b'operation not permitted')):
                raise PermissionError('QUOTA_QUERY_DENIED')
    else:emit('QUOTA_TOOL',{'installed':False,'queried':False,'installation_attempted':False})
    emit('COMPLETE',{'command_count':command_count,'Linux_file_writes':0,'service_actions':0,'DCL_imports':0,
        'models_executed':0,'elapsed_seconds':time.monotonic()-started,'rusage_self':list(resource.getrusage(resource.RUSAGE_SELF)),
        'rusage_children':list(resource.getrusage(resource.RUSAGE_CHILDREN)),'FD_count_end':len(os.listdir('/proc/self/fd'))})

try:execute()
except BaseException as exc:
    emit('EARLY_STOP',{'reason':type(exc).__name__,'detail':str(exc),'command_count':command_count,
        'service_or_configuration_repair':False,'Linux_file_writes':0})
