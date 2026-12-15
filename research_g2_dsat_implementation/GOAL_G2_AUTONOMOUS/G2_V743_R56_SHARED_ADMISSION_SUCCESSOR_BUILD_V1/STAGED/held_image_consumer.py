"""Verify that live images are backed by exact retained read-only file objects."""


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def observe_shared_images(backend, os_path, rows, alternate=None):
    """Borrow verified originals. The caller retains all source handles."""
    require(type(rows) is list and 0 < len(rows) <= 64, "SHARED_IMAGE_CATALOGUE_SIZE")
    keys = {"path", "identity", "bytes", "sha256", "handle"}
    offered = {}
    for row in rows + ([] if alternate is None else [alternate]):
        require(type(row) is dict and set(row) == keys and type(row["path"]) is str
                and 0 < len(row["path"]) <= 511 and os_path.isabs(row["path"])
                and type(row["handle"]) is int and 0 < row["handle"] < 2**64
                and type(row["bytes"]) is int and row["bytes"] > 0
                and all(type(row[key]) is str and len(row[key]) == width
                        and all(char in "0123456789abcdef" for char in row[key])
                        for key, width in (("identity", 48), ("sha256", 64))), "SHARED_IMAGE_REFERENCE")
        if row is not alternate:
            key = os_path.normcase(os_path.normpath(row["path"]))
            require(key not in offered, "SHARED_IMAGE_PATH_ALIAS")
            offered[key] = row
    require(len({row["handle"] for row in rows}) == len(rows), "SHARED_IMAGE_HANDLE_ALIAS")

    indices = {name: i for i, name in enumerate(backend.API_NAMES)}
    calls = metadata = 0

    def invoke(name, *args, read=0):
        nonlocal calls, metadata
        calls += 1
        metadata += read
        require(calls <= 1024, "SHARED_IMAGE_CALL_LIMIT")
        frame = backend.Frame()
        backend.invoke(frame, indices[name], args)
        observed = frame.snapshot()
        require(observed["stage"] == 2, "SHARED_IMAGE_NATIVE_RETURN_UNKNOWN")
        frame.ack()
        return observed["raw_return"]

    def same_metadata(row):
        file_id, standard = bytearray(24), bytearray(24)
        handle = row["handle"]
        require(invoke("GetFileInformationByHandleEx", handle, 18, file_id, len(file_id), read=len(file_id)) == 1
                and invoke("GetFileInformationByHandleEx", handle, 1, standard, len(standard), read=len(standard)) == 1,
                "SHARED_IMAGE_METADATA")
        identity = f'{int.from_bytes(file_id[:8], "little"):016x}' + file_id[8:].hex()
        require(identity == row["identity"] and int.from_bytes(standard[8:16], "little", signed=True) == row["bytes"]
                and not any(standard[20:22]), "SHARED_IMAGE_WRONG_ORIGINAL")

    def compare(address, row):
        same_metadata(row)
        section = invoke("CreateFileMappingRead", row["handle"])
        require(section, "SHARED_IMAGE_READ_SECTION")
        view = None
        try:
            view = invoke("MapViewOfFileRead", section)
            require(view, "SHARED_IMAGE_READ_VIEW")
            status = invoke("NtAreMappedFilesTheSame", address, view)
        finally:
            if view:
                require(invoke("UnmapViewOfFile", view) == 1, "SHARED_IMAGE_UNMAP_UNKNOWN")
            require(invoke("CloseHandle", section) == 1, "SHARED_IMAGE_SECTION_CLOSE_UNKNOWN")
        same_metadata(row)
        return status

    current = invoke("GetCurrentProcess")
    modules, needed = bytearray(4096), bytearray(4)
    require(invoke("K32EnumProcessModulesEx", current, modules, len(modules), needed, 3,
                   read=len(modules)+len(needed)) == 1, "SHARED_IMAGE_MODULE_ENUM")
    width = int.from_bytes(needed, "little")
    require(0 < width <= len(modules) and width % 8 == 0, "SHARED_IMAGE_MODULE_WIDTH")
    matched = {}
    for offset in range(0, width, 8):
        address = int.from_bytes(modules[offset:offset+8], "little")
        raw_path = bytearray(2048)
        n = invoke("K32GetModuleFileNameExW", current, address, raw_path, 1024, read=len(raw_path))
        require(0 < n < 1024, "SHARED_IMAGE_MODULE_PATH")
        path = bytes(raw_path[:n*2]).decode("utf-16-le")
        key = os_path.normcase(os_path.normpath(path))
        require(key in offered and key not in matched, "SHARED_IMAGE_LIVE_SET_CHANGED")
        row = offered[key]
        require(compare(address, row) == 0, "SHARED_IMAGE_BACKING_MISMATCH")
        matched[key] = {"path": path, "identity": row["identity"], "status": 0, "address": address}
    require(matched.keys() == offered.keys(), "SHARED_IMAGE_LIVE_SET_INCOMPLETE")

    negative = None
    if alternate is not None:
        intended = os_path.normcase(os_path.normpath(alternate["path"]))
        require(intended in matched and alternate["identity"] != offered[intended]["identity"]
                and alternate["bytes"] == offered[intended]["bytes"]
                and alternate["sha256"] == offered[intended]["sha256"]
                and alternate["handle"] not in {r["handle"] for r in rows}, "SHARED_IMAGE_ALTERNATE_SCOPE")
        status = compare(matched[intended]["address"], alternate)
        require(status != 0, "SHARED_IMAGE_DISTINCT_EQUAL_BYTES_ACCEPTED")
        negative = {"path": alternate["path"], "different_identity": alternate["identity"], "status": status}

    return {"matched": [{k: v for k, v in row.items() if k != "address"} for row in matched.values()],
            "negative_equal_bytes": negative, "native_calls_before_source_close": calls,
            "metadata_read_requests": metadata, "explicit_full_body_read_requests": 0}
