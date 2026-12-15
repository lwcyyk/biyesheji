"""Verify mapped images while borrowing at most one original file at a time."""


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def verify_serial_images(backend, paths, files, acquire, released):
    """The holder retains all originals. Acquisition and close are sequenced by the caller."""
    require(type(files) is list and 0 < len(files) <= 64, "R56_SERIAL_CATALOGUE")
    expected = {}
    for report in files:
        require(type(report) is dict and set(report) == {"path", "identity", "bytes", "sha256"}
                and type(report["path"]) is str and paths.isabs(report["path"])
                and type(report["bytes"]) is int and report["bytes"] > 0
                and all(type(report[k]) is str and len(report[k]) == n
                        and all(c in "0123456789abcdef" for c in report[k])
                        for k, n in (("identity", 48), ("sha256", 64))), "R56_SERIAL_CATALOGUE_ROW")
        key = paths.normcase(paths.normpath(report["path"]))
        require(key not in expected, "R56_SERIAL_CATALOGUE_PATH_ALIAS")
        expected[key] = report.copy()

    indices = {name: index for index, name in enumerate(backend.API_NAMES)}
    operations = read_requested = live = acquired = peak = 0

    def call(name, *args, read=0):
        nonlocal operations, read_requested
        operations += 1
        read_requested += read
        require(operations <= 1024, "R56_SERIAL_NATIVE_CALL_LIMIT")
        frame = backend.Frame()
        opcode = 45 if name == "NtQueryObject" else indices[name]
        backend.invoke(frame, opcode, args)
        result = frame.snapshot()
        require(result["stage"] == 2, "R56_SERIAL_NATIVE_RETURN_UNKNOWN")
        if name == "NtQueryObject":
            require(result["opcode"] == 45 and result["return_kind"] == 4 and result["raw_transferred"] == 56,
                    "R56_SERIAL_OBJECT_BASIC_ABI")
        frame.ack()
        return result["raw_return"]

    def metadata(handle, row):
        info, standard = bytearray(24), bytearray(24)
        require(call("GetFileInformationByHandleEx", handle, 18, info, len(info), read=24) == 1
                and call("GetFileInformationByHandleEx", handle, 1, standard, len(standard), read=24) == 1,
                "R56_SERIAL_FILE_QUERIES")
        identity = f'{int.from_bytes(info[:8], "little"):016x}' + info[8:].hex()
        require(identity == row["identity"] and int.from_bytes(standard[8:16], "little", signed=True) == row["bytes"]
                and not any(standard[20:22]), "R56_SERIAL_WRONG_ORIGINAL")

    current = call("GetCurrentProcess")
    modules, needed = bytearray(4096), bytearray(4)
    require(call("K32EnumProcessModulesEx", current, modules, len(modules), needed, 3, read=4100) == 1,
            "R56_SERIAL_LIVE_MODULE_ENUM")
    width = int.from_bytes(needed, "little")
    require(0 < width <= len(modules) and width % 8 == 0, "R56_SERIAL_LIVE_MODULE_WIDTH")
    addresses = {}
    for at in range(0, width, 8):
        address = int.from_bytes(modules[at:at+8], "little")
        text = bytearray(2048)
        used = call("K32GetModuleFileNameExW", current, address, text, 1024, read=2048)
        require(0 < used < 1024, "R56_SERIAL_LIVE_MODULE_NAME")
        path = paths.normcase(paths.normpath(bytes(text[:used*2]).decode("utf-16-le")))
        require(path in expected and path not in addresses, "R56_SERIAL_LIVE_SET_CHANGED")
        addresses[path] = address
    require(addresses.keys() == expected.keys(), "R56_SERIAL_LIVE_SET_INCOMPLETE")

    matched = []
    for ordinal, key in enumerate(sorted(expected), 1):
        row = expected[key]
        require(live == 0, "R56_SERIAL_PRIOR_LEASE_OPEN")
        handle = acquire(ordinal, row.copy())
        require(type(handle) is int and 0 < handle < 2**64, "R56_SERIAL_RECEIVED_HANDLE")
        live += 1
        acquired += 1
        peak = max(peak, live)
        view = section = None
        try:
            details = bytearray(56)
            require(call("NtQueryObject", handle, details, read=56) == 0
                    and int.from_bytes(details[4:8], "little") == 0x120089,
                    "R56_SERIAL_FILE_ACCESS")
            metadata(handle, row)
            section = call("CreateFileMappingRead", handle)
            require(section, "R56_SERIAL_SECTION")
            live += 1
            peak = max(peak, live)
            view = call("MapViewOfFileRead", section)
            require(view, "R56_SERIAL_VIEW")
            require(call("NtAreMappedFilesTheSame", addresses[key], view) == 0, "R56_SERIAL_BACKING_MISMATCH")
            metadata(handle, row)
        finally:
            if view:
                require(call("UnmapViewOfFile", view) == 1, "R56_SERIAL_UNMAP_UNKNOWN")
            if section:
                require(call("CloseHandle", section) == 1, "R56_SERIAL_SECTION_CLOSE_UNKNOWN")
                live -= 1
            require(call("CloseHandle", handle) == 1, "R56_SERIAL_LEASE_CLOSE_UNKNOWN")
            live -= 1
        released(ordinal, row.copy())
        matched.append({"path": row["path"], "identity": row["identity"], "status": 0, "lease_closed": True})
    return {"matched": matched, "explicit_full_body_read_requests": 0, "local_mapped_source_handle_peak": peak,
            "acquired_leases": acquired, "named_native_calls": operations,
            "named_native_metadata_requests": read_requested, "all_leases_closed": live == 0}
