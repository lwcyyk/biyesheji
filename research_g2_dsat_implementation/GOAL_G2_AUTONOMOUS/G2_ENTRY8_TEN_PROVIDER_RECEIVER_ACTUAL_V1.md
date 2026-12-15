# Entry8-derived ten-provider receiving fixture

A workspace diagnostic build derived from Entry8 accepted ten inherited provider pairs plus its own source pair. The normal receiver exited with tag and mask `0x470004ff`. A second receiver received a different backing section for its self image and rejected it with exit 3. The holder held the original source handles across both original receiver process lifetimes; it exited 0 with stdout and stderr EOF and no known handles remaining.

The normal mask contains apphelp and the self image. It does not contain bcrypt or kernel.appcore: both were pinned and offered, but not naturally loaded in this diagnostic process. The earlier protected Entry8 observation independently saw appcore under its own debug and Job conditions. This fixture does not equate those two process lifetimes or establish the actual formal Entry load set.

The fixture requested 12,383,451 source bytes over 112 reads, with 261 work calls, 55 tail calls and a 36-handle holder peak. Its source-body total consists of the previous nine-object vector, bcrypt plus EOF, and the 241,664-byte candidate plus EOF. These are component costs and do not replace the formal source budget.

The Entry8 source clone adds a diagnostic-only branch; its included supervisor clone points to the ten-provider component header. It is a workspace binary, and the original protected Entry8 is unchanged. The diagnostic branch does not authenticate an issuer or execute the formal dispatch path. Same-attempt parent custody, protected receiver handoff, full failures and B-H/R1-R8 remain unproved. Formal Native starts 0, quota 1; the earlier failed fixture's supervisor terminal stays UNKNOWN.
