#include <stdio.h>
typedef int BOOL;
typedef void *HANDLE;
typedef void *PSECURITY_DESCRIPTOR;

static BOOL issuer_trace_export_allowed(BOOL handles_closed, BOOL trace_authorized,
                                        HANDLE directory_original, PSECURITY_DESCRIPTOR private_descriptor)
{
    return handles_closed && trace_authorized && directory_original && private_descriptor;
}

int main(void)
{
    int allowed=0, dummy=0;
    for(int flags=0; flags<16; ++flags) {
        BOOL result=issuer_trace_export_allowed((flags&1)!=0,(flags&2)!=0,
            (flags&4)? &dummy : NULL,(flags&8)? &dummy : NULL);
        if ((result!=0)!=(flags==15)) return 2;
        allowed += result!=0;
    }
    printf("{\"cases\":16,\"allowed\":%d,\"filesystem_operations\":0}\n",allowed);
    return allowed==1 ? 0 : 3;
}
