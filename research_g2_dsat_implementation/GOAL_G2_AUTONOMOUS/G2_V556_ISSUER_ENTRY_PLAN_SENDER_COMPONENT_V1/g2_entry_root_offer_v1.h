#ifndef G2_ENTRY_ROOT_OFFER_V1_H
#define G2_ENTRY_ROOT_OFFER_V1_H
#include <stdint.h>
#include <stdio.h>

#define G2_ENTRY_ROOT_OFFER_MAX 512U

typedef struct {
    uint32_t entry_pid, root_pid;
    uint64_t entry_created, root_created, entry_root_process, entry_raw_reader;
    char manifest[65], raw_file_id[49];
} G2EntryRootOffer;

static int g2_offer_hex(const char *s,size_t size)
{
    for(size_t i=0;i<size;++i)
        if(!((s[i]>='0'&&s[i]<='9')||(s[i]>='a'&&s[i]<='f')))return 0;
    return !s[size];
}

/* These are names of handles in the bound Entry process. Only a qualifying
   holder of that original process may resolve them. This wire is not a grant. */
static int g2_root_offer_encode(const G2EntryRootOffer *v,char out[G2_ENTRY_ROOT_OFFER_MAX])
{
    int n;
    if(!v || !out || !v->entry_pid || !v->root_pid || v->entry_pid==v->root_pid ||
       !v->entry_created || v->root_created<v->entry_created ||
       !v->entry_root_process || !v->entry_raw_reader || v->entry_root_process==v->entry_raw_reader ||
       v->entry_root_process>UINT64_MAX-16 || v->entry_raw_reader>UINT64_MAX-16 ||
       !g2_offer_hex(v->manifest,64) || !g2_offer_hex(v->raw_file_id,48))
        return 0;
    n=snprintf(out,G2_ENTRY_ROOT_OFFER_MAX,
      "{\"schema\":\"g2-entry-root-original-offer/1\",\"entry_pid\":%u,\"entry_created\":\"%llu\","
      "\"root_pid\":%u,\"root_created\":\"%llu\",\"entry_root_process\":\"%llu\","
      "\"entry_raw_reader\":\"%llu\",\"manifest_sha256\":\"%s\",\"raw_file_id\":\"%s\"}\n",
      v->entry_pid,(unsigned long long)v->entry_created,v->root_pid,(unsigned long long)v->root_created,
      (unsigned long long)v->entry_root_process,(unsigned long long)v->entry_raw_reader,v->manifest,v->raw_file_id);
    return n>0 && (unsigned)n<G2_ENTRY_ROOT_OFFER_MAX ? n:0;
}
#endif
