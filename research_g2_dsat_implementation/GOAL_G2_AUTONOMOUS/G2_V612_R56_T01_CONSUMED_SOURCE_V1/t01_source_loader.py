"""Bind selected Python module execution to an exact original source read."""

import _sha2
import msvcrt
from pathlib import Path
import sys


T01_PYTHON_MODULES = ('shutil', 'bz2', 'lzma', '_compression')
_external = sys.modules['_frozen_importlib_external']


def require_t01(condition, issue):
    if not condition:
        raise ImportError(issue)


class T01SourceFinder:
    def __init__(self, rows, backend, io_call):
        require_t01(set(rows) == set(T01_PYTHON_MODULES), 'T01_SOURCE_SET')
        require_t01(not set(rows).intersection(sys.modules), 'T01_SOURCE_ALREADY_LOADED')
        self.rows = rows
        self.io_call = io_call
        self.backend = backend
        self.file_info_opcode = backend.API_NAMES.index('GetFileInformationByHandleEx')
        self.completed = {}
        self.requested = 0
        self.calls = 0

    def find_spec(self, fullname, path=None, target=None):
        if fullname not in self.rows:
            return None
        expected = self.rows[fullname]
        original = _external.PathFinder.find_spec(fullname, path, target)
        require_t01(original is not None and type(original.loader) is _external.SourceFileLoader and
                    Path(original.origin) == Path(expected['path']) and fullname not in self.completed,
                    'T01_SOURCE_RESOLUTION')
        original.loader = T01SourceLoader(fullname, original.origin, self, expected)
        original.cached = None
        return original

    def call(self, name, function, *args, **kwargs):
        self.calls += 1
        return self.io_call(name, function, *args, **kwargs)

    def identity(self, file):
        result = bytearray(24)
        frame = self.backend.Frame()
        handle = msvcrt.get_osfhandle(file.fileno())
        self.call('t01.source.identity', self.backend.invoke, frame, self.file_info_opcode,
                  (handle, 18, result, len(result)))
        saved = frame.snapshot()
        require_t01(saved['stage'] == 2 and saved['raw_return'] == 1, 'T01_SOURCE_IDENTITY_QUERY')
        frame.ack()
        return f'{int.from_bytes(result[:8], "little"):016x}' + result[8:].hex()


class T01SourceLoader(_external.SourceFileLoader):
    def __init__(self, fullname, path, finder, reference):
        super().__init__(fullname, path)
        self.finder, self.reference = finder, reference

    def get_code(self, _fullname):
        raise ImportError('T01_SOURCE_EXEC_ORIGINAL_HANDLE_REQUIRED')

    def exec_module(self, module):
        finder = self.finder
        reference = self.reference
        size = reference['bytes']
        require_t01(type(size) is int and size > 0, 'T01_SOURCE_LENGTH')
        source = finder.call('t01.source.open', Path(self.path).open, 'rb', buffering=0)
        try:
            before = finder.identity(source)
            require_t01(before == reference['identity'], 'T01_SOURCE_WRONG_ORIGINAL')
            finder.requested += size + 1
            raw = finder.call('t01.source.read', source.read, size + 1)
            digest = _sha2.sha256(raw).hexdigest()
            require_t01(len(raw) == size and digest == reference['sha256'], 'T01_SOURCE_WRONG_BYTES')
            code = self.source_to_code(raw, self.path)
            exec(code, module.__dict__)
            after = finder.identity(source)
            require_t01(after == before, 'T01_SOURCE_CHANGED_AFTER_EXEC')
        finally:
            finder.call('t01.source.close', source.close)
        finder.completed[self.name] = {'module':self.name,'path':self.path,'identity':after,
                                       'bytes':len(raw),'sha256':digest,'executed':True}


def select_t01_rows(sources):
    rows = {}
    for row in sources:
        path = Path(row['path'])
        if path.suffix == '.py' and path.stem in T01_PYTHON_MODULES:
            require_t01(path.stem not in rows, 'T01_SOURCE_AMBIGUOUS')
            rows[path.stem] = row
    require_t01(set(rows) == set(T01_PYTHON_MODULES), 'T01_SOURCE_SET_INCOMPLETE')
    return rows
