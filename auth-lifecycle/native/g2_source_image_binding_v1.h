#ifndef G2_SOURCE_IMAGE_BINDING_V1_H
#define G2_SOURCE_IMAGE_BINDING_V1_H

/* Component-only instrumentation. The native comparison describes backing
   objects on the tested Windows build; it is not an image-byte attestation. */
__declspec(dllimport) LONG NTAPI NtAreMappedFilesTheSame(PVOID, PVOID);

enum {
    G2_MAP_SIZE = 4096,
    G2_OP_SECTION = O_LAST,
    G2_OP_VIEW,
    G2_OP_VIEW_INFO,
    G2_OP_SAME_BACKING,
    G2_OP_UNMAP,
    G2_OP_MODULE_HOLD,
    G2_OP_MODULE_RELEASE
};

static HANDLE g2_source_map_grant(HANDLE guard)
{
    HANDLE self = (HANDLE)(LONG_PTR)-1;
    HANDLE section, grant = NULL;

    section = hold((HANDLE)(ULONG_PTR)CALL(G2_OP_SECTION, 0, 0,
                    CreateFileMappingW(guard, NULL, PAGE_READONLY, 0, G2_MAP_SIZE, NULL)),
                   "source_read_only_section");
    if (!section) {
        fail("SOURCE_IMAGE_FILE_MAPPING", C.last_error);
        return NULL;
    }
    if (!CALL(O_DUPLICATE_HANDLE, 0, 0,
              DuplicateHandle(self, section, self, &grant, SECTION_MAP_READ, TRUE, 0))) {
        if (grant)
            C.uncertain = TRUE;
        fail("SOURCE_IMAGE_SECTION_GRANT", C.last_error);
        return NULL;
    }
    hold(grant, "source_read_only_section_grant");
    return close_held(section) ? grant : NULL;
}

static BOOL g2_map_same_backing(HMODULE module, HANDLE grant, LONG *status)
{
    MEMORY_BASIC_INFORMATION image = {0}, mapped = {0};
    PVOID view;
    BOOL ok = FALSE;
    size_t before;

    if (CALL(G2_OP_VIEW_INFO, sizeof(image), 0, VirtualQuery(module, &image, sizeof(image))) !=
            sizeof(image) || image.AllocationBase != module || image.Type != MEM_IMAGE)
        return fail("SOURCE_IMAGE_VIEW_TYPE", C.last_error);

    view = (PVOID)(ULONG_PTR)CALL(G2_OP_VIEW, 0, 0,
                                MapViewOfFile(grant, FILE_MAP_READ, 0, 0, G2_MAP_SIZE));
    if (!view)
        return fail("SOURCE_IMAGE_MAP_VIEW", C.last_error);

    if (CALL(G2_OP_VIEW_INFO, sizeof(mapped), 0, VirtualQuery(view, &mapped, sizeof(mapped))) ==
            sizeof(mapped) && mapped.AllocationBase == view && mapped.Type == MEM_MAPPED &&
        mapped.State == MEM_COMMIT && mapped.Protect == PAGE_READONLY &&
        mapped.RegionSize == G2_MAP_SIZE) {
        before = C.trace_count;
        *status = (LONG)CALL(G2_OP_SAME_BACKING, 0, 0,
                            NtAreMappedFilesTheSame(module, view));
        /* The native operation must have actually returned. A denied meter
           reservation also projects zero through CALL. */
        ok = C.issue[0] == 0 && C.trace_count == before + 1 &&
             C.trace[before].stage == 2 && !C.uncertain;
    } else {
        fail("SOURCE_IMAGE_DATA_VIEW_TYPE", C.last_error);
    }
    if (!ok)
        C.tail = TRUE;
    if (!CALL(G2_OP_UNMAP, 0, 0, UnmapViewOfFile(view)))
        return fail("SOURCE_IMAGE_UNMAP", C.last_error);
    return ok;
}

#endif
