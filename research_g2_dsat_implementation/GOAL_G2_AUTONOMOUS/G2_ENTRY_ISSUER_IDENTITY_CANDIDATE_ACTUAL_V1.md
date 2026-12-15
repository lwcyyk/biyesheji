# Entry source-issuer identity candidate

A new workspace Entry candidate can bind a source-issuer query/wait handle to a PID, creation FILETIME, image path, same-user elevated primary token, high integrity and no-Job observation. Its authenticated manifest shape also requires a protected source-issuer file reference and matching process instance. The candidate reports observed identity and file fields while keeping loaded-image backing and continuous custody explicitly `UNKNOWN`.

The process-identity function was tested read-only against the existing administrator PowerShell PID 14132. It accepted the current original process handle and rejected a one-tick wrong birth time. The component's own original process exited 0 with stdout/stderr EOF and zero known handles. The PowerShell process served only as a test target; it is not the source custodian. The test opened the handle itself and did not test an inherited issuer handle or the absent protected issuer executable.

The issuer witness increases the Entry named memory expression by 152 bytes in an x64 comparison. Synthetic maximum-width trace output plus a 118-byte prefix fit the existing reservations with 4,201 bytes room at 1,000 rows and 4,737 bytes room at 1,536 rows. Actual all-path output and complete memory remain unproved. Entry admission and allocation self-tests passed; a dispatch command without issuer/provider arguments exited 2.

The actual issuer verification flag has no setter and remains false. Remote loaded-image backing, full-file guard ownership, continuous custody, actual no-Job issuer, independently sealed evidence and complete B-H/R1-R8 remain open. No protected candidate was published and formal Native starts remain 0, quota 1.
