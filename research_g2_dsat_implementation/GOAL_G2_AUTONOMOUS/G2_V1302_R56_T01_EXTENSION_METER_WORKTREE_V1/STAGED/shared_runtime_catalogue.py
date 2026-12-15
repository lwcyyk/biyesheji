"""Join a protected holder's live image offer to an admitted role certificate."""

from hashlib import sha256
import json
from pathlib import PureWindowsPath


ROLES = {"ROOT", "H", "L", "W"}
RECORD_BYTES = 16384
CATALOGUE_BODY_CAP = 33554432


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def hex_text(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


def path_key(value):
    require(type(value) is str and 0 < len(value) <= 511 and "\0" not in value, "SHARED_CATALOGUE_PATH")
    path = PureWindowsPath(value)
    require(path.is_absolute() and ".." not in path.parts, "SHARED_CATALOGUE_PATH")
    return str(path).casefold()


def unique(members):
    result = dict(members)
    require(len(result) == len(members), "SHARED_CATALOGUE_DUPLICATE_KEY")
    return result


def reference(row):
    require(type(row) is dict and {"path", "bytes", "sha256"} <= row.keys()
            and type(row["bytes"]) is int and 0 <= row["bytes"] <= CATALOGUE_BODY_CAP
            and hex_text(row["sha256"], 64), "SHARED_CATALOGUE_REFERENCE")
    return path_key(row["path"]), row["bytes"], row["sha256"]


def exact_instance(row):
    return (type(row) is dict and set(row) == {"pid", "created"}
            and type(row["pid"]) is int and 0 < row["pid"] < 2**32
            and type(row["created"]) is str and 0 < len(row["created"]) <= 20
            and row["created"].isascii() and row["created"].isdecimal()
            and 0 < int(row["created"]) < 2**64 and row["created"] == str(int(row["created"])))


class SharedRuntimeCatalogue:
    """One role, one approved catalogue, and one continuous holder epoch.

    The qualified loader supplies the externally pinned offer digest and the
    callbacks bound to its retained process and file originals. A receipt file
    or this class alone cannot authorize the holder or the role.
    """

    def __init__(self, *, role, expected_attempt, offer_bytes, approved_offer_sha256,
                 observe_originals, verify_live_images, verify_terminal_images, required_extensions):
        require(role in ROLES and hex_text(expected_attempt, 64), "SHARED_CATALOGUE_EXPECTED_SCOPE")
        require(type(offer_bytes) is bytes and 0 < len(offer_bytes) <= RECORD_BYTES
                and sha256(offer_bytes).hexdigest() == approved_offer_sha256, "SHARED_CATALOGUE_APPROVED_OFFER")
        offer = json.loads(offer_bytes, object_pairs_hook=unique)
        require(type(offer) is dict and set(offer) == {"schema", "role", "attempt", "certificate", "holder", "recipient", "files"}
                and offer["schema"] == "r56-shared-runtime-images/1" and offer["role"] == role
                and offer["attempt"] == expected_attempt, "SHARED_CATALOGUE_OFFER_SCOPE")
        require(exact_instance(offer["holder"]) and exact_instance(offer["recipient"])
                and offer["holder"]["pid"] != offer["recipient"]["pid"], "SHARED_CATALOGUE_PROCESS_INSTANCES")
        self.certificate = reference(offer["certificate"])
        self.instances = {key: offer[key].copy() for key in ("holder", "recipient")}
        self.role = role
        self.attempt = expected_attempt
        self.observe_originals = observe_originals
        self.verify_live_images = verify_live_images
        self.shareable = {}
        require(type(offer["files"]) is list and 0 < len(offer["files"]) <= 64, "SHARED_CATALOGUE_OFFER_COUNT")
        for row in offer["files"]:
            key, size, digest = reference(row)
            require(set(row) == {"path", "bytes", "sha256", "identity"} and size > 0
                    and hex_text(row["identity"], 48) and key not in self.shareable, "SHARED_CATALOGUE_OFFER_SOURCE")
            self.shareable[key] = (size, digest, row["identity"])
        require(callable(verify_terminal_images) and type(required_extensions) is tuple,
                "SHARED_TERMINAL_IMPLEMENTATION")
        self.verify_terminal_images = verify_terminal_images
        self.required_extensions = tuple(dict(row) for row in required_extensions)
        if self.role == "W":
            require(len(self.required_extensions) == 2 and
                    {PureWindowsPath(row["path"]).name for row in self.required_extensions} == {"_bz2.pyd", "_lzma.pyd"},
                    "SHARED_WORKER_EXTENSION_SET")
        else:
            require(not self.required_extensions, "SHARED_PARENT_EXTENSION_SET")
        self.terminal_rows = None
        self.state = "CREATED"

    def check_originals(self):
        observed = self.observe_originals()
        require(type(observed) is dict and set(observed) == set(self.instances)
                and all(exact_instance(row) for row in observed.values()) and observed == self.instances,
                "SHARED_CATALOGUE_ORIGINAL_INSTANCE_CHANGED")

    def read_catalogue(self, role, certificate, rows, read_original):
        require(self.state == "CREATED", "SHARED_CATALOGUE_ALREADY_SPENT")
        self.state = "UNKNOWN_NO_RETRY"
        require(role == self.role and reference(certificate) == self.certificate, "SHARED_CATALOGUE_WRONG_CERTIFICATE")
        require(type(rows) is list and 0 < len(rows) <= 4096, "SHARED_CATALOGUE_ROWS")
        index = {}
        for row in rows:
            path, size, digest = reference(row)
            require(path not in index, "SHARED_CATALOGUE_ROW_ALIAS")
            index[path] = (row, size, digest)
        require(self.shareable.keys() <= index.keys(), "SHARED_CATALOGUE_MISSING_APPROVED_IMAGE")
        for path, (size, digest, physical_id) in self.shareable.items():
            row, expected_size, expected_digest = index[path]
            require((expected_size, expected_digest) == (size, digest)
                    and row.get("identity", physical_id) == physical_id, "SHARED_CATALOGUE_ROW_BINDING")
        terminal_rows = [dict(path=key, bytes=size, sha256=checksum, identity=identity)
                         for key,(size,checksum,identity) in sorted(self.shareable.items())]
        for late in self.required_extensions:
            key, size, checksum = reference(late)
            require(key not in self.shareable and key in index and size > 0 and hex_text(late.get("identity"), 48)
                    and index[key][0].get("identity") == late["identity"]
                    and index[key][1:] == (size, checksum), "SHARED_T01_TERMINAL_BINDING")
            terminal_rows.append(dict(path=key, bytes=size, sha256=checksum, identity=late["identity"]))
        require(len({row["identity"] for row in terminal_rows}) == len(terminal_rows) <= 64,
                "SHARED_TERMINAL_PHYSICAL_ALIAS")
        self.terminal_rows = tuple(terminal_rows)
        self.check_originals()
        proof = self.verify_live_images()
        require(type(proof) is dict and type(proof.get("matched")) is list
                and len(proof["matched"]) == len(self.shareable)
                and type(proof.get("explicit_full_body_read_requests")) is int
                and proof["explicit_full_body_read_requests"] == 0, "SHARED_CATALOGUE_LIVE_IMAGE_PROOF")
        seen = set()
        for row in proof["matched"]:
            require(type(row) is dict and set(row) == {"path", "identity", "status"}
                    and type(row["status"]) is int and row["status"] == 0, "SHARED_CATALOGUE_BACKING_REFUSAL")
            path = path_key(row["path"])
            require(path in self.shareable and row["identity"] == self.shareable[path][2]
                    and path not in seen, "SHARED_CATALOGUE_LIVE_IMAGE_BINDING")
            seen.add(path)
        self.check_originals()
        for path, (row, _size, _digest) in index.items():
            if path not in self.shareable:
                read_original(row)
        self.check_originals()
        self.state = "SHARED_RUNTIME_CATALOGUE_ADMITTED"

    def before_success_receipt(self, native, *, ledger=None, counter=None):
        require(self.state == "SHARED_RUNTIME_CATALOGUE_ADMITTED", "SHARED_CATALOGUE_SUCCESS_SCOPE")
        self.state = "UNKNOWN_NO_RETRY"
        self.check_originals()
        proof = self.verify_terminal_images(self.terminal_rows, native, ledger, counter)
        require(type(proof) is dict and proof.get("state") == "TERMINAL_IMAGES_CONFIRMED"
                and proof.get("matched") == len(self.terminal_rows), "SHARED_TERMINAL_BACKING_REQUIRED")
        self.check_originals()
        self.state = "ROLE_SUCCESS_CUSTODY_CHECKED"
        return dict(proof, role=self.role, attempt=self.attempt, holder=self.instances["holder"].copy(),
                    recipient=self.instances["recipient"].copy(), source_epoch_rechecked=True)
