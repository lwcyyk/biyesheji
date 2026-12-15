"""Separate the bounded exchange from the unchanged formal Job admission rule."""

from hashlib import sha256
from pathlib import Path
import ast


HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "G2_V672_NATIVE_AUTHORITY_ORIGINAL_REGISTRATION_V1" / "authority_observer_registration.py"
EXPECTED = "0c5fea1869fdc14d47c8f0f3b99ea6d08c9bb83b93ce1c7e9fdceb4826bb0642"


def change(text, old, new):
    if text.count(old) != 1:
        raise ValueError("PINNED_REGISTRATION_PATCH:" + old.splitlines()[0])
    return text.replace(old, new, 1)


def main():
    body = ORIGINAL.read_bytes()
    if sha256(body).hexdigest() != EXPECTED:
        raise ValueError("FROZEN_REGISTRATION_SOURCE_CHANGED")
    code = body.decode()
    code = change(code, "class ObserverRegistrationServer:", "class _RegistrationExchange:")
    code = change(code, 'require(valid_endpoint(endpoint) and live_shape(authority_birth) and not authority_birth["in_job"]\n'
                        '                and live_shape(transport.birth) and not transport.birth["in_job"]',
                        'require(valid_endpoint(endpoint) and live_shape(authority_birth)\n'
                        '                and live_shape(transport.birth)')
    code = change(code, "def serve(self, deadline):", "def _serve_once(self, deadline, observer_allowed):")
    code = change(code, 'require(live_shape(birth) and not birth["in_job"] and Path(birth["image"]) == self.observer_image',
                        'require(live_shape(birth) and observer_allowed(birth) and Path(birth["image"]) == self.observer_image')
    code += '''


class ObserverRegistrationServer(_RegistrationExchange):
    """Register only the admitted process instances outside any Windows Job."""

    def __init__(self, transport, held, authority_birth, endpoint, observer_image):
        require(live_shape(authority_birth) and not authority_birth["in_job"]
                and live_shape(transport.birth) and not transport.birth["in_job"],
                "REGISTRATION_SERVER_QUALIFIED_ORIGINALS")
        super().__init__(transport, held, authority_birth, endpoint, observer_image)

    def serve(self, deadline):
        return self._serve_once(deadline, lambda birth: not birth["in_job"])
'''
    ast.parse(code)
    compile(code, str(HERE / "authority_observer_registration_v674.py"), "exec")
    emitted = code.encode()
    with (HERE / "authority_observer_registration_v674.py").open("xb") as stream:
        if stream.write(emitted) != len(emitted):
            raise OSError("REGISTRATION_CANDIDATE_SHORT_WRITE")
    print(len(emitted),sha256(emitted).hexdigest())


if __name__ == "__main__":
    main()
