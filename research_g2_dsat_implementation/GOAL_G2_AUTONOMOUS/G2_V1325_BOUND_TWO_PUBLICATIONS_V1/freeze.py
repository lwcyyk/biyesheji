from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1323_PARTIAL_LEDGER_V1.json","1f8c0421f78f43e572bb1cf8d3690f0b6112121c1f40eb29ed72b5c67ebfec1b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1323'
assert prior['acceptance']['sha256']=='5f6a0a15d2e33264ea9bb18eabe2ac06ad698dcae4f7e28ac4f951d5711f40e3'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import re
scope=checked(HERE/'SCOPE.md','b465a30f2fbd49fd901ba7d0458b63a72c6568183d08ebb27b00221f657416b7')
old=a['V1010_bound_console_combined_handoff']['combined_entry']
assert old['sha256']=='79521700d72012ef832544954239c99a91b82525eb1d055ea2b0d1c8abb8b208'
original=read(old).decode()
first=checked(ROOT/'G2_V1324_NATIVE_CHECKPOINT_AND_BINDER_PUBLICATION_V1'/'package.frozen.json','1b62f95e5251b61519b42734a62e88320c4d79f83d984dbd7bb1fe80690603b9')
second=a['r47_V1273_V1274_pair_publication_preparation']['frozen']
assert second['sha256']=='f9548ae27b5f927c90959ba84a1dfd04d9ee69d1b0b3904653f2216db0fa498c'
packages={'V1324':first,'V1274':second}
host=doc(first)['host']
source_bytes=0;targets=[];tested_paths=[]
for role,ref0 in packages.items():
    package=doc(ref0)
    for key in ('wrapper','publisher','inputs','ordinary_preflight','site_command','framework_parser'):
        read(package[key])
    prefix=Path(ref0['path']).parent
    assert package['state']=='AWAITING_BOUND_ADMIN_CONSOLE' and package['host']==host
    assert package['automatic_retries']==package['publication_starts']==package['ordinary_preflight_attempts_remaining']==0
    assert package['maximum_publication_attempts']==package['publication_attempts_remaining']==package['independent_readback_remaining']==1
    assert not package['formal_dispatch_allowed'] and package['formal_native_starts']==0 and package['formal_native_remaining']==1
    assert host['pid']==14520 and host['created']=='134413599898703617'
    size=4 if role=='V1324' else 2
    rows=doc(package['inputs'])['entries']
    assert len(rows)==package['maximum_code_creations']==len(package['protected_targets'])==size
    for r,t in zip(rows,package['protected_targets'],strict=True):
        assert r['protected_target']==t and r['desired_disposition']=='CREATE_NEW_ONLY'
        source_bytes+=len(read(r['frozen_source']))
    targets.extend(package['protected_targets'])
    assert doc(package['ordinary_preflight'])['state']=='PASS_ORDINARY_PREPUBLICATION_SOURCE_ONLY'
    assert Path(package['wrapper']['path'])==prefix/'publish_from_existing_console.ps1'
    for p in (Path(package['protected_exit']),*[Path(z) for z in package['protected_targets']],
        *[prefix/name for name in ('publisher.outer.intent.json','publication.journal.jsonl','publication.actual.json',
                               'publisher.stdout.raw','publisher.stderr.raw','independent_readback.actual.json')]):
        try:p.lstat()
        except FileNotFoundError:tested_paths.append(str(p))
        else:raise RuntimeError('EXISTING_ATTEMPT_PRESERVED:'+str(p))
assert len(set(tested_paths))==len(tested_paths)==20 and len(set(targets))==6 and source_bytes==374327
def keep(name,raw):
    p=HERE/name
    if p.exists():assert p.read_bytes()==raw
    else:create(p,raw)
    return ref(p,raw)

