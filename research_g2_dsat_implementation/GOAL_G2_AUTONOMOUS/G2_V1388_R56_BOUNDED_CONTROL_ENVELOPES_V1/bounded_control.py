"""Bounded verification data only. The caller independently pins the physical byte stream."""
from _sha2 import sha256
import zlib

CONTROL_MAGIC=b'G2R56D01'
CONTROL_MAX=262144
CONTROL_WIRE_MAX=65536
def control_require(ok,issue):
    if not ok:raise ValueError(issue)
def control_pack(raw):
    control_require(type(raw)is bytes and 0<len(raw)<=CONTROL_MAX,'PLAIN_LENGTH')
    packet=CONTROL_MAGIC+len(raw).to_bytes(4,'little')+sha256(raw).digest()+zlib.compress(raw,9)
    control_require(len(packet)<=CONTROL_WIRE_MAX,'WIRE_LENGTH')
    return packet
def control_unpack(packet,pinned):
    control_require(type(packet)is bytes and 44<len(packet)<=CONTROL_WIRE_MAX,'WIRE_LENGTH')
    control_require(type(pinned)is str and len(pinned)==64 and sha256(packet).hexdigest()==pinned,'CONTROL_PIN')
    control_require(packet[:8]==CONTROL_MAGIC,'CONTROL_DOMAIN')
    n=int.from_bytes(packet[8:12],'little')
    control_require(0<n<=CONTROL_MAX,'PLAIN_LENGTH')
    obj=zlib.decompressobj()
    try:
        plain=obj.decompress(packet[44:],n+1)
    except zlib.error as exc:
        raise ValueError('DEFLATE_ERROR') from exc
    control_require(obj.eof and not obj.unused_data and not obj.unconsumed_tail,'CONTROL_BOUNDARY')
    control_require(len(plain)==n,'DECODED_LENGTH')
    control_require(sha256(plain).digest()==packet[12:44],'PLAIN_DIGEST')
    return plain
