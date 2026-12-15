import sys
SELF='D:\\G2-CC02-FormalHostCode-V1\\g2_native_job_zip_control_v14.py'
PYTHON='D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python.exe'
REFERENCE={'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1283_NATIVE_CURRENT_P14_WORKSPACE_INPUTS_V1\\REVIEW_ONLY\\runtime_certificate.unapproved.json', 'bytes': 3552, 'sha256': '5d7b1fe8d3207a0d0aa4c8444c689747429407193ce9dc27d919fed74efde791'}
SOURCE={'path': 'D:\\G2-CC02-FormalHostCode-V1\\g2_native_job_zip_control_v14.py', 'bytes': 100314, 'sha256': '7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63'}
def runtime():
    global argparse, hashlib, json, os, Path, stat, struct, sys
    global time, traceback, threading, queue, INPUT, WRITE, ROLE_BUS
    global SOURCE_IO, SOURCE_ZIP, SOURCE_FILE_OPEN, SOURCE_FILE_VIEW
    import argparse, json, os, stat, struct, sys, ast
    import _io as SOURCE_IO, zipimport as SOURCE_ZIP, linecache
    import io as source_file_io
    import _sha2
    hashlib = type("R62BuiltinSHA256", (), {"sha256": staticmethod(_sha2.sha256)})
    import time, traceback, threading, queue
    from pathlib import Path
    INPUT = {"calls": 0, "bytes": 0, "meter": None,
             "_source_raw": {}, "_source_lines": {}, "_source_view_state": "NOT_PREPARED",
             "_source_view_bytes": 0, "_source_view_line_count": 0}
    # Qualified sources stay immutable through the independently held pins.
    # Before that proof, the standard traceback still retains frames/locations;
    # the existing pre-Writer INCOMPLETE evidence path remains authoritative.
    linecache.getlines = _source_view_lines
    linecache.checkcache = lambda filename=None: None
    # Match only the measured original C traceback reader. Path.open's
    # full signature and all forensic raw reads retain their original path.
    SOURCE_FILE_OPEN = getattr(source_file_io.open, "_g2_original_source_open", source_file_io.open)
    _source_view_file_open._g2_original_source_open = SOURCE_FILE_OPEN
    # The unchanged C formatter requires a real readonly fd for encoding
    # detection and its lseek. Its subsequent line reads use paid raw bytes.
    class SourceFileView(SOURCE_IO.BytesIO):
        def __init__(self, data, source_file):
            super().__init__(data)
            self._source_file = source_file

        def fileno(self):
            return self._source_file.fileno()

        def close(self):
            source_file = getattr(self, "_source_file", None)
            self._source_file = None
            try:
                if source_file is not None:
                    source_file.close()
            finally:
                super().close()

    SOURCE_FILE_VIEW = SourceFileView
    source_file_io.open = _source_view_file_open
    WRITE = None
    ROLE_BUS = None

def _source_view_file_open(*args, **kwargs):
    own = INPUT["_source_raw"].get(SELF)
    if (type(own) is bytes and len(args) == 2 and not kwargs
            and type(args[0]) is str and args[0] == SELF and args[1] == "rb"):
        source_file = SOURCE_FILE_OPEN(*args, **kwargs)
        try:
            return SOURCE_FILE_VIEW(own, source_file)
        except BaseException:
            source_file.close()
            raise
    return SOURCE_FILE_OPEN(*args, **kwargs)

def _source_view_lines(filename, module_globals=None):
    # Standard frozen-source memoization: no stat, file open or cache refill.
    if INPUT["_source_view_state"] != "READY":
        return ()
    return INPUT["_source_lines"].get(filename, ())

def _source_view_prepare(origin):
    need(INPUT["_source_view_state"] == "NOT_PREPARED", "SOURCE_VIEW_ONCE")
    INPUT["_source_view_state"] = "PREPARING"
    previous = SOURCE_IO.open_code
    try:
        need(threading.active_count() == 1, "SOURCE_VIEW_SINGLE_PREPARE_THREAD")
        archive = str(Path(PYTHON).parent / "stdlib.zip")
        refs = origin["code_archive"]
        members = tuple(refs["members"])
        need(refs["path"] == archive and len(members) == 64 and len(set(members)) == 64,
             "SOURCE_VIEW_FIXED_MEMBER_SET")
        own = INPUT["_source_raw"][SELF]
        packed = INPUT["_source_raw"][archive]
        need(type(own) is bytes and type(packed) is bytes and
             len(packed) == refs["bytes"] and hashlib.sha256(packed).hexdigest() == refs["sha256"] and
             refs["sha256"] == "002cb3205697f247004dd442834b7686a78a989e2c561c8e764af4b914ef2e26",
             "SOURCE_VIEW_PINNED_BYTES")
        def memory_open_code(path):
            need(os.fspath(path) == archive, "SOURCE_VIEW_ONLY_PINNED_ARCHIVE")
            return SOURCE_IO.BytesIO(packed)
        SOURCE_IO.open_code = memory_open_code
        # Use the frozen CPython3.12 ZIP reader on the paid byte stream.
        # __new__ plus its normal table avoids constructor filesystem stats.
        directory = SOURCE_ZIP._read_directory(archive)
        need({key.replace("\\", "/") for key in directory} == set(members), "SOURCE_VIEW_EXACT_ARCHIVE_ENTRIES")
        view = {}
        size, count = 0, 0
        for member in members:
            need(type(member) is str and member.endswith(".py") and "\\" not in member and
                 not member.startswith("/") and ".." not in member.split("/"),
                 "SOURCE_VIEW_MEMBER_SCOPE")
            logical = member[:-3].replace("/", ".")
            if logical.endswith(".__init__"):
                logical = logical[:-9]
            loader = SOURCE_ZIP.zipimporter.__new__(SOURCE_ZIP.zipimporter)
            loader.archive = archive
            parent = logical.rpartition(".")[0].replace(".", "\\")
            loader.prefix = parent + "\\" if parent else ""
            loader._files = directory
            text = loader.get_source(logical)
            need(type(text) is str, "SOURCE_VIEW_SOURCE_REQUIRED")
            lines = text.replace("\r\n", "\n").replace("\r", "\n").splitlines(True)
            if lines and not lines[-1].endswith("\n"):
                lines[-1] += "\n"
            size += len(text.encode("utf-8"))
            count += len(lines)
            need(size <= 2097152 and count <= 65536, "SOURCE_VIEW_MEMORY_DOMAIN")
            view[archive + "\\" + member.replace("/", "\\")] = tuple(lines)
        text = (own[3:] if own.startswith(b"\xef\xbb\xbf") else own).decode("utf-8")
        lines = text.replace("\r\n", "\n").replace("\r", "\n").splitlines(True)
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        size += len(own)
        count += len(lines)
        need(size <= 2097152 and count <= 65536, "SOURCE_VIEW_MEMORY_DOMAIN")
        view[SELF] = tuple(lines)
        need(len(view) == 65, "SOURCE_VIEW_ENTRY_COUNT")
        INPUT["_source_lines"] = view
        INPUT["_source_view_bytes"] = size
        INPUT["_source_view_line_count"] = count
        INPUT["_source_view_state"] = "READY"
    except BaseException:
        INPUT["_source_view_state"] = "INCOMPLETE"
        raise
    finally:
        SOURCE_IO.open_code = previous

