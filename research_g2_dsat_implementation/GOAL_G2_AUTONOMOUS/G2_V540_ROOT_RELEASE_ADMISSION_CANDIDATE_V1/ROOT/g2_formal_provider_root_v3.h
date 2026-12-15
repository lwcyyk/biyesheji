#ifndef G2_FORMAL_PROVIDER_ROOT_V3_H
#define G2_FORMAL_PROVIDER_ROOT_V3_H
#include "g2_formal_provider_types_v1.h"

/* The caller must authenticate the original issuer and its full-hash custody.
   These metadata/section grants alone do not prove the issuer's authority. */


static BOOL g2_formal_provider_accept(wchar_t **args, G2FormalProviders *set)
{
    HANDLE incoming[2 * G2_FORMAL_PROVIDER_COUNT];
    size_t i, j;
    uint64_t value;
    DWORD granted;
    if (!args || !set) { C.uncertain = TRUE; return fail("FORMAL_PROVIDER_ARGUMENTS", 0); }
    _Static_assert(G2_FORMAL_PROVIDER_COUNT==11,"fixed pending provider layout");
    /* Parse the full vector and reject aliases before acquiring or mutating it.
       Unknown values remain unknown until the original process terminal. */
    for (i = 0; i < _countof(incoming); ++i) {
        if (!root_decimal(args[i], &value)) {
            C.uncertain = TRUE; return fail("FORMAL_PROVIDER_HANDLE_VALUE", 0);
        }
        incoming[i] = (HANDLE)(UINT_PTR)value;
        if (g2_root_vector_preheld && (!root_pending.verified ||
            (UINT_PTR)incoming[i]!=root_pending.vector.handles[15+i])) {
            C.uncertain=TRUE;return fail("FORMAL_PROVIDER_PENDING_BINDING",0);
        }
        for (j = 0; j < i; ++j)
            if (incoming[j] == incoming[i]) {
                C.uncertain = TRUE; return fail("FORMAL_PROVIDER_HANDLE_ALIAS", 0);
            }
        for (j = 0; j < C.held_count; ++j)
            if (!C.held[j].closed && C.held[j].value == incoming[i] &&
                !(g2_root_vector_preheld && C.held[j].kind &&
                  !strcmp(C.held[j].kind,"root_inherited_pending"))) {
                C.uncertain = TRUE; return fail("FORMAL_PROVIDER_HANDLE_ALIAS", 0);
            }
    }
    if (C.live > C.handle_cap || (!g2_root_vector_preheld && _countof(incoming) > C.handle_cap - C.live)) {
        C.uncertain = TRUE; return fail("FORMAL_PROVIDER_HANDLE_RESERVATION", 0);
    }
    for (i = 0; i < _countof(incoming); ++i) {
        set->handles[i] = hold(incoming[i], "formal_provider_grant");
        if (!set->handles[i] || C.uncertain) return FALSE;
    }
    for (i = 0; i < _countof(incoming); ++i)
        if (!root_query_handle(set->handles[i], i % 2 ? SECTION_MAP_READ : G2_SOURCE_OBSERVER_ACCESS, &granted))
            return FALSE;
    for (i = 0; i < G2_FORMAL_PROVIDER_COUNT; ++i) {
        Identity identity;
        if (!file_identity(set->handles[2 * i], g2_formal_providers[i].path, &identity, FALSE) ||
            !g2_source_identity_matches(&identity, g2_formal_providers[i].id, g2_formal_providers[i].bytes))
            return fail("FORMAL_PROVIDER_METADATA_ID", 0);
    }
    return TRUE;
}

static BOOL g2_formal_provider_snapshot(HMODULE *items, DWORD cap, DWORD *count)
{
    DWORD bytes = 0;
    if (!CALL(O_MODULES, cap * (DWORD)sizeof(*items), 0,
              K32EnumProcessModulesEx((HANDLE)(LONG_PTR)-1, items, cap * (DWORD)sizeof(*items),
                                      &bytes, LIST_MODULES_ALL)) ||
        !bytes || bytes > cap * sizeof(*items) || bytes % sizeof(*items))
        return fail("FORMAL_PROVIDER_SNAPSHOT", C.last_error);
    *count = bytes / (DWORD)sizeof(*items);
    return TRUE;
}

