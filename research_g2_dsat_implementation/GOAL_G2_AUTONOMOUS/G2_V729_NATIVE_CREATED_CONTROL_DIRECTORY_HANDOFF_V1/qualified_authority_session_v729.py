"""Drive one authority session using admitted originals and issued documents."""

import ctypes
from pathlib import Path
import time


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


class QualifiedAuthoritySession:
    """The qualified caller owns held and its terminal disposition.

    The caller supplies the pinned modules, the approved plan parameters and
    the already-issued document source. This class never issues a decision.
    """

    def __init__(self, *, sdk, api, held, registration, channel, witness, references,
                 records, manager_original, manager_birth, endpoints, images,
                 directory_reference, inspect_listener, offer, offer_start, deadlines, limits):
        self.sdk = sdk
        self.api = api
        self.held = held
        self.registration = registration
        self.channel = channel
        self.witness = witness
        self.references = references
        self.records = records
        self.manager_original = manager_original
        self.manager_birth = manager_birth.copy()
        self.endpoints = endpoints.copy()
        self.images = images.copy()
        require(type(directory_reference) is dict and set(directory_reference) == {"path"}
                and Path(directory_reference["path"]).is_absolute(), "AUTHORITY_SESSION_EXPECTED_DIRECTORY")
        self.directory = Path(directory_reference["path"])
        self.directory_reference = None
        self.inspect_listener = inspect_listener
        self.offer = offer
        self.offer_start = offer_start
        self.deadlines = deadlines.copy()
        self.limits = limits.copy()
        self.approval_until_ns = deadlines["approval"]
        self.pins = []
        self.namespace_pins = []
        self.listeners = {}
        self.listener_acl = {}
        self.state = "CREATED"
        self.registration_receipts = []
        self.ordinary = None

    def validate(self):
        require(callable(self.offer) and callable(self.offer_start), "AUTHORITY_SESSION_SUPPLY_CALLBACKS")
        require(set(self.endpoints) == {"control", "observer", "witness"}
                and len(set(self.endpoints.values())) == 3
                and self.registration.valid_endpoint(self.endpoints["control"])
                and self.registration.valid_endpoint(self.endpoints["observer"])
                and self.registration.valid_witness_endpoint(self.endpoints["witness"]),
                "AUTHORITY_SESSION_ENDPOINTS")
        require(set(self.images) == {"observer", "issuer", "entry"}, "AUTHORITY_SESSION_ROLE_IMAGES")
        require(set(self.deadlines) == {"registration", "commit", "approval"}
                and all(type(value) is int for value in self.deadlines.values())
                and self.sdk.moment_ns() < self.deadlines["registration"] < self.deadlines["commit"]
                < self.deadlines["approval"] <= self.api.budget.work_until_ns,
                "AUTHORITY_SESSION_DEADLINES")
        require(set(self.limits) == {"frame_request", "frame_response", "read_polls",
                                    "connect_polls", "interval_ns"}
                and all(type(value) is int and value > 0 for value in self.limits.values())
                and 516 <= self.limits["frame_request"] <= self.sdk.MAX_RECORD
                and 0 < self.limits["frame_response"] <= self.sdk.MAX_RECORD - 4,
                "AUTHORITY_SESSION_LIMITS")
        require(self.registration.live_shape(self.manager_birth) and not self.manager_birth["in_job"],
                "AUTHORITY_SESSION_MANAGER_BIRTH")

    def prepare(self):
        require(self.state == "CREATED", "AUTHORITY_SESSION_PREPARATION_SPENT")
        self.state = "PREPARATION_UNKNOWN_NO_RETRY"
        self.validate()
        authority = self.sdk.verified_admin(self.api, job_free=True)["process"]
        require(self.manager_birth["pid"] != authority["pid"], "AUTHORITY_SESSION_ROLES_ALIASED")
        self.registration.verify_original(self.api, self.manager_original, self.manager_birth)
        token = self.api.token(self.manager_original)
        require(token["user_sid"] == self.sdk.OWNER_SID and token["type"] == 1
                and token["elevated"] == 1 and not token["appcontainer"],
                "AUTHORITY_SESSION_MANAGER_PRIMARY_TOKEN")
        self.authority_birth = authority
        self.ordinary = self.held.enter_context(self.api.linked_ordinary_token())
        inspect = self.inspect_listener(self.api, require)
        for role, name in self.endpoints.items():
            self.listeners[role], self.listener_acl[role] = self.listen_on(name, inspect)
        self.state = "LISTENERS_READY"
        return {"authority_birth":self.authority_birth.copy(),"listener_acl":self.listener_acl.copy()}

    def listen_on(self, name, inspect):
        api = self.api
        sd = ctypes.c_void_p()
        api.budget.charge("authority_listener_descriptor_resolve_and_release", calls=2)
        api.win(api.ConvertStringSecurityDescriptorToSecurityDescriptorW(
            self.sdk.PRIVATE_SD, 1, ctypes.byref(sd), None), "authority listener descriptor")
        try:
            attrs = self.sdk.SecurityAttributes(ctypes.sizeof(self.sdk.SecurityAttributes), sd, False)
            api.budget.charge("authority_listener_create_once")
            value = api.CreateNamedPipeW(name, 3 | 0x80000, 1 | 8, 1, 8192, 8192, 1000, ctypes.byref(attrs))
            pipe = self.held.enter_context(self.sdk.OwnedHandle(api, value, "qualified_authority_listener"))
        finally:
            api.LocalFree(sd)
        desc = inspect(pipe)
        ordinary = api.allowed_mask(desc["raw"], self.ordinary)
        require(desc["protected"] and desc["owner"] == "S-1-5-32-544"
                and not ordinary & 0xD0007, "AUTHORITY_SESSION_LISTENER_ACCESS")
        return pipe, {"descriptor_sha256":desc["sha256"],"ordinary_maximum":ordinary}

    def await_connection(self, pipe, deadline):
        for _ in range(self.limits["connect_polls"]):
            require(self.sdk.moment_ns() < deadline, "AUTHORITY_SESSION_CONNECT_DEADLINE")
            self.api.budget.charge("authority_listener_connect_poll")
            connected = self.api.ConnectNamedPipe(pipe.value, None)
            error = ctypes.get_last_error() if not connected else 0
            if connected or error == 535:  # client won the connection race
                return
            require(error == 536, "AUTHORITY_SESSION_CONNECT_REFUSED:" + str(error))
            remaining = deadline - self.sdk.moment_ns()
            require(remaining > 0, "AUTHORITY_SESSION_CONNECT_DEADLINE")
            time.sleep(min(remaining,self.limits["interval_ns"])/1_000_000_000)
        raise ValueError("AUTHORITY_SESSION_CONNECT_POLL_BOUND")

    def transport(self, pipe, original, birth):
        return self.channel.AuthorityReferenceChannel(
            self.sdk, self.api, pipe, original, birth, maximum_request=self.limits["frame_request"],
            maximum_response=self.limits["frame_response"], maximum_polls=self.limits["read_polls"],
            interval_ns=self.limits["interval_ns"])

    def serve_once(self):
        require(self.state == "LISTENERS_READY", "AUTHORITY_SESSION_ALREADY_SPENT_OR_UNPREPARED")
        self.state = "REGISTRATION_UNKNOWN_NO_RETRY"
        registration_end = self.deadlines["registration"]
        commit_end = self.deadlines["commit"]
        control = self.listeners["control"]
        self.await_connection(control, registration_end)
        transport = self.transport(control,self.manager_original,self.manager_birth)
        registrar = self.registration.WitnessRegistrationServer(
            transport,self.held,self.authority_birth,self.endpoints["observer"],self.images["observer"],
            self.endpoints["witness"],self.images["issuer"],self.images["entry"])
        observer_receipt = registrar.serve_observer(registration_end)
        published_directory = observer_receipt.get("directory_reference")
        require(self.registration.directory_shape(published_directory)
                and published_directory["path"] == str(self.directory), "AUTHORITY_SESSION_DIRECTORY_HANDOFF")
        self.directory_reference = published_directory.copy()
        self.registration_receipts.append(observer_receipt)
        self.registration_receipts.append(registrar.serve_issuer(registration_end))
        observer, self.observer_birth = registrar.original_for_reference_exchange()
        issuer, self.issuer_birth = registrar.original_for_commit_witness()
        entry, self.entry_birth = registrar.original_entry_for_reference_exchange()
        self.originals = {"observer":observer,"issuer":issuer,"entry":entry}

        data = self.listeners["observer"]
        self.await_connection(data,commit_end)
        channel = self.transport(data,observer,self.observer_birth)
        records = self.records.IndependentDocumentRecords(
            self,self.directory_reference,self.offer,self.open_commit_witness,
            self.issuer_birth,self.entry_birth,self.observer_birth,offer_start=self.offer_start)
        server = self.references.AuthorityReferenceServer(
            channel,records,self.directory,self.issuer_birth,self.entry_birth)
        self.state = "DOCUMENT_EXCHANGE_UNKNOWN_NO_RETRY"
        server.serve_next(commit_end)
        server.serve_next(commit_end)
        server.serve_next(self.approval_until_ns)
        self.state = "DECISION_REFERENCE_DELIVERED_ORIGINALS_RETAINED"
        return {"state":self.state,"registrations":self.registration_receipts.copy(),
                "authority_birth":self.authority_birth.copy()}

    def open_commit_witness(self, commit, deadline):
        require(self.state == "DOCUMENT_EXCHANGE_UNKNOWN_NO_RETRY", "AUTHORITY_SESSION_WITNESS_ORDER")
        pipe = self.listeners["witness"]
        self.await_connection(pipe,deadline)
        transport = self.transport(pipe,self.originals["issuer"],self.issuer_birth)
        return self.witness.IndependentCommitWitness(
            transport,commit["sha256"],self.verify_witness_peer)

    def verify_witness_peer(self, api, pipe, original, birth, *, server_end):
        from ctypes import wintypes
        require(server_end and original is self.originals["issuer"] and birth == self.issuer_birth,
                "AUTHORITY_SESSION_WITNESS_ORIGINAL")
        peer = wintypes.DWORD()
        api.budget.charge("witness_client_pid_matches_retained_issuer", read=4)
        api.win(api.GetNamedPipeClientProcessId(pipe.value,ctypes.byref(peer)), "authority witness client")
        require(peer.value == birth["pid"], "AUTHORITY_SESSION_WITNESS_PEER")
        return self.registration.verify_original(api,original,birth)
