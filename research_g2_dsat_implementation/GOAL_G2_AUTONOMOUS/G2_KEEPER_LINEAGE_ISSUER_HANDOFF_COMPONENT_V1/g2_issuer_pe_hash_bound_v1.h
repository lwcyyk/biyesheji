#ifndef G2_ISSUER_PE_HASH_BOUND_V1_H
#define G2_ISSUER_PE_HASH_BOUND_V1_H
/* Fixed x64 PE profile. The caller must own a fresh, continuously guarded
   original file and must qualify its source and platform independently. */
#define G2_PE_POSITION ((Op)(O_LAST + 120))
static BOOL g2_pe_header_extent(const BYTE *raw,size_t n,uint64_t total,DWORD *extent)
{
    WORD mz=0,magic=0,optional=0;DWORD pe=0,signature=0,alignment=0,image=0,headers=0;size_t opt;
    if(!raw||!extent||n<64)return FALSE;
    memcpy(&mz,raw,2);memcpy(&pe,raw+60,4);
    if(mz!=0x5a4d||pe>n||n-(size_t)pe<24)return FALSE;
    memcpy(&signature,raw+pe,4);memcpy(&optional,raw+pe+20,2);opt=(size_t)pe+24;
    if(signature!=0x00004550UL||optional<64||opt>n||n-opt<optional)return FALSE;
    memcpy(&magic,raw+opt,2);memcpy(&alignment,raw+opt+32,4);memcpy(&image,raw+opt+56,4);memcpy(&headers,raw+opt+60,4);
    if(magic!=0x20b||alignment!=4096||!image||(image&4095)||!headers||headers>total||headers>image||
       (uint64_t)headers<(uint64_t)opt+optional)return FALSE;
    *extent=image;return TRUE;
}
static BOOL g2_issuer_hash_and_pe(Pin *pin,const char *expected_sha,uint64_t admitted_extent,uint64_t *verified_extent)
{
    LARGE_INTEGER zero={0},position={0};uint64_t left;DWORD got=0,candidate=0;BOOL header_ok=FALSE,first=TRUE;Sha hash;char digest[65];
    if(verified_extent)*verified_extent=0;
    if(!pin||!pin->handle||!expected_sha||!valid_digest(expected_sha)||!verified_extent||pin->sha[0]||
       pin->identity.bytes<=0||(uint64_t)pin->identity.bytes>SOURCE_CAP||!admitted_extent||admitted_extent>UINT32_MAX)
        return fail("ISSUER_PE_ARGUMENTS",0);
    if(!CALL(G2_PE_POSITION,sizeof(position),0,SetFilePointerEx(pin->handle,zero,&position,FILE_CURRENT))||position.QuadPart!=0)
        return fail("ISSUER_PE_POSITION",C.last_error);
    left=(uint64_t)pin->identity.bytes;sha_init(&hash);
    while(left){DWORD n=(DWORD)(left>HASH_CHUNK?HASH_CHUNK:left);
        if(!read_exact(pin->handle,C.hash_buffer,n))return FALSE;
        if(first){header_ok=g2_pe_header_extent(C.hash_buffer,n,(uint64_t)pin->identity.bytes,&candidate);first=FALSE;}
        sha_update(&hash,C.hash_buffer,n);left-=n;
    }
    if(!CALL_IO(O_READ,1,0,ReadFile(pin->handle,C.hash_buffer,1,&got,NULL),got)||got)
        return fail("ISSUER_PE_EOF",C.last_error);
    if(!same_file_end(pin->handle,&pin->identity))return FALSE;
    sha_final(&hash,digest);
    if(strcmp(digest,expected_sha))return fail("ISSUER_PE_SHA_MISMATCH",0);
    if(!header_ok)return fail("ISSUER_PE_HEADER",0);
    if((uint64_t)candidate>admitted_extent)return fail("ISSUER_PE_EXTENT_EXCEEDS_ADMISSION",0);
    strcpy_s(pin->sha,sizeof(pin->sha),digest);*verified_extent=candidate;return TRUE;
}
#endif
