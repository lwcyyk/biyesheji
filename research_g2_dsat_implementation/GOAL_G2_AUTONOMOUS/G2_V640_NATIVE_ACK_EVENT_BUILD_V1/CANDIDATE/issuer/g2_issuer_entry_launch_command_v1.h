#ifndef G2_ISSUER_ENTRY_LAUNCH_COMMAND_V1_H
#define G2_ISSUER_ENTRY_LAUNCH_COMMAND_V1_H

#define G2_ISSUER_ENTRY_CMD_CAP 4096U
#define G2_ISSUER_ENTRY_HANDLES (6U+2U*G2_FORMAL_PROVIDER_COUNT)

typedef struct {
    HANDLE stdin_reader,stdout_writer,stderr_writer,issuer_query;
    HANDLE providers[2U*G2_FORMAL_PROVIDER_COUNT];
    HANDLE receipt_reader,ack_reader;
} G2IssuerEntryLaunchGrants;

/* Only the positional ABI and closed allowlist shape. Does not authenticate
   the source, inheritance rights, or permit an Entry launch. */
static BOOL g2_issuer_entry_launch_command(const wchar_t *image,DWORD issuer_pid,uint64_t issuer_created,
       const G2IssuerEntryLaunchGrants *in,HANDLE allow[G2_ISSUER_ENTRY_HANDLES],
       wchar_t command[G2_ISSUER_ENTRY_CMD_CAP])
{
    size_t used;
    int n;
    if(!in || !safe_path(image) || !issuer_pid || !issuer_created)
        return FALSE;
    allow[0]=in->stdin_reader;allow[1]=in->stdout_writer;allow[2]=in->stderr_writer;
    allow[3]=in->issuer_query;
    for(size_t i=0;i<_countof(in->providers);++i)allow[4+i]=in->providers[i];
    allow[G2_ISSUER_ENTRY_HANDLES-2]=in->receipt_reader;
    allow[G2_ISSUER_ENTRY_HANDLES-1]=in->ack_reader;
    for(size_t i=0;i<G2_ISSUER_ENTRY_HANDLES;++i) {
        if(!allow[i] || allow[i]==INVALID_HANDLE_VALUE)return FALSE;
        for(size_t j=0;j<i;++j)if(allow[i]==allow[j])return FALSE;
    }
    n=swprintf_s(command,G2_ISSUER_ENTRY_CMD_CAP,
      L"\"%s\" --dispatch-protected-plan --source-issuer %lu %llu %llu --formal-providers",
      image,issuer_pid,(unsigned long long)issuer_created,(unsigned long long)(UINT_PTR)in->issuer_query);
    if(n<=0)return FALSE;
    used=(size_t)n;
    for(size_t i=0;i<_countof(in->providers);++i) {
        n=swprintf_s(command+used,G2_ISSUER_ENTRY_CMD_CAP-used,L" %llu",
                     (unsigned long long)(UINT_PTR)in->providers[i]);
        if(n<=0)return FALSE;
        used+=(size_t)n;
    }
    return swprintf_s(command+used,G2_ISSUER_ENTRY_CMD_CAP-used,
      L" --receipt-reader %llu --release-ack-reader %llu",
      (unsigned long long)(UINT_PTR)in->receipt_reader,
      (unsigned long long)(UINT_PTR)in->ack_reader)>0;
}
#endif
