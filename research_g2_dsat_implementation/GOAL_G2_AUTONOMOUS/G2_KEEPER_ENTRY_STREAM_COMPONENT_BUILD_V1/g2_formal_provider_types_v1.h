#ifndef G2_FORMAL_PROVIDER_TYPES_V1_H
#define G2_FORMAL_PROVIDER_TYPES_V1_H
#include "g2_formal_provider_catalog_v1.h"
typedef struct {
    HANDLE handles[2 * G2_FORMAL_PROVIDER_COUNT];
    DWORD matched;
} G2FormalProviders;
#endif
