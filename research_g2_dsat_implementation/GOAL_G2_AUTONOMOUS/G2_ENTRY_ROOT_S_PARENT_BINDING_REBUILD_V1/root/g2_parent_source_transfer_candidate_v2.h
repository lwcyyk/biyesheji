#ifndef G2_PARENT_SOURCE_TRANSFER_V1_H
#define G2_PARENT_SOURCE_TRANSFER_V1_H
/* Caller must authenticate the live issuer and independently prove source and
   mapped-memory authority. These booleans are never inferred from path or PID. */
#ifndef G2_PARENT_SOURCE_DIAGNOSTIC
#define G2_PARENT_SOURCE_DIAGNOSTIC 0
#endif
#define G2_PARENT_SEC_IMAGE ((Op)(O_LAST + 110))
#define G2_PARENT_IMAGE_VIEW ((Op)(O_LAST + 111))
#define G2_PARENT_DATA_VIEW ((Op)(O_LAST + 112))
#define G2_PARENT_VIEW_QUERY ((Op)(O_LAST + 113))
#define G2_PARENT_SAME_BACKING ((Op)(O_LAST + 114))
#define G2_PARENT_UNMAP ((Op)(O_LAST + 115))
typedef struct {
    HANDLE metadata,section,guard,image_section;
    PVOID image_view,data_view;
    Identity identity;
    uint64_t image_extent;
    DWORD image_regions;
    LONG backing_status;
    BOOL compared,matched,views_released;
    char sha[65];
} G2ParentSourceTransfer;

static BOOL g2_parent_source_accept(G2ParentSourceTransfer *x,const wchar_t *path,
        const char *expected_id,const char *expected_sha,uint64_t expected_bytes,
        uint64_t expected_image_extent,uint64_t admitted_image_extent,
        BOOL issuer_qualified,BOOL memory_qualified,BOOL enforce_protected_acl)
{
    DWORD granted=0;Identity meta={0},physical={0};MEMORY_BASIC_INFORMATION info={0};
    size_t before;uint64_t offset;BOOL mapped_ok=FALSE,unmapped=TRUE;HANDLE image_section;
    if(!x||!x->metadata||!x->section||x->metadata==x->section||
       (UINT_PTR)x->metadata>UINTPTR_MAX-16||(UINT_PTR)x->section>UINTPTR_MAX-16) {
        C.uncertain=TRUE;return fail("PARENT_SOURCE_VECTOR_UNKNOWN",0);
    }
    if(C.live>C.handle_cap || 2>C.handle_cap-C.live){C.uncertain=TRUE;return fail("PARENT_SOURCE_HANDLE_RESERVE",0);}
    hold(x->metadata,"parent_source_metadata");hold(x->section,"parent_source_section");
    if(C.uncertain||!root_query_handle(x->metadata,G2_SOURCE_OBSERVER_ACCESS,&granted)||
       !root_query_handle(x->section,SECTION_MAP_READ,&granted)) {C.uncertain=TRUE;return FALSE;}
    if(!safe_path(path)||!expected_id||strlen(expected_id)!=48||!valid_digest(expected_sha)||
       expected_bytes<4096||expected_bytes>SOURCE_CAP||!expected_image_extent||expected_image_extent>UINT32_MAX||
       expected_image_extent>admitted_image_extent)return fail("PARENT_SOURCE_ARGUMENTS",0);
    if(!issuer_qualified||!memory_qualified)return fail("PARENT_SOURCE_AUTHORITY_OR_MEMORY_UNQUALIFIED",0);
    if(!file_identity(x->metadata,path,&meta,FALSE)||!g2_source_identity_matches(&meta,expected_id,expected_bytes)||meta.links!=1)
        return fail("PARENT_SOURCE_METADATA_ID",0);
    x->guard=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!x->guard||!file_identity(x->guard,path,&physical,FALSE)||memcmp(meta.id,physical.id,sizeof(meta.id))||
       physical.bytes!=meta.bytes||physical.links!=1)return fail("PARENT_SOURCE_GUARD_ID",0);
#if G2_PARENT_SOURCE_DIAGNOSTIC
    if(enforce_protected_acl && !acl_read_only(x->guard,TRUE,NULL))return fail("PARENT_SOURCE_GUARD_ACL",0);
