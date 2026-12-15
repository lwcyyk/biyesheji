"""Extract the published records. No model outputs enter the table."""
from pathlib import Path
import hashlib,zipfile,json
P=Path(__file__).resolve().parent
url='https://csrc.nist.gov/CSRC/media/Projects/Cryptographic-Algorithm-Validation-Program/documents/mac/gcmtestvectors.zip'
z=P.parent/'build/nist.zip'
assert hashlib.sha256(z.read_bytes()).hexdigest()=='f9fc479e134cde2980b3bb7cddbcb567b2cd96fd753835243ed067699f26a023'
name='gcmEncryptExtIV128.rsp'
s=zipfile.ZipFile(z).read(name).decode().replace('\r','')
h='[Keylen = 128]\n[IVlen = 96]\n[PTlen = 128]\n[AADlen = 128]\n[Taglen = 128]'
assert s.count(h)==1
rows=[dict(line.split(' = ') for line in block.splitlines()) for block in s.split(h)[1].split('[Keylen')[0].strip().split('\n\n') if block.strip()]
assert [int(row['Count']) for row in rows]==list(range(15))
(P/'cavp.json').write_text(json.dumps(dict(url=url,file=name,section=h,rows=rows),indent=2),encoding='utf8')
