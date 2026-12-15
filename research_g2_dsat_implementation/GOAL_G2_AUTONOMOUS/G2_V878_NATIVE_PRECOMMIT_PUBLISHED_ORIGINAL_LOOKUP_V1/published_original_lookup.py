"""Supply a pre-Commit reference from an independently issued read-only lease."""

import ctypes
from ctypes import wintypes
from hashlib import sha256
from pathlib import Path


DOCUMENTS = (("manifest.json", 32768), ("execution_plan.json", 32768), ("issuer_commit.json", 8192))
READ_CHUNK = 8192
MUTATIONS = 0xD0156
READ_LEASE_ACCESS = 0x120089


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def hexadecimal(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


def verify_access(api, ordinary, original):
    descriptor = api.descriptor(original)
    mask = api.allowed_mask(descriptor["raw"], ordinary)
    require(descriptor["owner"] in ("S-1-5-32-544", "S-1-5-18") and descriptor["protected"]
            and not mask & MUTATIONS, "PUBLISHED_ORIGINAL_PROTECTION")
    return descriptor["sha256"], mask


def require_read_lease(api, lease):
    api.budget.charge("published_lease_query_symbol", calls=2)
    query = ctypes.WinDLL(r"C:\Windows\System32\ntdll.dll").NtQueryObject
    query.restype = ctypes.c_long
    query.argtypes = (wintypes.HANDLE, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD, ctypes.c_void_p)
    info = (wintypes.DWORD * 14)()
    used = wintypes.DWORD()
    api.budget.charge("published_lease_granted_access", read=ctypes.sizeof(info))
    status = query(lease.value, 0, ctypes.byref(info), ctypes.sizeof(info), ctypes.byref(used))
    require(status == 0 and used.value >= 8 and info[1] == READ_LEASE_ACCESS,
            "PUBLISHED_ORIGINAL_READ_ACCESS")


def verify_lease(api, ordinary, lease, reference, width, check_deadline):
    """Use the start-of-file lease while its owner continues to hold it."""
    require(not lease.closed and not ordinary.closed, "PUBLISHED_ORIGINAL_UNAVAILABLE")
    require(type(reference) is dict and set(reference) == {"path", "identity", "bytes", "sha256"}
            and type(reference["bytes"]) is int and 0 < reference["bytes"] <= width
            and hexadecimal(reference["identity"], 48) and hexadecimal(reference["sha256"], 64),
            "PUBLISHED_ORIGINAL_REFERENCE")
    path = Path(reference["path"])
    require(path.is_absolute(), "PUBLISHED_ORIGINAL_PATH")
    check_deadline()
    facts = api.identity(lease, path, require_unique_link=True)
    require(facts["identity"] == reference["identity"] and facts["bytes"] == reference["bytes"],
            "PUBLISHED_ORIGINAL_FILE_ID")
    require_read_lease(api, lease)
    verify_access(api, ordinary, lease)
    remaining = facts["bytes"]
    digest = sha256()
    while remaining:
        check_deadline()
        count = min(remaining, READ_CHUNK)
        data = api.read(lease, count)
        require(type(data) is bytes and len(data) == count, "PUBLISHED_ORIGINAL_SHORT_READ")
        digest.update(data)
        remaining -= count
    check_deadline()
    require(api.read(lease, 1) == b"" and digest.hexdigest() == reference["sha256"],
            "PUBLISHED_ORIGINAL_DIGEST_OR_EOF")
    api.source_end_identity(lease, facts)
    check_deadline()
    return facts


class PublishedPrecommitLookup:
    """The caller owns the admitted publisher and every lease, including failed attempts.

    receive_publication returns a request-bound reference and the publisher's start-of-file lease
    held with read sharing. It performs its own authenticated receipt intake. This lookup does not issue documents.
    """

    def __init__(self, sdk, api, registration, *, directory_original, directory_ref, ordinary,
                 publisher_original, publisher_birth, receive_publication):
        require(type(directory_ref) is dict and set(directory_ref) >= {"path", "identity", "descriptor_sha256",
                "ordinary_maximum"} and callable(receive_publication), "PUBLISHED_LOOKUP_INPUT")
        self.directory = Path(directory_ref["path"])
        require(self.directory.is_absolute() and registration.live_shape(publisher_birth)
                and not publisher_birth["in_job"] and not publisher_original.closed, "PUBLISHED_LOOKUP_AUTHORITY")
        self.sdk, self.api, self.registration = sdk, api, registration
        self.directory_original, self.directory_ref, self.ordinary = directory_original, directory_ref.copy(), ordinary
        self.publisher_original, self.publisher_birth = publisher_original, publisher_birth.copy()
        self.receive_publication = receive_publication
        self.index = 0
        self.spent_after_failure = False
        self.attempts = []

    def verify_origins(self, deadline):
        require(type(deadline) is int and self.sdk.moment_ns() < deadline <= self.api.budget.work_until_ns,
                "PUBLISHED_LOOKUP_DEADLINE")
        require(not self.directory_original.closed and not self.ordinary.closed and not self.publisher_original.closed,
                "PUBLISHED_LOOKUP_ORIGINALS_CLOSED")
        observed = self.registration.verify_original(self.api, self.publisher_original, self.publisher_birth)
        require(observed == self.publisher_birth, "PUBLISHED_LOOKUP_PUBLISHER_ORIGINAL")
        parent = self.api.identity(self.directory_original, self.directory, directory=True)
        desc, mask = verify_access(self.api, self.ordinary, self.directory_original)
        require(parent["identity"] == self.directory_ref["identity"] and desc == self.directory_ref["descriptor_sha256"]
                and mask == self.directory_ref["ordinary_maximum"], "PUBLISHED_LOOKUP_DIRECTORY_ORIGINAL")

    def __call__(self, leaf, context, deadline):
        require(not self.spent_after_failure and self.index < len(DOCUMENTS), "PUBLISHED_LOOKUP_ALREADY_SPENT")
        self.spent_after_failure = True
        expected_leaf, width = DOCUMENTS[self.index]
        require(leaf == expected_leaf and type(context) is dict and all(
                type(context.get(role + "_pid")) is int and context[role + "_pid"] > 0
                and context[role + "_pid"] != self.publisher_birth["pid"] for role in ("issuer", "entry", "observer")),
                "PUBLISHED_LOOKUP_PHASE_OR_ALIAS")
        self.verify_origins(deadline)
        request_sha = sha256(self.sdk.canonical({"leaf": leaf, "context": context})).hexdigest()
        result = self.receive_publication(leaf, request_sha, deadline)
        require(type(result) is dict and set(result) == {"lease", "reference", "request_sha256"},
                "PUBLISHED_LOOKUP_RECEIPT_SCOPE")
        lease, reference = result["lease"], result["reference"]
        prior = tuple(self.attempts)
        self.attempts.append(lease)
        require(result["request_sha256"] == request_sha and type(reference) is dict
                and reference.get("path") == str(self.directory / leaf) and lease not in prior
                and lease is not self.directory_original, "PUBLISHED_LOOKUP_REQUEST_OR_LEASE")

        def check_time():
            require(self.sdk.moment_ns() < deadline <= self.api.budget.work_until_ns, "PUBLISHED_LOOKUP_DEADLINE")

        verify_lease(self.api, self.ordinary, lease, reference, width, check_time)
        self.verify_origins(deadline)
        self.index += 1
        self.spent_after_failure = False
        return reference.copy()
