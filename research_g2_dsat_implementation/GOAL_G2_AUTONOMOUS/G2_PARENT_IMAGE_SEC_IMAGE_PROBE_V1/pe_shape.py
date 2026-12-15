from pathlib import Path
import struct,hashlib,json
r=Path(__file__).resolve().parent;p=r/'original.exe';b=p.read_bytes();off=struct.unpack_from('<I',b,60)[0];assert b[:2]==b'MZ' and b[off:off+4]==b'PE\0\0';opt=off+24;magic=struct.unpack_from('<H',b,opt)[0];assert magic==0x20b
out={'schema':'g2-sec-image-pe-shape/1','file_bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'pe_magic':hex(magic),'section_alignment':struct.unpack_from('<I',b,opt+32)[0],'size_of_image':struct.unpack_from('<I',b,opt+56)[0],'size_of_headers':struct.unpack_from('<I',b,opt+60)[0],'scope':'PE header fields only; virtual residency, committed pages and mapped-I/O costs remain unmeasured.'}
assert out['file_bytes']==244736 and out['size_of_image']==1449984
with (r/'pe_shape.json').open('xb') as f:f.write((json.dumps(out,indent=2)+'\n').encode())
print(json.dumps(out))
