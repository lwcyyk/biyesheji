"""Unpublished R56 loader candidate. External qualification is pending."""
import time
_START = time.monotonic()
import _sha2
import _winapi
import importlib.util
import msvcrt
import os
import sys
import types

_ROOT = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V619"
_QUALIFIED_LOADER_READY = False
_SPECS = {'abi': ('g2_platform_abi.cp312-win_amd64.pyd', 34304, 'b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f'), 'r56_direct_memory': ('r56_direct_memory.py', 4525, '4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30'), 'r56_descriptor': ('r56_descriptor.py', 1832, '95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9'), 'file_facade': ('file_facade.py', 9256, '02f3f3a8fc69b9200f6296cae23af8fb888b5be84d8ede6b126e5ed3c5b9f5b5'), 'process_facade': ('process_facade.py', 7263, '56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479'), 'r56_native_direct': ('r56_native_direct.py', 9651, '7e2fb5490c93b81501324a7aa4744ab6b4fec68a78a1c3808c9513bfb5406fbf'), 'h_bootstrap_direct': ('h_bootstrap_direct.py', 1998, '5b7a5bbedfabfc2eef58c827566928ba53d73500e1e8c1f291b0948a0b52756c'), 'root_bootstrap_direct': ('root_bootstrap_direct.py', 2659, '8a1143e8607ba2eb025f23a35808b0a87cae3f672e5cad7b080cf40d6f729cd3'), 'directory_recovery': ('directory_recovery.py', 6118, '64fcae8cd67125187cb21752287ed7274d5167dbd8726e928aae5831eb318d6d'), 'file_bridge_v2': ('file_bridge_v2.py', 5318, '6e84a71c177292e06ed4cbc9a2610158af597ae0cadc930c56396fa64d723454'), 'direct_sdk': ('direct_sdk.py', 18695, '89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb'), 'driver_guard': ('driver_import_guard.py', 1214, '7d97248e161ecb7eb7f3085571553855fee6d02961b33a44b3c1501fce1461bb'), 'ROOT': ('root_provider.py', 66080, '65f1c3ce37e874771a095e4cdce57d308fd5a44e6c910b57b10787f6dcb18836'), 'H': ('trusted_h.py', 62273, '30e4249aa1c0402a2930946699c393af756dd17c978ef77cc911ec63cccb8d33'), 'L': ('targeted_validator.py', 92343, '54d56c0785c24f31ff8c7dd760e78300f60fcffa71a9e5cb12bc6493cea38f22')}
_ROLE_SOURCE = {"ROOT": "ROOT", "H": "H", "L": "L", "W": "L"}


def _read_open(key, charge):
    leaf, length, digest = _SPECS[key]
    path = os.path.join(_ROOT, leaf)
    # Five named open/fstat/read/fstat/close operations are reserved up front.
    # Their underlying native and interpreter overhead remains independently due.
    charge["io"] += 5
    charge["win32"] += 5
    charge["read_bytes"] += length + 1
    if charge["io"] > 10000 or charge["read_bytes"] > 33554432:
        raise RuntimeError("LOADER_PREFIX_BUDGET")
    handle = _winapi.CreateFile(path, 0x80000000, 1, 0, 3, 0x80, 0)
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        _winapi.CloseHandle(handle)
        raise
    try:
        before = os.fstat(fd)
        data = os.read(fd, length + 1)
        after = os.fstat(fd)
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
                after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
            raise RuntimeError("LOADER_SOURCE_IDENTITY_CHANGED")
        if len(data) != length or _sha2.sha256(data).hexdigest() != digest:
            raise RuntimeError("LOADER_SOURCE_DIGEST_MISMATCH")
        return fd, data, path
    except BaseException:
        os.close(fd)
        raise


def _load_code(name, key, charge):
    fd, raw, path = _read_open(key, charge)
    try:
        module = types.ModuleType(name)
        module.__file__ = path
        sys.modules[name] = module
        exec(compile(raw, path, "exec", dont_inherit=True), module.__dict__)
        return module
    finally:
        os.close(fd)


def _load_abi(charge):
    fd, raw, path = _read_open("abi", charge)
    try:
        spec = importlib.util.spec_from_file_location("g2_platform_abi", path)
        if spec is None or spec.loader is None:
            raise RuntimeError("LOADER_ABI_SPEC")
        module = importlib.util.module_from_spec(spec)
        sys.modules["g2_platform_abi"] = module
        spec.loader.exec_module(module)
        return module
    finally:
        os.close(fd)


def prepare(role):
    if role not in _ROLE_SOURCE:
        raise RuntimeError("LOADER_ROLE")
    charge = {"io": 0, "win32": 0, "read_bytes": 0}
    abi = _load_abi(charge)
    memory = _load_code("r56_direct_memory", "r56_direct_memory", charge)
    _load_code("r56_descriptor", "r56_descriptor", charge)
    _load_code("file_facade", "file_facade", charge)
    _load_code("process_facade", "process_facade", charge)
    native = _load_code("r56_native_direct", "r56_native_direct", charge)
    bootstrap = _load_code("h_bootstrap_direct", "h_bootstrap_direct", charge)
    root_bootstrap = _load_code("root_bootstrap_direct", "root_bootstrap_direct", charge)
    directory = _load_code("directory_recovery", "directory_recovery", charge)
    files = _load_code("file_bridge_v2", "file_bridge_v2", charge)
    sdk = _load_code("direct_sdk", "direct_sdk", charge)
    driver_guard = _load_code("driver_guard", "driver_guard", charge)
    target = _load_code("_r56_target_" + role, _ROLE_SOURCE[role], charge)
    target._DIRECT_COMPONENTS = {"backend": abi, "memory": memory, "native": native,
        "bootstrap": bootstrap, "root_bootstrap": root_bootstrap,
        "root": (abi, directory, files, sdk), "driver_guard": driver_guard,
        "loader_charge": dict(charge), "loader_start": _START}
    return target, dict(charge)


def main(argv):
    # This switch stays closed until a separately qualified outer entry binds
    # initialization, sources, images, original processes and complete costs.
    if not _QUALIFIED_LOADER_READY:
        raise RuntimeError("QUALIFIED_LOADER_UNAVAILABLE")
    if len(argv) < 2 or argv[0] != "--r56-role" or argv[1] not in _ROLE_SOURCE:
        raise RuntimeError("LOADER_ARGUMENTS")
    if os.path.normcase(os.path.abspath(__file__)) != os.path.normcase(os.path.join(_ROOT, "direct_loader.py")):
        raise RuntimeError("LOADER_PATH")
    if not (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode):
        raise RuntimeError("LOADER_ISOLATED_RUNTIME")
    target, _charge = prepare(argv[1])
    return target.main(argv[2:])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
