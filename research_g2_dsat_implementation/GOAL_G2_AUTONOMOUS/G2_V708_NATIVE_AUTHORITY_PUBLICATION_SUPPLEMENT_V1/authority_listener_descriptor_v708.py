from ctypes import wintypes
from hashlib import sha256
import ctypes


def listener_descriptor_reader(api, require):
    api.budget.charge("resolve_named_listener_descriptor_checks",calls=3)
    library=ctypes.WinDLL(r"C:\Windows\System32\advapi32.dll",use_last_error=True)
    valid=library.IsValidSecurityDescriptor
    valid.argtypes=(ctypes.c_void_p,)
    valid.restype=wintypes.BOOL
    length=library.GetSecurityDescriptorLength
    length.argtypes=(ctypes.c_void_p,)
    length.restype=wintypes.DWORD

    def inspect(handle):
        raw=ctypes.create_string_buffer(4096)
        reported=wintypes.DWORD()
        api.budget.charge("GetKernelObjectSecurity_listener",read=len(raw))
        api.win(api.GetKernelObjectSecurity(handle.value,7,raw,len(raw),ctypes.byref(reported)),
                "listener security descriptor")
        control=wintypes.WORD()
        revision=wintypes.DWORD()
        api.budget.charge("GetSecurityDescriptorControl_listener")
        api.win(api.GetSecurityDescriptorControl(raw,ctypes.byref(control),ctypes.byref(revision)),
                "listener descriptor control")
        require(bool(control.value & 0x8000),"DIAGNOSTIC_LISTENER_DESCRIPTOR_NOT_RELATIVE")
        api.budget.charge("IsValidSecurityDescriptor_listener")
        require(bool(valid(raw)),"DIAGNOSTIC_LISTENER_DESCRIPTOR_INVALID")
        api.budget.charge("GetSecurityDescriptorLength_listener")
        actual=length(raw)
        require(20<=actual<=len(raw) and reported.value in (0,actual),
                "DIAGNOSTIC_LISTENER_DESCRIPTOR_LENGTH")
        owner=ctypes.c_void_p()
        defaulted=wintypes.BOOL()
        api.budget.charge("listener_descriptor_owner_sid_and_release",calls=3)
        api.win(api.GetSecurityDescriptorOwner(raw,ctypes.byref(owner),ctypes.byref(defaulted)),
                "listener descriptor owner")
        require(bool(owner.value),"DIAGNOSTIC_LISTENER_DESCRIPTOR_OWNER")
        body=raw.raw[:actual]
        return {"raw":body,"sha256":sha256(body).hexdigest(),"owner":api.sid_text(owner),
                "protected":bool(control.value & 0x1000),
                "descriptor_bytes":actual,"kernel_reported_bytes":reported.value}

    return inspect
