"""Time one manual comparison of two archived public diagnostic digests.

This ordinary desktop exercise has no signing or dispatch functionality.
"""

from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import secrets
import sys
from time import perf_counter_ns
import tkinter as tk
from tkinter import font


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ANCHOR = "753464932edd6101c7b1554b092de465b92a3a12344382a9e64b179a2f715dc1"
INTENT = HERE / "comparison.intent.json"
RESULT = HERE / "comparison.actual.json"
REVIEW_NS = 20_000_000_000
SCOPE = "One ordinary, non-authorizing comparison of archived SHA-256 values. No live Commit or START."
BLUE = "#164582"
INK = "#17293D"
MUTED = "#485F76"
BG = "#F5F8FC"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def ref(path, data):
    return {"path": str(path), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def read(row):
    path = Path(row["path"])
    data = path.read_bytes()
    check(all(row[k] == v for k, v in ref(path, data).items()), path.name)
    return json.loads(data)


def store_once(path, value):
    body = (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    with path.open("xb") as stream:
        check(stream.write(body) == len(body), "SHORT_RECORD")
        stream.flush()
        os.fsync(stream.fileno())
    check(path.read_bytes() == body, "READBACK_CHANGED")
    return ref(path, body)


def evidence():
    anchor = ROOT / "G2_V1167_PARTIAL_LEDGER_V1.json"
    raw = anchor.read_bytes()
    check(sha256(raw).hexdigest() == ANCHOR, "LEDGER_PIN")
    ledger = json.loads(raw)
    check(ledger["state"] == "COMMITTED", "LEDGER_STATE")
    accepted = read(ledger["acceptance"])
    owner_ref = accepted["native_V1166_decision_owner_designation"]["receipt"]
    owner = read(owner_ref)
    check(owner["designation"]["role"] == "researcher_in_person" and owner["post_commit_decision"] is None,
          "DESIGNATION_ONLY")
    source = accepted["native_V1154_V1109_actual_transport"]
    checked = read(source["readback"])
    site = read(source["site_actual"])
    check(site["documents_issued"] == site["formal_native_starts"] == 0, "ARCHIVE_SCOPE")
    examples = []
    for case in ("normal", "stale"):
        value = checked["cases"][case]["request_payload_sha256"]
        recorded = site["exchanges"]["provider"]["effects"][case]["times"]["request_sha256"]
        check(value == recorded and len(value) == 64 and bytes.fromhex(value).hex() == value, case)
        examples.append(value)
    check(len(set(examples)) == 2, "DISTINCT_PUBLIC_EXAMPLES")
    time_ref = accepted["native_V1007_current_R8_receive_coverage"]["current_manager_and_issuer_control"]
    window = read(time_ref)["phase_window_predicates"]["covers_boundary"]["approval"]
    check(window["covered"] and window["candidate_latest_ms"] < window["cutoff_ms"], "R8_EXAMPLE")
    samples = {k: window["cutoff_ms"] - window["candidate_" + k + "_ms"] for k in ("earliest", "latest")}
    return {
        "anchor": ref(anchor, raw), "designation": owner_ref, "diagnostic": source["site_actual"],
        "independent_archive": source["readback"], "conditional_R8": time_ref,
        "example_windows_ms": samples, "examples": examples,
    }


def classification(elapsed_ns, answer, expected):
    if answer is None:
        return "TIMED_OUT" if elapsed_ns >= REVIEW_NS else "CANCELLED"
    if elapsed_ns >= REVIEW_NS:
        return "LATE_RESPONSE"
    return "MATCH_OBSERVED" if answer == expected else "MISMATCH_OBSERVED"


def format_digest(value):
    return "\n".join("   ".join(value[i:i + 8] for i in range(start, start + 32, 8))
                     for start in (0, 32))


class Comparison:
    def __init__(self, root, sources):
        self.root = root
        self.sources = sources
        self.start_ns = None
        self.finished = False
        self.intent = None
        self.expected = None
        self.timer = None
        self.status = None
        root.title("G2 · 现场核对用时观测")
        root.configure(bg=BG)
        root.protocol("WM_DELETE_WINDOW", lambda: self.finish(None))
        root.bind("<Escape>", lambda event: self.finish(None))
        families = font.families(root)
        self.family = "Microsoft YaHei UI" if "Microsoft YaHei UI" in families else "TkDefaultFont"
        self.fixed = "Consolas" if "Consolas" in families else "TkFixedFont"
        self.panel = tk.Frame(root, bg=BG, padx=26, pady=20)
        self.panel.pack(fill="both", expand=True)
        self.text("G2    /    人工核对计时", 11, BLUE, "bold")
        self.headline = self.text("准备好后再开始", 18, INK, "bold", 8)
        self.help = self.text("本次只测核对用时，不产生授权，也不启动正式实验。", 11, MUTED, pady=6)
        self.stage = tk.Frame(self.panel, bg=BG)
        self.stage.pack(fill="both", expand=True)
        self.hint = tk.Label(self.stage, text="开始后会出现一份参考摘要和两个选项。\n请在 20 秒内，点击与参考摘要完全相同的一行。",
                             bg="white", fg=INK, font=(self.family, 12), justify="left", anchor="w",
                             padx=20, pady=25)
        self.hint.pack(fill="both", expand=True, pady=12)
        self.actions = tk.Frame(self.panel, bg=BG)
        self.actions.pack(fill="x", pady=(10, 0))
        self.cancel = tk.Button(self.actions, text="取消", command=lambda: self.finish(None),
                                bg=BG, fg=MUTED, relief="flat", font=(self.family, 11), padx=15, pady=6)
        self.cancel.pack(side="left")
        self.begin = tk.Button(self.actions, text="开始核对", command=self.arm, bg=BLUE, fg="white",
                               activebackground="#113561", activeforeground="white", relief="flat",
                               font=(self.family, 11, "bold"), cursor="hand2", padx=20, pady=7)
        self.begin.pack(side="right")
        self.progress = tk.Label(self.actions, bg=BG, fg=MUTED, font=(self.family, 10))
        self.progress.pack(side="right")
        root.update_idletasks()
        scale = root.winfo_fpixels("1i") / 96
        width = min(round(680 * scale), root.winfo_screenwidth() - 28)
        height = min(round(534 * scale), root.winfo_screenheight() - 75)
        left = (root.winfo_screenwidth() - width) // 2
        top = max(0, (root.winfo_screenheight() - height) // 2 - 16)
        root.geometry(f"{width}x{height}+{left}+{top}")
        root.lift()

    def text(self, value, size, color, weight="normal", pady=0):
        label = tk.Label(self.panel, text=value, fg=color, bg=BG, font=(self.family, size, weight),
                         justify="left", anchor="w")
        label.pack(fill="x", pady=pady)
        return label

    def arm(self):
        if self.finished or self.intent is not None:
            return
        self.begin.configure(state="disabled")
        options = list(self.sources["examples"])
        if secrets.randbelow(2):
            options.reverse()
        target = secrets.choice(self.sources["examples"])
        self.expected = "AB"[options.index(target)]
        attempt = {
            "schema": "g2-v1168-manual-comparison-intent/1", "scope": SCOPE,
            "at_utc": datetime.now(timezone.utc).isoformat(), "source": ref(Path(__file__), Path(__file__).read_bytes()),
            "sources": self.sources, "target": target, "options": dict(zip("AB", options, strict=True)),
            "measurement_ceiling_ns": REVIEW_NS, "fixture_pid": os.getpid(), "automatic_retries": 0,
            "formal_native_starts": 0, "approval_files_created": 0,
        }
        try:
            self.intent = store_once(INTENT, attempt)
        except (OSError, ValueError):
            self.finished = True
            self.status = "INTENT_UNCONFIRMED"
            self.root.destroy()
            return
        self.hint.destroy()
        self.begin.destroy()
        self.headline.configure(text="哪一行与参考摘要完全相同？")
        self.help.configure(text="使用已归档的公开测试数据。点击 A 或 B 即可结束计时。")
        sample = tk.Label(self.stage, text="参考摘要", font=(self.family, 10, "bold"), bg=BG, fg=BLUE, anchor="w")
        sample.pack(fill="x", pady=(6, 0))
        digits = tk.Label(self.stage, text=format_digest(target), font=(self.fixed, 13, "bold"), justify="left",
                          anchor="w", bg="#E5EFFB", fg=INK, padx=16, pady=10)
        digits.pack(fill="x", pady=(3, 7))
        for label, value in zip("AB", options, strict=True):
            button = tk.Button(self.stage, text=label + "    " + format_digest(value).replace("\n", "\n     "),
                               bg="white", fg=INK, activebackground="#DCE9F7", relief="flat", anchor="w",
                               font=(self.fixed, 13), padx=16, pady=10, justify="left", cursor="hand2",
                               command=lambda choice=label: self.finish(choice))
            button.pack(fill="x", pady=4)
        self.start_ns = perf_counter_ns()
        self.tick()

    def tick(self):
        if self.finished:
            return
        left = REVIEW_NS - (perf_counter_ns() - self.start_ns)
        if left <= 0:
            self.finish(None)
            return
        self.progress.configure(text=f"剩余 {(left + 999_999_999) // 1_000_000_000} 秒")
        self.timer = self.root.after(50, self.tick)

    def finish(self, answer):
        if self.finished:
            return
        observed_ns = perf_counter_ns()
        self.finished = True
        if self.timer is not None:
            self.root.after_cancel(self.timer)
        if self.start_ns is None:
            self.status = "CANCELLED_BEFORE_MEASUREMENT"
            self.root.destroy()
            return
        elapsed = observed_ns - self.start_ns
        self.status = classification(elapsed, answer, self.expected)
        result = {
            "schema": "g2-v1168-manual-comparison-result/1", "scope": SCOPE, "intent": self.intent,
            "state": self.status, "fixture_pid": os.getpid(), "start_ns": self.start_ns,
            "observed_ns": observed_ns, "elapsed_ns": elapsed, "choice": answer, "expected": self.expected,
            "timing_scope": "From preparing to paint the comparison to the local UI callback. Excludes startup, authorization, sealing, transfer and verification. A sample does not bound future human response time.",
            "site_decision_issued": False, "formal_dispatch_allowed": False,
            "formal_native_starts": 0, "formal_native_remaining": 1, "automatic_retries": 0,
        }
        if self.status == "MATCH_OBSERVED":
            result["conditional_residual_ns_before_other_costs"] = {
                name: width * 1_000_000 - elapsed for name, width in self.sources["example_windows_ms"].items()
            }
        try:
            store_once(RESULT, result)
        except (OSError, ValueError):
            self.status = "RESULT_UNCONFIRMED"
        self.root.destroy()


def main():
    check(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "ISOLATED_READER_REQUIRED")
    check(not INTENT.exists() and not RESULT.exists(), "MEASUREMENT_ALREADY_SPENT")
    sources = evidence()
    root = tk.Tk()
    window = Comparison(root, sources)
    print(json.dumps({"state": "WAITING_FOR_LOCAL_COMPARISON", "fixture_pid": os.getpid()}), flush=True)
    root.mainloop()
    print(json.dumps({"state": window.status, "formal_native_starts": 0}), flush=True)


if __name__ == "__main__":
    main()
