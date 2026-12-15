"""Provide the existing collector interface over a bounded archive writer."""

from hashlib import sha256
import json


class ArchiveHelpers:
    def __init__(self, retention):
        self.retention = retention

    def record(self, path, raw):
        if path.parent != self.retention.directory:
            raise ValueError("OUTER_ARCHIVE_PATH_OUTSIDE_BOUND_DIRECTORY")
        self.retention.write(path.name, raw)
        return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}

    def document(self, path, value):
        raw = (json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode("utf-8")
        return self.record(path,raw)
