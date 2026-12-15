"""Pass only an authenticated offer into the qualified serial source adapter."""


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


class AuthenticatedSerialResolver:
    """Single-window adapter for direct_loader's separately supplied resolver.

    Origin expectations, borrowed readers and serial lease functions belong
    to the already-qualified outer startup. This class issues no approval.
    """

    def __init__(self, *, role, expected_window, reader_type, reader_arguments, serial_routes, descendant_control):
        require(role in ("H", "L", "W") and type(expected_window) is dict
                and set(expected_window) == {"attempt", "offer_reader", "grant_reader"},
                "R56_AUTHENTICATED_SERIAL_EXPECTED_WINDOW")
        allowed_reader_fields = {"read_pipe", "reserve", "parent_original", "issuer_original", "parent_birth",
                                 "issuer_birth", "maximum_polls", "deadline"}
        require(type(reader_arguments) is dict and set(reader_arguments) == allowed_reader_fields,
                "R56_AUTHENTICATED_SERIAL_READER_SCOPE")
        methods = {"observe_originals", "reserve_serial_window", "acquire_source", "release_source"}
        require(type(serial_routes) is dict and set(serial_routes) == methods | {"reply_reader"}
                and all(callable(serial_routes[key]) for key in methods)
                and type(serial_routes["reply_reader"]) is int and 0 < serial_routes["reply_reader"] < 2**64,
                "R56_AUTHENTICATED_SERIAL_SOURCE_SCOPE")
        self.role = role
        self.expected = expected_window.copy()
        self.reader_type = reader_type
        self.reader_arguments = reader_arguments.copy()
        self.routes = serial_routes.copy()
        self.reply_reader = self.routes.pop("reply_reader")
        self.descendant_control = descendant_control
        self.reader = None
        self.state = "CREATED"

    def __call__(self, role, requested, backend):
        require(self.state == "CREATED", "R56_AUTHENTICATED_SERIAL_ALREADY_SPENT")
        self.state = "UNKNOWN_NO_RETRY"
        require(role == self.role and requested == self.expected, "R56_AUTHENTICATED_SERIAL_WINDOW_MISMATCH")
        self.reader = self.reader_type(backend, role=role, **self.reader_arguments, **self.expected)
        offer, approved_digest = self.reader.resolve()
        require(self.reader.state == "AUTHENTICATED_OFFER_BYTES_READY", "R56_AUTHENTICATED_SERIAL_READER_INCOMPLETE")
        result = {"role": self.role, "attempt": self.expected["attempt"], "offer_bytes": offer,
                  "approved_offer_sha256": approved_digest, **self.routes,
                  "receive_final_release": self.receive_final_release}
        self.state = "AUTHENTICATED_SERIAL_BINDING_READY"
        return result, self.descendant_control

    def receive_final_release(self, width):
        return self.reader.receive_final_release(self.reply_reader, width)
