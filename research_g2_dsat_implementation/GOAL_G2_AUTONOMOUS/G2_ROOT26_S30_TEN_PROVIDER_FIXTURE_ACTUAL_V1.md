# Root26 and S30 source-derived ten-provider fixture

Independent Root26 and S30 diagnostic builds passed normal custody transfer, S image-section mismatch rejection, and parent birth-time mismatch rejection. Each source clone differs from its frozen current source only in the diagnostic chain include; the resulting executable is a new workspace candidate. Original Root and S process timestamps and receipt EOF were captured where the roles were started; the outer holder exited 0 with stdout/stderr EOF and zero known handles.

The holder pinned ten providers. Root and S naturally loaded masks `0x4ff` and `0x5ff`, respectively: appcore was guarded but not loaded by either receiver in this run. Compared with the previous Root21/S24 fixture, the holder requested 17,920 additional source bytes for the larger component executables; 116 source reads, 321 work calls, 60 tail calls and a 42-handle holder peak were unchanged. The previous failed attempt's S terminal remains UNKNOWN.

These programs entered a diagnostic mode before the formal paths. This test does not establish actual protected Entry8/Root26/S30 same-attempt custody, the Entry issuer's authority, the no-Job load set, or complete failure and resource budgets. No protected program was changed, formal Native starts remain zero, and one formal attempt remains.
