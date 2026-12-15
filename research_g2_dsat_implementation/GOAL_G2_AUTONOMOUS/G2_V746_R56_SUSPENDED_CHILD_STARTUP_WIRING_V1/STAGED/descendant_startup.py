"""Attach an independently authorized grant to an existing suspended child."""


EDGES = {"ROOT": "H", "H": "L", "L": "W"}
OPTION = "--r56-shared-edge"


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def handle(value):
    return type(value) is int and 0 < value < 2**64


def digest(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


class PreparedDescendant:
    """The trusted route owns remote copies; the creating native owner holds the readers."""

    def __init__(self, control, native, parent_role, child_role, stdio):
        require(EDGES.get(parent_role) == child_role and len(stdio) == 3
                and all(handle(value) for value in stdio) and len(set(stdio)) == 3,
                "R56_DESCENDANT_EDGE_OR_STDIO")
        window = control.prepare_edge(native, parent_role, child_role)
        require(type(window) is dict and set(window) == {"attempt", "offer_reader", "grant_reader"}
                and digest(window["attempt"]), "R56_DESCENDANT_WINDOW")
        readers = (window["offer_reader"], window["grant_reader"])
        require(all(handle(value) for value in readers) and len(set(readers + stdio)) == 5
                and set(readers) <= native.handles, "R56_DESCENDANT_READER_OWNERSHIP")
        need_modes = {"offer_reader": "READ_ONLY_INHERITABLE", "grant_reader": "READ_ONLY_INHERITABLE"}
        require(control.check_reader_modes(window.copy()) == need_modes, "R56_DESCENDANT_READER_MODE")
        self.control = control
        self.parent_role, self.child_role = parent_role, child_role
        self.readers = readers
        self.inherited = stdio + readers
        self.attempt = window["attempt"]
        self.state = "AWAITING_SUSPENDED_ORIGINAL"

    def add_role_arguments(self, argv):
        role_index = argv.index("--r56-role")
        end = role_index + 2
        require(argv[role_index+1] == self.child_role and OPTION not in argv, "R56_DESCENDANT_ARGV_SCOPE")
        prefix = [OPTION, self.attempt, *(str(value) for value in self.readers)]
        return argv[:end] + prefix + argv[end:]

    def bind_suspended_original(self, process, identity):
        require(self.state == "AWAITING_SUSPENDED_ORIGINAL", "R56_DESCENDANT_HANDOFF_ALREADY_SPENT")
        self.state = "UNKNOWN_NO_RETRY"
        require(handle(process) and process not in self.inherited and type(identity) is dict
                and type(identity.get("pid")) is int and 0 < identity["pid"] < 2**32
                and type(identity.get("creation_ticks")) is int and 0 < identity["creation_ticks"] < 2**64,
                "R56_DESCENDANT_CREATION_ORIGINAL")
        receipt = self.control.offer_suspended_original(self.parent_role, self.child_role, self.attempt,
                                                         process, identity.copy(), self.readers)
        require(type(receipt) is dict and set(receipt) == {"state", "role", "attempt", "pid", "creation_ticks", "grant_sha256"}
                and receipt["state"] == "ORIGINAL_AND_GRANT_BOUND" and receipt["role"] == self.child_role
                and receipt["attempt"] == self.attempt and receipt["pid"] == identity["pid"]
                and receipt["creation_ticks"] == identity["creation_ticks"] and digest(receipt["grant_sha256"]),
                "R56_DESCENDANT_ORIGINAL_GRANT_UNCONFIRMED")
        self.state = "READY_FOR_EXISTING_RESUME_PATH"
        return receipt


def split_child_arguments(argv):
    """Separate the two startup readers without passing them as ordinary role argv."""
    if not argv or argv[0] != OPTION:
        require(OPTION not in argv, "R56_DESCENDANT_ROLE_OPTION_POSITION")
        return None, argv
    require(len(argv) >= 4 and digest(argv[1]) and OPTION not in argv[4:], "R56_DESCENDANT_ROLE_WINDOW")
    raw = argv[2:4]
    require(all(type(item) is str and 0 < len(item) <= 20 and item.isascii() and item.isdecimal()
                and str(int(item)) == item and handle(int(item)) for item in raw), "R56_DESCENDANT_ROLE_READER")
    readers = tuple(int(value) for value in raw)
    require(readers[0] != readers[1], "R56_DESCENDANT_ROLE_READER_ALIAS")
    return {"attempt": argv[1], "offer_reader": readers[0], "grant_reader": readers[1]}, argv[4:]
