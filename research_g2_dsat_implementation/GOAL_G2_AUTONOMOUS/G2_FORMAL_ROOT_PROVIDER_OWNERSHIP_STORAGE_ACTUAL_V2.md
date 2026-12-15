# Root provider candidate: ownership and named storage

A successor workspace candidate parses the full ten-pair vector, rejects malformed or aliased values, checks handle capacity, then registers all 20 handles before querying rights and provider identities. If parsing, alias checks or capacity reservation fail, the code marks uncertainty. Unregistered inherited handles still require the original process terminal to establish their closure; the component exit code alone does not expose the internal uncertainty flag.

The fixed component tests passed correct mapping, wrong self backing, wrong provider metadata, and duplicate numeric handle rejection. Each independent holder exited 0 with its original-process terminal and both stdout/stderr EOF observed. The first compilation attempt failed because the builder substituted the output directory before the source path; the corrected build and both compiler records are retained.

The Root's declared named storage expression now includes `sizeof(G2FormalProviders)` and `sizeof(g2_formal_providers)`. An independent x64 build measured 168 and 320 bytes, respectively: a 488-byte named increase. The catalog's literal strings, loaded image, call stacks, concurrent objects and whole-process memory still require separate accounting; this number is not a complete R5 proof.

The candidate still stops at `FORMAL_PROVIDER_S_FORWARDING_PENDING` before starting S. Issuer authority, S forwarding, partial-failure original-handle evidence and full B-H/R1-R8 remain open. No protected executable changed; formal Native starts remain 0, with one remaining.
