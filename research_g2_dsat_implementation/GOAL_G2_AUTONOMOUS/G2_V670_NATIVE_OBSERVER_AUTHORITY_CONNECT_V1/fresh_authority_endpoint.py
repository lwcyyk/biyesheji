"""Bind an observer-opened local pipe to an original live authority process."""

import ctypes
from ctypes import wintypes
import re


LOCAL_ENDPOINT = re.compile(r"\\\\\.\\pipe\\g2-native-authority-v670-[0-9a-f]{32}")
# The client supplies identification only. Pipe creation and its DACL belong to
# the independently qualified authority.
IDENTIFICATION_ONLY = 0x00110000


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def verify_original_peer(api, pipe, original, birth, *, server_end):
    """Compare the OS-reported pipe peer with the retained original handle."""
    require(type(birth) is dict and set(birth) == {"pid", "created", "exited", "image", "in_job"}
            and type(birth["pid"]) is int and birth["pid"] > 0
            and type(birth["created"]) is int and birth["created"] > 0
            and birth["exited"] == 0, "AUTHORITY_ENDPOINT_BIRTH")
    peer = wintypes.DWORD()
    query = api.GetNamedPipeClientProcessId if server_end else api.GetNamedPipeServerProcessId
    api.budget.charge("fresh_endpoint_peer_pid", read=4)
    api.win(query(pipe.value, ctypes.byref(peer)), "fresh authority pipe peer")
    api.budget.charge("fresh_endpoint_original_pid", read=4)
    require(peer.value == birth["pid"] == api.GetProcessId(original.value), "AUTHORITY_ENDPOINT_PEER_PID")
    actual = api.fingerprint(original, expected_pid=peer.value)
    require(actual == birth, "AUTHORITY_ENDPOINT_PEER_CHANGED")
    return actual


class ObserverAuthorityEndpoint:
    """One client open of the protected attempt's endpoint, with no wait/retry."""

    def __init__(self, sdk, api, endpoint):
        require(isinstance(endpoint, str) and LOCAL_ENDPOINT.fullmatch(endpoint),
                "AUTHORITY_ENDPOINT_NAME_SCOPE")
        self.sdk = sdk
        self.api = api
        self.endpoint = endpoint
        self.open_issued = False

    def connect(self, held, authority_original, authority_birth, deadline):
        api = self.api
        require(not self.open_issued, "AUTHORITY_ENDPOINT_OPEN_ALREADY_ISSUED")
        require(self.sdk.moment_ns() < deadline <= api.budget.work_until_ns,
                "AUTHORITY_ENDPOINT_CONNECT_DEADLINE")
        api.budget.charge("CreateFileW_observer_authority_once")
        self.open_issued = True
        value = api.CreateFileW(self.endpoint, 0xc0000000, 0, None, 3, IDENTIFICATION_ONLY, None)
        pipe = self.sdk.OwnedHandle(api, value, "observer_opened_authority_pipe")
        try:
            mode = wintypes.DWORD(1)
            api.budget.charge("SetNamedPipeHandleState_observer_authority_nowait")
            api.win(api.SetNamedPipeHandleState(pipe.value, ctypes.byref(mode), None, None),
                    "observer authority pipe mode")
            verify_original_peer(api, pipe, authority_original, authority_birth, server_end=False)
            require(self.sdk.moment_ns() < deadline, "AUTHORITY_ENDPOINT_CONNECT_DEADLINE")
        except BaseException:
            pipe.close(tail=True)
            raise
        return held.enter_context(pipe)
