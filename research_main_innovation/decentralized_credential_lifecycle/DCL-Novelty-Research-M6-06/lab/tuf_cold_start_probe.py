"""Exercise stock TUF v6 clients with the stock app container transports."""
from datetime import datetime, timezone
from hashlib import sha256
import importlib.metadata as package_metadata
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

LAB = Path(__file__).resolve().parent
TRUST = LAB / "evidence/trust"
AREA = TRUST / "tuf-baseline"
sys.path.insert(0, str(LAB / "private/tuf-baseline-material/packages"))

from tuf.api import exceptions
from tuf.ngclient import Updater
from tuf.ngclient.fetcher import FetcherInterface

ORIGIN = "https://m606-authority:8443"
APP_CLI = {
    "bao": ["docker","exec","-i","-e","SSL_CERT_FILE=/m606-tls/root.pem",
            "dcl-m6-06-bao-1","wget","-Y","off","-T","5","-S","-O","-"],
    "gitea": ["docker","exec","-i","-u","git","dcl-m6-06-gitea-1","curl","--noproxy","*",
              "--connect-timeout","4","--max-time","8","--silent","--show-error","--fail-with-body",
              "--cacert","/m606-tls/root.pem","--write-out","\nDCL_STATUS=%{http_code}"],
}


def stamp():
    return datetime.now(timezone.utc).isoformat()


def put(path, document):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(document, stream, indent=2)
        stream.write("\n")


class ContainerTLS(FetcherInterface):
    def __init__(self, app):
        self.app = app
        self.transcript = []

    def _fetch(self, url):
        scope = urlsplit(url)
        if scope.scheme != "https" or scope.netloc != "m606-authority:8443":
            raise ValueError("The lab fetcher is scoped to its one pinned publisher")
        command = APP_CLI[self.app] + [url]
        start = stamp()
        result = subprocess.run(command, capture_output=True, timeout=12)
        stderr = result.stderr.decode("utf-8", "replace")
        body = result.stdout
        status = 0
        if self.app == "gitea":
            body, _, tail = result.stdout.rpartition(b"\nDCL_STATUS=")
            if len(tail)==3 and tail.isdigit():
                status = int(tail)
        else:
            match = re.findall(r"HTTP/\d(?:\.\d)?\s+(\d{3})", stderr)
            if match:
                status = int(match[-1])
        self.transcript.append({
            "url":url,"argv":command,"started_utc":start,"ended_utc":stamp(),"curl_or_wget_exit":result.returncode,
            "http_status":status,"response_body_bytes":len(body),"response_body_sha256":sha256(body).hexdigest(),
            "stderr":stderr,
        })
        if status>=400:
            raise exceptions.DownloadHTTPError(f"Publisher returned HTTP {status} for {url}",status)
        if status!=200 or result.returncode:
            raise exceptions.DownloadError(f"Publisher transport failed for {url}, exit {result.returncode}")
        return iter((body,))


def root_cms(control, with_root):
    command = ["openssl","cms","-verify","-binary","-inform","DER","-purpose","any",
        "-content",str(AREA/"bootstrap/1.root.json"),"-in",str(AREA/"bootstrap/1.root.p7s"),
        "-no-CApath","-no-CAstore","-out",os.devnull]
    command += ["-CAfile",str(TRUST/"root.pem")] if with_root else ["-no-CAfile"]
    res = subprocess.run(command, capture_output=True, timeout=12)
    put(control, {"argv":command,"exit_code":res.returncode,"stderr":res.stderr.decode("utf-8","replace")})
    assert (res.returncode==0) is with_root
    return (AREA/"bootstrap/1.root.json").read_bytes()


def state_read(path):
    known = {}
    for entry in ("root", "timestamp", "snapshot", "targets"):
        dest = path/(entry+".json")
        if dest.is_file():
            known[entry] = json.loads(dest.read_bytes())["signed"]["version"]
    return known


