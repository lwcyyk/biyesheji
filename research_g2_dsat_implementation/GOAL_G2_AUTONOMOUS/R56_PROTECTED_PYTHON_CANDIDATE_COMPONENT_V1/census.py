"""List module availability without importing the R56 or SDK targets."""
import importlib.util
import json
import sys

names = ("argparse", "ast", "base64", "binascii", "ctypes", "_ctypes", "dataclasses",
         "datetime", "hashlib", "json", "os", "pathlib", "queue", "re", "struct",
         "subprocess", "threading", "time", "traceback", "types", "typing", "zlib", "_sha2")
rows = []
for name in names:
    try:
        spec = importlib.util.find_spec(name)
        rows.append({"name": name, "available": spec is not None,
                     "origin": spec.origin if spec is not None else None})
    except BaseException as error:
        rows.append({"name": name, "available": False, "error": type(error).__name__})
print(json.dumps({"schema": "r56-protected-python-module-census/1", "state": "COMPLETE_CENSUS",
    "executable": sys.executable, "version": sys.version,
    "flags": {"isolated": sys.flags.isolated, "no_site": sys.flags.no_site,
              "utf8_mode": sys.flags.utf8_mode, "dont_write_bytecode": sys.dont_write_bytecode},
    "sys_path": sys.path, "modules": rows, "formal_native_starts": 0}, separators=(",", ":")))
