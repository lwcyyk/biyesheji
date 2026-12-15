"""Observe image spelling for two harmless Python path aliases."""
import _sha2
import json
from pathlib import Path
import subprocess
import sys
import threading
import types

here = Path(__file__).resolve().parent
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert _sha2.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
v9 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9")
expected = {"g2_platform_abi.cp312-win_amd64.pyd": "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb",
            "r56_descriptor.py": "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            "file_facade.py": "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
            "process_facade.py": "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
            "direct_sdk.py": "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"}
for name, digest in expected.items():
    assert _sha2.sha256((v9 / name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(v9))
import g2_platform_abi as abi
import direct_sdk as sdk

class Budget:
    def __init__(self):
        self.calls, self.read_bytes, self.live_handles, self.retained = 0, 0, 0, []
        self._lock = threading.RLock()
    def charge(self, operation, *, calls=1, read=0, **kwargs):
        self.calls += calls
        self.read_bytes += read
    def hold(self):
        self.live_handles += 1
    def released(self):
        self.live_handles -= 1

budget = Budget()
api = sdk.Win32(budget, abi)
anchor = python.anchor
tail = str(python.relative_to(anchor))
aliases = (("short", anchor + ".\\" + tail), ("long", anchor + (".\\" * 1000) + tail))
script = ('import json,os,sys;value=sys.stdin.buffer.read(1);'
          'print(json.dumps({"pid":os.getpid(),"parent":os.getppid(),"image":sys.executable,"input":value.hex()}),flush=True)')
rows = []
for label, alias in aliases:
    assert Path(alias) == python
    process = None
    stdout = stderr = b""
    row = {"case": label, "alias_characters": len(alias), "path_equality": True,
           "create_attempts": 1, "formal_native_starts": 0}
    try:
        process = subprocess.Popen([alias, "-I", "-S", "-B", "-X", "utf8", "-c", script], executable=alias,
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   creationflags=0x08000000)
        original = types.SimpleNamespace(value=int(process._handle))
        facts = api.fingerprint(original, expected_pid=process.pid)
        assert facts["exited"] == 0
        stdout, stderr = process.communicate(input=b"x", timeout=15)
        child = json.loads(stdout)
        assert process.returncode == 0 and not stderr and child["pid"] == process.pid and child["input"] == "78"
        row.update(state="OBSERVED", pid=process.pid, fingerprint=facts, child_image=child["image"],
                   actual_query_equals_exact=facts["image"] == str(python), stdout_bytes=len(stdout), stderr_bytes=len(stderr),
                   exit=process.returncode, communicate_completed=True)
    except OSError as error:
        row.update(state="CREATE_FAILED" if process is None else "UNKNOWN_OR_FAIL", error_type=type(error).__name__, winerror=getattr(error, "winerror", None),
                   message=str(error)[:256], process_created=process is not None)
    except BaseException as error:
        row.update(state="UNKNOWN_OR_FAIL", error_type=type(error).__name__, message=str(error)[:256],
                   process_created=process is not None)
    finally:
        if process is not None:
            if process.poll() is None:
                process.terminate()
                try:
                    stdout, stderr = process.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    row["state"] = "UNKNOWN_TERMINAL"
                    while process.poll() is None:
                        print("ALIAS_PROCESS_STILL_LIVE_HOLDING_ORIGINAL_HANDLE", flush=True)
                        try:
                            process.wait(timeout=10)
                        except subprocess.TimeoutExpired:
                            pass
                    stdout, stderr = process.communicate()
                row["terminal_after_termination"] = process.poll() is not None
            if process.poll() is not None:
                try:
                    process._handle.Close()
                    row["original_handle_closed"] = True
                except BaseException as error:
                    row["state"] = "UNKNOWN_CLOSE"
                    row["close_issue"] = type(error).__name__
        for suffix, data in (("stdout.raw", stdout), ("stderr.raw", stderr)):
            with (here / (label + "." + suffix)).open("xb") as fp:
                fp.write(data)
        rows.append(row)
    if row["state"] != "OBSERVED":
        break
record = {"schema": "r56-v12-image-spelling-probe/1", "state": "OBSERVATIONS_RECORDED", "rows": rows,
          "fingerprint_calls": budget.calls, "fingerprint_read_bytes": budget.read_bytes,
          "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "two harmless local process aliases; does not establish all Windows path spellings or formal issuer qualification"}
with (here / "image_spelling_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "cases": [{"case": x["case"], "state": x["state"],
      "exact": x.get("actual_query_equals_exact"), "winerror": x.get("winerror")} for x in rows]}))
