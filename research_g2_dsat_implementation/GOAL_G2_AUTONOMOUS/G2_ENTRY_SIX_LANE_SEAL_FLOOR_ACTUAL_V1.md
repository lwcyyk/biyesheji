# V168: Six-lane terminal cost lower bound and conservative gate

For the named successful Entry path after the original Root wait, suppose all six raw lanes are guarded, their launch writers are closed, all six bodies are empty, terminal observations succeed, and L tracked handles are live at that cut. The existing source requires at least the following selected tail calls before successful final cleanup:

| Obligations | Calls |
| --- | ---: |
| First terminal-domain check plus final Job account | 7 |
| Claim, issuer and plan end rechecks; additional pinned files excluded | at least 6 |
| Second terminal-domain check inside keeper finish | 6 |
| Six empty lane finalizations | 96 |
| Closing the L original handles excluding six guards already counted in lane finalization | L − 6 |
| Freeing the created security descriptor | 1 |
| Named-path lower bound | **L + 110** |

Each empty lane needs four guard identity calls, unlock, flush, guard close, reader open, four reader identity calls, EOF read, two same-file end calls and reader close: 16. Six actual ordinary-workspace empty-lane fixtures measured 16 each, 96 total, six one-byte EOF requests, and zero remaining tracked handles; the component original process exited 0 with two EOFs. Nonempty bodies, more pinned files, receipt joining, error branches and independent observation cost extra. The L+110 bound is a selected-call lower bound under the stated path, not an all-path upper bound or an assertion of actual budget overrun.

Entry V23 adds a conservative gate immediately before the formal transition. It reserves current tracked handles plus 118 extra selected tail slots: the 110-call named terminal increment, six future lane guards, and two potential new returned handles. It uses the same six-native-call and three-clock-read factors per slot as the existing meter. The early gate may reject a feasible execution because some currently held handles could close before the terminal cut. It does not cover all additional obligations; the protected issuer gate remains closed.

A synthetic arithmetic fixture with L=23 rejected 140 tail calls, 845 native tail calls or 422 clock reads, accepted the exact conservative 141/846/423 shape and rejected an unqualified vector. The release candidate rejected its diagnostic verb, and diagnostic admission/allocation self-tests passed. No actual protected dispatch or Job was started.

Compared with V167, measured named Entry storage increased by 4 bytes to 2233788; release image increased 512 bytes to 244736. Max-width synthetic summaries grew 27 bytes; the 1000/1536-row reserves retain 3525/4061 bytes under the 118-byte prefix assumption. Full R1–R8, receipt/failure costs, hard-deadline behavior, source authority, B–H and the 32 MiB source account remain unproved. Formal Native starts 0, remaining quota 1; G2 incomplete.
