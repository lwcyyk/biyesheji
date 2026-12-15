"""Charge fixed archive slots before an exclusive, one-shot write."""

from hashlib import sha256
import os


CAPS = {
    "fixture.execution.intent.json": 8192,
    "fixture.stdout.raw": 1024,
    "fixture.stderr.raw": 1024,
    "fixture.terminal.actual.json": 16384,
    "archive.summary.actual.json": 65536,
    "archive.tail.actual.json": 8192,
    "archive.readback.actual.json": 65536,
    "fixture.unknown.actual.json": 8192,
    "unknown.stdout.prefix.raw": 1024,
    "unknown.stderr.prefix.raw": 1024,
    "unknown.final.stdout.raw": 1024,
    "unknown.final.stderr.raw": 1024,
    "fixture.unknown_terminal.actual.json": 16384,
}


class Retention:
    """The caller owns an independently qualified, initially empty directory."""

    def __init__(self, directory, maximum_bytes):
        if type(maximum_bytes) is not int or sum(CAPS.values()) > maximum_bytes:
            raise ValueError("OUTER_ARCHIVE_RESERVATION")
        if not directory.is_dir() or any(directory.iterdir()):
            raise ValueError("OUTER_ARCHIVE_EMPTY_DIRECTORY_REQUIRED")
        self.directory = directory
        self.entries = {}

    @staticmethod
    def _open(path):
        return path.open("xb", buffering=0)

    def write(self, leaf, raw):
        if type(leaf) is not str or leaf not in CAPS:
            raise ValueError("OUTER_ARCHIVE_SLOT")
        if leaf in self.entries:
            raise ValueError("OUTER_ARCHIVE_SLOT_ALREADY_SPENT")
        if type(raw) is not bytes or len(raw) > CAPS[leaf]:
            raise ValueError("OUTER_ARCHIVE_RECORD_WIDTH")
        entry = {"state":"UNKNOWN_NO_RETRY", "requested_bytes":len(raw), "write_returned_bytes":None}
        self.entries[leaf] = entry
        path = self.directory / leaf
        with self._open(path) as output:
            count = output.write(raw)
            entry["write_returned_bytes"] = count
            if count != len(raw):
                raise OSError("OUTER_ARCHIVE_SHORT_WRITE")
            os.fsync(output.fileno())
        entry.update(state="CLOSED_WRITTEN", sha256=sha256(raw).hexdigest())

    @property
    def charged_bytes(self):
        return sum(row["requested_bytes"] for row in self.entries.values())
