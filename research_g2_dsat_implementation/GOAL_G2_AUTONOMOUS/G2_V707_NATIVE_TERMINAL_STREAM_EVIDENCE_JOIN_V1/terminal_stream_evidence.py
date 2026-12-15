"""Join one authority terminal observation to protected receipts and six archives."""

from hashlib import sha256
import json
from pathlib import Path


ROLES = ("observer", "issuer", "entry")
LANES = ("stdout", "stderr")
ARCHIVE_PREFIX = {
    "observer": "management.observer.",
    "issuer": "observer.issuer.",
    "entry": "issuer.entry.",
}
TERMINAL_KEYS = ("pid", "created", "exited", "image", "in_job")


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def hex_field(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


def unique_members(members):
    document = dict(members)
    require(len(document) == len(members), "TERMINAL_EVIDENCE_DUPLICATE_MEMBER")
    return document


def same_terminal(expected, evidence):
    return (type(evidence) is dict and evidence.get("same_original_handle") is True
            and all(type(evidence.get(k)) is type(expected[k]) and evidence[k] == expected[k]
                    for k in TERMINAL_KEYS))


class TerminalStreamEvidence:
    """Hold verified inputs in the caller's existing custody until disposition."""

    def __init__(self, sdk, api, held, ordinary, directory_original, directory_reference, lane_limits, deadline_ns):
        require(type(lane_limits) is dict
                and set(lane_limits) == {role + "_" + lane for role in ROLES for lane in LANES}
                and all(type(value) is int and value >= 0 for value in lane_limits.values()),
                "TERMINAL_EVIDENCE_LANE_LIMITS")
        require(type(deadline_ns) is int and sdk.moment_ns() < deadline_ns <= api.budget.tail_until_ns
                and api.budget.cleanup is True, "TERMINAL_EVIDENCE_TAIL_BUDGET")
        self.sdk, self.api, self.held, self.ordinary = sdk, api, held, ordinary
        self.directory = Path(directory_reference["path"])
        require(self.directory.is_absolute(), "TERMINAL_EVIDENCE_DIRECTORY")
        require(not directory_original.closed, "TERMINAL_EVIDENCE_DIRECTORY_RELEASED")
        self.directory_original = directory_original
        self.directory_reference = directory_reference.copy()
        self.limits = lane_limits.copy()
        self.deadline_ns = deadline_ns
        self.identities = set()
        self.sources = []
        self.spent = False

    def check_time(self):
        require(self.sdk.moment_ns() < self.deadline_ns, "TERMINAL_EVIDENCE_DEADLINE")

    def protected_access(self, handle):
        descriptor = self.api.descriptor(handle)
        allowed = self.api.allowed_mask(descriptor["raw"], self.ordinary)
        require(descriptor["protected"] and descriptor["owner"] in ("S-1-5-32-544", "S-1-5-18")
                and not allowed & 0xD0156, "TERMINAL_EVIDENCE_PROTECTION")
        return descriptor["sha256"], allowed

    def check_original_directory(self):
        self.check_time()
        ref = self.directory_reference
        parent = self.directory_original
        require(not parent.closed, "TERMINAL_EVIDENCE_DIRECTORY_RELEASED")
        before = self.api.identity(parent, self.directory, directory=True)
        require(before["identity"] == ref["identity"]
                and self.protected_access(parent) == (ref["descriptor_sha256"], ref["ordinary_maximum"]),
                "TERMINAL_EVIDENCE_DIRECTORY_ORIGINAL")
        self.identities.add(before["identity"])
        return parent, before

    def shape(self, reference, leaf, maximum, *, document=False):
        path = self.directory / leaf
        require(type(reference) is dict and reference.get("path") == str(path)
                and hex_field(reference.get("identity"), 48) and hex_field(reference.get("sha256"), 64)
                and type(reference.get("bytes")) is int and int(document) <= reference["bytes"] <= maximum
                and (document or reference.get("EOF") is True), "TERMINAL_EVIDENCE_REFERENCE:" + leaf)
        return path

    def verify(self, reference, leaf, maximum, *, document=False):
        self.check_time()
        path = self.shape(reference, leaf, maximum, document=document)
        require(reference["identity"] not in self.identities, "TERMINAL_EVIDENCE_DUPLICATE_FILE_ID")
        handle = self.held.enter_context(self.api.open(path, 0x80020080, share=1))
        actual = self.api.identity(handle, path, require_unique_link=True)
        require(actual["identity"] == reference["identity"] and actual["bytes"] == reference["bytes"],
                "TERMINAL_EVIDENCE_ORIGINAL:" + leaf)
        self.protected_access(handle)
        digest = sha256()
        contents = bytearray() if document else None
        left = actual["bytes"]
        while left:
            self.check_time()
            size = min(left, 65536)
            chunk = self.api.read(handle, size)
            require(len(chunk) == size, "TERMINAL_EVIDENCE_SHORT:" + leaf)
            left -= size
            digest.update(chunk)
            if contents is not None:
                contents.extend(chunk)
        self.check_time()
        require(not self.api.read(handle, 1) and digest.hexdigest() == reference["sha256"],
                "TERMINAL_EVIDENCE_BODY:" + leaf)
        self.api.source_end_identity(handle, actual)
        self.identities.add(actual["identity"])
        self.sources.append((handle, actual))
        if contents is not None:
            decoded = json.loads(contents, object_pairs_hook=unique_members)
            require(type(decoded) is dict, "TERMINAL_EVIDENCE_DOCUMENT")
            return decoded
        return {"path": str(path), "identity": actual["identity"], "bytes": actual["bytes"],
                "sha256": reference["sha256"], "EOF": True}

    def verify_once(self, independent, manager_reference):
        require(not self.spent, "TERMINAL_EVIDENCE_SPENT")
        self.spent = True
        require(type(independent) is dict
                and independent.get("state") == "ALL_ORIGINAL_TERMINALS_OBSERVED_HANDLES_HELD"
                and type(independent.get("terminals")) is dict and set(independent["terminals"]) == set(ROLES),
                "TERMINAL_EVIDENCE_ORIGINAL_TERMINALS_REQUIRED")
        originals = independent["terminals"]
        require(all(type(row["exit_code"]) is int and row["exit_code"] == 0
                    and row["terminal"]["same_original_handle"] is True
                    and row["terminal"]["in_job"] is False for row in originals.values()),
                "TERMINAL_EVIDENCE_ORIGINAL_EXIT")
        parent, parent_before = self.check_original_directory()
        manager = self.verify(manager_reference, "management.result.json", 512 * 1024, document=True)
        require(manager.get("schema") == "g2-v651-positive-management-originals/1"
                and manager.get("state") == "PASS_POSITIVE_ORIGINALS_ONLY"
                and type(manager.get("formal_native_starts")) is int and manager["formal_native_starts"] == 1
                and type(manager.get("automatic_retries")) is int and manager["automatic_retries"] == 0
                and all(same_terminal(originals[role]["terminal"], manager.get(role + "_terminal"))
                        and type(manager.get(role + "_exit")) is int and manager[role + "_exit"] == 0
                        for role in ROLES), "TERMINAL_EVIDENCE_MANAGER_ORIGINAL_JOIN")
        observer = self.verify(manager.get("observer_result"), "observer.result.json", 32768, document=True)
        require(observer.get("schema") == "g2-v649-positive-observer-originals/1"
                and observer.get("state") == "PASS_FORMAL_OBSERVER_ORIGINALS_ONLY"
                and type(observer.get("original_entry_resumes")) is int and observer["original_entry_resumes"] == 1
                and type(observer.get("formal_native_starts")) is int and observer["formal_native_starts"] == 1
                and type(observer.get("automatic_retries")) is int and observer["automatic_retries"] == 0,
                "TERMINAL_EVIDENCE_OBSERVER_RECEIPT")
        seal = self.verify(observer.get("terminal_receipt"), "closed_complete.json", 32768, document=True)
        require(seal.get("schema") == "g2-live-observer-checkpoint/1" and seal.get("state") == "CLOSED_COMPLETE"
                and type(seal.get("automatic_retries")) is int and seal["automatic_retries"] == 0
                and type(seal.get("issuer_exit")) is int and seal["issuer_exit"] == 0
                and same_terminal(originals["issuer"]["terminal"], seal.get("issuer_terminal"))
                and all(seal.get(role) == observer.get(role + "_birth") == manager.get(role + "_birth")
                        and type(seal.get(role)) is dict
                        and all(seal[role].get(key) == originals[role]["terminal"][key]
                                for key in ("pid", "created", "image", "in_job"))
                        for role in ("issuer", "entry")),
                "TERMINAL_EVIDENCE_CHECKPOINT_JOIN")
        lane_rows = {
            "observer": {lane: manager.get(lane) for lane in LANES},
            "issuer": {lane: seal.get(lane) for lane in LANES},
            "entry": {lane: seal.get("inner_" + lane) for lane in LANES},
        }
        for role in ROLES:
            for lane in LANES:
                self.shape(lane_rows[role][lane], ARCHIVE_PREFIX[role] + lane + ".raw",
                           self.limits[role + "_" + lane])
        lane_ids = [reference["identity"] for lanes in lane_rows.values() for reference in lanes.values()]
        require(len(set(lane_ids)) == len(lane_ids) and not self.identities.intersection(lane_ids),
                "TERMINAL_EVIDENCE_ARCHIVE_ALIAS")
        verified = {}
        for role in ROLES:
            verified[role] = {}
            for lane in LANES:
                verified[role][lane] = self.verify(lane_rows[role][lane], ARCHIVE_PREFIX[role] + lane + ".raw",
                                                   self.limits[role + "_" + lane])
        for handle, identity in self.sources:
            self.check_time()
            self.api.source_end_identity(handle, identity)
        self.check_time()
        require(self.api.identity(parent, self.directory, directory=True)["identity"] == parent_before["identity"]
                and self.protected_access(parent) == (self.directory_reference["descriptor_sha256"],
                                                       self.directory_reference["ordinary_maximum"]),
                "TERMINAL_EVIDENCE_DIRECTORY_CHANGED")
        self.check_time()
        return {"state": "ORIGINAL_TERMINALS_AND_SIX_RAW_ARCHIVES_BOUND", "streams": verified}