def case(app, label, view, state_dir, expected_error=None, expected_epoch=None, cold=True):
    output = AREA / "cases" / f"{app}-{label}"
    output.mkdir(parents=True, exist_ok=False)
    state_dir.mkdir(parents=True, exist_ok=True)
    initial = state_read(state_dir)
    bootstrap = None
    if cold:
        assert not list(state_dir.iterdir())
        bootstrap = root_cms(output/"bootstrap-cms.json", True)
    else:
        assert initial["root"]==2 and initial["timestamp"]==2
    download = ContainerTLS(app)
    targets = {}
    error = None
    phase = "load_initial_root"
    begin = stamp()
    try:
        client = Updater(str(state_dir), f"{ORIGIN}/{view}/metadata/", target_dir=str(state_dir),
                         target_base_url=f"{ORIGIN}/{view}/targets/", fetcher=download, bootstrap=bootstrap)
        phase = "refresh"
        client.refresh()
        phase = "download_target"
        names = ["manifest.json"] + (["enrollment.json"] if label in ("current","recover") else [])
        for name in names:
            info = client.get_targetinfo(name)
            assert info is not None
            payload = Path(client.download_target(info)).read_bytes()
            d = json.loads(payload)
            targets[name] = {"bytes":len(payload),"sha256":sha256(payload).hexdigest(),
                             "epoch":d.get("epoch")}
        phase = "verified"
    except (exceptions.RepositoryError, exceptions.DownloadError) as outcome:
        error = {"type":type(outcome).__name__,"detail":str(outcome)}
    final = state_read(state_dir)
    put(output/"RESULT.json",{"transport_app_container":app,"tuf_runtime":"Ubuntu 24.04 Linux user process",
        "kind":"external common TUF bootstrap client","view":view,"started_utc":begin,"ended_utc":stamp(),
        "cold_empty_cache_at_entry":cold,"qualified_bootstrap_delivered_out_of_band":cold,
        "preexisting_trusted_metadata":initial,"final_trusted_metadata":final,
        "expected_error":expected_error,"observed_error":error,"phase":phase,"targets":targets,
        "fetches":download.transcript})
    if expected_error is None:
        assert error is None and expected_epoch==targets["manifest.json"]["epoch"]
        expected = (TRUST/f"manifest-epoch{expected_epoch}.json").read_bytes()
        assert targets["manifest.json"]["sha256"]==sha256(expected).hexdigest()
        assert final["root"]==final["timestamp"]==final["snapshot"]==final["targets"]==expected_epoch
    else:
        assert error and error["type"] in expected_error,(label,error,expected_error)
        assert not targets


def run(stage):
    out = AREA / f"RUN_{stage.upper()}.json"
    with TemporaryDirectory(prefix=f"dcl-m606-tuf-{stage}-") as temporary:
        temp = Path(temporary)
        for app in APP_CLI:
            if stage=="online":
                warm = temp / app / "working"
                case(app,"current","current",warm,expected_epoch=2)
                case(app,"warm-rollback","prior",warm,expected_error=("BadVersionNumberError",),cold=False)
                case(app,"cold-prior","prior",temp/app/"cold-prior",expected_epoch=1)
                case(app,"bad-target","bad-target",temp/app/"bad-target",
                     expected_error=("LengthOrHashMismatchError",))
                case(app,"bad-signature","bad-signature",temp/app/"bad-signature",
                     expected_error=("UnsignedMetadataError",))
                case(app,"expired","expired",temp/app/"expired",
                     expected_error=("ExpiredMetadataError",))
                root_cms(AREA/"cases"/f"{app}-no-cms-root.json",False)
            elif stage=="offline":
                case(app,"offline","current",temp/app/"offline",expected_error=("DownloadError",))
            elif stage=="recovery":
                case(app,"recover","current",temp/app/"recover",expected_epoch=2)
            else:
                raise SystemExit("Expected online, offline or recovery stage")
    put(out, {"stage":stage,"local_python":sys.version,
              "loaded_packages":{name:package_metadata.version(name) for name in
                                 ("tuf","securesystemslib","urllib3","cryptography")},
              "containers":list(APP_CLI),"all_expectations_matched":True})
    print(f"Verified TUF baseline {stage} in both application transport contexts")


if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Expected one stage name")
    run(sys.argv[1])

