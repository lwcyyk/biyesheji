"""Register the manager-created original observer over a dedicated control channel."""

import ctypes
from ctypes import wintypes
import json
from pathlib import Path


ACTION = "register_observer_original"
QUERY_WAIT = 0x101000
BIRTH_FIELDS = {"pid", "created", "exited", "image", "in_job"}
BOUND = "AUTHORITY_OBSERVER_ORIGINAL_BOUND"


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def valid_endpoint(name):
    prefix = r"\\.\pipe\g2-native-authority-v670-"
    return (type(name) is str and name.startswith(prefix) and len(name) == len(prefix) + 32
            and all(char in "0123456789abcdef" for char in name[len(prefix):]))


def live_shape(birth):
    return (type(birth) is dict and set(birth) == BIRTH_FIELDS
            and type(birth["pid"]) is int and birth["pid"] > 0
            and type(birth["created"]) is int and birth["created"] > 0
            and type(birth["exited"]) is int and birth["exited"] == 0
            and type(birth["in_job"]) is bool and type(birth["image"]) is str
            and 0 < len(birth["image"]) <= 511)


def directory_shape(reference):
    if type(reference) is not dict or set(reference) != {"path", "identity", "descriptor_sha256", "ordinary_maximum"}:
        return False
    path = reference["path"]
    if type(path) is not str or not (0 < len(path) <= 511) or "\x00" in path:
        return False
    if not Path(path).is_absolute() or ".." in Path(path).parts:
        return False
    for field, width in (("identity", 48), ("descriptor_sha256", 64)):
        value = reference[field]
        if type(value) is not str or len(value) != width or any(c not in "0123456789abcdef" for c in value):
            return False
    mask = reference["ordinary_maximum"]
    return type(mask) is int and 0 <= mask <= 0xFFFFFFFF and not mask & 0xD0156


def verify_original(api, original, birth):
    require(live_shape(birth), "REGISTRATION_BIRTH_SHAPE")
    api.budget.charge("registration_original_pid", read=4)
    pid = api.GetProcessId(original.value)
    require(pid == birth["pid"], "REGISTRATION_ORIGINAL_PID_MISMATCH")
    actual = api.fingerprint(original, expected_pid=pid)
    require(actual == birth, "REGISTRATION_ORIGINAL_BIRTH_MISMATCH")
    return actual


def adopt_observer_original(sdk, api, held, manager_original, offered_value, observer_birth):
    """Duplicate only query/wait rights from the retained manager's handle table."""
    require(type(offered_value) is int and 0 < offered_value < 2**64 and live_shape(observer_birth),
            "REGISTRATION_OFFER_SHAPE")
    copy = wintypes.HANDLE()
    target = api.GetCurrentProcess()
    api.budget.charge("DuplicateHandle_registration_observer_query_wait")
    ok = api.DuplicateHandle(manager_original.value, offered_value, target,
                             ctypes.byref(copy), QUERY_WAIT, False, 0)
    if not ok and copy.value:
        api.budget.retained.append(copy)
        raise sdk.HostUnknown("REGISTRATION_DUPLICATE_RETURN_UNKNOWN")
    api.win(ok, "registration observer query/wait original")
    original = sdk.OwnedHandle(api, copy.value, "registered_observer_original")
    try:
        verify_original(api, original, observer_birth)
    except BaseException:
        original.close(tail=True)
        raise
    return held.enter_context(original)


class ObserverRegistrationClient:
    """The manager consumes one control exchange before it may resume the observer."""

    def __init__(self, channel):
        require(channel.phase == "manifest_ref" and channel.sequence == 0,
                "REGISTRATION_REQUIRES_UNUSED_CONTROL_CHANNEL")
        self.channel = channel
        channel.phase = ACTION

    def __call__(self, *, authority_original, authority_control, observer_original,
                 observer_birth, endpoint, deadline_ns):
        channel = self.channel
        require(authority_original is channel.authority and authority_control is channel.pipe
                and valid_endpoint(endpoint), "REGISTRATION_CONTROL_CHANNEL_OR_ENDPOINT")
        verify_original(channel.api, observer_original, observer_birth)
        return channel.exchange(ACTION, None,
                                {"endpoint": endpoint, "observer_handle": observer_original.value,
                                 "observer_birth": observer_birth}, deadline_ns)


