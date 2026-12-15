def drain(proc, deadline, lanes, meter):
    handles = {name: msvcrt.get_osfhandle(getattr(proc, name).fileno()) for name in lanes}
    terminal = False
    while not (terminal and all(lane["EOF"] for lane in lanes.values())):
        need(monotonic() < deadline and meter["rounds"] < 700, "V810_OUTER_DEADLINE")
        meter["rounds"] += 1
        for name, lane in lanes.items():
            if lane["EOF"]:
                continue
            lane["PeekNamedPipe"] += 1
            try:
                available, _ = win.PeekNamedPipe(handles[name], 0)
            except OSError as error:
                if error.winerror != 109:
                    raise
                lane["EOF"] = True
                continue
            if available:
                count = min(available, 256, CAPS[name] + 1 - len(lane["raw"]))
                need(count > 0, "V810_LANE_CAP")
                lane["ReadFile"] += 1
                lane["read_requested"] += count
                raw, status = win.ReadFile(handles[name], count)
                need(status == 0 and 0 < len(raw) <= count, "V810_LANE_READ")
                lane["raw"].extend(raw)
                need(len(lane["raw"]) <= CAPS[name], "V810_LANE_WIDTH")
        wait_ms = max(0, min(250, int((deadline - monotonic()) * 1000)))
        if terminal:
            if not all(lane["EOF"] for lane in lanes.values()):
                sleep(wait_ms / 1000)
        else:
            meter["WaitForSingleObject"] += 1
            terminal = win.WaitForSingleObject(proc._handle, wait_ms) == 0
    return win.GetExitCodeProcess(proc._handle)