def need(condition, label):
    if not condition:
        raise Refusal(label)

class Refusal(RuntimeError):
    pass

def read_known(record):
    with Path(record['path']).open('rb',buffering=0) as fd:
        raw=fd.read(record['bytes']+1)
    assert len(raw)==record['bytes'] and hashlib.sha256(raw).hexdigest()==record['sha256']
    return raw

def size_graph():
    raw=INPUT['_source_raw']
    lines=INPUT['_source_lines']
    kinds={}
    seen=set()
    def walk(v):
        ident=id(v)
        if ident in seen:return 0
        seen.add(ident)
        name=type(v).__name__
        n=sys.getsizeof(v)
        kinds[name]=kinds.get(name,0)+n
        if type(v) is dict:
            for k,x in v.items():
                n+=walk(k)+walk(x)
        elif type(v) is tuple:
            for item in v:n+=walk(item)
        else:assert type(v) in (bytes,str)
        return n
    raw_size=walk(raw)
    line_size=walk(lines)
    assert raw_size+line_size==sum(kinds.values())
    return dict(total=raw_size+line_size,raw_objects=raw_size,incremental_line_objects=line_size,
                count=len(seen),by_type=kinds)

def snapshot():
    assert INPUT['_source_view_state']=='READY'
    assert len(INPUT['_source_lines'])==65 and len(INPUT['_source_raw'])==2
    h=hashlib.sha256()
    length=count=0
    for path,lines in INPUT['_source_lines'].items():
        assert type(lines) is tuple
        h.update(path.encode('utf8')+b'\0')
        for item in lines:
            b=item.encode('utf8')
            h.update(b)
            length+=len(b)
            count+=1
        h.update(b'\0')
    assert count==INPUT['_source_view_line_count']
    return dict(graph=size_graph(),raw_payload=sum(len(x) for x in INPUT['_source_raw'].values()),
        raw_id=id(INPUT['_source_raw']),lines_id=id(INPUT['_source_lines']),
        entries=len(INPUT['_source_lines']),utf8_before_normalization=INPUT['_source_view_bytes'],
        normalized_bytes=length,lines=count,sha256=h.hexdigest())

def emit(kind,row):
    data=json.dumps(dict(kind=kind,slot=SLOT,pid=os.getpid(),time_ns=time.perf_counter_ns(),observation=row),
        separators=(',',':')).encode('ascii')+b'\n'
    assert len(data)<1500 and sys.stdout.buffer.write(data)==len(data)
    sys.stdout.buffer.flush()

if __name__=='__main__':
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
    assert len(sys.argv)==3 and sys.argv[1]=='--ordinary-source-view' and sys.argv[2] in ('one','two','three','four')
    SLOT=sys.argv[2]
    runtime()
    assert Path(sys.executable)==Path(PYTHON)
    emit('boot',dict(version=sys.version.split()[0],view=INPUT['_source_view_state']))
    assert sys.stdin.buffer.read(1)==b'B'
    origin=json.loads(read_known(REFERENCE))
    assert not origin['approved'] and not origin['closure_verified'] and origin['source_sha256']==SOURCE['sha256']
    INPUT['_source_raw'][SELF]=read_known(SOURCE)
    INPUT['_source_raw'][origin['code_archive']['path']]=read_known(origin['code_archive'])
    _source_view_prepare(origin)
    retained=snapshot()
    emit('ready',retained)
    assert sys.stdin.buffer.read(1)==b'Q'
    check=snapshot()
    assert check==retained
    emit('intact',check)
    assert sys.stdin.buffer.read(1)==b'E'
    assert INPUT['_source_view_state']=='READY' and id(INPUT['_source_raw'])==retained['raw_id'] and id(INPUT['_source_lines'])==retained['lines_id']
    emit('closed_window',dict(same_objects=True,original_main_calls=0,role_calls=0))
