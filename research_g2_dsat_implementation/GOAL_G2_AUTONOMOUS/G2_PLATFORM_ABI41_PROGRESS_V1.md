## Material Passport

- Origin: G2 standard engineering continuation
- Date: 2026-11-28 Asia/Shanghai
- Verification scope: compiled binding and named owned-object components
- Full G2: INCOMPLETE

## Actual implementation and build

Added `auth-lifecycle/native/g2_platform_abi.c` and `auth-lifecycle/scripts/build_g2_platform_abi.ps1`. The original R62 C binding and build recipe retain their bytes. This successor uses the same mature Win64/CPython technique and claims zero research separation from a generic method using the same SDK primitives.

The successor preserves the old 24 API indices and adds 17 fixed file/token/module/memory interfaces. It retains preallocated C return, LastError, output-handle and transferred/required-length slots before restoring the GIL. Parameter buffers remain pinned until explicit acknowledgment. Destruction supplies no implicit close, stop or retry.

- Source: 30,950 bytes, SHA-256 `0ffce262a7106aa301c4e6db56668ce512f399cf152251fd01f731014f47e88d`.
- Binary: 28,160 bytes, SHA-256 `935353e17715ad15c08f6335a5ce3a6beb36a5822aa5dd7335176e9e7f91a0ca`.
- `/W4 /WX` compilation succeeded; independent PE parsing and dumpbin agree.
- Direct imports: kernel32, advapi32, python312, VCRUNTIME140 and the CRT API set. Actual header paths and after-build hashes were collected for 246 headers; immutable custody during compilation remains a separate provenance obligation.
- Protected publication used CREATE_NEW, BA ownership and a protected DACL. Same-object readback matched all bytes; the actual ordinary maximum access includes read/execute and excludes the checked mutation rights. Publication imported the component zero times.

See `G2_PLATFORM_ABI_BUILD_AND_PE_V1.json` and `G2_PLATFORM_ABI_PROTECTED_COMPONENT_V1.json`.

## Actual interface qualification

The first component invoked 40 unique interfaces. It created one fixed child in two private jobs, observed that child through its retained original handle, terminated it with exit 37, observed both raw EOFs and released all known handles. The final coverage check found that WriteFile had not been invoked. That record remains UNKNOWN for its own full-coverage claim; its actual observations remain available without rewriting the record.

An independent owned-pipe component then issued exactly one seven-byte WriteFile. A controlled Python MemoryError occurred after the native return and before the Python record. The C slot retained success, LastError 0 and transferred count 7. Explicit recovery preserved the original exception and unknown original Python outcome; a repeated recovery produced no duplicate repair. Exact bytes and Win32 pipe EOF were observed and all known handles, pending calls and retained slots were released.

The same protected binary therefore has actual calls for all 41 interfaces across the two named components. This is a component union. It supplies no claim that a complete qualification scenario or all failure paths have passed.

Fourteen malformed-input controls were rejected at Frame stage 0 before native dispatch, including short/read-only/noncontiguous buffers, unsupported file/token classes, a linked-token owned-output request, remote privilege lookup, malformed privilege arrays and integer overflow. The token adjustment control requested the already-existing enabled state and verified that enabled states were unchanged.

Relevant records:

- `G2_PLATFORM_ABI_COMPONENT_V1/ACTUAL_V1.json`
- `G2_PLATFORM_ABI_WRITE_SLOT_ACTUAL_V1.json`

## Supported metadata input domain

The added file-information query supports Basic, Standard, AttributeTag and FileId classes with exact minimum widths and typed alignment. Token queries use the fixed raw metadata class subset encoded in the C source. TokenLinkedToken remains outside that raw-data interface because it would return another owned handle. Security descriptor queries cover owner/group/DACL/label information. Privilege lookup is local-only; privilege adjustment uses bounded arrays and explicit previous-state-buffer forms. These are the engineering input forms needed by this experiment, with no generic-mechanism superiority claim.

## Current source price

Four staged runtime/constructor subjects using the new binding exited 0 with both raw EOFs. Parser construction and diagnostic formatting were warmed in V2; their imports are part of the price. V1 omitted that warmup and remains retained as the narrower observation.

The V2 conditional price is:

| Component | Bytes |
|---|---:|
| Four module/source body-and-sentinel catalogues | 8,037,020 |
| Four interpreter policy pins | 429,252 |
| Four extra component pins | 112,644 |
| Favorably shared external PE bodies once | 21,249,831 |
| Conditional subtotal | 29,828,747 |
| 32 MiB remainder before other obligations | 3,725,685 |

The subjects loaded neither `_ctypes` nor `_hashlib`. Source roots, physical immutable loading, pre-script bootstrap/shutdown, actual Policy/Approval/certificates, metadata, pipe/failure/tail fees and final integrated source deltas remain outstanding. PE file lengths were observed; these price studies did not hash all mapped PE bodies. Complete source and budget qualification remain UNKNOWN.

## Current authority and R5 boundary

The previous turn's directory-handoff, working-set and administrator-entry records remain intact. The successful elevated operator is an available preparation/interface-control context, while the frozen Native admission requires `platform.elevation` to be false. A privileged preparation process does not by itself qualify the actual Native actors. This distinction remains part of the next actual role/entry binding.

Working-set configuration, prevention/readback of changes and reported lifetime peaks remain separate R5 facts. The +4,096/+8,192 observations from the prior controls do not supply a universal counter-slack bound. Full R5 qualification remains open.

## Main goal and bookkeeping

CC02 formal two-case results remain unchanged. Complete Native, R56 14/20 and original28/54 runs remain 0. The original eight default approval values remain null; no component result activates them.

The prior combined report/ledger shell command was rejected with `blocked by policy` and never started. Reconciliation uses a separate fixed-data bookkeeping operation with hardcoded ledger paths, expected prior hashes, exact-byte snapshots, JSON validation and one event insertion. It performs no experiment, elevation, compilation or resource approval. Its actual receipt determines whether ledger synchronization completed; this document alone makes no such claim.

Next work: finish immutable interpreter/source preparation and actual ordinary-role binding, integrate metadata without weakening the original admission/controller AST, and close the remaining B–H/R1–R8 proofs before formal dispatch.
