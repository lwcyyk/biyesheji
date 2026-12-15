from pathlib import Path
from hashlib import sha256
import json

HERE=Path(__file__).resolve().parent
prior=HERE/'publish_from_existing_console_v4.ps1'
body=prior.read_text(encoding='utf-8')
body=body.replace("if([IO.File]::Exists($cc02Intent)",
    "if($cc02Sid -cne 'S-1-5-21-3999791725-3004789629-844009965-1001'){throw 'V575_MANAGER_SID'}\nif([IO.File]::Exists($cc02Intent)")
body=body.replace('RawClosures=@();Readers=@();InteropReady=$false',
                  'RawClosures=@();Readers=@();InteropReady=$false;ReadRequests=0;ReadRequestCap=3145728')
body=body.replace('$raw=[IntPtr]::Zero;$transferred=$false',
                  '$raw=[IntPtr]::Zero;$transferred=$false;$nativeClosed=$false')
body=body.replace('        $raw=[IntPtr]::Zero\n    } catch {\n        $cc02Context.Capture=$stream',
                  '        $raw=[IntPtr]::Zero;$nativeClosed=$true\n    } catch {\n        $cc02Context.Capture=$stream')
body=body.replace('    } finally {if($raw -eq [IntPtr]::Zero){$stream.Dispose()}}',
                  '    } finally {if($nativeClosed){$stream.Dispose()}}')
body=body.replace('        $state.Task=$state.Stream.ReadAsync($state.Buffer,0,$state.Buffer.Length);$state.Reads++;$state.Requests+=4096',
    "        if($cc02Context.ReadRequests+4096 -gt $cc02Context.ReadRequestCap){throw 'V575_OUTER_REQUEST_CAP'}\n"
    '        $cc02Context.ReadRequests+=4096\n'
    '        $state.Task=$state.Stream.ReadAsync($state.Buffer,0,$state.Buffer.Length);$state.Reads++;$state.Requests+=4096')
body=body.replace('                    $state.Task=$state.Stream.ReadAsync($state.Buffer,0,$state.Buffer.Length);$state.Reads++;$state.Requests+=4096',
    "                    if($cc02Context.ReadRequests+4096 -gt $cc02Context.ReadRequestCap){throw 'V575_OUTER_REQUEST_CAP'}\n"
    '                    $cc02Context.ReadRequests+=4096\n'
    '                    $state.Task=$state.Stream.ReadAsync($state.Buffer,0,$state.Buffer.Length);$state.Reads++;$state.Requests+=4096')
# Replacement 1 matches both indentations, so assert every submit has one gate.
assert body.count('ReadAsync(')==2
assert body.count('ReadRequestCap){throw')==2
anchor="    if($value.state -cne 'PASS_PUBLICATION_CURRENT_FIVE_ONLY'"
point=body.index(anchor)
join='''    $childValue=[Text.UTF8Encoding]::new($false,$true).GetString($stdout)|ConvertFrom-Json
    $childCanonical=ConvertTo-Json -InputObject $childValue -Depth 16 -Compress
    $fileCanonical=ConvertTo-Json -InputObject $value -Depth 16 -Compress
    if($childCanonical -cne $fileCanonical){throw 'V575_CHILD_STDOUT_RECEIPT_MISMATCH'}
'''
body=body[:point]+join+body[point:]
body=body.replace('outer_wait_calls=$cc02Context.WorkCalls;',
                  'outer_wait_calls=$cc02Context.WorkCalls;outer_read_requests=$cc02Context.ReadRequests;')
current=HERE/'publish_from_existing_console_v5.ps1'
with current.open('x',encoding='utf-8',newline='\n') as out:out.write(body)
def ref(path):
    data=path.read_bytes();return {'path':str(path),'bytes':len(data),'sha256':sha256(data).hexdigest()}
old=ref(prior);new=ref(current)
text=(HERE/'SITE_COMMAND_V4.md').read_text(encoding='utf-8')
text=text.replace(str(prior),str(current)).replace(str(old['bytes']),str(new['bytes'])).replace(old['sha256'],new['sha256'])
with (HERE/'SITE_COMMAND_V5.md').open('x',encoding='utf-8',newline='\n') as out:out.write(text)
package=json.loads((HERE/'package.frozen.v4.json').read_text(encoding='utf-8'))
package.update(schema='g2-v575-publication-package/5',wrapper=new,site_command=ref(HERE/'SITE_COMMAND_V5.md'),
    outer_stream_request_cap=3145728,outer_stream_payload_caps=[16384,8192],
    mutable_receipt_provenance='complete successful child stdout object equality before protected SHA witness',
    pretransfer_writer_failure='retain stream intact; dispose only after confirmed native close',
    external_loader_scope='runs before internal registry; any loader failure prevents publisher execution and is observed through real terminal/EOF; full bootstrap resource closure remains separate')
with (HERE/'package.frozen.v5.json').open('x',encoding='utf-8') as out:json.dump(package,out,ensure_ascii=True,indent=2)
print(json.dumps({'wrapper':new,'package':ref(HERE/'package.frozen.v5.json')},ensure_ascii=True))
