"""A single, metered Windows byte-pipe reader with one reusable event."""
import ctypes
from ctypes import wintypes


ERROR_BROKEN_PIPE = 109
ERROR_IO_PENDING = 997


class OverlappedPacket(ctypes.Structure):
    _fields_ = [
        ("internal", ctypes.c_size_t), ("internal_high", ctypes.c_size_t),
        ("offset", wintypes.DWORD), ("offset_high", wintypes.DWORD),
        ("event", wintypes.HANDLE),
    ]


class OverlappedByteReader:
    def __init__(self, sdk, api, pipe, kernel):
        self.sdk, self.api, self.pipe, self.kernel = sdk, api, pipe, kernel
        self.pending = None
        self.event_used = False
        api.budget.charge("CreateEventW_capture", tail=True)
        handle = kernel.CreateEventW(None, True, False, None)
        api.win(handle not in (None, 0), "capture completion event")
        self.event = sdk.OwnedHandle(api, handle, "capture_completion_event")

    def read(self, pipe, maximum, *, tail=True):
        self.sdk.need(pipe is self.pipe and self.pending is None and not self.event.closed
                      and type(maximum) is int and 0 < maximum <= 512, "CAPTURE_OVERLAPPED_READ_SCOPE")
        api = self.api
        if self.event_used:
            api.budget.charge("ResetEvent_capture", tail=tail)
            api.win(self.kernel.ResetEvent(self.event.value), "reset completed capture event")
        packet = OverlappedPacket()
        packet.event = self.event.value
        buffer = ctypes.create_string_buffer(maximum)
        api.budget.charge("ReadFile_capture_overlapped", read=maximum, tail=tail)
        self.pending = (packet, buffer)
        self.event_used = True
        try:
            ok = api.ReadFile(pipe.value, buffer, maximum, None, ctypes.byref(packet))
            error = 0 if ok else ctypes.get_last_error()
            if error == ERROR_BROKEN_PIPE:
                self.pending = None
                return b""
            if not ok and error != ERROR_IO_PENDING:
                raise ctypes.WinError(error, "capture ReadFile")
            if error == ERROR_IO_PENDING:
                self.wait(tail=tail)
            actual = wintypes.DWORD()
            api.budget.charge("GetOverlappedResult_capture", read=4, tail=tail)
            ok = self.kernel.GetOverlappedResult(pipe.value, ctypes.byref(packet), ctypes.byref(actual), False)
            error = 0 if ok else ctypes.get_last_error()
            if error == ERROR_BROKEN_PIPE:
                self.pending = None
                return b""
            if not ok:
                raise ctypes.WinError(error, "capture overlapped result")
            self.pending = None
            self.sdk.need(0 < actual.value <= maximum, "CAPTURE_OVERLAPPED_RETURN_WIDTH")
            return bytes(buffer.raw[:actual.value])
        except BaseException:
            if self.pending is not None:
                api.budget.retained.append(self)
            raise

    def wait(self, *, tail):
        api = self.api
        effective_tail = tail or api.budget.cleanup
        limit = api.budget.tail_until_ns if effective_tail else api.budget.work_until_ns
        while True:
            remaining = limit - self.sdk.moment_ns()
            if remaining <= 0:
                raise self.sdk.HostUnknown("CAPTURE_OVERLAPPED_DEADLINE")
            milliseconds = min(1000, max(1, remaining // 1_000_000))
            api.budget.charge("WaitForSingleObject_capture_event", tail=tail)
            status = api.WaitForSingleObject(self.event.value, milliseconds)
            if status == 0:
                return
            self.sdk.need(status == self.sdk.WAIT_TIMEOUT, "CAPTURE_OVERLAPPED_WAIT_STATUS")

    def close(self):
        self.sdk.need(self.pending is None, "CAPTURE_OVERLAPPED_STILL_PENDING")
        self.event.close(tail=True)
