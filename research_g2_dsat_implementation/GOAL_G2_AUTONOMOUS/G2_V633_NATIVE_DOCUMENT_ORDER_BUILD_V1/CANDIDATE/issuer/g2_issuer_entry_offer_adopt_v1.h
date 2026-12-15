#ifndef G2_ISSUER_ENTRY_OFFER_ADOPT_V1_H
#define G2_ISSUER_ENTRY_OFFER_ADOPT_V1_H
#include "g2_entry_root_offer_v1.h"

typedef struct {
    HANDLE root,raw_reader;
    DWORD root_pid;
    uint64_t root_created;
    Identity raw;
} G2IssuerAdoptedOffer;

static BOOL issuer_offer_decimal(Json *j,const char *name,uint64_t *out)
{
    wchar_t text[32];
    return wide_string(j,member(j,0,name),text,_countof(text)) && root_decimal(text,out);
}

static BOOL issuer_offered_live(HANDLE process,DWORD expected_pid,uint64_t expected_created,
                                 const wchar_t *image)
{
    FILETIME born={0},ended={0},kernel={0},user={0};
    wchar_t observed[PATH_CAP];
    DWORD chars=PATH_CAP;
    return process && image && expected_pid && expected_created &&
           (DWORD)CALL(O_PID,sizeof(DWORD),0,GetProcessId(process))==expected_pid &&
           CALL(O_TIMES,32,0,GetProcessTimes(process,&born,&ended,&kernel,&user)) &&
           ft64(born)==expected_created && !ft64(ended) &&
           (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0))==WAIT_TIMEOUT &&
           CALL(O_IMAGE,sizeof(observed),0,QueryFullProcessImageNameW(process,0,observed,&chars)) &&
           chars && chars<PATH_CAP && !_wcsicmp(observed,image);
}

static BOOL issuer_offer_granted(HANDLE handle,DWORD exact)
{
    BYTE basic[56]={0};ULONG used=0;
    DWORD access=0,flags=0;
    if((LONG)CALL(O_ROOT_OBJECT,sizeof(basic),0,NtQueryObject(handle,0,basic,sizeof(basic),&used))!=0 ||
       used!=sizeof(basic))return FALSE;
    memcpy(&access,basic+sizeof(DWORD),sizeof(access));
    return exact==access && CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(handle,&flags)) &&
           !(flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE));
}

/* Entry original and policy context are authenticated by the caller. Numeric
   names from the offer never create authority on anybody else's process. */
static BOOL issuer_adopt_entry_offer(HANDLE original_entry,DWORD entry_pid,uint64_t entry_created,
              const wchar_t *entry_path,const wchar_t *root_path,const wchar_t *raw_path,
              const char *manifest,const char *frame,size_t length,G2IssuerAdoptedOffer *out)
{
    Json view;
    G2EntryRootOffer offer={0};
    char canonical[G2_ENTRY_ROOT_OFFER_MAX],id[49];
    int width;
    uint64_t e_pid=0,r_pid=0;
    DWORD root_rights=PROCESS_DUP_HANDLE|PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE;
    if(!out || out->root || out->raw_reader || !frame || length>=G2_ENTRY_ROOT_OFFER_MAX ||
       !manifest || !valid_digest(manifest) || !raw_path ||
       !parse(&view,frame,length,C.pt) ||
       !jeq(&view,member(&view,0,"schema"),"g2-entry-root-original-offer/1") ||
       !number_member(&view,0,"entry_pid",&e_pid) || e_pid!=entry_pid ||
       !number_member(&view,0,"root_pid",&r_pid) || !r_pid || r_pid>MAXDWORD ||
       !issuer_offer_decimal(&view,"entry_created",&offer.entry_created) || offer.entry_created!=entry_created ||
       !issuer_offer_decimal(&view,"root_created",&offer.root_created) ||
       !issuer_offer_decimal(&view,"entry_root_process",&offer.entry_root_process) ||
       !issuer_offer_decimal(&view,"entry_raw_reader",&offer.entry_raw_reader) ||
       !ascii(&view,member(&view,0,"manifest_sha256"),offer.manifest,sizeof(offer.manifest)) ||
       strcmp(manifest,offer.manifest) ||
       !ascii(&view,member(&view,0,"raw_file_id"),offer.raw_file_id,sizeof(offer.raw_file_id)))
        return fail("ISSUER_ENTRY_OFFER_SCOPE",0);
    offer.entry_pid=(uint32_t)e_pid;
    offer.root_pid=(uint32_t)r_pid;
    width=g2_root_offer_encode(&offer,canonical);
    if(width<=0 || (size_t)width!=length || memcmp(frame,canonical,length) ||
       !issuer_offered_live(original_entry,entry_pid,entry_created,entry_path) || C.issue[0] || C.uncertain)
        return fail("ISSUER_ENTRY_OFFER_CANONICAL_OR_ORIGINAL",0);

    if(!CALL(O_DUPLICATE_HANDLE,0,0,DuplicateHandle(original_entry,(HANDLE)(UINT_PTR)offer.entry_root_process,
          GetCurrentProcess(),&out->root,root_rights,FALSE,0))) {
        if(out->root){hold(out->root,"issuer_ROOT_duplicate_uncertain");C.uncertain=TRUE;}
        return fail("ISSUER_ENTRY_ROOT_DUPLICATE",C.last_error);
    }
    if(!hold(out->root,"issuer_ROOT_original_reference") || !issuer_offer_granted(out->root,root_rights) ||
       !issuer_offered_live(out->root,offer.root_pid,offer.root_created,root_path))
        return fail("ISSUER_ENTRY_ROOT_BIRTH_MISMATCH",C.last_error);
    if(!CALL(O_DUPLICATE_HANDLE,0,0,DuplicateHandle(original_entry,(HANDLE)(UINT_PTR)offer.entry_raw_reader,
          GetCurrentProcess(),&out->raw_reader,FILE_GENERIC_READ,FALSE,0))) {
        if(out->raw_reader){hold(out->raw_reader,"issuer_raw_duplicate_uncertain");C.uncertain=TRUE;}
        return fail("ISSUER_ENTRY_RAW_DUPLICATE",C.last_error);
    }
    if(!hold(out->raw_reader,"issuer_ROOT_raw_readonly") || !issuer_offer_granted(out->raw_reader,FILE_GENERIC_READ) ||
       !file_identity(out->raw_reader,raw_path,&out->raw,FALSE) || out->raw.links!=1 ||
       out->raw.bytes<0 || out->raw.bytes>8192)
        return fail("ISSUER_ENTRY_RAW_OBJECT_SCOPE",C.last_error);
    identity_text(out->raw.id,id);
    if(strcmp(id,offer.raw_file_id) ||
       !issuer_offered_live(original_entry,entry_pid,entry_created,entry_path) || C.issue[0] || C.uncertain)
        return fail("ISSUER_ENTRY_RAW_OR_PARENT_CHANGED",0);
    out->root_pid=offer.root_pid;
    out->root_created=offer.root_created;
    return TRUE;
}
#endif