static BOOL g2_formal_provider_bind(G2FormalProviders *set, HANDLE self_metadata, HANDLE self_section)
{
    HMODULE modules[16], final[16];
    DWORD count, end_count, i, j, chars;
    wchar_t self_path[PATH_CAP], path[PATH_CAP];
    HANDLE self = (HANDLE)(LONG_PTR)-1;
    if (!set || !self_metadata || !self_section) return fail("FORMAL_PROVIDER_SELF_GRANT", 0);
    chars = (DWORD)CALL(O_SELF_IMAGE, sizeof(self_path), 0, GetModuleFileNameW(NULL, self_path, PATH_CAP));
    if (!chars || chars >= PATH_CAP || !safe_path(self_path) ||
        !g2_formal_provider_snapshot(modules, _countof(modules), &count)) return FALSE;
    for (i = 0; i < count; ++i) {
        size_t slot = 0;
        Identity observed;
        HANDLE meta, section;
        HMODULE retained = NULL;
        LONG status = 0;
        BOOL bound, released;
        chars = (DWORD)CALL(O_MODULE_NAME, sizeof(path), 0,
                            K32GetModuleFileNameExW(self, modules[i], path, PATH_CAP));
        if (!chars || chars >= PATH_CAP) return fail("FORMAL_PROVIDER_MODULE_PATH", C.last_error);
        if (!_wcsicmp(path, self_path)) slot = G2_FORMAL_PROVIDER_COUNT;
        else {
            while (slot < G2_FORMAL_PROVIDER_COUNT && _wcsicmp(path, g2_formal_providers[slot].path)) ++slot;
            if (slot == G2_FORMAL_PROVIDER_COUNT) return fail("FORMAL_PROVIDER_MODULE_UNKNOWN", 0);
        }
        if (set->matched & (1UL << slot)) return fail("FORMAL_PROVIDER_DUPLICATE_MODULE", 0);
        meta = slot == G2_FORMAL_PROVIDER_COUNT ? self_metadata : set->handles[2 * slot];
        section = slot == G2_FORMAL_PROVIDER_COUNT ? self_section : set->handles[2 * slot + 1];
        if (!file_identity(meta, path, &observed, FALSE) || observed.bytes <= 0) return FALSE;
        if (slot < G2_FORMAL_PROVIDER_COUNT &&
            !g2_source_identity_matches(&observed, g2_formal_providers[slot].id, g2_formal_providers[slot].bytes))
            return fail("FORMAL_PROVIDER_LOADED_ID", 0);
        if (slot == G2_FORMAL_PROVIDER_COUNT) {
            retained = (HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD, 0, 0, GetModuleHandleW(NULL));
        } else if (!CALL(G2_OP_MODULE_HOLD, 0, 0,
                         GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS,
                                           (LPCWSTR)modules[i], &retained)))
            return fail("FORMAL_PROVIDER_MODULE_HOLD", C.last_error);
        bound = retained == modules[i] && g2_map_same_backing(retained, section, &status) && status == 0;
        if (!bound) C.tail = TRUE;
        released = slot == G2_FORMAL_PROVIDER_COUNT || CALL(G2_OP_MODULE_RELEASE, 0, 0, FreeLibrary(retained)) != 0;
        if (!released) return fail("FORMAL_PROVIDER_MODULE_RELEASE", C.last_error);
        if (!bound) return fail("FORMAL_PROVIDER_WRONG_BACKING", (DWORD)status);
        set->matched |= 1UL << slot;
    }
    if (!(set->matched & (1UL << G2_FORMAL_PROVIDER_COUNT)) ||
        !g2_formal_provider_snapshot(final, _countof(final), &end_count) || count != end_count)
        return fail("FORMAL_PROVIDER_SET_CHANGED", 0);
    for (i = 0; i < count; ++i) {
        for (j = 0; j < end_count && modules[i] != final[j]; ++j) ;
        if (j == end_count) return fail("FORMAL_PROVIDER_SET_CHANGED", 0);
    }
    return TRUE;
}


