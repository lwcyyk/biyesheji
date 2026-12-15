#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include "g2_formal_provider_types_v1.h"
int main(void) {
    printf("{\"handles\":%zu,\"provider_structure\":%zu,\"provider_catalog\":%zu,\"provider_count\":%zu}\n",
        sizeof(HANDLE), sizeof(G2FormalProviders), sizeof(g2_formal_providers), (size_t)G2_FORMAL_PROVIDER_COUNT);
    return 0;
}