class _RegistrationExchange:
    """Use the retained original manager and keep the registered observer for V647."""

    def __init__(self, transport, held, authority_birth, endpoint, observer_image):
        require(valid_endpoint(endpoint) and live_shape(authority_birth)
                and live_shape(transport.birth)
                and transport.birth["pid"] != authority_birth["pid"],
                "REGISTRATION_SERVER_QUALIFIED_ORIGINALS")
        self.transport = transport
        self.held = held
        self.authority_birth = authority_birth.copy()
        self.own = wintypes.HANDLE(transport.api.GetCurrentProcess())
        self.endpoint = endpoint
        self.observer_image = Path(observer_image)
        self.observer = None
        self.observer_birth = None
        self.receipt_written = False
        self.spent = False

    def verify_manager(self):
        transport = self.transport
        api = transport.api
        peer = wintypes.DWORD()
        api.budget.charge("registration_control_manager_pid", read=4)
        api.win(api.GetNamedPipeClientProcessId(transport.pipe.value, ctypes.byref(peer)),
                "registration control client")
        require(peer.value == transport.birth["pid"], "REGISTRATION_CONTROL_CLIENT_MISMATCH")
        verify_original(api, transport.authority, transport.birth)
        mode = wintypes.DWORD()
        api.budget.charge("registration_control_pipe_mode", read=4)
        api.win(transport.pipe_state(transport.pipe.value, ctypes.byref(mode), None, None, None, None, 0),
                "registration control pipe mode")
        require(mode.value & 3 == 1, "REGISTRATION_CONTROL_PIPE_NOT_NOWAIT")

    def _serve_once(self, deadline, observer_allowed, *, directory_required=False):
        require(not self.spent, "REGISTRATION_ALREADY_SPENT")
        self.spent = True
        transport = self.transport
        transport.check_time(deadline)
        self.verify_manager()
        verify_original(transport.api, self.own, self.authority_birth)
        transport.polls_left = transport.maximum_polls
        transport.bytes_left = transport.maximum_request
        width = int.from_bytes(transport.read_exact(4, deadline), "little")
        require(0 < width <= transport.maximum_request - 4, "REGISTRATION_REQUEST_WIDTH")
        raw = transport.read_exact(width, deadline)
        request = json.loads(raw)
        require(type(request) is dict and transport.sdk.canonical(request) == raw
                and request.get("action") == ACTION and type(request.get("sequence")) is int
                and request["sequence"] == 1, "REGISTRATION_REQUEST")
        offer = request.get("value")
        fields = {"endpoint", "observer_handle", "observer_birth"}
        if directory_required:
            fields.add("directory_reference")
        require(type(offer) is dict and set(offer) == fields
                and offer["endpoint"] == self.endpoint, "REGISTRATION_OFFER_DOMAIN")
        if directory_required:
            require(directory_shape(offer["directory_reference"]), "REGISTRATION_DIRECTORY_REFERENCE")
        birth = offer["observer_birth"]
        require(live_shape(birth) and observer_allowed(birth) and Path(birth["image"]) == self.observer_image
                and birth["pid"] not in (transport.birth["pid"], self.authority_birth["pid"]),
                "REGISTRATION_OBSERVER_QUALIFIED_BIRTH")
        transport.check_time(deadline)
        self.verify_manager()
        self.observer = adopt_observer_original(transport.sdk, transport.api, self.held, transport.authority,
                                                offer["observer_handle"], birth)
        self.observer_birth = birth.copy()
        receipt = {"state": BOUND, "observer_birth": birth,
                   "authority_birth": self.authority_birth, "endpoint": self.endpoint}
        if directory_required:
            receipt["directory_reference"] = offer["directory_reference"].copy()
        response = transport.sdk.bounded_canonical(
            {"action": ACTION, "sequence": 1, "status": "CONFIRMED", "value": receipt},
            min(transport.maximum_response, transport.sdk.MAX_RECORD - 4))
        transport.check_time(deadline)
        self.verify_manager()
        transport.api.write(transport.pipe, len(response).to_bytes(4, "little") + response)
        self.receipt_written = True
        return receipt

    def original_for_reference_exchange(self):
        require(self.receipt_written and self.observer is not None, "REGISTRATION_REFERENCE_NOT_READY")
        birth = verify_original(self.transport.api, self.observer, self.observer_birth)
        return self.observer, birth



