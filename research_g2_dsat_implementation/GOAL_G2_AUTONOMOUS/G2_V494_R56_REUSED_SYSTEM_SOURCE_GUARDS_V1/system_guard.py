"""Read-only R47 system-image guard for the exact V452/V470 catalogue."""
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import sys
import types
import threading

BASE = Path(__file__).resolve().parent.parent
SYSTEM = Path(r"C:\Windows")
OBSERVATION = BASE / "G2_V470_R47_PROTECTED_MAPPED_IMAGE_OBSERVATION_V2"
SNAPSHOT = BASE / "G2_V452_R47_OS_IMAGE_CURRENT_IDENTITY_V1.json"
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
INSTALLER = "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"
INPUTS = {
    SNAPSHOT: (25238, "7b66566b8068b5c5757d9d13a789827f6b85ed20cae8895bad6c9a6dfc95ab39"),
    OBSERVATION / "scope.json": (50733, "f46ef64ee96bb895d081bad3a56fc9ca5f72956fa1627506ab2880171cfc0210"),
    OBSERVATION / "observation.actual.json": (13884, "f7fc35d5d57e61521558b2e9e651fd2e078566f50eda97f3733128e9ccf783f6"),
    SDK: (187148, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"),
}
MAX_OUTPUT = 262144


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def read_locked(path, meter):
    length, digest = INPUTS[path]
    meter["calls"] += 1
    with path.open("rb", buffering=0) as stream:
        try:
            meter["calls"] += 1
            meter["read_requests"] += length + 1
            raw = stream.read(length + 1)
        finally:
            meter["calls"] += 1
    require(len(raw) == length and hashlib.sha256(raw).hexdigest() == digest, "LOCKED_INPUT_CHANGED")
    return raw


def catalogue(snapshot, scope, observation):
    rows = snapshot["records"]
    scoped = {Path(row["path"]): row for row in scope["held_sources"] if row["role"] == "os_snapshot"}
    images = {Path(row["path"]): row for row in observation["images"] if row["role"] == "os_snapshot"}
    paths = {Path(row["path"]) for row in rows}
    require(len(rows) == len(paths) == len(scoped) == len(images) == 22 and paths == scoped.keys() == images.keys(),
            "SYSTEM_CATALOGUE_SET")
    exact = []
    for row in rows:
        path = Path(row["path"])
        raw_id = bytes.fromhex(row["identity"])
        identity = raw_id[:8][::-1].hex() + raw_id[8:].hex()
        scope_row = scoped[path]
        image = images[path]
        aliases = {Path(alias["path"]): alias["identity"] for alias in row["aliases"]}
        other = set(aliases) - {path}
        require(path.parent == SYSTEM / "System32" and row["link_count"] == len(aliases) == 2
                and len(row["aliases"]) == 2 and path in aliases and len(other) == 1
                and all(value == row["identity"] for value in aliases.values()), "SYSTEM_ALIAS_CATALOGUE")
        alternate = next(iter(other))
        require(alternate.parent.parent == SYSTEM / "WinSxS" and alternate.name.casefold() == path.name.casefold(),
                "SYSTEM_ALIAS_SCOPE")
        require(len(raw_id) == 24 and (identity, row["sha256"], row["bytes"]) ==
                (scope_row["identity"], scope_row["sha256"], scope_row["bytes"])
                and image["identity"] == identity and image["state"] == "SAME_MAPPED_OBJECT" and image["status"] == 0,
                "SYSTEM_MAPPING_HISTORY")
        exact.append((path, alternate, identity, row["bytes"], row["sha256"]))
    return exact


def file_metadata(sdk, api, handle, path, expected):
    facts = api.identity(handle, path, require_unique_link=False)
    standard = sdk.FileStandardInfo()
    size = ctypes.sizeof(standard)
    api.budget.charge("system_alias_exact_link_count", read=size)
    api.win(api.GetFileInformationByHandleEx(handle.value, 1, ctypes.byref(standard), size), "system alias links")
    require((facts["identity"], facts["bytes"]) == expected and standard.length == expected[1]
            and standard.links == 2 and not standard.directory and not standard.pending_delete,
            "SYSTEM_IMAGE_OBJECT_OR_LINK_COUNT_CHANGED")
    return facts


def access(api, handle, ordinary, forbidden):
    descriptor = api.descriptor(handle)
    mask = api.allowed_mask(descriptor["raw"], ordinary)
    require(mask & 0x21 == 0x21 and mask & forbidden == 0, "SYSTEM_NAMESPACE_EFFECTIVE_ACCESS")
    return {"owner": descriptor["owner"], "ordinary_maximum": mask,
            "descriptor_sha256": descriptor["sha256"], "dacl_protected": descriptor["protected"]}


def inspect(sdk, api, exact, ordinary, report, body):
    parents = {parent for path, alias, *_ in exact for part in (path, alias) for parent in part.parents}
    with ExitStack() as retained:
        directories = []
        for path in sorted(parents, key=lambda item: (len(item.parts), str(item).casefold())):
            report["step"] = str(path)
            handle = retained.enter_context(api.open(path, 0x20080, directory=True, share=3))
            facts = api.identity(handle, path, directory=True)
            # Root-level create rights elsewhere on the volume cannot replace this chain.
            acl = access(api, handle, ordinary, 0xD0040 if path == SYSTEM.parent else 0xD0156)
            directories.append((path, handle, facts, acl))
            report["directories"].append({"path": str(path), **facts, **acl})
        pins = []
        system_pins = {}
        for path, alias, identity, length, digest in exact:
            expected = (identity, length)
            report["step"] = str(path)
            image = retained.enter_context(api.open(path, 0x80020080, share=1))
            file_metadata(sdk, api, image, path, expected)
            acl = access(api, image, ordinary, 0xD0156)
            require(acl["owner"] == INSTALLER and acl["dacl_protected"], "SYSTEM_IMAGE_OWNER_OR_DACL")

            report["step"] = str(alias)
            alias_handle = retained.enter_context(api.open(alias, 0x20080, share=1))
            file_metadata(sdk, api, alias_handle, alias, expected)

            report["step"] = str(path)
            checksum = hashlib.sha256()
            remaining = length
            while remaining:
                ask = min(65536, remaining)
                block = api.read(image, ask)
                require(len(block) == ask, "SYSTEM_IMAGE_SHORT_READ")
                checksum.update(block)
                remaining -= ask
            require(not api.read(image, 1) and checksum.hexdigest() == digest, "SYSTEM_IMAGE_BYTES_OR_EOF")
            pins.extend(((path, image, expected), (alias, alias_handle, expected)))
            report["images"].append({"path": str(path), "alias": str(alias), "identity": identity, "bytes": length,
                                     "link_count": 2, "sha256": digest, "EOF": True, **acl})
            key = str(path).casefold()
            require(key not in system_pins, "SYSTEM_PIN_DUPLICATE")
            system_pins[key] = {"handle": image, "identity": identity, "bytes": length, "sha256": digest}

        body(system_pins)

        for path, handle, expected in pins:
            report["step"] = str(path)
            file_metadata(sdk, api, handle, path, expected)
        for path, handle, facts, acl in directories:
            report["step"] = str(path)
            require(api.identity(handle, path, directory=True) == facts
                    and access(api, handle, ordinary, 0xD0040 if path == SYSTEM.parent else 0xD0156) == acl,
                    "SYSTEM_DIRECTORY_END_CHANGED")
        report["terminal_recheck"] = True


