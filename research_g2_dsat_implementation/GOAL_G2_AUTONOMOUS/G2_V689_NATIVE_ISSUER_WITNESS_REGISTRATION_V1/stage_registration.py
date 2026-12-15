"""Extend the pinned control exchange with a second, issuer-only registration."""

from hashlib import sha256
from pathlib import Path


HERE=Path(__file__).resolve().parent
PREVIOUS=HERE.parent/"G2_V674_NATIVE_REGISTRATION_TWO_PIPE_BRIDGE_V1"/"authority_observer_registration_v674.py"
PIN="6a66ac0c4582ea7874c47ae50fa61dfd454f67a19fcd606999fe30dce4de0712"


FOLLOWUP=r'''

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
                 observer_birth, endpoint, deadline_ns):
        channel = self.channel
        require(self.observer_birth is None and channel.phase == ACTION
                and authority_original is channel.authority and authority_control is channel.pipe
                and valid_endpoint(endpoint), "TWO_STAGE_OBSERVER_REGISTRATION_SCOPE")
        verify_original(channel.api, observer_original, observer_birth)
        value = channel.exchange(ACTION, ISSUER_ACTION,
                                 {"endpoint": endpoint, "observer_handle": observer_original.value,
                                  "observer_birth": observer_birth}, deadline_ns)
        require(value == {"state": BOUND, "observer_birth": observer_birth,
                          "authority_birth": channel.birth, "endpoint": endpoint},
                "TWO_STAGE_OBSERVER_RECEIPT")
        self.observer_birth = observer_birth.copy()
        return value

    def register_issuer(self, *, authority_original, authority_control, issuer_original,
                        issuer_birth, endpoint, deadline_ns):
        channel = self.channel
        require(self.observer_birth is not None and channel.phase == ISSUER_ACTION
                and authority_original is channel.authority and authority_control is channel.pipe
                and valid_witness_endpoint(endpoint), "ISSUER_REGISTRATION_CONTROL_OR_ORDER")
        verify_original(channel.api, issuer_original, issuer_birth)
        value = channel.exchange(ISSUER_ACTION, None,
                                 {"endpoint": endpoint, "issuer_handle": issuer_original.value,
                                  "issuer_birth": issuer_birth, "observer_birth": self.observer_birth}, deadline_ns)
        require(value == {"state": ISSUER_BOUND, "issuer_birth": issuer_birth,
                          "authority_birth": channel.birth, "endpoint": endpoint},
                "ISSUER_REGISTRATION_RECEIPT")
        return value


class _WitnessRegistrationExchange(_RegistrationExchange):
    def __init__(self, transport, held, authority_birth, endpoint, observer_image, witness_endpoint, issuer_image):
        require(valid_witness_endpoint(witness_endpoint), "ISSUER_REGISTRATION_WITNESS_ENDPOINT")
        super().__init__(transport, held, authority_birth, endpoint, observer_image)
        self.witness_endpoint = witness_endpoint
        self.issuer_image = Path(issuer_image)
        self.issuer = None
        self.issuer_birth = None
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
        require(type(offer) is dict and set(offer) == {"endpoint", "issuer_handle", "issuer_birth", "observer_birth"}
                and offer["endpoint"] == self.witness_endpoint and offer["observer_birth"] == self.observer_birth,
                "ISSUER_REGISTRATION_OFFER_DOMAIN")
        birth = offer["issuer_birth"]
        require(live_shape(birth) and issuer_allowed(birth) and Path(birth["image"]) == self.issuer_image
                and birth["created"] >= self.observer_birth["created"]
                and birth["pid"] not in (self.observer_birth["pid"], transport.birth["pid"], self.authority_birth["pid"]),
                "ISSUER_REGISTRATION_QUALIFIED_BIRTH")
        transport.check_time(deadline)
        self.verify_manager()
        self.issuer = adopt_observer_original(transport.sdk, transport.api, self.held, transport.authority,
                                              offer["issuer_handle"], birth)
        self.issuer_birth = birth.copy()
        response = {"state": ISSUER_BOUND, "issuer_birth": birth,
                    "authority_birth": self.authority_birth, "endpoint": self.witness_endpoint}
        raw = transport.sdk.bounded_canonical(
            {"action": ISSUER_ACTION, "sequence": 2, "status": "CONFIRMED", "value": response},
            min(transport.maximum_response, transport.sdk.MAX_RECORD - 4))
        transport.check_time(deadline)
        self.verify_manager()
        transport.api.write(transport.pipe, len(raw).to_bytes(4, "little") + raw)
        self.issuer_receipt_written = True
        return response

    def original_for_commit_witness(self):
        require(self.issuer_receipt_written and self.issuer is not None, "ISSUER_REGISTRATION_WITNESS_NOT_READY")
        birth = verify_original(self.transport.api, self.issuer, self.issuer_birth)
        return self.issuer, birth


class WitnessRegistrationServer(_WitnessRegistrationExchange):
    """The formal Job-free authority keeps both independent original handles."""

    def __init__(self, transport, held, authority_birth, endpoint, observer_image, witness_endpoint, issuer_image):
        require(live_shape(authority_birth) and not authority_birth["in_job"]
                and live_shape(transport.birth) and not transport.birth["in_job"],
                "REGISTRATION_SERVER_QUALIFIED_ORIGINALS")
        super().__init__(transport, held, authority_birth, endpoint, observer_image, witness_endpoint, issuer_image)

    def serve_observer(self, deadline):
        return self._serve_once(deadline, lambda birth: not birth["in_job"])

    def serve_issuer(self, deadline):
        return self._serve_issuer_once(deadline, lambda birth: not birth["in_job"])
'''


def main():
    body=PREVIOUS.read_bytes()
    if sha256(body).hexdigest()!=PIN:
        raise ValueError("PINNED_REGISTRAR_PREDECESSOR")
    body+=FOLLOWUP.encode()
    path=HERE/"authority_witness_registration_v689.py"
    compile(body,str(path),"exec")
    with path.open("xb") as stream:
        assert stream.write(body)==len(body)
    print(len(body),sha256(body).hexdigest())


if __name__=="__main__":
    main()
