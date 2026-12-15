# Ten-provider source handoff: independent fixture

A new, separate fixture guarded and hashed ten provider objects, forwarded narrow metadata and read-only section handles to Root21 and S24, and completed the three fixed branches. Normal transfer passed; the S image-section mismatch returned S=3 and Root=5; the parent creation-time mismatch returned Root=4 before S. Original Root and S process timestamps and receipt EOF were recorded for the first two branches. The holder exited 0 with both captured streams at EOF and no known handles left.

The normal Root and S masks were `0x4ff` and `0x5ff`. Both include the respective self bit and neither includes the new appcore bit; appcore was pinned by the holder but not naturally loaded by either receiver in this run. This is a separate fixture using earlier Root21/S24, not an actual protected Entry8/Root26/S30 handoff.

| Holder accounting | Earlier nine-provider fixture | New ten-provider fixture | Difference |
| --- | ---: | ---: | ---: |
| Source read requests, bytes | 12,535,099 | 12,669,660 | +134,561 |
| Source read calls | 113 | 116 | +3 |
| Work calls | 307 | 321 | +14 |
| Tail calls | 55 | 60 | +5 |
| Peak held handles | 39 | 42 | +3 |

The bytes include the new 132,512-byte appcore object plus its EOF request, and 2,048 bytes from the larger two component executables. These are independent fixture costs. They are not automatically added to or subtracted from the formal conditional joint budget. The candidate Root handle cap is 52; the actual Root peak was not exposed by this fixture. This run does not prove why the previous Root exited 2, because cap, diagnostics and binaries changed together. Its missing S terminal stays UNKNOWN.

Formal Native, Root/S/P dispatch and new Job starts remain 0; one formal Native attempt remains. Same-attempt trusted issuer, actual protected receivers, failure accounting and the full B-H/R1-R8 gates remain open.