static BOOL g2_formal_provider_forward(G2FormalProviders *set, HANDLE *out)
{
    HANDLE self = (HANDLE)(LONG_PTR)-1;
    size_t i;uint64_t used;
    if (!set || !out)
        return fail("FORMAL_PROVIDER_FORWARD_RESERVATION", 0);
    used=(uint64_t)C.live+g2_entry_pending_untracked;
    if (used>(uint64_t)C.handle_cap || _countof(set->handles)>(uint64_t)C.handle_cap-used) {
        if (!g2_root_report_snapshot_done) g2_root_note_refusal(O_DUPLICATE_HANDLE,4);
        C.last_error=ERROR_NOT_ENOUGH_QUOTA;
        return fail("FORMAL_PROVIDER_FORWARD_RESERVATION", C.last_error);
    }
    for (i = 0; i < _countof(set->handles); ++i) {
        DWORD flags = 0;
        BOOL ok, issued=FALSE;
        out[i] = NULL;
        ok = (BOOL)CALL(O_DUPLICATE_HANDLE, 0, 0,
             (issued=TRUE,DuplicateHandle(self, set->handles[i], self, &out[i],
                             i % 2 ? SECTION_MAP_READ : G2_SOURCE_OBSERVER_ACCESS, TRUE, 0)));
        if (!issued) return FALSE;
        if (out[i]) hold(out[i], "formal_provider_forwarded_grant");
        if (!ok || !out[i]) { C.uncertain = TRUE; return fail("FORMAL_PROVIDER_FORWARD_DUPLICATE", C.last_error); }
        if (!CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(out[i], &flags)) ||
            (flags & (HANDLE_FLAG_INHERIT | HANDLE_FLAG_PROTECT_FROM_CLOSE)) != HANDLE_FLAG_INHERIT)
            return fail("FORMAL_PROVIDER_FORWARD_FLAGS", C.last_error);
    }
    return TRUE;
}

/* As in the existing Entry-to-Root move, the authenticated issuer must keep
   full-file guards through the complete child tree.  Each local source is
   closed only after its replacement is known and inheritable. */
static BOOL g2_formal_provider_move_to_S(G2FormalProviders *set,HANDLE *out)
{
    HANDLE self=(HANDLE)(LONG_PTR)-1;size_t i,j;uint64_t used;uintptr_t src,dst;
    if(!set||!out)return fail("ROOT_PROVIDER_MOVE_ARGUMENTS",0);
    src=(uintptr_t)set->handles;dst=(uintptr_t)out;
    if(src>UINTPTR_MAX-sizeof(set->handles)||dst>UINTPTR_MAX-sizeof(set->handles)||
       (src<dst+sizeof(set->handles)&&dst<src+sizeof(set->handles)))
        return fail("ROOT_PROVIDER_MOVE_OUTPUT_ALIAS",0);
    for(i=0;i<_countof(set->handles);++i){
        BOOL held=FALSE;HANDLE source=set->handles[i];out[i]=NULL;
        if(!source||source==INVALID_HANDLE_VALUE){C.uncertain=TRUE;return fail("ROOT_PROVIDER_MOVE_SOURCE_UNKNOWN",0);}
        for(j=0;j<i;++j)if(set->handles[j]==source){C.uncertain=TRUE;return fail("ROOT_PROVIDER_MOVE_SOURCE_ALIAS",0);}
        for(j=0;j<C.held_count;++j)if(C.held[j].value==source&&!C.held[j].closed){held=TRUE;break;}
        if(!held){C.uncertain=TRUE;return fail("ROOT_PROVIDER_MOVE_NOT_HELD",0);}
    }
    used=(uint64_t)C.live+g2_entry_pending_untracked;
    if(used>=(uint64_t)C.handle_cap){
        if(!g2_root_report_snapshot_done)g2_root_note_refusal(O_DUPLICATE_HANDLE,4);
        C.last_error=ERROR_NOT_ENOUGH_QUOTA;return fail("ROOT_PROVIDER_MOVE_RESERVATION",C.last_error);
    }
    for(i=0;i<_countof(set->handles);++i){
        HANDLE source=set->handles[i];DWORD flags=0;BOOL ok,issued=FALSE;
        ok=(BOOL)CALL(O_DUPLICATE_HANDLE,0,0,(issued=TRUE,DuplicateHandle(self,source,self,&out[i],
                 i%2?SECTION_MAP_READ:G2_SOURCE_OBSERVER_ACCESS,TRUE,0)));
        if(out[i])hold(out[i],"root_S_moved_provider_grant");
        if(!issued)return FALSE;
        if(!ok||!out[i]||C.uncertain){C.uncertain=TRUE;return fail("ROOT_PROVIDER_MOVE_DUPLICATE_UNKNOWN",C.last_error);}
        if(!CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(out[i],&flags))||
           (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE))!=HANDLE_FLAG_INHERIT){
            C.uncertain=TRUE;return fail("ROOT_PROVIDER_MOVE_FLAGS_UNKNOWN",C.last_error);}
        if(!close_held(source))return FALSE;
        set->handles[i]=NULL;
    }
    return TRUE;
}

