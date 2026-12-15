"""Prepare the selected authority code from originals held by the caller."""

from hashlib import sha256
from pathlib import Path
from types import ModuleType


ROLE_ORDER = (
    "AuthorityRegistration",
    "CommitWitness",
    "AuthorityReferenceChannel",
    "AuthorityReferenceServer",
    "AuthorityDocumentRecords",
    "AuthoritySession",
    "AuthorityTerminalObservation",
    "AuthorityTerminalStreamEvidence",
    "AuthorityListenerDescriptor",
)
MAX_SOURCE_BYTES = 32768


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def hex_field(value, width):
    return type(value) is str and len(value) == width and all(c in "0123456789abcdef" for c in value)


class AuthorityModulePins:
    """Hold selected raw source originals across the authority session."""

    def __init__(self, sdk, api, held, ordinary, parent_ref, selected, frozen):
        require(type(selected) is dict and type(frozen) is dict
                and set(frozen) == set(ROLE_ORDER) and set(ROLE_ORDER) <= set(selected),
                "AUTHORITY_CODE_ROLE_SCOPE")
        self.sdk, self.api, self.held, self.ordinary = sdk, api, held, ordinary
        self.parent_ref = parent_ref.copy()
        self.directory = Path(parent_ref["path"])
        require(self.directory.is_absolute() and hex_field(parent_ref.get("identity"), 48),
                "AUTHORITY_CODE_PARENT_PATH")
        self.selected = {}
        for role in ROLE_ORDER:
            expected, binding = frozen[role], selected[role]
            require(binding.get("role") == role and binding.get("readback_state") == "PASS"
                    and binding.get("descriptor_protected") is True and binding.get("eof") is True
                    and type(binding.get("bytes")) is int and 0 < binding["bytes"] <= MAX_SOURCE_BYTES
                    and hex_field(binding.get("identity"), 48)
                    and hex_field(binding.get("sha256"), 64)
                    and binding.get("owner") == "S-1-5-32-544"
                    and all(expected[name] == binding[name] for name in ("path", "bytes", "sha256"))
                    and Path(binding["path"]).parent == self.directory,
                    "AUTHORITY_CODE_FROZEN_BINDING:" + role)
            self.selected[role] = binding.copy()
        require(len({row["identity"] for row in self.selected.values()}) == len(ROLE_ORDER)
                and len({row["path"].casefold() for row in self.selected.values()}) == len(ROLE_ORDER),
                "AUTHORITY_CODE_OBJECT_ALIAS")
        self.originals = {}
        self.spent = False

    def check_descriptor(self, original, reference):
        descriptor = self.api.descriptor(original)
        ordinary = self.api.allowed_mask(descriptor["raw"], self.ordinary)
        require(descriptor["protected"] and descriptor["owner"] == reference["owner"]
                and descriptor["sha256"] == reference["descriptor_sha256"]
                and ordinary == reference["ordinary_maximum"] and not ordinary & 0xD0156,
                "AUTHORITY_CODE_PROTECTION")

    def load_once(self):
        require(not self.spent, "AUTHORITY_CODE_LOAD_ALREADY_SPENT")
        self.spent = True
        self.parent = self.held.enter_context(self.api.open(self.directory, 0x120081, directory=True, share=3))
        self.check_parent()
        compiled = {}
        for role, reference in self.selected.items():
            path = Path(reference["path"])
            original = self.held.enter_context(self.api.open(path, 0x80020080, share=1))
            before = self.api.identity(original, path, require_unique_link=True)
            require(before["identity"] == reference["identity"] and before["bytes"] == reference["bytes"],
                    "AUTHORITY_CODE_ORIGINAL:" + role)
            self.check_descriptor(original, reference)
            raw = self.api.read(original, before["bytes"])
            require(len(raw) == before["bytes"] and not self.api.read(original, 1)
                    and sha256(raw).hexdigest() == reference["sha256"],
                    "AUTHORITY_CODE_BODY:" + role)
            self.api.source_end_identity(original, before)
            self.originals[role] = (original, before)
            compiled[role] = compile(raw, str(path), "exec", dont_inherit=True)
            del raw
        self.recheck_originals()
        modules = {}
        for role, code in compiled.items():
            module = ModuleType("_g2_pinned_authority_" + role)
            module.__file__ = self.selected[role]["path"]
            exec(code, module.__dict__)
            modules[role] = module
        return modules

    def check_parent(self):
        actual = self.api.identity(self.parent, self.directory, directory=True)
        require(actual["identity"] == self.parent_ref["identity"], "AUTHORITY_CODE_PARENT_ORIGINAL")
        self.check_descriptor(self.parent, self.parent_ref)

    def recheck_originals(self):
        require(tuple(self.originals) == ROLE_ORDER, "AUTHORITY_CODE_INCOMPLETE_ORIGINALS")
        self.check_parent()
        for original, before in self.originals.values():
            self.api.source_end_identity(original, before)
