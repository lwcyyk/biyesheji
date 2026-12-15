import sys

flags = {
    "isolated": sys.flags.isolated,
    "no_site": sys.flags.no_site,
    "dont_write_bytecode": sys.flags.dont_write_bytecode,
    "utf8_mode": sys.flags.utf8_mode,
}
before = sorted(sys.modules)
search_path = list(sys.path)
assert all(flags.values())
assert len(before) <= 256 and len(search_path) <= 16
assert "site" not in before and "_distutils_hack" not in before
assert not any("site-packages" in p.lower() for p in search_path)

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
import os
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
    "subprocess", "sys", "threading", "time", "traceback", "types", "unittest", "zlib",
    "_imp", "_thread",
)
assert "site" not in sys.modules and "_distutils_hack" not in sys.modules
assert sys.path == search_path
assert len(sys.modules) <= 512
origins = {
    name: getattr(getattr(sys.modules[name], "__spec__", None), "origin", None)
    for name in direct
}
report = {
    "schema": "g2-r47-no-site-standard-library-observation-v1",
    "flags": flags,
    "executable": sys.executable,
    "pid": os.getpid(),
    "before": before,
    "search_path": search_path,
    "standard_library_origins": origins,
    "loaded_module_count_after_imports": len(sys.modules),
    "site_loaded_after_imports": "site" in sys.modules,
    "distutils_loaded_after_imports": "_distutils_hack" in sys.modules,
}
wire = (json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")
assert len(wire) <= 16384
sys.stdout.buffer.write(wire)
sys.stdout.buffer.flush()