static int g2_formal_provider_forward_component(int argc, wchar_t **argv)
{
    uint64_t meta, section;
    DWORD granted, flags;
    HANDLE self_meta, self_section, forwarded[2 * G2_FORMAL_PROVIDER_COUNT] = {0};
    size_t i;
    BOOL ok, closed;
    if (argc != 4 + 2 * (int)G2_FORMAL_PROVIDER_COUNT || !g2_chain_open_meter(0, 64) ||
        !root_decimal(argv[2 + 2 * G2_FORMAL_PROVIDER_COUNT], &meta) ||
        !root_decimal(argv[3 + 2 * G2_FORMAL_PROVIDER_COUNT], &section) || meta == section) return 2;
    self_meta = (HANDLE)(UINT_PTR)meta; self_section = (HANDLE)(UINT_PTR)section;
    if (!root_query_handle(self_meta, G2_SOURCE_OBSERVER_ACCESS, &granted)) return 2;
    hold(self_meta, "forward_component_self_metadata");
    if (!root_query_handle(self_section, SECTION_MAP_READ, &granted)) return 2;
    hold(self_section, "forward_component_self_section");
    ok = g2_formal_provider_accept(argv + 2, &g2_root_providers) &&
         g2_formal_provider_bind(&g2_root_providers, self_meta, self_section) &&
         g2_formal_provider_forward(&g2_root_providers, forwarded);
    for (i = 0; ok && i < _countof(forwarded); ++i) {
        flags = 0;
        if (!CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(forwarded[i], &flags)) ||
            !(flags & HANDLE_FLAG_INHERIT) ||
            !root_query_handle(forwarded[i], i % 2 ? SECTION_MAP_READ : G2_SOURCE_OBSERVER_ACCESS, &granted)) ok = FALSE;
    }
    C.tail = TRUE; closed = release_all();
    if (ok && closed && !C.source_read_requests && !C.issue[0])
        return (int)(G2_ROLE_SOURCE_TAG | g2_root_providers.matched);
    if (closed && !strcmp(C.issue, "FORMAL_PROVIDER_WRONG_BACKING") && C.issue_error == 0xC00000D4UL)
        return 3;
    return 2;
}

static int g2_formal_provider_component(int argc, wchar_t **argv)
{
    uint64_t meta, section;
    DWORD granted;
    BOOL ok, closed;
    HANDLE self_meta, self_section;
    if (argc != 4 + 2 * (int)G2_FORMAL_PROVIDER_COUNT || !g2_chain_open_meter(0, 64) ||
        !root_decimal(argv[2 + 2 * G2_FORMAL_PROVIDER_COUNT], &meta) ||
        !root_decimal(argv[3 + 2 * G2_FORMAL_PROVIDER_COUNT], &section) || meta == section) return 2;
    self_meta = (HANDLE)(UINT_PTR)meta; self_section = (HANDLE)(UINT_PTR)section;
    if (!root_query_handle(self_meta, G2_SOURCE_OBSERVER_ACCESS, &granted)) return 2;
    hold(self_meta, "component_self_metadata");
    if (!root_query_handle(self_section, SECTION_MAP_READ, &granted)) return 2;
    hold(self_section, "component_self_section");
    ok = g2_formal_provider_accept(argv + 2, &g2_root_providers) &&
         g2_formal_provider_bind(&g2_root_providers, self_meta, self_section);
    C.tail = TRUE;
    closed = release_all();
    if (ok && closed && !C.source_read_requests && !C.issue[0])
        return (int)(G2_ROLE_SOURCE_TAG | g2_root_providers.matched);
    if (closed && !strcmp(C.issue, "FORMAL_PROVIDER_WRONG_BACKING") && C.issue_error == 0xC00000D4UL)
        return 3;
    return 2;
}
#endif
