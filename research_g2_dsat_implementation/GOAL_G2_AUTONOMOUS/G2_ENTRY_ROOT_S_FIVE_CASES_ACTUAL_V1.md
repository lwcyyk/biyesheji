# Entry → Root → S: five named source-handoff cases

One source-derived diagnostic fixture held the same ten provider files and three candidate executables through five cases. Both receipt pipes reached EOF in each case; started role processes have original-handle creation and exit times.

| Case | Entry exit | Root exit | S exit |
| --- | ---: | ---: | ---: |
| Normal handoff | tagged success | tagged success | tagged success |
| Wrong Entry backing section | 3 | not started | not started |
| Wrong Root backing section | 2 | 3 | not started |
| Wrong S backing section | 2 | 5 | 3 |
| Wrong Entry parent birth time | 4 | not started | not started |

The holder exited 0, with stdout and stderr EOF and zero known handles. It requested 12,936,925 source bytes in 119 reads, recorded 413 work and 65 tail calls, and peaked at 47 held handles. Against the earlier two-case run, the three additional cases added 91 holder work calls, no new source-read requests and no higher handle peak. Five 24-byte terminal records plus ten one-byte EOF reads requested 130 bytes from the two receipt pipes; other selected reads and receiver costs remain separate.

The three receivers are workspace diagnostic builds, and the fixed provider sources were held once across these five cases. The result does not establish production dispatch or complete failure coverage. Trusted earliest issuer, no-Job boot, full B-H/R1-R8 and the protected chain remain open. The earlier failed fixture's missing S terminal stays UNKNOWN. Formal Native starts 0; quota 1.
