"""Candidate read-and-parse adapter for an already owned Windows handle."""
from r56_descriptor import descriptor_owner_control


class DescriptorQueryError(RuntimeError):
    def __init__(self, reason, native_record=None):
        super().__init__(reason)
        self.reason = reason
        self.native_record = native_record


def descriptor_from_handle(backend, handle, budget):
    """Read owner/group/DACL once and expose the existing SDK's fields.

    External ownership, immutable loading, and complete resource accounting are
    obligations of the enclosing R56 host; this adapter grants no execution.
    """
    if type(handle) is not int or handle <= 0:
        raise DescriptorQueryError("DESCRIPTOR_HANDLE")
    body = bytearray(4096)
    used = bytearray(4)
    frame = backend.Frame()
    budget.charge("descriptor_kernel_query", read=4096, calls=1)
    backend.invoke(frame, 27, (handle, 7, body, len(body), used))
    evidence = frame.snapshot()
    if evidence["stage"] != 2:
        raise DescriptorQueryError("DESCRIPTOR_QUERY_UNKNOWN", evidence)
    frame.ack()
    if evidence["raw_return"] != 1:
        raise DescriptorQueryError("DESCRIPTOR_QUERY_FAILED", evidence)
    length = evidence["raw_transferred"]
    if not 20 <= length <= len(body) or length != int.from_bytes(used, "little"):
        raise DescriptorQueryError("DESCRIPTOR_QUERY_SIZE", evidence)
    return descriptor_owner_control(bytes(body[:length]))
