# One-run Entry → Root → S source-handoff fixture

In one ordinary-account fixture, a holder hashed and retained ten provider files and three source-derived diagnostic executables, then passed metadata and read-only section handles through Entry, Root and S. Each receiver checked its parent through an original query/wait handle, PID, creation time and image path. The holder verified the two 24-byte downstream terminal records and both independent pipe EOFs. Original process lifetimes were nested S within Root within Entry within the holder.

The positive Entry/Root/S masks were `0x4ff`, `0x4ff` and `0x5ff`; appcore was pinned but not naturally loaded by any receiver. A separate case passed a wrong backing section for Entry itself: Entry exited 3, Root and S were not launched, and both pipes reached EOF. The holder exited 0 with original process identity and both stdout/stderr EOF recorded.

The holder requested 12,936,925 source bytes in 119 reads, with 322 work calls, 65 tail calls, a 47-handle peak and zero known handles at exit. Compared with the immediately prior Root/S fixture, this adds 249,345 source bytes, 3 reads, 1 work call, 5 tail calls and 5 peak handles. The 249,345 bytes comprise the 248,832-byte Entry diagnostic image and its EOF plus 512 bytes of S image growth. The holder also requested 52 bytes across the two terminal records and four EOF reads; other selected reads and downstream costs remain separate.

This is an integrated source-derived diagnostic chain, not the protected production entry or its formal launch. Its holder's authority and no-Job deployment, complete failure paths, B–H and R1–R8 budgets remain unqualified. Previous failed fixture S terminal stays UNKNOWN. Formal Native starts 0 and the remaining quota is 1.
