"""Run one synthetic rotation with Gitea's built-in runtime SQL logging."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import time
from uuid import uuid4

import transaction_accounting_probe as accounting
from reverse_order_probe import GITEA, call, sanitize, save, timestamp

COMPOSE = ["docker", "compose"]
COMMAND = accounting.SHELL + ["gitea", "manager", "logging", "log-sql"]
PUBLIC = Path("evidence/dual-app/native-sql-trace")
PRIVATE = Path("private/native-sql-trace")


def raw_logs(container, begin, end):
    argv = ["docker", "logs", "--timestamps", "--since", begin, "--until", end, container]
    result = subprocess.run(argv, capture_output=True, timeout=18, check=True)
    return argv, result.stdout, result.stderr


def run(out, private):
    container = accounting.observe(out,"trace-container-before",COMPOSE+["ps","-q","gitea"]).decode().strip()
    settings=accounting.SHELL+["sh","-c",
       'grep -E "^(LOG_SQL|MODE|LEVEL) *=" /data/gitea/conf/app.ini']
    config=accounting.observe(out,"trace-static-logging-config",settings)
    assert b"LOG_SQL = false" in config
    begin=timestamp()
    try:
        accounting.observe(out,"trace-enable-gitea-log-sql",COMMAND)
        accounting.run(out)
    finally:
        accounting.observe(out,"trace-disable-gitea-log-sql",COMMAND+["--off"])
        end=timestamp()
        argv,stdout,stderr=raw_logs(container,begin,end)
        for name,data in (("stdout",stdout),("stderr",stderr)):
            with (private/name).open("xb") as stream:
                stream.write(data)
        save(out/"TRACE_CAPTURE.json",{
          "argv":argv,"begin_utc":begin,"end_utc":end,"container_id":container,
          "stdout_sha256":sha256(stdout).hexdigest(),"stderr_sha256":sha256(stderr).hexdigest(),
          "stdout_bytes":len(stdout),"stderr_bytes":len(stderr),
          "raw_log_streams_contain_synthetic_values":True,"raw_export_scope":"private lab directory only",
        })
    before=timestamp()
    call(out,"trace-check-logging-off","gitea","GET",
       f"/api/v1/repos/{GITEA['user']}/{out.name}/contents/reference.json?ref=main",200)
    for _ in range(5):
        after=timestamp()
        _,stdout_after,stderr_after=raw_logs(container,before,after)
        combined=stdout_after+stderr_after
        assert b"[SQL]" not in combined
        if any(b"HTTPRequest" in row and out.name.encode() in row for row in combined.splitlines()):
            break
        time.sleep(0.25)
    else:
        raise RuntimeError("No target router completion record after restoring SQL logging")
    assert b"[SQL]" in (stdout+stderr)
    current=accounting.observe(out,"trace-container-after",COMPOSE+["ps","-q","gitea"]).decode().strip()
    assert container==current
    save(out/"TRACE_TOGGLE_RESULT.json",{
       "same_container":True,"sql_lines_during_window":(stdout+stderr).count(b"[SQL]"),
       "positive_read_control_after_off":True,"sql_lines_during_after_off_read":0,
       "static_config_and_image_not_recreated":True,
    })
    print(out)


if __name__=="__main__":
    lineage="m606-txcounter-"+uuid4().hex[:16]
    out=PUBLIC/lineage
    out.mkdir(parents=True,exist_ok=False)
    private=PRIVATE/lineage
    private.mkdir(parents=True,exist_ok=False)
    try:
        run(out,private)
    except Exception as error:
        save(out/"TRACE_FAILURE.json",{
          "type":type(error).__name__,"message":sanitize(str(error)),"observed_utc":timestamp()})
        raise
