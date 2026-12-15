"""Bounded Win64 memory layouts adapted from the existing R62 direct ABI.

This module does not load native code or dispatch calls on import.
"""

def need(value, code):
    if not value:
        raise ValueError(code)


class _Buffer:
    def __init__(self, size, initial=b"", *, root=None, offset=0):
        self._size = size
        self._root = bytearray(size) if root is None else root
        self._offset = offset
        self._keep = []
        if initial:
            need(len(initial) <= size, "ABI_BUFFER_INITIAL_SIZE")
            self.view()[:len(initial)] = initial
    def view(self):
        return memoryview(self._root)[self._offset:self._offset+self._size]
    @property
    def raw(self):
        return bytes(self.view())


class _ScalarMeta(type):
    def __mul__(cls, count):
        class Array(_Buffer):
            _size = cls._size * count
            def __init__(self, *values, root=None, offset=0):
                super().__init__(type(self)._size, root=root, offset=offset)
                need(len(values) <= count, "ABI_ARRAY_INITIAL_SIZE")
                for i, value in enumerate(values):
                    self.view()[i*cls._size:(i+1)*cls._size] = (int(value)&((1<<(8*cls._size))-1)).to_bytes(cls._size,"little")
            def __getitem__(self, index):
                need(0 <= index < count, "ABI_ARRAY_INDEX")
                return int.from_bytes(self.view()[index*cls._size:(index+1)*cls._size],"little",signed=cls._signed)
        return Array


class _Scalar(_Buffer, metaclass=_ScalarMeta):
    _size, _signed = 8, False
    def __init__(self, value=0):
        super().__init__(type(self)._size)
        self.value = value
    @property
    def value(self):
        return int.from_bytes(self.view(),"little",signed=self._signed)
    @value.setter
    def value(self, value):
        self.view()[:] = (int(value)&((1<<(8*self._size))-1)).to_bytes(self._size,"little")


class _U32(_Scalar):
    _size = 4


class _I32(_U32):
    _signed = True


class _I64(_Scalar):
    _signed = True


class _Wide(_Buffer):
    def __init__(self, value):
        if type(value) is int:
            super().__init__(2*value)
        else:
            data = value.encode("utf-16-le") + bytes(2)
            super().__init__(len(data),data)
    @property
    def value(self):
        raw = self.raw
        end = next((i for i in range(0,len(raw),2) if raw[i:i+2] == bytes(2)),len(raw))
        return raw[:end].decode("utf-16-le")


class _Address:
    def __init__(self, backend, owner):
        self.owner, self.value = owner, backend.address(owner.view())
    def __int__(self):
        return self.value


class _Struct(_Buffer):
    _layout = {}
    def __init__(self, *values, root=None, offset=0):
        super().__init__(type(self)._size,root=root,offset=offset)
        for name,value in zip(self._layout,values):
            setattr(self,name,value)
    def __getattr__(self,name):
        offset,kind = self._layout[name]
        if issubclass(kind,_Struct) or not issubclass(kind,_Scalar):
            return kind(root=self._root,offset=self._offset+offset)
        return int.from_bytes(self.view()[offset:offset+kind._size],"little",signed=kind._signed)
    def __setattr__(self,name,value):
        if name.startswith("_"):
            object.__setattr__(self,name,value); return
        offset,kind = self._layout[name]
        if value is None: value=0
        if isinstance(value,_Address): self._keep.append(value.owner)
        self.view()[offset:offset+kind._size]=(int(value)&((1<<(8*kind._size))-1)).to_bytes(kind._size,"little")


def _struct(name,size,layout):
    return type(name,(_Struct,),{"_size":size,"_layout":layout})


class _DirectMemory:
    c_void_p = c_size_t = c_uint64 = _Scalar
    c_uint32, c_int32, c_int64 = _U32, _I32, _I64
    def __init__(self,backend): self.backend=backend
    @staticmethod
    def sizeof(value): return value._size
    @staticmethod
    def byref(value): return value.view()
    @staticmethod
    def create_unicode_buffer(value): return _Wide(value)
    @staticmethod
    def create_string_buffer(value,size=None):
        return _Buffer(value) if type(value) is int else _Buffer(len(value)+1 if size is None else size,value)
    def cast(self,value,target):
        need(target is _Scalar,"ABI_POINTER_CAST")
        return _Address(self.backend,value)
    @staticmethod
    def arguments(values):
        return tuple(v.view() if isinstance(v,_Buffer) else int(v) if isinstance(v,_Address) else v for v in values)


