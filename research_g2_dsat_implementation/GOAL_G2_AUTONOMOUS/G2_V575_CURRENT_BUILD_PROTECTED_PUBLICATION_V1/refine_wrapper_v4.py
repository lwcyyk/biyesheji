from pathlib import Path
from hashlib import sha256
import json

HERE=Path(__file__).resolve().parent
path=HERE/'publish_from_existing_console_v3.ps1'
body=path.read_text(encoding='utf-8')
init="$cc02Context=[pscustomobject]@{Process=$null;Original=[IntPtr]::Zero;OriginalClosed=$false;Capture=$null;Streams=@();Terminal=$false;Retained=$false;Issue=$null;WorkCalls=0;TailCalls=0;RawClosures=@()}\n$global:G2V575PublicationCustody=$cc02Context\n"
assert body.count(init)==1
body=body.replace(init,'')
init=init.replace('RawClosures=@()','RawClosures=@();Readers=@();InteropReady=$false')
point=body.index('function Read-CC02Exact')
close='''function Close-CC02Reader($Reader) {
    $raw=[IntPtr]::Zero
    try {
        if($cc02Context.InteropReady) {
            $raw=[G2PublicationInteropV575]::Take($Reader.SafeFileHandle)
            if(-not [G2PublicationInteropV575]::CloseHandle($raw)){
                $cc02Context.RawClosures+=,$raw;throw 'V575_READER_NATIVE_CLOSE_UNKNOWN'
            }
            $raw=[IntPtr]::Zero
        }
        $Reader.Dispose()
        $cc02Context.Readers=@($cc02Context.Readers|Where-Object {-not [Object]::ReferenceEquals($_,$Reader)})
    } catch {
        $cc02Context.Retained=$true
        throw
    }
}
'''
body=body[:point]+init+close+body[point:]
body=body.replace("    $b=[byte[]]::new($Length)","    $cc02Context.Readers+=,$f\n    $b=[byte[]]::new($Length)")
body=body.replace('    } finally {$f.Dispose()}','    } finally {Close-CC02Reader $f}')
body=body.replace('$null=[Reflection.Assembly]::Load($cc02InteropBytes)',
                  '$null=[Reflection.Assembly]::Load($cc02InteropBytes)\n$cc02Context.InteropReady=$true')
body=body.replace("    try {\n        if($f.Length -gt 16384", "    $cc02Context.Readers+=,$f\n    try {\n        if($f.Length -gt 16384")
body=body.replace('    }finally{$f.Dispose()}', '    }finally{Close-CC02Reader $f}')
body=body.replace("    'V575_PUBLICATION_TERMINAL_EVIDENCE_READY'", """    foreach($state in $cc02Context.Streams){$state.Bytes.Dispose();$state.Bytes=$null;$state.Buffer=$null;$state.Task=$null}
    $cc02Context.Capture=$null
    'V575_PUBLICATION_TERMINAL_EVIDENCE_READY'""")
new=HERE/'publish_from_existing_console_v4.ps1'
with new.open('x',encoding='utf-8',newline='\n') as out:out.write(body)
def ref(path):
    data=path.read_bytes();return {'path':str(path),'bytes':len(data),'sha256':sha256(data).hexdigest()}
wrapper=ref(new)
old_command=(HERE/'SITE_COMMAND_V3.md').read_text(encoding='utf-8')
prior=ref(path)
new_command=old_command.replace(str(path),str(new)).replace(str(prior['bytes']),str(wrapper['bytes'])).replace(prior['sha256'],wrapper['sha256'])
with (HERE/'SITE_COMMAND_V4.md').open('x',encoding='utf-8',newline='\n') as out:out.write(new_command)
package=json.loads((HERE/'package.frozen.v3.json').read_text(encoding='utf-8'))
package.update(schema='g2-v575-publication-package/4',wrapper=wrapper,site_command=ref(HERE/'SITE_COMMAND_V4.md'),
               wrapper_reader_scope='tracked stream references; explicit CloseHandle after interop setup; early bootstrap managed Dispose failures remain tracked',
               retained_unknown='existing console globals own original process, stream tasks, raw uncertain handles and failed reader/writer objects')
with (HERE/'package.frozen.v4.json').open('x',encoding='utf-8') as out:json.dump(package,out,ensure_ascii=True,indent=2)
print(json.dumps({'wrapper':wrapper,'package':ref(HERE/'package.frozen.v4.json')},ensure_ascii=True))
