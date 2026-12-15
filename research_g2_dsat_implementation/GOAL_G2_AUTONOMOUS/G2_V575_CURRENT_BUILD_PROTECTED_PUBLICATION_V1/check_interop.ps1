param([Parameter(Mandatory=$true)][string]$Base)
$ErrorActionPreference='Stop'
$dll=[IO.File]::ReadAllBytes((Join-Path $Base 'PublicationInterop.dll'))
$sha=[Security.Cryptography.SHA256]::Create()
try{$digest=([BitConverter]::ToString($sha.ComputeHash($dll))).Replace('-','').ToLowerInvariant()}finally{$sha.Dispose()}
if($dll.Length -ne 4096 -or $digest -cne 'baf0f085713010c1fc3879c7394e9eba232652139bcd1f48ed9d311ea46fb735'){throw 'INTEROP_SOURCE'}
$null=[Reflection.Assembly]::Load($dll)
$path=Join-Path $Base 'interop.fixed-two-byte.bin'
$f=[IO.FileStream]::new($path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::Read)
$f.Write([byte[]](65,66),0,2);$f.Flush($true)
$raw=[G2PublicationInteropV575]::Take($f.SafeFileHandle)
$closed=[G2PublicationInteropV575]::CloseHandle($raw)
if(-not $closed){throw 'EXPLICIT_FILE_CLOSE'}
$f.Dispose()
$event=[Threading.EventWaitHandle]::new($true,[Threading.EventResetMode]::ManualReset)
$raw=[G2PublicationInteropV575]::Take($event.SafeWaitHandle)
$signaled=[G2PublicationInteropV575]::WaitForSingleObject($raw,0) -eq 0
$eventClosed=[G2PublicationInteropV575]::CloseHandle($raw)
$event.Dispose()
$p=[Diagnostics.Process]::GetCurrentProcess()
$ref=$p.SafeHandle
$raw=[G2PublicationInteropV575]::Take($ref)
$pidRead=[G2PublicationInteropV575]::GetProcessId($raw)
$b=[G2PublicationInteropV575+FileTime]::new();$e=$b;$k=$b;$u=$b
$times=[G2PublicationInteropV575]::GetProcessTimes($raw,[ref]$b,[ref]$e,[ref]$k,[ref]$u)
$identityClosed=[G2PublicationInteropV575]::CloseHandle($raw)
$p.Dispose()
if(-not $signaled -or -not $eventClosed -or $pidRead -ne $PID -or -not $times -or -not $identityClosed){throw 'INTEROP_IDENTITY_OR_CLOSE'}
[pscustomobject]@{schema='g2-v575-interop-owned-control/1';file_close_returned=$closed;event_signaled=$signaled;event_close_returned=$eventClosed;self_pid=$pidRead;self_created=$b.Value.ToString();self_query_close_returned=$identityClosed;actual_target_child_creations=0;protected_writes=0;formal_native_starts=0} | ConvertTo-Json -Compress
