param([Parameter(Mandatory=$true)][string]$Base)
$ErrorActionPreference='Stop'
$bytes=[IO.File]::ReadAllBytes((Join-Path $Base 'PublicationInterop.dll'))
$sha=[Security.Cryptography.SHA256]::Create()
try{$digest=([BitConverter]::ToString($sha.ComputeHash($bytes))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
if($digest -cne 'baf0f085713010c1fc3879c7394e9eba232652139bcd1f48ed9d311ea46fb735'){throw 'INTEROP_BINDING'}
$null=[Reflection.Assembly]::Load($bytes)
$psi=[Diagnostics.ProcessStartInfo]::new()
$psi.FileName='C:\Program Files\Python314\python.exe'
$psi.Arguments='-I -S -B -u -X utf8 -c "import sys;sys.stdout.buffer.write(b''SYNTHETIC_A''*700);sys.stderr.buffer.write(b''SYNTHETIC_B''*300)"'
$psi.UseShellExecute=$false;$psi.CreateNoWindow=$true;$psi.WindowStyle=[Diagnostics.ProcessWindowStyle]::Hidden
$psi.RedirectStandardOutput=$true;$psi.RedirectStandardError=$true
$p=[Diagnostics.Process]::new();$p.StartInfo=$psi
if(-not $p.Start()){throw 'FIXTURE_START'}
$original=[G2PublicationInteropV575]::Take($p.SafeHandle)
$born=[G2PublicationInteropV575+FileTime]::new();$ended=$born;$k=$born;$u=$born
if(-not [G2PublicationInteropV575]::GetProcessTimes($original,[ref]$born,[ref]$ended,[ref]$k,[ref]$u)){throw 'FIXTURE_BIRTH'}
$childPid=[G2PublicationInteropV575]::GetProcessId($original)
$created=$born.Value.ToString()
$job=$false
if(-not [G2PublicationInteropV575]::IsProcessInJob($original,[IntPtr]::Zero,[ref]$job)){throw 'FIXTURE_JOB'}
$lanes=@()
foreach($stream in @($p.StandardOutput.BaseStream,$p.StandardError.BaseStream)) {
    $lane=[pscustomobject]@{Stream=$stream;Buffer=[byte[]]::new(4096);Bytes=[IO.MemoryStream]::new();Task=$null;Eof=$false;Reads=0}
    $lane.Task=$stream.ReadAsync($lane.Buffer,0,4096);$lane.Reads++;$lanes+=,$lane
}
$terminal=$false
for($poll=0;$poll -lt 100;$poll++) {
    foreach($lane in $lanes) {
        if(-not $lane.Eof -and $lane.Task.IsCompleted) {
            $n=$lane.Task.GetAwaiter().GetResult()
            if($n -eq 0){$lane.Eof=$true}else{
                if($lane.Bytes.Length+$n -gt 8192){throw 'FIXTURE_CAP'}
                $lane.Bytes.Write($lane.Buffer,0,$n);$lane.Task=$lane.Stream.ReadAsync($lane.Buffer,0,4096);$lane.Reads++
            }
        }
    }
    if([G2PublicationInteropV575]::WaitForSingleObject($original,100) -eq 0){$terminal=$true}
    if($terminal -and $lanes[0].Eof -and $lanes[1].Eof){break}
}
if(-not $terminal -or -not $lanes[0].Eof -or -not $lanes[1].Eof){throw 'FIXTURE_TERMINAL_EOF'}
$exitCode=[uint32]0
if(-not [G2PublicationInteropV575]::GetExitCodeProcess($original,[ref]$exitCode) -or $exitCode -ne 0){throw 'FIXTURE_EXIT'}
if(-not [G2PublicationInteropV575]::GetProcessTimes($original,[ref]$born,[ref]$ended,[ref]$k,[ref]$u) -or $born.Value.ToString() -cne $created -or $ended.Value -eq 0){throw 'FIXTURE_ORIGINAL_ID'}
$data=@($lanes[0].Bytes.ToArray(),$lanes[1].Bytes.ToArray())
if([Text.Encoding]::ASCII.GetString($data[0]) -cne ('SYNTHETIC_A'*700) -or [Text.Encoding]::ASCII.GetString($data[1]) -cne ('SYNTHETIC_B'*300)){throw 'FIXTURE_FIXED_BYTES'}
foreach($lane in $lanes){$h=[G2PublicationInteropV575]::Take($lane.Stream.SafeFileHandle);if(-not [G2PublicationInteropV575]::CloseHandle($h)){throw 'FIXTURE_PIPE_CLOSE'};$lane.Stream.Dispose()}
if(-not [G2PublicationInteropV575]::CloseHandle($original)){throw 'FIXTURE_ORIGINAL_CLOSE'}
$p.Dispose()
[pscustomobject]@{schema='g2-v575-original-and-dual-stream-ordinary-control/1';child_pid=$childPid;child_created=$created;child_exited=$ended.Value.ToString();exit=0;terminal=$terminal;stdout_eof=$lanes[0].Eof;stderr_eof=$lanes[1].Eof;stdout_bytes=$data[0].Length;stderr_bytes=$data[1].Length;stdout_reads=$lanes[0].Reads;stderr_reads=$lanes[1].Reads;original_native_close_returned=$true;both_pipe_native_close_returned=$true;child_in_tool_job=$job;scope='ordinary fixed-data API compatibility control only';actual_fixture_child_starts=1;protected_writes=0;formal_native_starts=0}|ConvertTo-Json -Compress
