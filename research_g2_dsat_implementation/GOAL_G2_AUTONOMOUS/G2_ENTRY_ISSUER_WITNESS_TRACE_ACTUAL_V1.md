# V162: Entry issuer parent witness and trace mapping

Entry V14 extends the V13 workspace candidate with explicit parent-query and verified flags, kernel-observed parent and self PIDs, and the self creation FILETIME. It names the actual parent-query opcode 150 as NtQueryInformationProcess_Parent in extended_api_names. An unperformed or failed query keeps parent_checked false. The original formal issuer verification flag remains false.

A component using the same V14 function accepted its actual parent, rejected another PID and a future issuer birth, and exposed the returned fields. In a separate component, an actual parent query was serialized through entry_dispatch_summary: the recorded parent PID, child PID and child creation time matched the launcher's original-handle observations, and the emitted trace contained opcode 150 with the matching name. Both components terminated 0 with separate stdout/stderr EOF. Their parent was an ordinary Python launcher, not the formal source keeper.

| Candidate / output measure | V13 or prior | V14 |
|---|---:|---:|
| Release image bytes | 240640 | 242176 |
| Named issuer witness bytes | 152 | 192 |
| Entry named bytes | 2233480 | 2233520 |
| Synthetic 1000-row max-width output | 156873 | 157100 |
| Synthetic 1536-row max-width output | 238345 | 238572 |

The synthetic output grew by 227 bytes for each named stress shape. With the previously assumed 118-byte prefix, the 1000-row and 1536-row reserves leave 3974 and 4510 bytes respectively. These are conditional shape checks, not a full bound for all branches. The positive parent-query path remains 3 selected work calls and 84 requested metadata-buffer bytes; launcher, clocks, process creation, output, failure cleanup and other roles remain separately chargeable. Two size fixtures identify the 40-byte named storage increase; their toolchain selected mainCRTStartup despite LNK4067 and their resulting JSON was observed. No complete live memory peak was measured.

Parent information can be chosen at process creation by an actor with suitable process access. The resulting relation does not independently establish the real creator, source-guard continuity, file backing or issuer authorization. The actual formal keeper-to-Entry handoff, all-owner R1–R8, B–H and 32 MiB source accounting remain unqualified. The candidate has not been published; the formal issuer gate remains closed. Formal Native starts 0, remaining quota 1; G2 incomplete.
