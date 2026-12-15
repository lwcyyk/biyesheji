**Final scoped integrity verdict: PASS — same-family/provisional.** Evidence supports the five-object protected publication, original publisher termination and independent ordinary readback. Formal Goal acceptance remains separate.

Verified directly:

- All five protected files and their frozen originals match the expected lengths and SHA-256 values: **1,098,028 bytes total**.
- `publication.journal.jsonl:2–17` contains exactly five create-intent/returned-create/closed-readback sequences, followed by `ALL_TARGETS_OBSERVED`.
- `publication.actual.json:7–78` agrees with those journal observations and the complete captured `publisher.stdout.raw` JSON.
- The protected exit witness binds publisher **PID 30140**, birth **134408372267866300**, exit **0**, original-handle closure and dual EOF to the exact publication/stdout/stderr hashes. It records **16,384 requested stream bytes** and seven waits.
- `independent_readback.actual.json:5–64` matches all five published identities, lengths, descriptors and hashes. Its separate ordinary actor is **PID 44264** (`:68–74`); its pre-final-record snapshot has **zero live handles** (`:115–128`).

The two interpretation changes preserve the authority boundary:

- **ASCII paths:** `independent_readback_descriptor_v5.py:159–178` reconstructs only three fixed producer paths. Loss requires the exact frozen wrapper hash and exact ASCII-replacement bytes; original serialized paths remain recorded. Files are opened through fixed local constants and verified against complete protected-witness hashes. This reconstruction uses frozen producer constants.
- **.NET descriptor:** `:138–147` accepts the exact witness descriptor `d2b1…3a5d8`, with BA ownership, protected DACL, ordinary maximum `1179817` and excluded mutation rights. `exit_descriptor.diagnostic.actual.json:20–95`, supported by `inspect_exit_descriptor.py:16–40`, shows identical descriptor metadata and four allow ACEs, with OWNER RIGHTS ordered differently. The five code objects retain their original strict descriptor check at adapter `:291`.

The adapter accepts only `--independent-readback` (`:311`). Its publication branches remain unreachable through that entry point. The prior descriptor refusal remains preserved in `readback_v4.failure.actual.json`; this qualification work supplies no republishing evidence.

Checklist: **A PASS** for provenance and crosslinks; **B N/A**; **C PASS** for existence/hash agreement; **D PASS** for reachable verification gates; **E PASS within the stated component scope**; **F real Windows publication plus ordinary readback**, distinct from earlier simulation-only injections.

Remaining limitations:

- Native ACL/identity observations come from the supplied runtime records; this audit rechecked bytes/hashes without rerunning native queries.
- The cold-readback receipt records facts preceding its own final write. Its final flush/close and process exit require the executor’s command-result evidence.
- Bootstrap/runtime source closure, complete all-owner R1–R8 accounting, formal role execution and formal Goal completion remain open.

Protected witness fingerprint: **1,595 bytes**, SHA-256 `6efddcc2fd67ed0f9450ef423ad851268a9394f9c53709500051aa279e86f6a1`.
