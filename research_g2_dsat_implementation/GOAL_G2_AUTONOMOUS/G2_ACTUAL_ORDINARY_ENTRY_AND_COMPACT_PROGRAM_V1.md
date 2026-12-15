# Actual ordinary entry and compact program input

The ordinary entry was exercised through CreateProcessAsUserW with the qualified caller-LUA primary token and the readonly interpreter. Before resume, the retained process handle showed primary type1, elevation0, expected user SID and the copied interpreter image. The child independently queried type1/elevation0 and reported high integrity `S-1-16-12288`. This is an elevation-zero restricted/high-integrity actor, distinct from a default medium-integrity desktop token.

The child exited 0, stdout and stderr each reached actual EOF, original creation/termination identity matched and known handles closed to zero. No credential was read and no existing token or machine policy was changed. Full-source, peer-isolation and resource qualification remain separate. In particular, the qualified token helper's template field `process_and_main_thread_private_SD` is not a measurement of this component's actual process/thread descriptors: this component used default creation security and records no such private-descriptor claim.

Evidence: `G2_ORDINARY_FROZEN_ENTRY_COMPONENT_V1/ACTUAL_V1.json` and `G2_ORDINARY_FROZEN_ENTRY_CONTROLLER_ACTUAL_V1.json`.

## Published successor

Added `auth-lifecycle/tests/test_job_membership_native_qualification_platform_abi.py`, 82,531 bytes, SHA-256 `61fdd27a7c4e1af1da06fc8019d7577e22e62ab44909981f518a992d98eac09d`. The old original and direct-ABI sources retain their bytes. The new program is published as readonly BA-owned input at `D:\G2-CC02-FormalHostCode-V1\g2_native_job_qualification_v1.py` with same-object complete readback.

The original admit, validate_limits, controller, entered_main, main, Bus, child_role, spawn, resume and unwrap ASTs match the predecessor. Globals point to the new frozen interpreter/component and a separate output namespace. The real loader verifies the exact fixed41 API tuple. The constructor now observes the actual primary token and rejects type/elevation mismatches.

Successful native calls keep their original returned value, error, sequence, role, timing and ownership paths. The optional extra `abi_return_slot` snapshot is retained for ambiguous native ownership and recovered failures, rather than copied into every normal record. This removes added engineering duplication without removing any predecessor evidence field or changing Hex representation.

On the prior 113 actual call records, one canonical record-copy projection falls from 40,602 to 20,535 bytes, an exact 20,067-byte difference. Physical R6 savings depend on actual duplicate/relay occurrences and are not inferred from this single-copy difference.

The updated write-slot component issued one seven-byte write, raised the controlled Python MemoryError after native return, retained success/LastError0/transferred7 in the C slot, recovered once, observed exact bytes/EOF and closed known handles. The original Python failure remains preserved. Normal records contained zero extra C snapshots.

## Real loader check

`G2_PUBLISHED_PROGRAM_LOADER_ACTUAL_V1.json` used the published program's actual loader, actual source-verification function and actual ordinary-token constructor, with neither loader nor verifier substituted. Six native metadata calls completed, actual primary type1/elevation0/user SID matched, and handles/pending calls/native slots closed to zero.

This remains a staged constructor check with an explicitly listed research instrument. Original main/admit/controller and synthetic role handlers were uncalled. It provides no complete G4 or dispatch approval. The original eight default limits remain null.

## Remaining direct gate

The privileged operator and actual elevation-zero entry are now available as distinct contexts. Any privilege-dependent Job setup must execute under the operator and bind/read back the exact child-owned Job before the corresponding descendant resumes. Temporary query/set copies must close before acknowledgement. This preserves the ordinary actor condition and intended ancestor/lifetime observations.

The next two-file supervised-source boundary is frozen in `G2_NATIVE_SUPERVISED_SOURCE_SCOPE_V1.json`. Source implementation under that boundary remains pending. Complete B-H, R1-R8, R5 metric interpretation, true pre-P coverage and terminal/outer accounting remain prerequisites for formal dispatch. No formal Native or business regression started in this turn.