# Reuse the validated V1010 two-package handoff, with both packages pinned and both sets checked before invocation.
main=original.replace('V1010','V1325')
preamble=main[:main.index("function Read-V1325Pinned")]
read_fn=main[main.index("function Read-V1325Pinned"):main.index("$g2Root=")]
rootline=next(line for line in main.splitlines() if line.startswith('$g2Root='))
assert rootline=="$g2Root='"+str(ROOT)+"'"
records=[]
for version,q in packages.items():
    records.append("    [pscustomobject]@{id='"+version+"';directory='"+Path(q['path']).parent.name+
        "';length="+str(q['bytes'])+";sha256='"+q['sha256']+"';files="+str(len(doc(q)['protected_targets']))+"}")
pairs='$releases=@(\n'+',\n'.join(records)+'\n)\n'
check="""function Get-V1325FrozenInputs {
    foreach($release in $releases){
        $dir=Join-Path $g2Root $release.directory
        $package=Read-V1325Pinned (Join-Path $dir 'package.frozen.json') $release.length $release.sha256 | ConvertFrom-Json
        if($package.host.pid -ne 14520 -or $package.host.created -cne '134413599898703617' -or
           $package.publication_attempts_remaining -ne 1 -or $package.maximum_publication_attempts -ne 1 -or
           $package.independent_readback_remaining -ne 1 -or $package.publication_starts -ne 0 -or
           $package.ordinary_preflight_attempts_remaining -ne 0 -or $package.automatic_retries -ne 0 -or
           $package.formal_native_starts -ne 0 -or $package.formal_native_remaining -ne 1 -or
           $package.formal_dispatch_allowed -or $package.state -cne 'AWAITING_BOUND_ADMIN_CONSOLE' -or
           $package.maximum_code_creations -ne $release.files -or $package.maximum_independent_exit_creations -ne 1){
            throw ($release.id + '_FROZEN_SCOPE')
        }
        $targets=@($package.protected_targets)
        if($targets.Count -ne $release.files){throw ($release.id + '_TARGETS')}
        $evidence=@('publisher.outer.intent.json','publication.journal.jsonl','publication.actual.json',
                    'publisher.stdout.raw','publisher.stderr.raw','independent_readback.actual.json')
        $receipts=@(foreach($leaf in $evidence){Join-Path $dir $leaf})
        foreach($path in @($package.protected_exit)+$targets+$receipts){
            if(Test-Path -LiteralPath $path){throw ($release.id + '_EXISTING_ATTEMPT_PRESERVED')}
        }
        if($package.wrapper.path -cne (Join-Path $dir 'publish_from_existing_console.ps1') -or
           $package.publisher.path -cne (Join-Path $dir 'publish_frozen.py') -or
           $package.inputs.path -cne (Join-Path $dir 'inputs.json') -or
           $package.ordinary_preflight.path -cne (Join-Path $dir 'ordinary_preflight.actual.json') -or
           $package.expected_site_success_marker -cne ($release.id + '_PUBLICATION_TERMINAL_EVIDENCE_READY')){
            throw ($release.id + '_FROZEN_ENTRY')
        }
        $null=Read-V1325Pinned $package.publisher.path $package.publisher.bytes $package.publisher.sha256
        $check=Read-V1325Pinned $package.ordinary_preflight.path $package.ordinary_preflight.bytes $package.ordinary_preflight.sha256 | ConvertFrom-Json
        $set=Read-V1325Pinned $package.inputs.path $package.inputs.bytes $package.inputs.sha256 | ConvertFrom-Json
        if($check.state -cne 'PASS_ORDINARY_PREPUBLICATION_SOURCE_ONLY' -or $check.protected_writes -ne 0 -or
           $set.entries.Count -ne $release.files -or $set.create_new_per_leaf -ne 1 -or $set.automatic_retries -ne 0){
           throw ($release.id + '_PREPARATION_MISMATCH')
        }
        for($i=0;$i -lt $release.files;$i++){
            $row=$set.entries[$i]
            if($row.desired_disposition -cne 'CREATE_NEW_ONLY' -or $row.protected_target -cne $targets[$i]){throw ($release.id + '_NOT_NEW')}
            $file=$row.frozen_source
            $s=[IO.File]::OpenRead($file.path)
            try {
                if($s.Length -ne $file.bytes -or $s.Length -lt 1 -or $s.Length -gt 131072 -or
                   (Get-FileHash -InputStream $s -Algorithm SHA256).Hash -ine $file.sha256){throw ($release.id + '_CANDIDATE_BYTES')}
            } finally { $s.Dispose() }
        }
        $source=Read-V1325Pinned $package.wrapper.path $package.wrapper.bytes $package.wrapper.sha256
        if($source.Length -gt 0 -and $source[0] -eq [char]0xfeff){$source=$source.Substring(1)}
        $tok=$null
        $bad=$null
        $null=[System.Management.Automation.Language.Parser]::ParseInput($source,[ref]$tok,[ref]$bad)
        if($bad.Count -ne 0){throw ($release.id + '_WRAPPER_PARSE')}
        [pscustomobject]@{id=$release.id;sha=$package.wrapper.sha256;source=$source;expected=$package.expected_site_success_marker}
    }
}
"""
# Separate the pure input inspection function from the actual site code.
readonly=read_fn+rootline+'\n'+pairs+check
invoke=main[main.index('foreach($plan in $plans){'):]
entry=preamble+readonly+"""$frozen=@(Get-V1325FrozenInputs)
if($frozen.Count -ne 2 -or $frozen[0].id -cne 'V1324' -or $frozen[1].id -cne 'V1274'){throw 'V1325_SEQUENCE'}
$plans=foreach($item in $frozen){
    [pscustomobject]@{id=$item.id;sha=$item.sha;script=[ScriptBlock]::Create($item.source);expected=$item.expected}
}
"""+invoke
assert 'V1010' not in entry and entry.count('$results=@(& $plan.script -ExpectedWrapperSha256 $plan.sha)')==1
assert 'V1325_CONSOLE_INSTANCE_CHANGED' in preamble and '$PID -ne 14520' in preamble
assert '[ScriptBlock]::Create' not in readonly and '& $' not in readonly
entry_bytes=entry.encode('utf-8-sig')
assert len(entry_bytes)<32768
entry_ref=ref(HERE/'run_once.ps1',entry_bytes)
line="$f='"+entry_ref['path']+"'; $h='"+entry_ref['sha256']+"'; $s=[IO.File]::OpenRead($f); try { if($s.Length -ne "+str(len(entry_bytes))+" -or (Get-FileHash -InputStream $s -Algorithm SHA256).Hash -ine $h){throw 'V1325_SOURCE_CHANGED'}; & $f } finally { $s.Dispose() }"
guide="""# 现场一次交接

两项都未执行时，在原管理员 Windows PowerShell 窗口 PID 14520 复制下面整行一次。入口先校验两项输入和既有记录，随后依次运行 V1324 和 V1274。若以前已执行任一单项，请保留已有回证，跳过本合并入口。

```powershell
"""+line+"""
```

回传两个末行标记即可。有报错请原样保留、停止并回传。当前仅发布四份 Native 和两份 R47 源码，各有独立的退出回证。没有正式派发。请勿再执行单项发布指令。
"""

assert keep('run_once.ps1',entry_bytes)==entry_ref
guide_ref=keep('SITE_COMMAND.md',guide.encode())
# Pure verification statements only. No site invocation or wrapper ScriptBlock in this file.
check_only="$ErrorActionPreference='Stop'\nSet-StrictMode -Version 3\n"+readonly+"""
$verified=@(Get-V1325FrozenInputs)
if($verified.Count -ne 2 -or $verified[0].id -cne 'V1324' -or $verified[1].id -cne 'V1274'){throw 'V1325_SEQUENCE'}
[pscustomobject]@{state='READONLY_BOTH_INPUTS';edition=$PSVersionTable.PSEdition;version=$PSVersionTable.PSVersion.ToString();first=$verified[0].sha;second=$verified[1].sha;candidate_count=6;role_starts=0;publication_starts=0} | ConvertTo-Json -Compress
"""
assert '[ScriptBlock]::Create' not in check_only and '& $' not in check_only
readonly_ref=keep('check_inputs.ps1',check_only.encode('utf-8-sig'))
print(json.dumps([entry_ref,guide_ref,readonly_ref]))