class ObserverRegistrationServer(_RegistrationExchange):
    """Register only the admitted process instances outside any Windows Job."""

    def __init__(self, transport, held, authority_birth, endpoint, observer_image):
        require(live_shape(authority_birth) and not authority_birth["in_job"]
                and live_shape(transport.birth) and not transport.birth["in_job"],
                "REGISTRATION_SERVER_QUALIFIED_ORIGINALS")
        super().__init__(transport, held, authority_birth, endpoint, observer_image)

    def serve(self, deadline):
        return self._serve_once(deadline, lambda birth: not birth["in_job"])


ISSUER_ACTION = "register_issuer_witness_original"
ISSUER_BOUND = "AUTHORITY_ISSUER_WITNESS_ORIGINAL_BOUND"


def valid_witness_endpoint(name):
    prefix = r"\\.\pipe\g2-native-commit-v684-"
    return (type(name) is str and name.startswith(prefix) and len(name) == len(prefix) + 32
            and all(char in "0123456789abcdef" for char in name[len(prefix):]))


class AuthorityRegistrationClient(ObserverRegistrationClient):
    """Use one authenticated control pipe in the observer-then-issuer order."""

    def __init__(self, channel):
        super().__init__(channel)
        self.observer_birth = None

    def __call__(self, *, authority_original, authority_control, observer_original,
                 observer_birth, endpoint, deadline_ns, directory_reference):
        channel = self.channel
        require(self.observer_birth is None and channel.phase == ACTION
                and authority_original is channel.authority and authority_control is channel.pipe
                and valid_endpoint(endpoint) and directory_shape(directory_reference),
                "TWO_STAGE_OBSERVER_REGISTRATION_SCOPE")
        verify_original(channel.api, observer_original, observer_birth)
        value = channel.exchange(ACTION, ISSUER_ACTION,
                                 {"endpoint": endpoint, "observer_handle": observer_original.value,
                                  "observer_birth": observer_birth,
                                  "directory_reference": directory_reference.copy()}, deadline_ns)
        require(value == {"state": BOUND, "observer_birth": observer_birth,
                          "authority_birth": channel.birth, "endpoint": endpoint,
                          "directory_reference": directory_reference},
                "TWO_STAGE_OBSERVER_RECEIPT")
        self.observer_birth = observer_birth.copy()
        return value

    def register_issuer(self, *, authority_original, authority_control, issuer_original,
                        issuer_birth, entry_original, entry_birth, endpoint, deadline_ns):
        channel = self.channel
        require(self.observer_birth is not None and channel.phase == ISSUER_ACTION
                and authority_original is channel.authority and authority_control is channel.pipe
                and valid_witness_endpoint(endpoint), "ISSUER_REGISTRATION_CONTROL_OR_ORDER")
        require(issuer_original.value != entry_original.value, "ENTRY_ORIGINAL_OFFER_ALIASED_HANDLE")
        verify_original(channel.api, issuer_original, issuer_birth)
        verify_original(channel.api, entry_original, entry_birth)
        value = channel.exchange(ISSUER_ACTION, None,
                                 {"endpoint": endpoint, "issuer_handle": issuer_original.value,
                                  "issuer_birth": issuer_birth, "observer_birth": self.observer_birth,
                                  "entry_handle": entry_original.value, "entry_birth": entry_birth}, deadline_ns)
        require(value == {"state": ISSUER_BOUND, "issuer_birth": issuer_birth, "entry_birth": entry_birth,
                          "authority_birth": channel.birth, "endpoint": endpoint},
                "ISSUER_REGISTRATION_RECEIPT")
        return value


