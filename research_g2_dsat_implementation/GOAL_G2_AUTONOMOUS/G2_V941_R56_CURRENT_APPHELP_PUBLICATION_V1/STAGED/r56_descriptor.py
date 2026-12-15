"""Bounded owner/control extraction for self-relative Windows descriptors.

Callers must establish provenance and protection of the source descriptor.
This parser does not decide descriptor validity, access, or object identity.
"""
import _sha2


def owner_sid_text(sid):
    """Convert one complete SID byte sequence to the Windows string form."""
    if type(sid) is not bytes or len(sid) < 8:
        raise ValueError("SID_HEADER")
    revision, count = sid[0], sid[1]
    if revision != 1 or count > 15 or len(sid) != 8 + 4 * count:
        raise ValueError("SID_SHAPE")
    authority = int.from_bytes(sid[2:8], "big")
    authority_text = str(authority) if authority <= 0xFFFFFFFF else f"0x{authority:X}"
    parts = ["S", str(revision), authority_text]
    parts.extend(str(int.from_bytes(sid[i:i + 4], "little"))
                 for i in range(8, len(sid), 4))
    return "-".join(parts)


def descriptor_owner_control(raw):
    """Extract fields used by R56 from a supplied, self-relative descriptor."""
    if type(raw) is not bytes or not 20 <= len(raw) <= 4096:
        raise ValueError("DESCRIPTOR_SIZE_OR_TYPE")
    revision = raw[0]
    control = int.from_bytes(raw[2:4], "little")
    owner_offset = int.from_bytes(raw[4:8], "little")
    if revision != 1 or not control & 0x8000:
        raise ValueError("DESCRIPTOR_HEADER")
    if owner_offset < 20 or owner_offset % 4 or owner_offset + 8 > len(raw):
        raise ValueError("DESCRIPTOR_OWNER_OFFSET")
    count = raw[owner_offset + 1]
    owner_end = owner_offset + 8 + count * 4
    if count > 15 or owner_end > len(raw):
        raise ValueError("DESCRIPTOR_OWNER_LENGTH")
    owner = owner_sid_text(raw[owner_offset:owner_end])
    return {"raw": raw, "sha256": _sha2.sha256(raw).hexdigest(), "owner": owner,
            "protected": bool(control & 0x1000)}
