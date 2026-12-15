"""Connect the existing authority and activation callbacks to their startup lanes."""


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def authority_ready_callback(lane, *, manager_birth, authority_birth, endpoints, deadline):
    require(lane.steps == (("send", "ready"),) and lane.index == 0,
            "NATIVE_STARTUP_READY_SEND_LANE")
    manager_birth = manager_birth.copy()
    authority_birth = authority_birth.copy()
    endpoints = endpoints.copy()

    def send_ready(prepared):
        require(type(prepared) is dict and set(prepared) == {"authority_birth", "listener_acl"}
                and prepared["authority_birth"] == authority_birth,
                "NATIVE_STARTUP_READY_AUTHORITY_ORIGINAL")
        frame = {"manager_birth": manager_birth, "authority_birth": authority_birth,
                 "endpoints": endpoints, "listener_acl": prepared["listener_acl"]}
        require(lane.step("send", "ready", deadline, frame) == frame,
                "NATIVE_STARTUP_READY_SEND_UNCONFIRMED")
        return True

    return send_ready


def activate_over_startup_lanes(activation, *, authority_lane, manager_lane,
                               approved_bytes, approved_sha256, publish_plan):
    require(authority_lane.api is activation.api and manager_lane.api is activation.api
            and authority_lane.peer is activation.authority and manager_lane.peer is activation.manager
            and authority_lane.peer_birth == activation.authority_birth
            and manager_lane.peer_birth == activation.manager_birth
            and authority_lane.steps == (("receive", "ready"),)
            and manager_lane.steps == (("send", "activate"), ("receive", "ack"))
            and authority_lane.index == manager_lane.index == 0,
            "NATIVE_STARTUP_ORIGINAL_LANES")

    def read_ready(manager, authority, deadline):
        require(manager is activation.manager and authority is activation.authority,
                "NATIVE_STARTUP_READY_ORIGINALS")
        return authority_lane.step("receive", "ready", deadline)

    def send_activation(manager, frame, deadline):
        require(manager is activation.manager, "NATIVE_STARTUP_ACTIVATION_ORIGINAL")
        manager_lane.step("send", "activate", deadline, frame)
        return manager_lane.step("receive", "ack", deadline)

    return activation.activate_once(approved_bytes, approved_sha256, read_ready=read_ready,
                                    publish_plan=publish_plan, send_activation=send_activation)
