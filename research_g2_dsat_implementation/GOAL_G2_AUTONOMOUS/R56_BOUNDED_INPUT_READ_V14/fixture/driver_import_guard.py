"""Bounded import adapter for the frozen R56 synthetic Driver invocation."""
import _sha2
import builtins
import types

DRIVER_SHA256 = "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238"


class RefusedCtypes(types.ModuleType):
    def __getattr__(self, name):
        raise RuntimeError("R56_DRIVER_CTYPES_USE_REFUSED:" + name)


class DriverImportGuard:
    def __init__(self, raw):
        if type(raw) is not bytes or _sha2.sha256(raw).hexdigest() != DRIVER_SHA256:
            raise ValueError("R56_DRIVER_BYTES_REQUIRED")
        self.hits = 0
        self.module = RefusedCtypes("ctypes")
        self.original_import = builtins.__import__

    def _import(self, name, globals=None, locals=None, fromlist=(), level=0):
        if level == 0 and name == "ctypes" and not fromlist:
            self.hits += 1
            return self.module
        if level == 0 and (name == "ctypes" or name.startswith("ctypes.")):
            raise RuntimeError("R56_DRIVER_CTYPES_IMPORT_REFUSED")
        return self.original_import(name, globals, locals, fromlist, level)

    def make_builtins(self):
        result = dict(vars(builtins))
        result["__import__"] = self._import
        return result