#else
    if(!enforce_protected_acl || !acl_read_only(x->guard,TRUE,NULL))return fail("PARENT_SOURCE_GUARD_ACL",0);
#endif
    image_section=(HANDLE)(UINT_PTR)CALL(G2_PARENT_SEC_IMAGE,0,0,CreateFileMappingW(x->guard,NULL,PAGE_READONLY|SEC_IMAGE,0,0,NULL));
    if(image_section)x->image_section=hold(image_section,"parent_source_sec_image");
    if(!x->image_section){C.uncertain=TRUE;return fail("PARENT_SOURCE_IMAGE_SECTION",C.last_error);}
    x->image_view=(PVOID)(UINT_PTR)CALL(G2_PARENT_IMAGE_VIEW,0,0,MapViewOfFile(x->image_section,FILE_MAP_READ,0,0,0));
    if(!x->image_view){C.uncertain=TRUE;goto cleanup;}
    x->data_view=(PVOID)(UINT_PTR)CALL(G2_PARENT_DATA_VIEW,0,0,MapViewOfFile(x->section,FILE_MAP_READ,0,0,4096));
    if(!x->data_view){C.uncertain=TRUE;goto cleanup;}
    offset=0;
    while(offset<expected_image_extent){
        ZeroMemory(&info,sizeof(info));
        if(CALL(G2_PARENT_VIEW_QUERY,sizeof(info),0,VirtualQuery((BYTE*)x->image_view+(SIZE_T)offset,&info,sizeof(info)))!=sizeof(info)||
           info.BaseAddress!=(BYTE*)x->image_view+(SIZE_T)offset||info.AllocationBase!=x->image_view||info.Type!=MEM_IMAGE||
           !info.RegionSize||info.RegionSize>expected_image_extent-offset||x->image_regions>=256)goto cleanup;
        offset+=(uint64_t)info.RegionSize;++x->image_regions;
    }
    x->image_extent=offset;
    ZeroMemory(&info,sizeof(info));
    if(CALL(G2_PARENT_VIEW_QUERY,sizeof(info),0,VirtualQuery((BYTE*)x->image_view+(SIZE_T)offset,&info,sizeof(info)))!=sizeof(info)||
       info.AllocationBase==x->image_view)goto cleanup;
    ZeroMemory(&info,sizeof(info));
    if(CALL(G2_PARENT_VIEW_QUERY,sizeof(info),0,VirtualQuery(x->data_view,&info,sizeof(info)))!=sizeof(info)||
       info.AllocationBase!=x->data_view||info.Type!=MEM_MAPPED||info.State!=MEM_COMMIT||info.Protect!=PAGE_READONLY||info.RegionSize<4096)goto cleanup;
    before=C.trace_count;x->backing_status=(LONG)CALL(G2_PARENT_SAME_BACKING,0,0,NtAreMappedFilesTheSame(x->image_view,x->data_view));
    if(C.trace_count!=before+1||C.trace[before].stage!=2||C.uncertain||C.issue[0])goto cleanup;
    x->compared=TRUE;x->matched=x->backing_status==0;
    mapped_ok=x->matched&&same_file_end(x->guard,&physical);
cleanup:
    if(!mapped_ok)C.tail=TRUE;
    if(x->data_view){if(!CALL(G2_PARENT_UNMAP,0,0,UnmapViewOfFile(x->data_view))){C.uncertain=TRUE;unmapped=FALSE;}else x->data_view=NULL;}
    if(x->image_view){if(!CALL(G2_PARENT_UNMAP,0,0,UnmapViewOfFile(x->image_view))){C.uncertain=TRUE;unmapped=FALSE;}else x->image_view=NULL;}
    x->views_released=unmapped;
    if(x->image_section){if(!close_held(x->image_section)){C.uncertain=TRUE;unmapped=FALSE;}else x->image_section=NULL;}
    if(!mapped_ok||!unmapped)return fail("PARENT_SOURCE_BACKING_OR_CLEANUP",(DWORD)x->backing_status);
    x->identity=physical;strcpy_s(x->sha,sizeof(x->sha),expected_sha);
    return TRUE;
}
#endif
