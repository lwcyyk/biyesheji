#ifndef G2_BOUND_ISSUER_TYPES_V1_H
#define G2_BOUND_ISSUER_TYPES_V1_H
typedef struct {
    DWORD pid, integrity, ordinary_allowed;
    uint64_t created;
    BOOL verified, parent_verified, no_job;
    char identity[49], sha256[65];
} G2BoundIssuerWitness;
#endif