class _WitnessRegistrationExchange(_RegistrationExchange):
    def __init__(self, transport, held, authority_birth, endpoint, observer_image,
                 witness_endpoint, issuer_image, entry_image):
        require(valid_witness_endpoint(witness_endpoint), "ISSUER_REGISTRATION_WITNESS_ENDPOINT")
        super().__init__(transport, held, authority_birth, endpoint, observer_image)
        self.witness_endpoint = witness_endpoint
        self.issuer_image = Path(issuer_image)
        self.issuer = None
        self.issuer_birth = None
        self.entry_image = Path(entry_image)
        self.entry = None
        self.entry_birth = None
        self.issuer_spent = False
        self.issuer_receipt_written = False

    def _serve_issuer_once(self, deadline, issuer_allowed):
        require(self.receipt_written and self.observer is not None and not self.issuer_spent,
                "ISSUER_REGISTRATION_SERVER_ORDER")
        self.issuer_spent = True
        transport = self.transport
        transport.check_time(deadline)
        self.verify_manager()
        verify_original(transport.api, self.own, self.authority_birth)
        verify_original(transport.api, self.observer, self.observer_birth)
        transport.polls_left = transport.maximum_polls
        transport.bytes_left = transport.maximum_request
        width = int.from_bytes(transport.read_exact(4, deadline), "little")
        require(0 < width <= transport.maximum_request - 4, "ISSUER_REGISTRATION_REQUEST_WIDTH")
        raw = transport.read_exact(width, deadline)
        request = json.loads(raw)
        require(type(request) is dict and transport.sdk.canonical(request) == raw
                and request.get("action") == ISSUER_ACTION and type(request.get("sequence")) is int
                and request["sequence"] == 2, "ISSUER_REGISTRATION_REQUEST")
        offer = request.get("value")
        require(type(offer) is dict and set(offer) == {"endpoint", "issuer_handle", "issuer_birth", "observer_birth",
                                                       "entry_handle", "entry_birth"}
                and offer["issuer_handle"] != offer["entry_handle"]
                and offer["endpoint"] == self.witness_endpoint and offer["observer_birth"] == self.observer_birth,
                "ISSUER_REGISTRATION_OFFER_DOMAIN")
        birth = offer["issuer_birth"]
        require(live_shape(birth) and issuer_allowed(birth) and Path(birth["image"]) == self.issuer_image
                and birth["created"] >= self.observer_birth["created"]
                and birth["pid"] not in (self.observer_birth["pid"], transport.birth["pid"], self.authority_birth["pid"]),
                "ISSUER_REGISTRATION_QUALIFIED_BIRTH")
        entry_birth = offer["entry_birth"]
        require(live_shape(entry_birth) and issuer_allowed(entry_birth) and Path(entry_birth["image"]) == self.entry_image
                and entry_birth["created"] >= birth["created"]
                and entry_birth["pid"] not in (birth["pid"], self.observer_birth["pid"],
                                              transport.birth["pid"], self.authority_birth["pid"]),
                "ENTRY_REGISTRATION_QUALIFIED_BIRTH")
        transport.check_time(deadline)
        self.verify_manager()
        self.issuer = adopt_observer_original(transport.sdk, transport.api, self.held, transport.authority,
                                              offer["issuer_handle"], birth)
        self.issuer_birth = birth.copy()
        self.entry = adopt_observer_original(transport.sdk, transport.api, self.held, transport.authority,
                                             offer["entry_handle"], entry_birth)
        self.entry_birth = entry_birth.copy()
        response = {"state": ISSUER_BOUND, "issuer_birth": birth, "entry_birth": entry_birth,
                    "authority_birth": self.authority_birth, "endpoint": self.witness_endpoint}
        raw = transport.sdk.bounded_canonical(
            {"action": ISSUER_ACTION, "sequence": 2, "status": "CONFIRMED", "value": response},
            min(transport.maximum_response, transport.sdk.MAX_RECORD - 4))
        transport.check_time(deadline)
        self.verify_manager()
        transport.api.write(transport.pipe, len(raw).to_bytes(4, "little") + raw)
        self.issuer_receipt_written = True
        return response

    def original_entry_for_reference_exchange(self):
        require(self.issuer_receipt_written and self.entry is not None, "ENTRY_REGISTRATION_REFERENCE_NOT_READY")
        birth = verify_original(self.transport.api, self.entry, self.entry_birth)
        return self.entry, birth

    def original_for_commit_witness(self):
        require(self.issuer_receipt_written and self.issuer is not None, "ISSUER_REGISTRATION_WITNESS_NOT_READY")
        birth = verify_original(self.transport.api, self.issuer, self.issuer_birth)
        return self.issuer, birth


class WitnessRegistrationServer(_WitnessRegistrationExchange):
    """The formal Job-free authority keeps both independent original handles."""

    def __init__(self, transport, held, authority_birth, endpoint, observer_image,
                 witness_endpoint, issuer_image, entry_image):
        require(live_shape(authority_birth) and not authority_birth["in_job"]
                and live_shape(transport.birth) and not transport.birth["in_job"],
                "REGISTRATION_SERVER_QUALIFIED_ORIGINALS")
        super().__init__(transport, held, authority_birth, endpoint, observer_image,
                         witness_endpoint, issuer_image, entry_image)

    def serve_observer(self, deadline):
        return self._serve_once(deadline, lambda birth: not birth["in_job"], directory_required=True)

    def serve_issuer(self, deadline):
        return self._serve_issuer_once(deadline, lambda birth: not birth["in_job"])
