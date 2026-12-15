"""Run the three TUF baseline phases with only the temporary publisher changing state."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import time

LAB = Path(__file__).resolve().parent
AREA = LAB / "evidence/trust/tuf-baseline"
COMPOSE = ["docker","compose","-f","compose.yaml","-f","conf/gitea-manifest-trust.yaml",
           "-f","conf/tuf-authority-compose.yaml"]
SERVICE = "m606-tuf-authority"
IMAGE = "sha256:209331cfcaec00da781f5b8a38e0d1c0abd00cb2b51e6ad385a30abbbdb04e15"


def time_utc():
    return datetime.now(timezone.utc).isoformat()


def execute(label, argv, maximum=25):
    start=time_utc()
    result = subprocess.run(argv, cwd=LAB, capture_output=True, timeout=maximum)
    with (AREA/(label+".json")).open("x",encoding="utf-8",newline="\n") as f:
        json.dump({"argv":argv,"started_utc":start,"ended_utc":time_utc(),
                   "exit_code":result.returncode,
                   "stdout":result.stdout.decode("utf-8","replace").replace("\x00",""),
                   "stderr":result.stderr.decode("utf-8","replace").replace("\x00","")},f,indent=2)
        f.write("\n")
    if result.returncode:
        raise RuntimeError(f"{label} exited {result.returncode}; see captured command")
    return result.stdout.decode("utf-8","replace").strip()


def inspect(label,cid,running):
    output=execute(label,["docker","inspect",cid,"--format",
                          '{{.Image}} {{.State.Running}} {{.HostConfig.Privileged}} {{.HostConfig.ReadonlyRootfs}} {{json .HostConfig.PortBindings}}'])
    p=output.split(maxsplit=4)
    assert p[:4]==[IMAGE,str(running).lower(),"false","true"]
    assert json.loads(p[4]) in ({},None)


def wsl(stage):
    execute("outer-"+stage,["wsl.exe","-d","Ubuntu-24.04","--","python3","-B",
                            "tuf_cold_start_probe.py",stage],maximum=105)


if __name__=="__main__":
    live=execute("existing-app-ids-before",COMPOSE+["ps","-q","bao","gitea"])
    old=execute("existing-publisher-state",["docker","inspect","dcl-m6-06-m606-authority-1",
                                           "--format","{{.State.Running}}"])
    assert old=="false"
    cid=""
    try:
        execute("tuf-publisher-up",COMPOSE+["up","-d","--no-deps","--pull","never",SERVICE])
        cid=execute("tuf-publisher-id",COMPOSE+["ps","-q",SERVICE])
        inspect("tuf-publisher-online",cid,True)
        time.sleep(0.5)
        wsl("online")
        execute("tuf-publisher-stop",COMPOSE+["stop","-t","3",SERVICE])
        inspect("tuf-publisher-offline",cid,False)
        wsl("offline")
        execute("tuf-publisher-restart",COMPOSE+["start",SERVICE])
        inspect("tuf-publisher-recovered",cid,True)
        time.sleep(0.5)
        wsl("recovery")
        execute("tuf-publisher-request-log",COMPOSE+["logs","--no-log-prefix",SERVICE])
    finally:
        if cid:
            execute("tuf-publisher-final-stop",COMPOSE+["stop","-t","3",SERVICE])
            inspect("tuf-publisher-final",cid,False)
    current=execute("existing-app-ids-after",COMPOSE+["ps","-q","bao","gitea"])
    assert set(current.splitlines())==set(live.splitlines()) and len(current.splitlines())==2
    print("All TUF test phases finished and temporary publisher stopped.")

