# Provider-handle move: work-budget failure

An independent synthetic component capped the work-call budget during the eleventh move. The first ten moves completed; the next duplicate was held in the component ledger alongside its still-held original when the following counted operation was rejected. The component retained the original file guard, marked uncertainty, entered cleanup and recorded zero known handles afterward. `release_all` returned false because uncertainty remained, so the evidence does not assert a fully known completion state.

The original component process exited 0 after reporting the expected condition; its original-handle terminal and stdout/stderr EOF were observed. The component created no Job or child. It recorded 110 work calls, 26 tail calls and a 24-handle peak. Source control flow explains the selected-call stop, while the retained output is the actual observation.

This single injected budget branch does not cover actual DuplicateHandle or CloseHandle failures, ambiguous output slots, timeout, concurrent mutation or the complete production issuer and cleanup paths. The real issuer gate, protected chain and full B-H/R1-R8 remain unqualified. Formal Native starts 0, quota 1.
