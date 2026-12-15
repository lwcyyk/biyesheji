"""Single readback of two data archives. Caller owns the live read-only handles."""
from pathlib import Path
from hashlib import sha256
import os, stat, msvcrt

WIDTHS={'A':450560,'B':49152}
BLOCK=65536

def require(condition,name):
    if not condition: raise ValueError(name)

def _write(stream,data):
    return stream.write(data)

def _sync(stream):
    os.fsync(stream.fileno())

def _read(fd,width):
    return os.read(fd,width)

def _close(stream):
    stream.close()

class ArchiveWindow:
    """A successful return covers data and pinned identity, not the authority of the directory."""
    def __init__(self,directory,guard,stack):
        require(type(directory) is type(Path()) and directory.is_absolute() and '..' not in directory.parts,
                'DIRECTORY_SCOPE')
        self.directory=directory
        self.guard=guard
        self.stack=stack
        self.receipts={}
        self.originals=[]
        self.state='COLLECTING'
        self.active=None

    def _fact(self,fd,stage):
        rec=self.active
        rec['metadata_bytes']+=24
        h=msvcrt.get_osfhandle(fd)
        file_id=self.guard.file_id(h)
        st=os.fstat(fd)
        require(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not st.st_file_attributes&0x400,
                'ARCHIVE_SINGLE_REGULAR')
        rec['facts'][stage]=dict(identity=file_id,bytes=st.st_size,mtime=st.st_mtime_ns,links=st.st_nlink)
        return file_id,st

    def _read_checked(self,fd,count,eof=False):
        rec=self.active
        bill=dict(width=count,returned=None,eof=eof)
        require(rec['read_requested']+count<=rec['bytes']+1,'LOCAL_READ_BOUND')
        rec['reads'].append(bill)
        rec['read_requested']+=count
        data=_read(fd,count)
        bill['returned']=len(data)
        rec['read_returned']+=len(data)
        require(len(data)==(0 if eof else count),'ARCHIVE_EOF' if eof else 'ARCHIVE_SHORT_READ')
        return data

    def store(self,key,data,expected):
        require(self.state=='COLLECTING' and key in WIDTHS and key not in self.receipts,'ARCHIVE_ONCE')
        self.state='UNKNOWN_NO_RETRY'
        path=self.directory/(key+'.deflate')
        rec=dict(path=str(path),stage='input',state='UNKNOWN_NO_RETRY',write_requested=0,write_returned=None,
             read_requested=0,read_returned=0,reads=[],metadata_bytes=0,facts={},sync=False,closed=False,
             bridge_closed=False,acquired=False,bytes_checked=0,has_eof=False)
        self.receipts[key]=self.active=rec
        require(type(data)is bytes and 0<len(data)<=WIDTHS[key] and len(data)==expected['bytes'] and
                sha256(data).hexdigest()==expected['sha256'],'ARCHIVE_INPUT_REFERENCE')
        rec['bytes']=len(data)
        rec['stage']='directory'
        for p in reversed((self.directory,*self.directory.parents)):
            info=p.lstat()
            require(stat.S_ISDIR(info.st_mode) and not stat.S_ISLNK(info.st_mode) and
                    not info.st_file_attributes&0x400,'ARCHIVE_PARENT')
        rec['stage']='exclusive_open'
        bridge=None
        writer=path.open('xb',buffering=0)
        try:
            try:
                rec['stage']='initial'
                identity,initial=self._fact(writer.fileno(),'initial')
                require(initial.st_size==0,'ARCHIVE_NEW_EMPTY')
                rec['stage']='write'
                rec['write_requested']=len(data)
                n=_write(writer,data)
                rec['write_returned']=n
                require(n==len(data),'ARCHIVE_SHORT_WRITE')
                rec['stage']='flush'
                writer.flush()
                rec['stage']='sync'
                _sync(writer)
                rec['sync']=True
                rec['stage']='written'
                same,final=self._fact(writer.fileno(),'written')
                require(same==identity and final.st_size==len(data),'ARCHIVE_WRITTEN_ID')
                # Keep the object alive while replacing the writer with a deny-write read handle.
                rec['stage']='bridge'
                bridge=path.open('rb',buffering=0)
                token,stable=self._fact(bridge.fileno(),'bridge')
                require(token==identity and stable.st_size==len(data),'ARCHIVE_BRIDGE_ID')
                rec['stage']='writer_close'
            finally:
                rec['close_issued']=True
                _close(writer)
                rec['closed']=writer.closed
                require(writer.closed,'ARCHIVE_CLOSE')
            rec['stage']='pin'
            fd,h=self.guard.original_source(self.stack,path)
            rec['acquired']=True
            self.originals.append((fd,h,rec))
            token,before=self._fact(fd,'read_start')
            require(token==identity and before.st_size==len(data),'ARCHIVE_HANDOFF_ID')
            rec['stage']='bridge_close'
        finally:
            if bridge is not None:
                rec['bridge_close_issued']=True
                bridge.close()
                rec['bridge_closed']=bridge.closed
                require(bridge.closed,'ARCHIVE_BRIDGE_CLOSE')
        # Only this pass consumes data. Compare it byte-for-byte and hash the returned bytes.
        rec['stage']='readback'
        total=0
        digest=sha256()
        view=memoryview(data)
        while total<len(data):
            n=min(BLOCK,len(data)-total)
            raw=self._read_checked(fd,n)
            require(raw==view[total:total+n],'ARCHIVE_BODY_MISMATCH')
            digest.update(raw)
            total+=n
            rec['bytes_checked']=total
        rec['stage']='eof'
        self._read_checked(fd,1,True)
        rec['has_eof']=True
        rec['stage']='end'
        actual,after=self._fact(fd,'read_end')
        require(actual==identity and (before.st_size,before.st_mtime_ns)==(after.st_size,after.st_mtime_ns),
                'ARCHIVE_UNSTABLE')
        checksum=digest.hexdigest()
        require(checksum==expected['sha256'],'ARCHIVE_DIGEST')
        rec.update(stage='held',state='DATA_CHECKED_ORIGINAL_HELD',identity=actual,sha256=checksum,
                   links=after.st_nlink,mtime=after.st_mtime_ns)
        self.state='COLLECTING'
        return dict(path=str(path),identity=actual,bytes=total,sha256=checksum)

    def finish(self):
        require(self.state=='COLLECTING' and set(self.receipts)==set(WIDTHS) and len(self.originals)==2,'ARCHIVE_SET')
        self.state='UNKNOWN_NO_RETRY'
        identifiers=set()
        for fd,h,rec in self.originals:
            self.active=rec
            token,now=self._fact(fd,'retained_end')
            require(token==rec['identity'] and token not in identifiers and
                    (now.st_size,now.st_mtime_ns)==(rec['bytes'],rec['mtime']),'ARCHIVE_PIN_END')
            identifiers.add(token)
        self.state='ORIGINALS_CHECKED_RELEASE_PENDING'
        return len(identifiers)
