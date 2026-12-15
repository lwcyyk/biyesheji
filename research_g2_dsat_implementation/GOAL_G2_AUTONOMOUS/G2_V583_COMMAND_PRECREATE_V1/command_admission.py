"""Source and creation-boundary checks for the existing observer mechanism."""
import sys
from pathlib import Path


def codec_paths():
    if sys.implementation.cache_tag != "cpython-314":
        raise RuntimeError("COMMAND_CODEC_INTERPRETER")
    encodings = Path(sys.base_prefix) / "Lib" / "encodings"
    return encodings / "utf_16_le.py", encodings / "__pycache__" / "utf_16_le.cpython-314.pyc"


def normalized(path):
    return str(path).replace("/", "\\").casefold()


def check_command_codec(source_window, observed_code_opens):
    """Run beneath the existing source guard and before recording creation intent."""
    source, cache = codec_paths()
    expected = {normalized(source), normalized(cache)}
    selected = [row for row in source_window if normalized(row["path"]) in expected]
    if len(selected) != 2 or {normalized(row["path"]) for row in selected} != expected:
        raise RuntimeError("COMMAND_CODEC_SOURCE_LEASE_MISSING")
    if "encodings.utf_16_le" in sys.modules:
        raise RuntimeError("COMMAND_CODEC_ALREADY_LOADED")
    before = len(observed_code_opens)
    if "A\U0001f642".encode("utf-16-le") != b"A\x00=\xd8B\xde":
        raise RuntimeError("COMMAND_CODEC_ENCODING")
    module = sys.modules.get("encodings.utf_16_le")
    if (module is None or normalized(getattr(module, "__file__", "")) != normalized(source)
            or normalized(getattr(module, "__cached__", "")) != normalized(cache)):
        raise RuntimeError("COMMAND_CODEC_MODULE_ORIGIN")
    opened = observed_code_opens[before:]
    if not opened or any(normalized(path) not in expected for path in opened):
        raise RuntimeError("COMMAND_CODEC_OPEN_WINDOW")
    return {"source": str(source), "cache": str(cache), "observed_code_opens": opened,
            "scope": "guarded code open selection during command encoding"}


def issuer_creation_observation(attempt_intent, reserved_before, reserved_now, process_returned):
    """Classify the pinned SDK counter and original handle separately from intent."""
    delta = reserved_now - reserved_before
    if delta == 0 and not process_returned:
        state = "NATIVE_CREATE_NOT_REACHED"
        native_issued = False
    elif delta == 1 and process_returned:
        state = "SDK_RETURNED_ORIGINAL_PROCESS_HANDLE"
        native_issued = True
    else:
        state = "NATIVE_CREATE_OR_RETURN_UNKNOWN"
        native_issued = None
    return {"creation_intent_recorded": bool(attempt_intent), "sdk_process_reservation_delta": delta,
            "original_process_handle_returned": bool(process_returned), "native_create_issued": native_issued,
            "state": state}
