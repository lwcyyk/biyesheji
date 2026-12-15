import sys

assert all([sys.flags.isolated, sys.flags.no_site, sys.flags.dont_write_bytecode, sys.flags.utf8_mode])
import os
root = os.path.dirname(sys.executable)
norm = lambda p: os.path.normcase(os.path.abspath(p))
expected_path = [os.path.join(root, "DLLs"), os.path.join(root, "Lib"), root]
assert [norm(p) for p in sys.path] == [norm(p) for p in expected_path]
assert "site" not in sys.modules and "_distutils_hack" not in sys.modules

import argparse
import ast
import base64
import binascii
import builtins
import contextlib
import ctypes
import ctypes.wintypes
import datetime
import errno
import hashlib
import importlib.machinery
import importlib.util
import io
import json
import pathlib
import sqlite3
import struct
import subprocess
import threading
import time
import traceback
import types
import unittest
import zlib
import _imp
import _thread

direct = (
    "argparse", "ast", "base64", "binascii", "builtins", "contextlib", "ctypes",
    "ctypes.wintypes", "datetime", "errno", "hashlib", "importlib.machinery",
    "importlib.util", "io", "json", "os", "pathlib", "sqlite3", "struct",
    "subprocess", "sys", "threading", "time", "traceback", "types", "unittest",
    "zlib", "_imp", "_thread",
)
assert "site" not in sys.modules and "_distutils_hack" not in sys.modules
assert [norm(p) for p in sys.path] == [norm(p) for p in expected_path]
assert len(sys.modules) <= 512
assert pathlib.Path(root).is_absolute()
all_origins = {}
for name, mod in sys.modules.copy().items():
    origin = getattr(getattr(mod, "__spec__", None), "origin", None)
    if origin is not None and origin not in ("built-in", "frozen"):
        assert pathlib.Path(origin).is_relative_to(root), (name, origin)
        all_origins[name] = str(pathlib.Path(origin).relative_to(root))

W = ctypes.wintypes
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.GetModuleHandleW.argtypes = [W.LPCWSTR]
k.GetModuleHandleW.restype = W.HMODULE
k.GetModuleFileNameW.argtypes = [W.HMODULE, W.LPWSTR, W.DWORD]
k.GetModuleFileNameW.restype = W.DWORD
slots = {}
for leaf in ("python312.dll", "_sqlite3.pyd", "sqlite3.dll", "_hashlib.pyd", "libcrypto-3-x64.dll"):
    handle = k.GetModuleHandleW(leaf)
    assert handle, (leaf, ctypes.get_last_error())
    buf = ctypes.create_unicode_buffer(1024)
    width = k.GetModuleFileNameW(handle, buf, len(buf))
    assert 0 < width < len(buf), (leaf, width)
    path = pathlib.Path(buf.value)
    assert path.is_relative_to(root), (leaf, str(path))
    slots[leaf] = str(path.relative_to(root))
with contextlib.closing(sqlite3.connect(":memory:")) as memory:
    value = memory.execute("SELECT 19").fetchone()[0]
assert value == 19
report = {"schema": "g2-r47-assembled-source-runtime-import-observation-v1",
          "child_pid": os.getpid(), "exe": sys.executable, "sys_path": sys.path,
          "stdlib_direct": sorted(direct), "file_origins": all_origins, "named_images": slots,
          "sqlite_memory_only": value}
wire = (json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")
assert len(wire) <= 32768
sys.stdout.buffer.write(wire)
sys.stdout.buffer.flush()
