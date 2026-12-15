"""R56 ordinary corpus control. Decode verification bytes only, never import or execute them."""
from _sha2 import sha256
import json
from pathlib import PureWindowsPath
import zlib

PROFILES={
 'A':(71,1788443,125930,450560,'fb74e7f4d26d85eee3c669953bc7d6fed24f91f06ee85c8e681026e092e6f730'),
 'B':(8,182076,64452,49152,'459d1d48ef06940df079ef3d2625e8b2054b40d2c57a79ab8577b6a2c8c0504a'),
 'C':(1,187148,187148,49152,'1395cc6d4883cd7b896f3307a94be60018bd437b8c43cf86236cb9552d3a3044')}
MEMBERS={'ROOT':('A','C'),'H':('A','B','C'),'L':('A','B','C'),'W':('A','B')}
BLOCK=16384
LIB=PureWindowsPath(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\Lib')

def need(ok,message):
    if not ok:raise ValueError(message)

def canonical(rows):
    return json.dumps(rows,ensure_ascii=True,separators=(',',':'),sort_keys=True).encode('ascii')

def validate(group,rows):
    need(group in PROFILES,'PROFILE')
    COUNT,TOTAL,MAX_ITEM,MAX_STREAM,CORPUS=PROFILES[group]
    need(type(rows) is list and len(rows)==COUNT,'FILE_COUNT')
    previous=None
    identifiers=set()
    total=0
    for row in rows:
        need(type(row) is dict and set(row)=={'path','identity','bytes','sha256'},'FIELDS')
        need(type(row['path']) is str and 0<len(row['path'])<=511,'PATH_WIDTH')
        p=PureWindowsPath(row['path'])
        need(p.is_absolute() and str(p)==row['path'] and p.suffix=='.py' and '..' not in p.parts,'SCOPE')
        need(previous is None or previous<p,'ORDER_OR_ALIAS')
        previous=p
        for key,size in [('identity',48),('sha256',64)]:
            v=row[key]
            need(type(v) is str and len(v)==size and all(c in '0123456789abcdef' for c in v),'IDENTIFIER')
        need(row['identity'] not in identifiers,'REPEATED_ID')
        identifiers.add(row['identity'])
        need(type(row['bytes']) is int and 0<=row['bytes']<=MAX_ITEM,'FILE_WIDTH')
        if row['bytes']==0:
            need(p==LIB/'urllib'/'__init__.py' and row['sha256']==sha256(b'').hexdigest(),'EMPTY_SOURCE')
        total+=row['bytes']
    need(total==TOTAL and sha256(canonical(rows)).hexdigest()==CORPUS,'LOCKED_CORPUS')

def verify_only(group,rows,packed,expected,check_original):
    validate(group,rows)
    COUNT,TOTAL,MAX_ITEM,MAX_STREAM,CORPUS=PROFILES[group]
    need(type(packed) is bytes and 0<len(packed)<=MAX_STREAM,'TRANSPORT_WIDTH')
    need(sha256(packed).hexdigest()==expected,'TRANSPORT_DIGEST')
    decoder=zlib.decompressobj()
    pos=0
    pending=b''
    calls=0
    total=0
    largest=0
    def pull(limit):
        nonlocal pos,pending,calls,largest
        need(0<limit<=BLOCK and calls<256,'DECODE_LIMIT')
        if not pending and pos<len(packed):
            pending=packed[pos:pos+BLOCK]
            pos+=len(pending)
        size=len(pending)
        calls+=1
        try:out=decoder.decompress(pending,limit)
        except zlib.error as error:raise ValueError('TRANSPORT_FORMAT') from error
        pending=decoder.unconsumed_tail
        need(not decoder.unused_data,'TRAILING_DATA')
        need(out or len(pending)<size or decoder.eof,'PREMATURE_END')
        largest=max(largest,len(out))
        return out
    # The caller retains the original of each path from before till after digest comparison.
    with_verified=0
    for row in rows:
        with check_original(row) as fact:
            need(fact==(row['identity'],row['bytes'],1),'ORIGINAL_BINDING')
            h=sha256()
            left=row['bytes']
            while left:
                need(not decoder.eof,'PREMATURE_END')
                data=pull(min(left,BLOCK))
                h.update(data)
                left-=len(data)
                total+=len(data)
            need(h.hexdigest()==row['sha256'],'FILE_DIGEST')
        with_verified+=1
    while not decoder.eof:
        need(not pull(1),'EXTRA_PLAINTEXT')
    need(not pending and not decoder.unused_data and pos==len(packed) and total==TOTAL,'TRANSPORT_EXACT_END')
    return dict(files=with_verified,logical_bytes=total,compressed_bytes=pos,decoder_calls=calls,
                largest_output_block=largest,stream_end=True)
