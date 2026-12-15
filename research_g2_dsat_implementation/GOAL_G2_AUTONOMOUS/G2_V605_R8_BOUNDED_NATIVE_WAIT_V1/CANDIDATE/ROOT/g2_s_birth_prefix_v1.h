#ifndef G2_S_BIRTH_PREFIX_V1_H
#define G2_S_BIRTH_PREFIX_V1_H
#include <stdint.h>
#include <stddef.h>
#include <string.h>

#define G2_BIRTH_NOTICE_BYTES 128U

typedef struct {
    uint32_t root_pid, child_pid;
    uint64_t root_created, child_created, root_local_child_handle;
    char manifest_sha[65];
    uint8_t raw_file_id[24];
} G2BirthNotice;

static void g2_notice_put(uint8_t *out, uint64_t value, size_t bytes)
{
    for(size_t i=0;i<bytes;++i)out[i]=(uint8_t)(value>>(8*i));
}

static int g2_notice_encode(const G2BirthNotice *in,uint8_t out[G2_BIRTH_NOTICE_BYTES])
{
    static const uint8_t magic[]={'G','2','S','B','O','R','N','1'};
    size_t used=0;
    int file_nonzero=0;
    if(!in || !out || !in->root_pid || !in->child_pid || in->root_pid==in->child_pid ||
       !in->root_created || in->child_created<in->root_created ||
       !in->root_local_child_handle || in->root_local_child_handle>UINT64_MAX-16 ||
       in->manifest_sha[64]!=0)
        return 0;
    for(size_t i=0;i<64;++i)
        if(!((in->manifest_sha[i]>='0'&&in->manifest_sha[i]<='9')||
             (in->manifest_sha[i]>='a'&&in->manifest_sha[i]<='f')))return 0;
    for(size_t i=0;i<sizeof(in->raw_file_id);++i)
        if(in->raw_file_id[i])file_nonzero=1;
    if(!file_nonzero)return 0;

    memcpy(out,magic,sizeof(magic));used+=sizeof(magic);
    g2_notice_put(out+used,in->root_pid,4);used+=4;
    g2_notice_put(out+used,in->root_created,8);used+=8;
    g2_notice_put(out+used,in->child_pid,4);used+=4;
    g2_notice_put(out+used,in->child_created,8);used+=8;
    g2_notice_put(out+used,in->root_local_child_handle,8);used+=8;
    memcpy(out+used,in->manifest_sha,64);used+=64;
    memcpy(out+used,in->raw_file_id,sizeof(in->raw_file_id));used+=sizeof(in->raw_file_id);
    return used==G2_BIRTH_NOTICE_BYTES;
}

static int g2_notice_matches(const G2BirthNotice *expected,const uint8_t *body,size_t bytes)
{
    uint8_t canonical[G2_BIRTH_NOTICE_BYTES];
    return bytes==sizeof(canonical) && body &&
           g2_notice_encode(expected,canonical) && !memcmp(body,canonical,sizeof(canonical));
}
static uint64_t g2_notice_get(const uint8_t *p,size_t bytes)
{
    uint64_t value=0;
    for(size_t i=0;i<bytes;++i)value|=(uint64_t)p[i]<<(8*i);
    return value;
}

/* Structural parse only. Sender identity, release scope, same-file custody and
   adoption of the claimed child reference are separate caller checks. */
static int g2_notice_decode(const uint8_t *body,size_t bytes,G2BirthNotice *out)
{
    G2BirthNotice item={0};
    if(!out || !body || bytes!=G2_BIRTH_NOTICE_BYTES)return 0;
    item.root_pid=(uint32_t)g2_notice_get(body+8,4);
    item.root_created=g2_notice_get(body+12,8);
    item.child_pid=(uint32_t)g2_notice_get(body+20,4);
    item.child_created=g2_notice_get(body+24,8);
    item.root_local_child_handle=g2_notice_get(body+32,8);
    memcpy(item.manifest_sha,body+40,64);
    memcpy(item.raw_file_id,body+104,sizeof(item.raw_file_id));
    if(!g2_notice_matches(&item,body,bytes))return 0;
    *out=item;
    return 1;
}
#endif
