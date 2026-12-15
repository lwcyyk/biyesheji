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

_ROOT = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V1302"
_QUALIFIED_LOADER_READY = False
_SPECS = {'abi': ('g2_platform_abi.cp312-win_amd64.pyd', 34816, '6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079'), 'r56_direct_memory': ('r56_direct_memory.py', 4525, '4a4913f2e1fe735e5c5e901c3cde3943db55300b3648bead7d7c1d317efd4a30'), 'r56_descriptor': ('r56_descriptor.py', 1832, '95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9'), 'file_facade': ('file_facade.py', 9256, '02f3f3a8fc69b9200f6296cae23af8fb888b5be84d8ede6b126e5ed3c5b9f5b5'), 'process_facade': ('process_facade.py', 7263, '56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479'), 'r56_native_direct': ('r56_native_direct.py', 9651, '7e2fb5490c93b81501324a7aa4744ab6b4fec68a78a1c3808c9513bfb5406fbf'), 'h_bootstrap_direct': ('h_bootstrap_direct.py', 1998, '5b7a5bbedfabfc2eef58c827566928ba53d73500e1e8c1f291b0948a0b52756c'), 'root_bootstrap_direct': ('root_bootstrap_direct.py', 2659, '8a1143e8607ba2eb025f23a35808b0a87cae3f672e5cad7b080cf40d6f729cd3'), 'directory_recovery': ('directory_recovery.py', 6118, '64fcae8cd67125187cb21752287ed7274d5167dbd8726e928aae5831eb318d6d'), 'file_bridge_v2': ('file_bridge_v2.py', 5318, '6e84a71c177292e06ed4cbc9a2610158af597ae0cadc930c56396fa64d723454'), 'direct_sdk': ('direct_sdk.py', 18695, '89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb'), 'driver_guard': ('driver_import_guard.py', 1214, '7d97248e161ecb7eb7f3085571553855fee6d02961b33a44b3c1501fce1461bb'), 'ROOT': ('root_provider.py', 69146, '4e0bdae651caa94eb91f8572eb8ac7b95b7968bdfb17d5fc031dedbd67d8238a'), 'H': ('trusted_h.py', 63943, 'f435bac4ad6b2b3f6f3d8ee28cd6af0281a1a8c9a7035ab8f06459f77ed98e3c'), 'L': ('targeted_validator.py', 105376, '304849024befb605fc63fc43d188c191faaa7fbe54d05004cc93ee2c4927f247'), 'serial_image_consumer': ('serial_image_consumer.py', 5428, 'e1f143c0961a0ee1f4e63889990e6b51a3a26743508c86730aa5b88bc1108ebf'), 'shared_runtime_catalogue': ('shared_runtime_catalogue.py', 8655, '505c5fec9f6e55478a98620ff92c3fbab0878334bd30e936206c4f930283558c'), 'shared_runtime_startup': ('shared_runtime_startup.py', 7564, '838ed1e1242e7c657ec4172dcd59e1f916c0c232398a7beca49b1fec4340358d'), 'descendant_startup': ('descendant_startup.py', 4264, 'af783df8526b5feaef88e17e5e17934d2a883f765da31f3940d5c59e822b5795'), 'dual_origin_grant': ('dual_origin_grant.py', 8404, '1e62b64b2c6f9cfbabbc6bf1fcefce73f7e426d8f2c6521e51cd3203eb8daf38'), 'authenticated_serial_resolver': ('authenticated_serial_resolver.py', 2959, 'b636caad0d06d6fa8635f868cd48e92c17b47b3a9dc7c9c15da1031806aae9cf')}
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


def prepare(role, *, shared_binding=None, descendant_control=None, role_arguments=None, authenticated_edge=None):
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
    mapper = _load_code("serial_image_consumer", "serial_image_consumer", charge)
    catalogue = _load_code("shared_runtime_catalogue", "shared_runtime_catalogue", charge)
    startup = _load_code("shared_runtime_startup", "shared_runtime_startup", charge)
    descendant = _load_code("descendant_startup", "descendant_startup", charge)
    grant_reader = _load_code("dual_origin_grant", "dual_origin_grant", charge)
    auth = _load_code("authenticated_serial_resolver", "authenticated_serial_resolver", charge)
    if role_arguments is not None:
        window, role_arguments = descendant.split_child_arguments(role_arguments)
        if window is not None:
            if shared_binding is not None or descendant_control is not None or type(authenticated_edge) is not dict:
                raise RuntimeError("R56_DESCENDANT_AUTHENTICATED_CONTEXT_REQUIRED")
            if set(authenticated_edge) != {"expected_window", "reader_arguments", "serial_routes", "descendant_control"}:
                raise RuntimeError("R56_DESCENDANT_AUTHENTICATED_CONTEXT_SCOPE")
            resolver = auth.AuthenticatedSerialResolver(role=role, reader_type=grant_reader.GrantReader, **authenticated_edge)
            shared_binding, descendant_control = resolver(role, window, abi)
    target = _load_code("_r56_target_" + role, _ROLE_SOURCE[role], charge)
    target._DIRECT_COMPONENTS = {"backend": abi, "memory": memory, "native": native,
        "bootstrap": bootstrap, "root_bootstrap": root_bootstrap,
        "root": (abi, directory, files, sdk), "driver_guard": driver_guard,
        "loader_charge": dict(charge), "loader_start": _START}
    target._prepared_role_arguments = role_arguments
    target._DIRECT_COMPONENTS["descendant_startup"] = descendant
    if descendant_control is not None:
        target._DIRECT_COMPONENTS["descendant_control"] = descendant_control
    if shared_binding is not None:
        target._DIRECT_COMPONENTS["shared_runtime_catalogue"] = startup.install(
            role, shared_binding, abi, catalogue, mapper,
            extensions=(tuple(dict(target.T01_FIXED_SOURCES[k]) for k in ("_bz2", "_lzma"))
                        if role == "W" else ()),
        )
    return target, dict(charge)


def main(argv, *, shared_binding=None, descendant_control=None, authenticated_edge=None):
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
    target, _charge = prepare(argv[1], shared_binding=shared_binding, descendant_control=descendant_control,
                              role_arguments=argv[2:], authenticated_edge=authenticated_edge)
    if "shared_runtime_catalogue" not in target._DIRECT_COMPONENTS:
        raise RuntimeError("R56_PROTECTED_SHARED_STARTUP_REQUIRED")
    if argv[1] != "W" and "descendant_control" not in target._DIRECT_COMPONENTS:
        raise RuntimeError("R56_DESCENDANT_CONTROL_REQUIRED")
    return target.main(target._prepared_role_arguments)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
